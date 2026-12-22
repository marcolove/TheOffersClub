"""
Funzioni aggiuntive del bot:
 4) storico prezzi costruito dal bot (data/prices_hist.json) + filtro sconti gonfiati
    + riga "prezzo più basso degli ultimi N giorni" nei post;
 5) link dai post alla classifica del sito collegata al prodotto;
 7) avvisi di errore e report giornaliero in privato (secret TELEGRAM_ADMIN_CHAT_ID).
Tutte le soglie si possono cambiare in config.py (valori predefiniti qui sotto).
"""
import html
import json
import os
import re
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import config
from bot import site
from bot.telegram import CAPTION_MAX
ROOT = os.path.dirname(os.path.dirname(__file__))
DATA = os.path.join(ROOT, "data")
HIST = os.path.join(DATA, "prices_hist.json")
ROME = ZoneInfo("Europe/Rome")
# 4) storico prezzi
HIST_DAYS = getattr(config, "PRICE_HISTORY_DAYS", 60)            # giorni di storico tenuti
HIST_MAX_ASINS = getattr(config, "PRICE_HISTORY_MAX_ASINS", 3000)
LOW_DAYS = getattr(config, "PRICE_LOW_DAYS", 30)                 # "prezzo più basso degli ultimi N giorni"
MIN_HIST_DAYS = getattr(config, "PRICE_HISTORY_MIN_DAYS", 5)     # giorni distinti di rilevazioni per giudicare
INFLATED_FILTER = getattr(config, "INFLATED_FILTER", True)
INFLATED_TOLERANCE = getattr(config, "INFLATED_TOLERANCE", 0.03) # prezzo "uguale" alla mediana entro il 3%
# 5) link classifiche
RANK_LINK = getattr(config, "RANK_LINK_IN_POSTS", True)
# 7) report
REPORT_HOUR = getattr(config, "REPORT_HOUR", 21)                 # ora italiana del report giornaliero
ALERT_MAX = 15                                                   # righe di errore per messaggio
IGNORE_ERRORS = ("message is not modified", "message to edit not found")
ERR_RX = re.compile(r"errore|error|traceback|exception|attenzione|non creato|non installata", re.I)
def _load(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default
def _eur(x):
    return f"{x:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")
class Tee:
    """Copia di quello che il bot scrive nel log, per trovare gli errori da segnalare."""
    def __init__(self, out):
        self.out, self.lines = out, []
        self.encoding = getattr(out, "encoding", "utf-8")
    def write(self, s):
        self.out.write(s)
        for ln in s.splitlines():
            if ln.strip():
                self.lines.append(ln)
    def flush(self):
        self.out.flush()
    def isatty(self):
        return False
class Extras:
    def __init__(self, state, site_url, now, dry=False):
        self.state, self.now, self.dry = state, now, dry
        self.site_url = (site_url or "").rstrip("/")
        self.day = now.astimezone(ROME).strftime("%Y-%m-%d")
        self.hist = _load(HIST, {})
        self.expired = 0
        self.verdict = {}                       # (asin, prezzo) -> True/False: un solo controllo per giro
        self.ranks = self._load_ranks()
        self.tee = Tee(sys.stdout)
        sys.stdout = self.tee
    # ------------------------------------------------------------------ 4) storico prezzi
    def observe(self, asin, price):
        """Una rilevazione al giorno per prodotto: si tiene il prezzo più basso del giorno."""
        if not asin or not price or price <= 0:
            return
        h = self.hist.setdefault(asin, {})
        h[self.day] = round(min(price, h.get(self.day, price)), 2)
    def observe_offers(self, offers):
        for o in offers or []:
            if o.get("origin") == "api" and o.get("asin") and o.get("price"):
                self.observe(o["asin"], o["price"])
    def ingest_prices_json(self):
        """Prezzi letti OGGI da classifiche/refresh_prices (data/prices.json) entrano nello storico."""
        for asin, v in _load(os.path.join(DATA, "prices.json"), {}).items():
            if not isinstance(v, dict) or not v.get("price"):
                continue
            try:
                at = datetime.fromisoformat(v["at"]).astimezone(ROME).strftime("%Y-%m-%d")
            except (KeyError, ValueError, TypeError):
                continue
            if at == self.day:
                self.observe(asin, v["price"])
    def _past(self, asin, days):
        """Prezzi dei giorni PRECEDENTI a oggi, negli ultimi 'days' giorni."""
        start = (self.now.astimezone(ROME) - timedelta(days=days)).strftime("%Y-%m-%d")
        return [p for d, p in self.hist.get(asin, {}).items() if start <= d < self.day]
    def is_inflated(self, o):
        """True se il prezzo "scontato" non è più basso del prezzo abituale rilevato dal bot:
        cioè il prezzo di listino è stato alzato per mostrare uno sconto finto."""
        if not INFLATED_FILTER or o.get("origin") != "api" or not o.get("asin") or not o.get("price"):
            return False
        key = (o["asin"], o["price"])
        if key in self.verdict:
            return self.verdict[key]
        past = self._past(o["asin"], LOW_DAYS)
        res = False
        if len(past) >= MIN_HIST_DAYS:
            s = sorted(past)
            median = s[len(s) // 2]
            res = o["price"] >= median * (1 - INFLATED_TOLERANCE)
            if res:
                print(f"[storico] scartato {o['asin']}: {_eur(o['price'])} è il prezzo abituale "
                      f"(mediana {len(past)} giorni {_eur(median)}), sconto non reale")
        self.verdict[key] = res
        return res
    def low_line(self, o):
        past = self._past(o.get("asin", ""), LOW_DAYS)
        if len(past) >= MIN_HIST_DAYS and o.get("price") and o["price"] < min(past) - 0.005:
            return f"📊 Prezzo più basso degli ultimi {LOW_DAYS} giorni"
        return ""
    def save_history(self):
        if self.dry:
            return
        start = (self.now.astimezone(ROME) - timedelta(days=HIST_DAYS)).strftime("%Y-%m-%d")
        out = {}
        for a, h in self.hist.items():
            h = {d: p for d, p in h.items() if d >= start}
            if h:
                out[a] = h
        if len(out) > HIST_MAX_ASINS:                  # tiene i prodotti visti più di recente
            out = dict(sorted(out.items(), key=lambda kv: max(kv[1]), reverse=True)[:HIST_MAX_ASINS])
        with open(HIST, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    # ------------------------------------------------------------------ 5) link classifiche
    def _load_ranks(self):
        if not RANK_LINK or not self.site_url:
            return []
        try:
            arts = site.load_articles("classifiche", "")
        except Exception as e:
            print(f"[classifiche] link nei post non disponibili: {e}")
            return []
        auto = _load(os.path.join(DATA, "classifiche.json"), {})
        out = []
        for a in arts:
            asins = {p.get("asin") for p in auto.get(a["slug"], {}).get("items", [])}
            asins |= {p[0] for p in a.get("products") or [] if p}
            out.append({"slug": a["slug"], "title": a["title"], "niche": a["niche"],
                        "search": a["search"], "exclude": a["exclude"],
                        "min": a.get("min_price"), "max": a.get("max_price"), "asins": asins})
        return out
    def rank_for(self, o):
        """Classifica collegata: prima quella che contiene il prodotto, poi per parole chiave."""
        asin, title = o.get("asin"), (o.get("title") or "").lower()
        for r in self.ranks:
            if asin and asin in r["asins"]:
                return r
        for r in self.ranks:
            if not r["search"] or (r["niche"] and r["niche"] != o.get("niche")):
                continue
            if not any(w in title for w in r["search"]) or any(w in title for w in r["exclude"]):
                continue
            p = o.get("price")
            if p and ((r["min"] and p < r["min"]) or (r["max"] and p > r["max"])):
                continue
            return r
        return None
    def rank_line(self, o):
        r = self.rank_for(o)
        if not r:
            return ""
        url = f"{self.site_url}/classifiche/{r['slug']}/"
        return (f'🏆 <a href="{html.escape(url, quote=True)}">'
                f'{html.escape(r["title"], quote=False)}</a>')
    # ------------------------------------------------------------------ testo del post
    def enrich(self, text, o):
        """Aggiunge le righe prima della riga finale (avviso affiliato). Se il post è una foto e
        il testo supererebbe il limite della didascalia, la riga della classifica viene tolta."""
        extra = [x for x in (self.low_line(o), self.rank_line(o)) if x]
        if not extra:
            return text
        lines = text.split("\n")
        if len(lines) >= 2 and lines[-2] == "":
            new = lines[:-2] + [""] + extra + lines[-2:]
        else:
            new = lines + [""] + extra
        out = "\n".join(new)
        if o.get("image") and len(out) > CAPTION_MAX and len(extra) > 1:
            return self.enrich_one(text, extra[0])
        if o.get("image") and len(out) > CAPTION_MAX:
            return text
        return out
    @staticmethod
    def enrich_one(text, line):
        lines = text.split("\n")
        if len(lines) >= 2 and lines[-2] == "":
            out = "\n".join(lines[:-2] + ["", line] + lines[-2:])
        else:
            out = f"{text}\n\n{line}"
        return out if len(out) <= CAPTION_MAX else text
    # ------------------------------------------------------------------ 7) avvisi e report
    def count_post(self, chat_id):
        rep = self.state.setdefault("report", {})
        if rep.get("day") != self.day:
            rep.clear()
            rep.update({"day": self.day, "posts": {}, "expired": 0, "errors": 0, "sent": False})
        if not self.dry:
            rep["posts"][chat_id] = rep["posts"].get(chat_id, 0) + 1
    def _errors(self):
        out = []
        for ln in self.tee.lines:
            if ERR_RX.search(ln) and not any(s in ln.lower() for s in IGNORE_ERRORS):
                out.append(ln.strip()[:300])
        return list(dict.fromkeys(out))
    def finish(self, tg):
        sys.stdout = self.tee.out
        admin = os.getenv("TELEGRAM_ADMIN_CHAT_ID", "").strip()
        rep = self.state.setdefault("report", {})
        if rep.get("day") != self.day:
            rep.clear()
            rep.update({"day": self.day, "posts": {}, "expired": 0, "errors": 0, "sent": False})
        errs = self._errors()
        if not self.dry:
            rep["expired"] = rep.get("expired", 0) + self.expired
            rep["errors"] = rep.get("errors", 0) + len(errs)
        if not admin:
            return
        if errs:
            body = "\n".join(html.escape(e, quote=False) for e in errs[:ALERT_MAX])
            more = f"\n… e altri {len(errs) - ALERT_MAX}" if len(errs) > ALERT_MAX else ""
            tg.call("sendMessage", chat_id=admin, text=f"⚠️ <b>Errori nel giro del bot</b>\n<code>{body}</code>{more}",
                    parse_mode="HTML", disable_web_page_preview="true")
        h = self.now.astimezone(ROME).hour
        if h >= REPORT_HOUR and not rep.get("sent"):
            tot = sum(rep.get("posts", {}).values())
            rows = "\n".join(f"• {html.escape(str(c), quote=False)}: {n}"
                             for c, n in sorted(rep.get("posts", {}).items()))
            text = (f"📊 <b>Report {self.now.astimezone(ROME):%d/%m}</b>\n"
                    f"Post pubblicati: {tot}\n{rows}\n"
                    f"Offerte segnate come terminate: {rep.get('expired', 0)}\n"
                    f"Righe di errore nei giri: {rep.get('errors', 0)}")
            if tg.call("sendMessage", chat_id=admin, text=text, parse_mode="HTML",
                       disable_web_page_preview="true") and not self.dry:
                rep["sent"] = True
