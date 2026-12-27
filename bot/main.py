"""
Esecuzione completa: controlla le offerte scadute -> pubblica le nuove -> aggiorna il sito.
Uso:  python -m bot.main            (pubblica davvero)
      python -m bot.main --dry-run  (prova senza inviare nulla)
      python -m bot.main --site-only
      python -m bot.main --force    (ignora la fascia oraria)
"""
import hashlib
import json
import os
import random
import re
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import config
from bot import quality, rankings, site, sources
from bot.extras import Extras
from bot.telegram import (Telegram, build_markup, expired_text, format_hub_pinned, format_niche_pinned,
                          format_offer)
ROOT = os.path.dirname(os.path.dirname(__file__))
STATE = os.path.join(ROOT, "data", "state.json")
HISTORY = os.path.join(ROOT, "data", "history.json")
ROME = ZoneInfo("Europe/Rome")
EXTRA = None                       # storico prezzi, link classifiche, report (vedi bot/extras.py)
_REJECT_LOGGED = set()             # offerte scartate per qualità: una riga di log per prodotto
VARIETY = None                     # ultimi post per canale: niente tipi ripetuti o prodotti quasi uguali
# Valori da config.py (con un valore predefinito se la riga manca)
MIN_HOUR = getattr(config, "MIN_HOUR", 8)
MAX_HOUR = getattr(config, "MAX_HOUR", 22)
MIN_POSTS = getattr(config, "MIN_POSTS_PER_NICHE_PER_RUN", 1)
MAX_POSTS = getattr(config, "MAX_POSTS_PER_NICHE_PER_RUN", 2)
PEAK_HOURS = set(getattr(config, "PEAK_HOURS", []))
PEAK_MAX_POSTS = getattr(config, "PEAK_MAX_POSTS", MAX_POSTS)
OFFPEAK_POST_CHANCE = getattr(config, "OFFPEAK_POST_CHANCE", 1.0)
MIN_DISCOUNT = getattr(config, "MIN_DISCOUNT", 15)
MIN_SAVING_VALUE = getattr(config, "MIN_SAVING_VALUE", 5)
PRICE_MAX_AGE_HOURS = getattr(config, "PRICE_MAX_AGE_HOURS", 24)
PREVIEW_FALLBACK = getattr(config, "PREVIEW_FALLBACK", False)   # True = senza foto usa l'anteprima del link
# Offerte scadute
EXPIRE_AUTO_HOURS = getattr(config, "EXPIRE_AUTO_HOURS", 24)    # prezzo scritto a mano: dopo N ore "non più garantito" (0 = mai)
TRACK_DAYS = getattr(config, "TRACK_DAYS", 3)                   # per quanti giorni il bot segue un post
PRICE_RISE_TOLERANCE = getattr(config, "PRICE_RISE_TOLERANCE", 0.03)  # +3% sul prezzo = offerta finita
EXPIRED_IMAGE = getattr(config, "EXPIRED_IMAGE", True)          # foto grigia con la scritta
LABEL_END = getattr(config, "EXPIRED_LABEL_END", "TERMINATA")
LABEL_STALE = getattr(config, "EXPIRED_LABEL_STALE", "SCADUTA")
# Controllo prezzi dei post già pubblicati (risparmia richieste alla Creators API):
# i post delle ultime EXPIRE_RECENT_HOURS ore si controllano a ogni giro, quelli più vecchi
# al massimo una volta ogni EXPIRE_OLD_CHECK_HOURS ore.
EXPIRE_RECENT_HOURS = getattr(config, "EXPIRE_RECENT_HOURS", 6)
EXPIRE_OLD_CHECK_HOURS = getattr(config, "EXPIRE_OLD_CHECK_HOURS", 3)
# Messaggi fissati: se il testo non è cambiato non si chiama Telegram; si ricontrolla comunque
# una volta ogni PIN_RECHECK_HOURS ore (es. messaggio fissato cancellato a mano).
PIN_RECHECK_HOURS = getattr(config, "PIN_RECHECK_HOURS", 24)
# ------------------------------------------------------------------ Solo prodotti "veri"
# Vale per le offerte trovate in automatico (API Amazon, eBay). I prodotti che metti a mano
# nel CSV li hai scelti tu e non vengono filtrati.
MIN_PRICE = getattr(config, "MIN_PRICE", 15)            # per nicchia: "min_price" in NICHES
EXCLUDE_WORDS = getattr(config, "EXCLUDE_WORDS", [
    "ricambio", "ricambi", "di ricambio", "pezzi di ricambio", "parti di ricambio",
    "compatibile con", "compatibili con", "compatibile per", "compatibili per",
    "adatto per", "adatta per", "adatti per", "adatto a", "sostituzione", "sostitutivo",
    "sostitutiva", "sostitutivi", "in sostituzione", "replacement", "spare", "compatible",
    "kit riparazione", "guarnizione", "guarnizioni", "o-ring", "spazzola di ricambio",
    "testine di ricambio", "filtro di ricambio", "filtri di ricambio", "sacchetti per",
    "cover per", "custodia per", "pellicola", "vetro temperato", "skin", "adesivo", "adesivi",
    "usato", "ricondizionato", "difettoso",
])
def _rx(words):
    words = [w.strip().lower() for w in words if w and w.strip()]
    if not words:
        return None
    return re.compile(r"(?<!\w)(" + "|".join(re.escape(w) for w in words) + r")(?!\w)", re.IGNORECASE)
_GLOBAL_RX = _rx(EXCLUDE_WORDS)
def is_real_product(o):
    """False per ricambi, accessori e articoli troppo economici (solo offerte automatiche)."""
    if o.get("origin") == "csv":
        return True
    niche = config.NICHES.get(o.get("niche"), {})
    title = o.get("title", "")
    min_price = niche.get("min_price", MIN_PRICE)
    if o.get("price") and o["price"] < min_price:
        return False
    if _GLOBAL_RX and _GLOBAL_RX.search(title):
        return False
    extra = _rx(niche.get("exclude_words", []))
    if extra and extra.search(title):
        return False
    return True
def load(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default
def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
def italy_hour():
    """Ora italiana esatta (gestisce ora legale/solare)."""
    return datetime.now(ROME).hour
def in_active_hours(h):
    if MIN_HOUR <= MAX_HOUR:
        return MIN_HOUR <= h <= MAX_HOUR
    return h >= MIN_HOUR or h <= MAX_HOUR          # fascia a cavallo della mezzanotte (es. 20-2)
def posts_limit(h):
    """Post massimi per canale in questo giro: di più nelle ore di punta, meno nelle altre."""
    if h in PEAK_HOURS:
        return random.randint(max(MIN_POSTS, 1), max(MIN_POSTS, 1, PEAK_MAX_POSTS))
    if random.random() >= OFFPEAK_POST_CHANCE:
        return 0
    return random.randint(MIN_POSTS, max(MIN_POSTS, MAX_POSTS))
def good_enough(o):
    """Filtro di qualità. I prodotti del CSV (senza prezzo o con prezzo a mano) passano sempre."""
    if not o.get("price") or o.get("manual_price"):
        return True
    if (o.get("discount") or 0) < MIN_DISCOUNT:
        return False
    niche = config.NICHES.get(o.get("niche"), {})
    min_saving = niche.get("min_saving", MIN_SAVING_VALUE)   # risparmio minimo per canale
    if min_saving >= 0:
        old = o.get("old_price") or 0
        if old - o["price"] < min_saving:           # es. da 10 € a 9 €: non vale un post
            return False
    why = quality.why_rejected(o)                   # sconto non credibile o prodotto datato
    if why:
        if o.get("key") not in _REJECT_LOGGED:
            _REJECT_LOGGED.add(o.get("key"))
            print(f"[qualità] scartato {o.get('asin') or o.get('key')}: {why}")
        return False
    if EXTRA and EXTRA.is_inflated(o):              # sconto gonfiato secondo lo storico del bot
        return False
    return True
def varied(chat, o):
    """True se il post non ripete un tipo di prodotto o un prodotto quasi uguale già usciti di
    recente in quel canale (vedi quality.Variety)."""
    if not VARIETY:
        return True
    why = VARIETY.why_not(chat, o)
    if why:
        k = ("v", chat, o.get("key"))
        if k not in _REJECT_LOGGED:
            _REJECT_LOGGED.add(k)
            print(f"[varietà] {chat}: salto {o.get('asin') or o.get('key')} ({why})")
        return False
    return True
def niche_chat(o):
    return config.NICHES.get(o.get("niche"), {}).get("channel", "")
def block_keywords(state, key, words):
    """Le parole chiave di tipi appena pubblicati finiscono tra quelle "usate di recente", così in
    questo giro non si sprecano ricerche Amazon su prodotti che verrebbero comunque scartati."""
    before = state.get(key, [])
    inject = [w for w in dict.fromkeys(words) if w not in before]
    state[key] = list(before) + inject
    return set(inject)
def unblock_keywords(state, key, inject):
    state[key] = [k for k in state.get(key, []) if k not in inject]
def add_note(o, niche):
    """Nota del post: per la moda la taglia a cui vale il prezzo, altrimenti la nota del canale."""
    if not o.get("note"):
        o["note"] = quality.size_note(o) or niche.get("post_note", "")
def expire_prices(history, now):
    """I prezzi non vanno mostrati sul sito oltre PRICE_MAX_AGE_HOURS."""
    limit = (now - timedelta(hours=PRICE_MAX_AGE_HOURS)).isoformat()
    for o in history:
        if o.get("source") == "amazon" and o.get("price") and o.get("seen", "") < limit:
            o["price"] = o["old_price"] = o["discount"] = None
            o["price_expired"] = True
def send(tg, chat_id, o, niche, tag, for_hub=False):
    """Pubblica il post. Restituisce (risultato Telegram, testo, bottoni)."""
    preview = o.get("preview_url", "") if PREVIEW_FALLBACK else ""
    text = format_offer(o, niche, for_hub=for_hub)
    if EXTRA:
        text = EXTRA.enrich(text, o)                 # storico prezzi + link alla classifica
    markup = build_markup(o, tag)
    res = tg.post_offer(chat_id, text, o.get("image"), markup, preview_url=preview)
    if res and EXTRA:
        EXTRA.count_post(chat_id)
    return res, text, (json.dumps(markup) if markup else "")
def track(state, o, res, chat_id, text, markup, now, new=False):
    """Memorizza il post per poterlo aggiornare quando l'offerta scade."""
    if not res or not res.get("message_id"):
        return
    live = state.setdefault("live", {})
    if new or o["key"] not in live:
        live[o["key"]] = {"posted": now.isoformat(), "origin": o.get("origin", ""),
                          "asin": o.get("asin", ""), "price": o.get("price"),
                          "manual_price": bool(o.get("manual_price")),
                          "image": o.get("image", ""), "msgs": []}
    live[o["key"]]["msgs"].append({"chat": chat_id, "id": res["message_id"],
                                   "kind": res.get("_kind", "text"), "text": text,
                                   "markup": markup})
def end_label(when, posted):
    t = when.astimezone(ROME)
    if t.date() == posted.astimezone(ROME).date():
        return f"❌ <b>Offerta terminata alle {t:%H:%M}</b>"
    return f"❌ <b>Offerta terminata il {t:%d/%m} alle {t:%H:%M}</b>"
def _due_price_check(e, now):
    """Il prezzo di questo post va ricontrollato in questo giro?
    Post recenti (< EXPIRE_RECENT_HOURS): sempre. Più vecchi: ogni EXPIRE_OLD_CHECK_HOURS ore."""
    posted = datetime.fromisoformat(e["posted"])
    if now - posted < timedelta(hours=EXPIRE_RECENT_HOURS):
        return True
    last = e.get("checked")
    if not last:
        return True
    try:
        return datetime.fromisoformat(last) <= now - timedelta(hours=EXPIRE_OLD_CHECK_HOURS)
    except ValueError:
        return True
def check_expired(tg, state, history, tag, now):
    """Aggiorna i post delle offerte finite (testo + foto grigia). Non manda notifiche.
    Il prezzo via API si controlla solo per i post "dovuti" (vedi _due_price_check)."""
    live = state.setdefault("live", {})
    if not live:
        return
    status = sources.csv_status()
    api_asins = [e["asin"] for e in live.values()
                 if e.get("origin") == "api" and e.get("asin") and _due_price_check(e, now)]
    api_asins = list(dict.fromkeys(api_asins))
    api_prices = sources.amazon_current_prices(api_asins, tag) if api_asins else {}
    if api_asins:
        print(f"Controllo prezzi post pubblicati: {len(api_prices)}/{len(api_asins)} prodotti "
              f"(su {sum(1 for e in live.values() if e.get('origin') == 'api')} seguiti)")
    if EXTRA:
        for a, p in api_prices.items():
            EXTRA.observe(a, p)
    done = 0
    for key, e in list(live.items()):
        posted = datetime.fromisoformat(e["posted"])
        asin = e.get("asin", "")
        st = status.get(asin) if e.get("origin") == "csv" else None
        reason, when = None, now
        if st and st["terminata"]:
            reason = "end"
        elif st and st["scadenza"] and st["scadenza"] <= now:
            reason, when = "end", st["scadenza"]
        elif e.get("origin") == "api" and asin in api_prices:
            e["checked"] = now.isoformat()
            cur = api_prices[asin]
            if cur == 0 or (e.get("price") and cur > e["price"] * (1 + PRICE_RISE_TOLERANCE) + 0.01):
                reason = "end"
        elif (e.get("manual_price") and EXPIRE_AUTO_HOURS > 0
              and now - posted >= timedelta(hours=EXPIRE_AUTO_HOURS)):
            reason = "stale"
        if reason:
            if reason == "end":
                label, img_label = end_label(when, posted), LABEL_END
            else:
                label, img_label = "⌛ <b>Prezzo non più garantito</b>: verifica su Amazon", LABEL_STALE
            for m in e["msgs"]:
                tg.mark_expired(m, expired_text(m["text"], label),
                                e.get("image") if EXPIRED_IMAGE else "", img_label)
            for o in history:                            # sul sito niente più prezzo
                if o.get("key") == key and o.get("seen") == e["posted"]:
                    o["price"] = o["old_price"] = o["discount"] = None
                    o["price_expired"] = True
            del live[key]
            done += 1
        elif now - posted > timedelta(days=TRACK_DAYS):
            del live[key]                                # troppo vecchio: non lo seguo più
    if done:
        print(f"Offerte segnate come scadute: {done}")
        if EXTRA:
            EXTRA.expired += done
def update_pin(tg, state, chat_id, text, current_id, now, fixed=None):
    """Aggiorna il messaggio fissato solo se il testo è cambiato (o ogni PIN_RECHECK_HOURS ore).
    Così non si fanno 2 chiamate a Telegram per canale a ogni giro."""
    meta = state.setdefault("pin_meta", {})
    h = hashlib.sha1(text.encode("utf-8")).hexdigest()
    m = meta.get(chat_id, {})
    target = fixed or current_id
    if target and m.get("hash") == h and m.get("id") == target:
        try:
            if datetime.fromisoformat(m.get("at", "")) > now - timedelta(hours=PIN_RECHECK_HOURS):
                return current_id                        # niente da cambiare
        except ValueError:
            pass
    new_id = tg.upsert_pinned(chat_id, text, current_id, fixed=fixed)
    ok = not tg.last_error or "message is not modified" in tg.last_error
    if new_id and ok and not tg.dry:
        meta[chat_id] = {"hash": h, "id": fixed or new_id, "at": now.isoformat()}
    return new_id
def hub_limit(h):
    """Post del General in questo giro (indipendente dai canali tematici)."""
    if h in PEAK_HOURS:
        return getattr(config, "HUB_PEAK_POSTS", 2)
    if random.random() >= OFFPEAK_POST_CHANCE:
        return 0
    return getattr(config, "HUB_POSTS_PER_RUN", 1)
def post_hub(tg, state, history, tag, now, h, seen_now):
    """General: ricerca propria, solo sconti >= HUB_MIN_DISCOUNT, nessun prodotto già uscito
    (in un canale tematico o nel General) negli ultimi REPOST_AFTER_DAYS giorni.
    Niente taglie estreme della moda: lo sconto vale per pochi."""
    n = hub_limit(h)
    if not n:
        print("[hub] giro di pausa")
        return
    hub_min = config.HUB_MIN_DISCOUNT
    chat = config.HUB["channel"]
    accept = lambda o: ((o.get("discount") or 0) >= hub_min and good_enough(o) and is_real_product(o)
                        and not quality.extreme_size(o) and varied(chat, o))
    blocked = VARIETY.blocked_types(chat) if VARIETY else set()
    words = [kw for ni in config.NICHES.values() for kw in ni["keywords"]]
    words += [kw for lst in (getattr(config, "HUB_KEYWORDS", {}) or {}).values() for kw in lst]
    inject = block_keywords(state, "hub_kw_recent", [w for w in words if quality.type_of_text(w) in blocked])
    found = sources.from_amazon_hub(tag, n, set(state["posted"]) | seen_now, accept, state)
    unblock_keywords(state, "hub_kw_recent", inject)
    found.sort(key=lambda o: o.get("discount") or 0, reverse=True)
    done = 0
    for o in found:
        if done >= n:
            break
        if o["key"] in state["posted"] or o["key"] in seen_now or not varied(chat, o):
            continue
        niche = config.NICHES[o["niche"]]
        add_note(o, niche)
        res, text, mk = send(tg, config.HUB["channel"], o, niche, tag, for_hub=True)
        if not res:
            continue
        if VARIETY:
            VARIETY.add(chat, o)
        track(state, o, res, config.HUB["channel"], text, mk, now, new=True)
        seen_now.add(o["key"])
        state["posted"][o["key"]] = now.isoformat()   # non uscirà nei canali tematici per N giorni
        o["seen"] = now.isoformat()
        history.insert(0, o)
        done += 1
    if EXTRA:
        EXTRA.observe_offers(found)                  # dopo la pubblicazione: storico prezzi
    print(f"[hub] pubblicate: {done}")
def main():
    global EXTRA, VARIETY
    dry = "--dry-run" in sys.argv
    site_only = "--site-only" in sys.argv
    tag = os.getenv("AMAZON_TAG", "").strip()
    site_url = site.site_base(os.getenv("SITE_URL", "").strip())
    token = os.getenv("TELEGRAM_TOKEN", "").strip()
    tg = Telegram(token, dry_run=dry or not token)
    state = load(STATE, {"posted": {}, "hub_pin_id": None, "live": {}})
    state.setdefault("posted", {})
    state.setdefault("live", {})
    history = load(HISTORY, [])
    now = datetime.now(timezone.utc)
    VARIETY = quality.Variety(state, now)
    if not site_only:
        EXTRA = Extras(state, site_url, now, dry=dry or not token)
    if not token and not dry:
        print("ATTENZIONE: TELEGRAM_TOKEN mancante, eseguo in modalità prova")
    if not tag:
        print("ATTENZIONE: AMAZON_TAG mancante, nessun prodotto Amazon verrà pubblicato")
    try:
        # pulizia prodotti pubblicati da più di N giorni (così possono tornare)
        cutoff = (now - timedelta(days=config.REPOST_AFTER_DAYS)).isoformat()
        state["posted"] = {k: v for k, v in state["posted"].items() if v > cutoff}
        if not site_only:
            # 1) offerte scadute: si aggiornano a ogni giro, anche fuori fascia (le modifiche non notificano)
            check_expired(tg, state, history, tag, now)
            # 2) nuovi post
            h = italy_hour()
            if not in_active_hours(h) and "--force" not in sys.argv:
                print(f"Ora italiana {h}: fuori fascia ({MIN_HOUR}-{MAX_HOUR}), niente post")
            else:
                limit = {n: posts_limit(h) for n in config.NICHES}
                if not any(limit.values()):
                    print(f"Ora italiana {h}: giro di pausa (fuori punta), niente post")
                    found = []                           # nessuna ricerca: si risparmiano richieste API
                else:
                    words = [kw for nid, ni in config.NICHES.items() if limit.get(nid)
                             for kw in ni["keywords"]
                             if quality.type_of_text(kw) in VARIETY.blocked_types(ni["channel"])]
                    inject = block_keywords(state, "kw_recent", words)
                    found = sources.collect_all(
                        tag, wanted={n: k for n, k in limit.items() if k},
                        skip_keys=set(state["posted"]),
                        accept=lambda o: good_enough(o) and is_real_product(o) and varied(niche_chat(o), o),
                        state=state)
                    unblock_keywords(state, "kw_recent", inject)
                offers = [o for o in found if good_enough(o) and is_real_product(o)]
                skipped = len([o for o in found if good_enough(o)]) - len(offers)
                if skipped:
                    print(f"Scartati {skipped} ricambi/accessori o prodotti sotto il prezzo minimo")
                random.shuffle(offers)
                # prima i prodotti con prezzo/sconto, poi gli altri
                offers.sort(key=lambda o: (o.get("discount") or 0, o.get("price") is not None), reverse=True)
                count = {n: 0 for n in config.NICHES}
                seen_now = set()
                for o in offers:
                    nid = o["niche"]
                    if nid not in config.NICHES or o["key"] in state["posted"] or o["key"] in seen_now:
                        continue
                    if count[nid] >= limit[nid]:
                        continue
                    niche = config.NICHES[nid]
                    if not varied(niche["channel"], o):        # stesso tipo o prodotto quasi uguale
                        continue
                    add_note(o, niche)                   # es. Moda: taglia del prezzo
                    res, text, mk = send(tg, niche["channel"], o, niche, tag)
                    if not res:
                        continue
                    track(state, o, res, niche["channel"], text, mk, now, new=True)
                    VARIETY.add(niche["channel"], o)
                    seen_now.add(o["key"])
                    count[nid] += 1
                    state["posted"][o["key"]] = now.isoformat()
                    o["seen"] = now.isoformat()
                    history.insert(0, o)
                    d = o.get("discount") or 0
                    # il General NON ripubblica più i canali tematici: ha una sua ricerca (sotto)
                    if config.LAMPO.get("enabled") and d >= config.LAMPO_MIN_DISCOUNT:
                        res, text, mk = send(tg, config.LAMPO["channel"], o, niche, tag, for_hub=True)
                        track(state, o, res, config.LAMPO["channel"], text, mk, now)
                if EXTRA:
                    EXTRA.observe_offers(found)          # dopo la pubblicazione: storico prezzi
                print(f"Pubblicate: {count}")
                post_hub(tg, state, history, tag, now, h, seen_now)
            # 3) messaggi fissati: Hub + un messaggio in ogni canale tematico.
            #    Vengono solo MODIFICATI (mai ripubblicati), e solo quando il testo cambia.
            state["hub_pin_id"] = update_pin(tg, state, config.HUB["channel"], format_hub_pinned(site_url),
                                             state.get("hub_pin_id"), now,
                                             fixed=getattr(config, "HUB_PIN_ID", None))
            pins = state.setdefault("pins", {})
            for nid, n in config.NICHES.items():
                pins[nid] = update_pin(tg, state, n["channel"], format_niche_pinned(n, site_url),
                                       pins.get(nid), now)
            # 4) classifiche automatiche e prezzi del sito (solo con la Creators API attiva)
            if not dry:
                try:
                    rankings.update(tag, now)
                    rankings.refresh_prices(tag, history, state, now)
                except Exception as ex:                  # un errore qui non deve fermare il bot
                    print(f"[classifiche/prezzi] errore: {ex}")
            if EXTRA:
                EXTRA.ingest_prices_json()               # anche i prezzi del sito entrano nello storico
        expire_prices(history, now)
        old = (now - timedelta(days=30)).isoformat()
        kept, per = [], {}
        for o in history:
            if o.get("seen", "") < old:
                continue
            per[o["niche"]] = per.get(o["niche"], 0) + 1
            if per[o["niche"]] <= 80:
                kept.append(o)
        history = kept
        if EXTRA:
            EXTRA.save_history()
    except Exception:
        import traceback
        print("errore grave nel giro:\n" + traceback.format_exc())
        if EXTRA:
            EXTRA.finish(tg)                             # avviso in privato, poi l'errore fa fallire il giro
            if not dry:
                save(STATE, state)
            EXTRA = None
        raise
    if EXTRA:
        EXTRA.finish(tg)                                 # 7) avvisi errori + report giornaliero
    if not dry:
        save(STATE, state)
        save(HISTORY, history)
    site.build(history, site_url or "http://localhost:8000", tag)
if __name__ == "__main__":
    main()
