"""
Funzioni aggiuntive del bot:
 4) STORICO PREZZI del bot (data/price_history.json)
    - riga nel post: "📊 Prezzo più basso rilevato dal bot dal 12/12" oppure
      "📊 Minimo rilevato dal bot: 39,99 € (15/12)";
    - filtro "sconti gonfiati": se il prezzo di solito è già questo, lo sconto non è reale.
    La Creators API non dà lo storico: il bot lo costruisce da solo con i prezzi che vede
    (ricerche, controllo dei post, aggiornamento prezzi del sito). Serve qualche giorno di dati.
 5) COLLEGAMENTO CLASSIFICHE: se il prodotto è in una classifica del sito, il post lo dice
    con il link alla pagina ("🏆 N° 2 tra Le migliori friggitrici ad aria").
 7) REPORT E AVVISI in privato su Telegram (serve TELEGRAM_ADMIN_CHAT_ID):
    - avviso subito se nel giro ci sono errori (stesso errore: al massimo ogni ALERT_REPEAT_HOURS);
    - report giornaliero dopo REPORT_HOUR: post per canale, ricerche a vuoto, offerte terminate.
"""
import hashlib
import html
import io
import json
import os
import re
import statistics
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import config
ROOT = os.path.dirname(os.path.dirname(__file__))
DATA = os.path.join(ROOT, "data")
HISTORY_FILE = os.path.join(DATA, "price_history.json")
RANKS_FILE = os.path.join(DATA, "classifiche.json")
PRICES_FILE = os.path.join(DATA, "prices.json")
ROME = ZoneInfo("Europe/Rome")
CAPTION_MAX = 950                     # come in telegram.py: oltre, Telegram toglierebbe la foto
# ------------------------------------------------------------------ impostazioni (config.py facoltativo)
PRICE_HISTORY = getattr(config, "PRICE_HISTORY", True)               # riga storico nei post
PRICE_HISTORY_MIN_DAYS = getattr(config, "PRICE_HISTORY_MIN_DAYS", 3)  # giorni di dati prima di mostrarla
PRICE_HISTORY_KEEP_DAYS = getattr(config, "PRICE_HISTORY_KEEP_DAYS", 90)
FAKE_DISCOUNT_FILTER = getattr(config, "FAKE_DISCOUNT_FILTER", True)
FAKE_MIN_POINTS = getattr(config, "FAKE_MIN_POINTS", 5)                # rilevazioni minime per giudicare
FAKE_MIN_DAYS = getattr(config, "FAKE_MIN_DAYS", 7)                    # su almeno N giorni
FAKE_TOLERANCE = getattr(config, "FAKE_TOLERANCE", 0.05)               # prezzo "solito" entro +5%
RANK_LINK_IN_POSTS = getattr(config, "RANK_LINK_IN_POSTS", True)
REPORT_HOUR = getattr(config, "REPORT_HOUR", 21)                       # report dopo quest'ora (italiana)
ALERT_REPEAT_HOURS = getattr(config, "ALERT_REPEAT_HOURS", 6)
ERROR_PATTERNS = re.compile(r"errore|ATTENZIONE|non pubblicata|non creato|non ottenuto|"
                            r"non aggiornato|non verificabile|Traceback|Exception", re.I)
IGNORE_PATTERNS = re.compile(r"message is not modified|nessun risultato|NoResults|ItemsNotFound", re.I)
SEARCH_RX = re.compile(r"^\[(amazon-api|hub)\] (\S+)/.* p\d+: (\d+) prodotti, (\d+) utili")
def _load(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default
def _save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=0)
def eur(x):
    return f"{x:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")
class Tee(io.TextIOBase):
    """Copia tutto quello che il bot stampa: serve al report e agli avvisi di errore."""
    def __init__(self, stream):
        self.stream, self.lines, self._buf = stream, [], ""
    def write(self, s):
        self.stream.write(s)
        self._buf += s
        while "\n" in self._buf:
            line, self._buf = self._buf.split("\n", 1)
            self.lines.append(line)
        return len(s)
    def flush(self):
        self.stream.flush()
class Extras:
    def __init__(self, state, site_url, now, dry=False):
        self.state, self.now, self.dry = state, now, dry
        self.site_url = (site_url or "").rstrip("/")
        self.hist = _load(HISTORY_FILE, {})
        self.tee = Tee(sys.stdout)
        sys.stdout = self.tee
        self._ranks = None
        self.posts = {}                  # chat -> post pubblicati in questo giro
        self.expired = 0
    # ============================================================== 4) storico prezzi
    def observe(self, asin, price, when=None):
        """Registra un prezzo visto (al massimo un punto ogni 3 ore per prodotto)."""
        if not asin or not price or price <= 0:
            return
        when = when or self.now
        h = self.hist.setdefault(asin, {"first": when.isoformat(), "pts": []})
        pts = h["pts"]
        if pts:
            last_at = datetime.fromisoformat(pts[-1][0])
            if when - last_at < timedelta(hours=3):
                if price < pts[-1][1]:
                    pts[-1] = [pts[-1][0], round(float(price), 2)]
                return
        pts.append([when.isoformat(), round(float(price), 2)])
    def observe_offers(self, offers):
        for o in offers or []:
            if o.get("origin") == "api":
                self.observe(o.get("asin"), o.get("price"))
    def ingest_prices_json(self):
        """Prezzi aggiornati dal bot per il sito (rankings.refresh_prices / update)."""
        for asin, c in _load(PRICES_FILE, {}).items():
            if c.get("price") and c.get("at"):
                try:
                    self.observe(asin, c["price"], datetime.fromisoformat(c["at"]))
                except ValueError:
                    pass
    def _points(self, asin, days=None):
        h = self.hist.get(asin)
        if not h:
            return None, []
        pts = h["pts"]
        if days:
            lim = (self.now - timedelta(days=days)).isoformat()
            pts = [p for p in pts if p[0] >= lim]
        return datetime.fromisoformat(h["first"]), pts
    def history_line(self, o):
        """Riga per il post (vuota se i dati sono pochi). Va calcolata PRIMA di registrare
        il prezzo attuale."""
        if not PRICE_HISTORY or not o.get("price") or o.get("origin") != "api":
            return ""
        first, pts = self._points(o.get("asin"))
        if not pts or self.now - first < timedelta(days=PRICE_HISTORY_MIN_DAYS):
            return ""
        low_at, low = min(pts, key=lambda p: p[1])
        since = first.astimezone(ROME).strftime("%d/%m")
        if o["price"] <= low + 0.01:
            return f"📊 Prezzo più basso rilevato dal bot dal {since}"
        when = datetime.fromisoformat(low_at).astimezone(ROME).strftime("%d/%m")
        return f"📊 Minimo rilevato dal bot: {eur(low)} ({when})"
    def is_inflated(self, o):
        """True se lo sconto sembra gonfiato: nelle ultime settimane il prezzo era già di solito
        questo (mediana entro FAKE_TOLERANCE), quindi il prezzo barrato non è reale."""
        if not FAKE_DISCOUNT_FILTER or not o.get("price") or o.get("origin") != "api":
            return False
        first, pts = self._points(o.get("asin"), days=30)
        if len(pts) < FAKE_MIN_POINTS:
            return False
        span = datetime.fromisoformat(pts[-1][0]) - datetime.fromisoformat(pts[0][0])
        if span < timedelta(days=FAKE_MIN_DAYS):
            return False
        typical = statistics.median(p[1] for p in pts)
        if typical <= o["price"] * (1 + FAKE_TOLERANCE):
            print(f"[storico] scartato {o.get('asin')}: prezzo solito {eur(typical)}, "
                  f"oggi {eur(o['price'])} (sconto dichiarato {o.get('discount')}%)")
            return True
        return False
    def save_history(self):
        lim = (self.now - timedelta(days=PRICE_HISTORY_KEEP_DAYS)).isoformat()
        out = {}
        for asin, h in self.hist.items():
            pts = [p for p in h["pts"] if p[0] >= lim]
            if pts:
                out[asin] = {"first": max(h["first"], pts[0][0]) if h["first"] < lim else h["first"],
                             "pts": pts}
        self.hist = out
        if not self.dry:
            _save(HISTORY_FILE, out)
    # ============================================================== 5) collegamento classifiche
    def _rank_index(self):
        if self._ranks is None:
            self._ranks = {}
            data = _load(RANKS_FILE, {})
            titles = {}
            try:
                from bot import site
                titles = {a["slug"]: a["title"] for a in site.load_articles("classifiche", "")}
            except Exception as ex:
                print(f"[classifiche] titoli non letti: {ex}")
            for slug, r in data.items():
                if slug not in titles:                  # classifica tolta o in bozza
                    continue
                for i, p in enumerate(r.get("items", []), 1):
                    if p.get("asin") and p["asin"] not in self._ranks:
                        self._ranks[p["asin"]] = (slug, i, titles[slug])
        return self._ranks
    def rank_line(self, o):
        if not RANK_LINK_IN_POSTS or not self.site_url or not o.get("asin"):
            return ""
        hit = self._rank_index().get(o["asin"])
        if not hit:
            return ""
        slug, pos, title = hit
        url = f"{self.site_url}/classifiche/{slug}/#p{pos}"
        label = html.escape(title, quote=False)
        return f'🏆 N° {pos} tra <a href="{html.escape(url, quote=True)}">{label}</a>'
    # ============================================================== testo del post
    def enrich(self, text, o):
        """Aggiunge storico e classifica sopra la riga finale (avviso affiliato), senza superare
        il limite della didascalia (altrimenti Telegram pubblicherebbe senza foto)."""
        extra = [x for x in (self.history_line(o), self.rank_line(o)) if x]
        lines = text.split("\n")
        while extra:
            new = lines[:-2] + [""] + extra + lines[-2:] if len(lines) >= 2 else lines + [""] + extra
            out = "\n".join(new)
            if not o.get("image") or len(out) <= CAPTION_MAX:
                return out
            extra.pop()                                 # troppo lungo: tolgo l'ultima riga aggiunta
        return text
    # ============================================================== 7) report e avvisi
    def count_post(self, chat):
        self.posts[chat] = self.posts.get(chat, 0) + 1
    def _admin(self):
        return (os.getenv("TELEGRAM_ADMIN_CHAT_ID", "").strip()
                or str(getattr(config, "ADMIN_CHAT_ID", "") or "").strip())
    def _send_admin(self, tg, text):
        chat = self._admin()
        if not chat or self.dry or tg.dry:
            return False
        return bool(tg.call("sendMessage", chat_id=chat, text=text[:4000], parse_mode="HTML",
                            disable_web_page_preview="true"))
    def _accumulate(self):
        """Somma le statistiche del giro in state["stats"][giorno]."""
        day = self.now.astimezone(ROME).strftime("%Y-%m-%d")
        st = self.state.setdefault("stats", {})
        d = st.setdefault(day, {"runs": 0, "posts": {}, "searches": 0, "empty": {}, "expired": 0, "errors": 0})
        d["runs"] += 1
        for chat, n in self.posts.items():
            d["posts"][chat] = d["posts"].get(chat, 0) + n
        d["expired"] += self.expired
        errors = []
        for ln in self.tee.lines:
            m = SEARCH_RX.match(ln.strip())
            if m:
                d["searches"] += 1
                if m.group(4) == "0":
                    key = m.group(2)
                    d["empty"][key] = d["empty"].get(key, 0) + 1
            if ERROR_PATTERNS.search(ln) and not IGNORE_PATTERNS.search(ln):
                errors.append(ln.strip()[:300])
        d["errors"] += len(errors)
        for k in sorted(st)[:-7]:                       # tiene solo gli ultimi 7 giorni
            del st[k]
        return day, d, errors
    def finish(self, tg):
        """Fine giro: statistiche, avviso errori, report giornaliero. Mai bloccante."""
        try:
            day, d, errors = self._accumulate()
            meta = self.state.setdefault("admin", {})
            if errors:
                sig = hashlib.sha1("\n".join(sorted(set(re.sub(r"\d+", "#", e) for e in errors))).encode()).hexdigest()
                last = meta.get("alert_at", "")
                old = (self.now - timedelta(hours=ALERT_REPEAT_HOURS)).isoformat()
                if sig != meta.get("alert_sig") or last < old:
                    body = "\n".join(f"• {html.escape(e, quote=False)}" for e in list(dict.fromkeys(errors))[:15])
                    if self._send_admin(tg, f"⚠️ <b>Errori nel giro del bot</b> ({len(errors)})\n\n{body}"):
                        meta.update({"alert_sig": sig, "alert_at": self.now.isoformat()})
            h = self.now.astimezone(ROME).hour
            if h >= REPORT_HOUR and meta.get("report_day") != day:
                if self._send_admin(tg, self.report_text(day, d)):
                    meta["report_day"] = day
        except Exception as ex:
            print(f"[report] non inviato: {ex}")
        finally:
            sys.stdout = self.tee.stream
    def report_text(self, day, d):
        names = {config.HUB["channel"]: "General"}
        names.update({n["channel"]: n["name"] for n in config.NICHES.values()})
        tot = sum(d["posts"].values())
        lines = [f"📈 <b>Report {datetime.fromisoformat(day):%d/%m}</b> · {d['runs']} giri", "",
                 f"<b>Post pubblicati: {tot}</b>"]
        for chat, name in names.items():
            lines.append(f"• {html.escape(name, quote=False)}: {d['posts'].get(chat, 0)}")
        lines += ["", f"🔎 Ricerche Amazon: {d['searches']}"]
        if d["empty"]:
            worst = sorted(d["empty"].items(), key=lambda x: -x[1])
            lines.append("Ricerche senza offerte utili: " + ", ".join(f"{k} {v}" for k, v in worst))
        lines.append(f"❌ Offerte segnate come terminate: {d['expired']}")
        lines.append(f"⚠️ Righe di errore nel log: {d['errors']}")
        lines.append(f"📊 Prodotti nello storico prezzi: {len(self.hist)}")
        return "\n".join(lines)
