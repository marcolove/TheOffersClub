"""
Fonti delle offerte.
 - Amazon Creators API (automatica, attiva quando inserisci le credenziali Creators API)
 - Lista prodotti data/prodotti.csv (fase di avvio): link, prezzo, data, immagine,
   scadenza e terminata facoltativi
 - eBay Browse API (facoltativa, prezzi reali da subito)
Ogni fonte restituisce offerte nello STESSO formato: il post che ne esce è identico.
Note Creators API (documentazione ufficiale):
 - la risposta NON contiene valutazioni né numero di recensioni: il filtro sulle stelle si fa
   nella RICHIESTA con minReviewsRating (4 = da 4 stelle in su);
 - lo sconto minimo si chiede ad Amazon con minSavingPercent, così non si sprecano richieste;
 - ogni ricerca usa la categoria Amazon.it più adatta alla parola chiave (vedi INDEX_RULES):
   risultati più pertinenti. Se una categoria dà errore si riprova in "All".
"""
import base64
import csv
import os
import random
import re
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import requests
import config
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
ROME = ZoneInfo("Europe/Rome")
def _offer(**kw):
    base = {"key": "", "source": "", "origin": "", "asin": "", "niche": "", "title": "", "url": "",
            "image": "", "price": None, "old_price": None, "discount": None, "note": "", "brand": "",
            "manual_price": False, "preview_url": "", "price_date": ""}
    base.update(kw)
    return base
def amazon_link(asin, tag):
    return f"https://www.amazon.it/dp/{asin}?tag={tag}"
def today_label():
    return datetime.now(ROME).strftime("%d/%m")
# --------------------------------------------------------------------------- categorie Amazon.it
# Regole per canale: (inizio di parola nella parola chiave, categoria Amazon.it). Vince la prima
# regola che corrisponde; "*" = categoria per tutte le altre parole del canale; se nessuna regola
# corrisponde si usa "amazon_search_index" del canale in config.py (di solito "All").
# Categorie valide su Amazon.it: Electronics, Computers, VideoGames, HomeAndKitchen, Lighting,
# ToolsAndHomeImprovement, GardenAndOutdoor, Automotive, Beauty, HealthPersonalCare, Fashion,
# Shoes, Watches, Luggage, Baby, ToysAndGames, GroceryAndGourmetFood ...
# Per forzare una parola chiave: in config.py, dentro il canale, "keyword_index": {"parola": "Categoria"}.
INDEX_RULES = {
    "tech": [
        ("console", "VideoGames"), ("controller", "VideoGames"), ("nintendo", "VideoGames"),
        ("ps5", "VideoGames"), ("xbox", "VideoGames"), ("visore vr", "VideoGames"),
        ("sedia gaming", "VideoGames"),
        ("notebook", "Computers"), ("laptop", "Computers"), ("mini pc", "Computers"),
        ("pc desktop", "Computers"), ("alimentatore pc", "Computers"), ("monitor", "Computers"),
        ("ssd", "Computers"), ("hard disk", "Computers"), ("memoria ram", "Computers"),
        ("scheda video", "Computers"), ("mouse", "Computers"), ("tastiera", "Computers"),
        ("webcam", "Computers"), ("docking", "Computers"), ("stampante", "Computers"),
        ("router", "Computers"), ("mesh wifi", "Computers"), ("ripetitore", "Computers"),
        ("cuffie", "Electronics"), ("auricolari", "Electronics"), ("soundbar", "Electronics"),
        ("cassa bluetooth", "Electronics"), ("smartphone", "Electronics"), ("tablet", "Electronics"),
        ("ebook", "Electronics"), ("powerbank", "Electronics"), ("caricatore", "Electronics"),
        ("smartwatch", "Electronics"), ("smartband", "Electronics"), ("action cam", "Electronics"),
        ("fotocamera", "Electronics"), ("drone", "Electronics"), ("smart tv", "Electronics"),
        ("proiettore", "Electronics"), ("echo dot", "Electronics"), ("fire tv", "Electronics"),
        ("chromecast", "Electronics"), ("microfono", "Electronics"),
    ],
    "casa": [
        ("luci led", "Lighting"), ("pile", "Electronics"),
        ("friggitrice", "HomeAndKitchen"), ("macchina caff", "HomeAndKitchen"),
        ("montalatte", "HomeAndKitchen"), ("bollitore", "HomeAndKitchen"),
        ("tostapane", "HomeAndKitchen"), ("frullatore", "HomeAndKitchen"),
        ("robot da cucina", "HomeAndKitchen"), ("planetaria", "HomeAndKitchen"),
        ("estrattore", "HomeAndKitchen"), ("macchina sottovuoto", "HomeAndKitchen"),
        ("forno", "HomeAndKitchen"), ("fornetto", "HomeAndKitchen"), ("multicooker", "HomeAndKitchen"),
        ("macinacaff", "HomeAndKitchen"), ("set pentole", "HomeAndKitchen"), ("padella", "HomeAndKitchen"),
        ("set coltelli", "HomeAndKitchen"), ("contenitori", "HomeAndKitchen"),
        ("bilancia da cucina", "HomeAndKitchen"), ("borraccia", "HomeAndKitchen"),
        ("robot aspirapolvere", "HomeAndKitchen"), ("aspirapolvere", "HomeAndKitchen"),
        ("lavapavimenti", "HomeAndKitchen"), ("pulitore a vapore", "HomeAndKitchen"),
        ("lavavetri", "HomeAndKitchen"), ("deumidificatore", "HomeAndKitchen"),
        ("purificatore", "HomeAndKitchen"), ("condizionatore", "HomeAndKitchen"),
        ("ventilatore", "HomeAndKitchen"), ("stufetta", "HomeAndKitchen"),
        ("umidificatore", "HomeAndKitchen"), ("ferro", "HomeAndKitchen"), ("stiratore", "HomeAndKitchen"),
        ("materasso", "HomeAndKitchen"), ("cuscino", "HomeAndKitchen"), ("set lenzuola", "HomeAndKitchen"),
        ("piumone", "HomeAndKitchen"),
        # consumabili (detersivi, capsule, carta): restano in "All", sono divisi tra più categorie
    ],
    "utensili": [
        ("idropulitrice", "All"),
        ("avviatore", "Automotive"), ("caricabatterie auto", "Automotive"),
        ("compressore auto", "Automotive"), ("cric", "Automotive"), ("lucidatrice auto", "Automotive"),
        ("aspirapolvere auto", "Automotive"),
        ("tagliaerba", "GardenAndOutdoor"), ("robot tagliaerba", "GardenAndOutdoor"),
        ("decespugliatore", "GardenAndOutdoor"), ("tagliasiepi", "GardenAndOutdoor"),
        ("motosega", "GardenAndOutdoor"), ("soffiatore", "GardenAndOutdoor"),
        ("potatore", "GardenAndOutdoor"),
        ("*", "ToolsAndHomeImprovement"),
    ],
    "persona": [
        ("rasoio", "HealthPersonalCare"), ("regolabarba", "HealthPersonalCare"),
        ("tagliacapelli", "HealthPersonalCare"), ("epilatore", "HealthPersonalCare"),
        ("luce pulsata", "HealthPersonalCare"), ("spazzolino", "HealthPersonalCare"),
        ("idropulsore", "HealthPersonalCare"), ("kit sbiancamento", "HealthPersonalCare"),
        ("misuratore", "HealthPersonalCare"), ("bilancia", "HealthPersonalCare"),
        ("pistola massaggiante", "HealthPersonalCare"), ("proteine", "HealthPersonalCare"),
        ("creatina", "HealthPersonalCare"), ("integratore", "HealthPersonalCare"),
        ("collagene", "HealthPersonalCare"), ("kit cura barba", "HealthPersonalCare"),
        ("*", "Beauty"),
    ],
    "moda": [
        ("orologio", "Watches"), ("zaino", "Luggage"), ("valigia", "Luggage"), ("samsonite", "Luggage"),
        ("guess borsa", "Shoes"), ("michael kors", "Shoes"), ("borsa", "Shoes"),
        ("scarpe", "Shoes"), ("sneakers", "Shoes"), ("nike air", "Shoes"), ("adidas superstar", "Shoes"),
        ("adidas stan smith", "Shoes"), ("new balance", "Shoes"), ("converse", "Shoes"),
        ("vans", "Shoes"), ("skechers", "Shoes"), ("geox", "Shoes"), ("timberland", "Shoes"),
        ("dr martens", "Shoes"), ("crocs", "Shoes"), ("birkenstock", "Shoes"), ("asics", "Shoes"),
        ("ugg", "Shoes"),
        ("*", "Fashion"),
    ],
    "bimbi": [
        ("tablet bambini", "All"),
        ("lego", "ToysAndGames"), ("playmobil", "ToysAndGames"), ("barbie", "ToysAndGames"),
        ("hot wheels", "ToysAndGames"), ("peluche", "ToysAndGames"), ("giochi", "ToysAndGames"),
        ("gioco", "ToysAndGames"), ("puzzle", "ToysAndGames"), ("bicicletta", "ToysAndGames"),
        ("monopattino", "ToysAndGames"), ("triciclo", "ToysAndGames"), ("cucina giocattolo", "ToysAndGames"),
        ("nerf", "ToysAndGames"), ("macchina telecomandata", "ToysAndGames"), ("trenino", "ToysAndGames"),
        ("costruzioni", "ToysAndGames"), ("pista", "ToysAndGames"), ("bambola", "ToysAndGames"),
        ("box gioco", "ToysAndGames"),
        ("*", "Baby"),
    ],
}
def search_index(niche_id, keyword):
    """Categoria Amazon.it per una ricerca (vedi INDEX_RULES)."""
    niche = config.NICHES.get(niche_id, {})
    kw = keyword.lower().strip()
    forced = niche.get("keyword_index", {})
    if kw in forced:
        return forced[kw]
    default = None
    for start, idx in INDEX_RULES.get(niche_id, []):
        if start == "*":
            default = idx
        elif re.search(r"(?<!\w)" + re.escape(start), kw):
            return idx
    return default or niche.get("amazon_search_index", "All")
# --------------------------------------------------------------------------- scelta delle ricerche
def pick_searches(n):
    """Sceglie n ricerche (nicchia, parola chiave) senza ripetizioni.
    Le parole in "top_keywords" pesano TOP_KEYWORD_WEIGHT volte di più. Siccome ogni nicchia
    ha lo stesso numero di parole e di top_keywords, l'equilibrio tra canali resta invariato."""
    w_top = getattr(config, "TOP_KEYWORD_WEIGHT", 1)
    pool = []
    for nid, ni in config.NICHES.items():
        top = set(ni.get("top_keywords", []))
        for kw in ni["keywords"]:
            pool.append(((nid, kw), w_top if kw in top else 1))
    chosen = []
    while pool and len(chosen) < n:
        items, weights = zip(*pool)
        pick = random.choices(items, weights=weights, k=1)[0]
        chosen.append(pick)
        pool = [p for p in pool if p[0] != pick]
    return chosen
# --------------------------------------------------------------------------- Amazon Creators API
_API = None
def _api(tag):
    """Client Creators API (creato una volta per giro). None se mancano le credenziali."""
    global _API
    if _API is not None:
        return _API or None
    cid = os.getenv("AMAZON_CREDENTIAL_ID")
    secret = os.getenv("AMAZON_CREDENTIAL_SECRET")
    version = (os.getenv("AMAZON_API_VERSION") or "").strip()
    if not (cid and secret and version and tag):
        _API = False
        return None
    try:
        from amazon_creatorsapi import AmazonCreatorsApi
    except ImportError:
        print("[amazon-api] libreria python-amazon-paapi >= 7 non installata")
        _API = False
        return None
    try:
        _API = AmazonCreatorsApi(credential_id=cid, credential_secret=secret, version=version,
                                 tag=tag, country="IT")
    except Exception as e:
        print(f"[amazon-api] client non creato (controlla AMAZON_API_VERSION): {e}")
        _API = False
        return None
    return _API
def api_available(tag):
    return bool(_api(tag))
def _filters(min_discount=None):
    """Filtri lato Amazon per SearchItems.
    - min_reviews_rating: stelle minime (intero 1-4; 4 = da 4 stelle in su)
    - min_saving_percent: sconto minimo (Amazon restituisce solo prodotti scontati)."""
    f = {}
    r = getattr(config, "MIN_RATING", 0) or 0
    if r:
        f["min_reviews_rating"] = max(1, min(4, int(r)))
    if min_discount:
        f["min_saving_percent"] = int(min_discount)
    return f
_FILTERS_OK = True          # diventa False se la libreria non accetta i filtri
def _search(api, **kw):
    """search_items con filtri e categoria.
    - se la libreria non accetta i filtri, riprova senza (avviso nel log, una volta sola);
    - se la categoria dà errore, riprova in "All"."""
    global _FILTERS_OK
    extra = kw.pop("_filters", {})
    if not (extra and _FILTERS_OK):
        extra = {}
    try:
        return api.search_items(**kw, **extra)
    except TypeError as e:
        if not extra:
            raise
        _FILTERS_OK = False
        print(f"[amazon-api] ATTENZIONE: filtri stelle/sconto non accettati dalla libreria ({e}): "
              f"ricerca senza filtri")
        return api.search_items(**kw)
    except Exception as e:
        # nessun risultato o limite di richieste: riprovare in "All" sprecherebbe una richiesta
        msg = f"{type(e).__name__} {e}".lower()
        if kw.get("search_index", "All") == "All" or any(
                s in msg for s in ("notfound", "not found", "noresult", "no result", "toomany",
                                   "too many", "throttl", "429", "quota")):
            raise
        print(f"[amazon-api] categoria {kw['search_index']} non valida per '{kw.get('keywords')}' "
              f"({e}): riprovo in All")
        kw["search_index"] = "All"
        return api.search_items(**kw, **extra)
def _pick_keyword(niche_id, avoid=()):
    """Una parola chiave della nicchia (top_keywords pesano di più), evitando quelle usate di recente."""
    ni = config.NICHES[niche_id]
    w_top = getattr(config, "TOP_KEYWORD_WEIGHT", 1)
    top = set(ni.get("top_keywords", []))
    pool = [(kw, w_top if kw in top else 1) for kw in ni["keywords"] if kw not in avoid]
    if not pool:                                    # tutte usate di recente: si ricomincia
        pool = [(kw, w_top if kw in top else 1) for kw in ni["keywords"]]
    if not pool:
        return None
    items, weights = zip(*pool)
    return random.choices(items, weights=weights, k=1)[0]
def _pick_hub_niche(exclude=()):
    """Nicchia per una ricerca del General, pesata con HUB_NICHE_WEIGHTS (config.py).
    Nicchie senza peso indicato: peso 1. Peso 0 = mai cercata dal General."""
    weights = getattr(config, "HUB_NICHE_WEIGHTS", {}) or {}
    pool = [(n, weights.get(n, 1)) for n in config.NICHES if n not in exclude]
    pool = [(n, w) for n, w in pool if w and w > 0]
    if not pool:
        return None
    items, w = zip(*pool)
    return random.choices(items, weights=w, k=1)[0]
def _pick_hub_keyword(niche_id, avoid=()):
    """Parola chiave per il General: parole della nicchia + HUB_KEYWORDS della nicchia (config.py).
    Le top_keywords e le HUB_KEYWORDS pesano TOP_KEYWORD_WEIGHT volte di più: sono le ricerche
    dove gli sconti dal HUB_MIN_DISCOUNT% in su sono più frequenti."""
    ni = config.NICHES[niche_id]
    w_top = getattr(config, "TOP_KEYWORD_WEIGHT", 1)
    extra = list((getattr(config, "HUB_KEYWORDS", {}) or {}).get(niche_id, []))
    strong = set(ni.get("top_keywords", [])) | set(extra)
    words = list(dict.fromkeys(list(ni["keywords"]) + extra))
    pool = [(kw, w_top if kw in strong else 1) for kw in words if kw not in avoid]
    if not pool:                                    # tutte usate di recente: si ricomincia
        pool = [(kw, w_top if kw in strong else 1) for kw in words]
    if not pool:
        return None
    items, weights = zip(*pool)
    return random.choices(items, weights=weights, k=1)[0]
def _run_search(api, niche_id, kw, page, flt, tag):
    """Una ricerca: restituisce la lista di offerte (vuota se nessun risultato o errore)."""
    idx = search_index(niche_id, kw)
    try:
        res = _search(api, keywords=kw, search_index=idx, item_count=10, item_page=page, _filters=flt)
        items = getattr(res, "items", None) or []
    except Exception as e:                          # nessun risultato o limite superato
        print(f"[amazon-api] {niche_id}/{kw} [{idx}] p{page}: {e}")
        items = []
    time.sleep(1.1)                                 # massimo 1 richiesta al secondo
    out = [o for o in (_parse_amazon_item(it, niche_id, tag) for it in items) if o]
    return out, idx
def from_amazon_api(tag, wanted=None, skip_keys=None, accept=None, state=None):
    """Ricerche MIRATE: solo per i canali che in questo giro possono pubblicare.
    - wanted:    {nicchia: post da pubblicare}; None = tutte le nicchie, 1 post ciascuna
    - skip_keys: offerte già pubblicate (non contano come trovate)
    - accept:    filtro di qualità del bot (sconto, risparmio, prezzo minimo, ricambi)
    - state:     state.json, per ricordare le parole chiave usate di recente
    Per ogni canale: pagina dei risultati a caso (1..AMAZON_MAX_PAGE) per non ritrovare sempre
    gli stessi 10 prodotti; se la ricerca non dà offerte utili, si riprova con un'altra parola
    (fino a AMAZON_TRIES_PER_NICHE). Tetto totale: AMAZON_MAX_SEARCHES_PER_ROUND."""
    api = _api(tag)
    if not api:
        print("[amazon-api] credenziali assenti: salto (normale prima delle 10 vendite)")
        return []
    wanted = dict(wanted) if wanted else {n: 1 for n in config.NICHES}
    skip_keys = set(skip_keys or ())
    accept = accept or (lambda o: True)
    tries = max(1, getattr(config, "AMAZON_TRIES_PER_NICHE", 2))
    budget = getattr(config, "AMAZON_MAX_SEARCHES_PER_ROUND", 8)
    max_page = max(1, getattr(config, "AMAZON_MAX_PAGE", 3))
    memory = getattr(config, "AMAZON_KEYWORD_MEMORY", 40)
    recent = list((state or {}).get("kw_recent", []))
    flt = _filters(getattr(config, "MIN_DISCOUNT", 0))
    niches = [n for n, k in wanted.items() if k > 0 and n in config.NICHES]
    random.shuffle(niches)
    offers, used, stats = [], 0, {}
    # giro a rotazione: prima un tentativo per ogni canale, poi i secondi tentativi a chi è a secco
    for attempt in range(tries):
        for nid in niches:
            if used >= budget:
                break
            if stats.get(nid, 0) >= wanted[nid]:
                continue
            kw = _pick_keyword(nid, avoid=set(recent))
            if not kw:
                continue
            page = random.randint(1, max_page)
            found, idx = _run_search(api, nid, kw, page, flt, tag)
            used += 1
            if not found and page > 1 and used < budget:   # pagina oltre la fine: torna alla prima
                page = 1
                found, idx = _run_search(api, nid, kw, page, flt, tag)
                used += 1
            good = [o for o in found if o["key"] not in skip_keys and accept(o)]
            print(f"[amazon-api] {nid}/{kw} [{idx}] p{page}: {len(found)} prodotti, {len(good)} utili")
            offers += found
            skip_keys.update(o["key"] for o in good)         # stesso prodotto da due ricerche: conta una volta
            stats[nid] = stats.get(nid, 0) + len(good)
            recent.append(kw)
        if used >= budget:
            break
    if state is not None:
        state["kw_recent"] = recent[-memory:]
    dry = [n for n in niches if not stats.get(n)]
    print(f"[amazon-api] {used} ricerche, {len(offers)} prodotti"
          f"{' (filtri Amazon: ' + str(flt) + ')' if flt and _FILTERS_OK else ''}"
          f"{'; senza offerte utili: ' + ', '.join(dry) if dry else ''}")
    return offers
def from_amazon_hub(tag, wanted=1, skip_keys=None, accept=None, state=None):
    """Ricerca INDIPENDENTE per il General, solo prodotti con sconto >= HUB_MIN_DISCOUNT (filtro
    chiesto ad Amazon).
    - nicchia scelta con i pesi HUB_NICHE_WEIGHTS (es. moda/tech/casa 25, bimbi 3);
    - parola chiave tra quelle della nicchia + HUB_KEYWORDS (top_keywords e HUB_KEYWORDS pesano di più).
    Ogni offerta mantiene la nicchia della parola chiave (serve per prezzo minimo, risparmio
    e rimando al canale tematico). Si ferma appena trova 'wanted' offerte utili."""
    api = _api(tag)
    if not api or wanted <= 0:
        return []
    skip_keys = set(skip_keys or ())
    accept = accept or (lambda o: True)
    budget = max(1, getattr(config, "HUB_SEARCHES_PER_ROUND", 6))
    max_page = max(1, getattr(config, "AMAZON_MAX_PAGE", 3))
    memory = getattr(config, "AMAZON_KEYWORD_MEMORY", 40)
    recent = list((state or {}).get("hub_kw_recent", []))
    flt = _filters(getattr(config, "HUB_MIN_DISCOUNT", 50))
    offers, good_n, used = [], 0, 0
    while used < budget and good_n < wanted:
        nid = _pick_hub_niche()
        if not nid:
            break
        kw = _pick_hub_keyword(nid, avoid=set(recent))
        if not kw:
            break
        page = random.randint(1, max_page)
        found, idx = _run_search(api, nid, kw, page, flt, tag)
        used += 1
        if not found and page > 1 and used < budget:
            page = 1
            found, idx = _run_search(api, nid, kw, page, flt, tag)
            used += 1
        good = [o for o in found if o["key"] not in skip_keys and accept(o)]
        print(f"[hub] {nid}/{kw} [{idx}] p{page}: {len(found)} prodotti, {len(good)} utili")
        offers += good
        skip_keys.update(o["key"] for o in good)
        good_n += len(good)
        recent.append(kw)
    if state is not None:
        state["hub_kw_recent"] = recent[-memory:]
    print(f"[hub] {used} ricerche, {good_n} offerte utili (sconto minimo {flt.get('min_saving_percent')}%)")
    return offers
def amazon_offer_details(asins, tag):
    """Dati aggiornati dei prodotti: {asin: {"price", "old_price", "discount", "title", "image",
    "url"}} oppure {asin: None} se non più disponibile. Gli ASIN non controllati (errore,
    limite, credenziali assenti) non compaiono: per quelli non si decide nulla."""
    api = _api(tag)
    out = {}
    if not api or not asins:
        return out
    asins = list(dict.fromkeys(asins))
    for i in range(0, len(asins), 10):                 # l'API accetta 10 ASIN per volta
        chunk = asins[i:i + 10]
        try:
            items = api.get_items(chunk) or []
        except Exception as e:
            if type(e).__name__ == "ItemsNotFoundError":   # nessuno dei prodotti esiste più
                for a in chunk:
                    out[a] = None
            else:                                       # errore o limite: non si decide nulla
                print(f"[amazon-api] controllo prezzi: {e}")
            continue
        found = set()
        for it in items:
            found.add(it.asin)
            lst = _listing(it)
            price = _g(lst, "price.money.amount")
            if not price:
                out[it.asin] = None
                continue
            old = _g(lst, "price.saving_basis.money.amount")
            disc = _g(lst, "price.savings.percentage")
            if disc is None and old and old > price:
                disc = round((1 - price / old) * 100)
            out[it.asin] = {"price": float(price), "old_price": float(old) if old else None,
                            "discount": int(disc) if disc else None,
                            "title": _g(it, "item_info.title.display_value") or "",
                            "image": _g(it, "images.primary.large.url") or "",
                            "url": getattr(it, "detail_page_url", None) or amazon_link(it.asin, tag)}
        for a in chunk:
            if a not in found:
                out[a] = None
        time.sleep(1.1)
    return out
def amazon_current_prices(asins, tag):
    """Prezzo attuale dei prodotti già pubblicati: {asin: prezzo}, 0 = non più disponibile."""
    return {a: (d["price"] if d else 0.0) for a, d in amazon_offer_details(asins, tag).items()}
def amazon_search_ranked(tag, keywords, niche_id="", pages=None, search_index_override=None):
    """Prodotti per le classifiche: fino a 10 x pages risultati, nella categoria Amazon.it adatta.
    Stelle minime filtrate da Amazon (minReviewsRating); ordine per valutazioni medie
    (sortBy AvgCustomerReviews). Se Amazon rifiuta l'ordinamento (qualsiasi errore), si riprova
    SENZA ordinamento; se la categoria non dà risultati, si riprova in "All"."""
    api = _api(tag)
    if not api:
        return []
    pages = pages or getattr(config, "RANK_PAGES", 3)
    flt = _filters()
    idx = search_index_override or (search_index(niche_id, keywords) if niche_id else "All")
    out, pos, seen = [], 0, set()
    sort_ok = True
    for page in range(1, pages + 1):
        res = None
        modes = ([{"sort_by": "AvgCustomerReviews"}] if sort_ok else []) + [{}]
        for extra in modes:
            try:
                res = _search(api, keywords=keywords, search_index=idx, item_count=10,
                              item_page=page, _filters=flt, **extra)
                break
            except Exception as e:
                if extra:                             # ordinamento non accettato: senza, da qui in poi
                    print(f"[classifiche] ordinamento non accettato per '{keywords}' ({e}): proseguo senza")
                    sort_ok = False
                    continue
                print(f"[amazon-api] classifica '{keywords}' [{idx}] pagina {page}: {e}")
                res = None
        time.sleep(1.1)
        items = getattr(res, "items", None) or []
        if not items:
            if page == 1 and idx != "All":            # categoria troppo stretta: riprova in All
                return amazon_search_ranked(tag, keywords, niche_id, pages, "All")
            break
        for it in items:
            pos += 1
            if it.asin in seen:
                continue
            seen.add(it.asin)
            lst = _listing(it)
            price = _g(lst, "price.money.amount")
            title = _g(it, "item_info.title.display_value")
            if not title or not price:
                continue
            old = _g(lst, "price.saving_basis.money.amount")
            disc = _g(lst, "price.savings.percentage")
            if disc is None and old and old > price:
                disc = round((1 - price / old) * 100)
            out.append({
                "asin": it.asin, "title": title, "position": pos,
                "url": getattr(it, "detail_page_url", None) or amazon_link(it.asin, tag),
                "image": _g(it, "images.primary.large.url") or "",
                "brand": _g(it, "item_info.by_line_info.brand.display_value") or "",
                "price": float(price), "old_price": float(old) if old else None,
                "discount": int(disc) if disc else None,
                "sales_rank": _num_or_none(_g(it, "browse_node_info.website_sales_rank.sales_rank")),
            })
    print(f"[classifiche] '{keywords}' [{idx}]: {len(out)} prodotti da Amazon")
    return out
def _num_or_none(x):
    try:
        return float(x) if x is not None else None
    except (TypeError, ValueError):
        return None
def _g(obj, path):
    for p in path.split("."):
        if obj is None:
            return None
        if p.isdigit():
            obj = obj[int(p)] if obj and len(obj) > int(p) else None
        else:
            obj = getattr(obj, p, None)
    return obj
def _listing(it):
    """Offerta principale: quella che vince la Buy Box, altrimenti la prima."""
    listings = _g(it, "offers_v2.listings") or []
    for l in listings:
        if getattr(l, "is_buy_box_winner", False):
            return l
    return listings[0] if listings else None
def _parse_amazon_item(it, niche_id, tag):
    title = _g(it, "item_info.title.display_value")
    lst = _listing(it)
    price = _g(lst, "price.money.amount")
    if not title or not price:
        return None
    old = _g(lst, "price.saving_basis.money.amount")
    disc = _g(lst, "price.savings.percentage")
    if disc is None and old and old > price:
        disc = round((1 - price / old) * 100)
    brand = _g(it, "item_info.by_line_info.brand.display_value") or ""
    # Link ESATTAMENTE come lo restituisce l'API: se si modifica si perde l'attribuzione
    url = getattr(it, "detail_page_url", None) or amazon_link(it.asin, tag)
    return _offer(key=f"amz:{it.asin}", source="amazon", origin="api", asin=it.asin, niche=niche_id,
                  title=title, url=url, preview_url=url,
                  image=_g(it, "images.primary.large.url") or "", price=float(price),
                  old_price=float(old) if old else None, discount=int(disc) if disc else None,
                  brand=brand, price_date=today_label())
# --------------------------------------------------------------------------- Lista prodotti (CSV)
def _num(s):
    """'14,99' / '14.99' / '14,99 €' -> 14.99 (None se vuoto o non valido)."""
    s = (s or "").replace("€", "").replace(" ", "").strip()
    if not s:
        return None
    if "," in s and "." in s:                      # 1.234,56
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", ".")
    try:
        v = float(s)
        return v if v > 0 else None
    except ValueError:
        return None
def _date(s):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime((s or "").strip(), fmt)
        except ValueError:
            pass
    return None
def _deadline(s):
    """'2026-11-18 22:00', '18/11/2026 22:00', '18/11/2026' (= fine giornata) -> datetime italiana."""
    s = (s or "").strip()
    if not s:
        return None
    for fmt in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%d-%m-%Y %H:%M"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=ROME)
        except ValueError:
            pass
    d = _date(s)
    return d.replace(hour=23, minute=59, tzinfo=ROME) if d else None
def _yes(s):
    return (s or "").strip().lower() in ("si", "sì", "x", "1", "true", "yes", "terminata")
def _rows():
    path = os.path.join(DATA_DIR, "prodotti.csv")
    if not os.path.exists(path):
        return []
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))
def csv_status():
    """{asin: {"terminata": bool, "scadenza": datetime|None}} per il controllo delle scadenze."""
    out = {}
    for r in _rows():
        asin = (r.get("asin") or "").strip()
        if asin:
            out[asin] = {"terminata": _yes(r.get("terminata")), "scadenza": _deadline(r.get("scadenza"))}
    return out
def _link(r, asin, tag):
    """Usa il link della colonna 'link' (es. link.amazon / amzn.to da SiteStripe) se presente."""
    link = (r.get("link") or "").strip()
    return link if link.startswith("http") else amazon_link(asin, tag)
def from_curated_csv(tag, per_niche=3):
    """Legge data/prodotti.csv. Colonne:
       asin, nicchia, titolo                                     (obbligatorie)
       nota, link, prezzo, prezzo_vecchio, data_prezzo, immagine,
       scadenza, terminata                                       (facoltative)
    Il prezzo scritto a mano viene usato SOLO se data_prezzo è recente
    (MANUAL_PRICE_MAX_AGE_DAYS, di default 2 giorni): oltre, il post esce senza prezzo.
    I prodotti terminati o con scadenza passata non vengono pubblicati."""
    rows = _rows()
    if not rows or not tag:
        return []
    max_age = getattr(config, "MANUAL_PRICE_MAX_AGE_DAYS", 2)
    today = datetime.now()
    now = datetime.now(ROME)
    offers = []
    for niche_id in config.NICHES:
        pool = [r for r in rows if (r.get("nicchia") or "").strip() == niche_id and (r.get("asin") or "").strip()]
        pool = [r for r in pool if not _yes(r.get("terminata"))
                and not ((_deadline(r.get("scadenza")) or now + timedelta(days=1)) <= now)]
        random.shuffle(pool)
        for r in pool[:per_niche * 3]:
            asin = r["asin"].strip()
            price, old = _num(r.get("prezzo")), _num(r.get("prezzo_vecchio"))
            d = _date(r.get("data_prezzo"))
            fresh = bool(price and d and today - d <= timedelta(days=max_age))
            disc = None
            if fresh and old and old > price:
                disc = round((1 - price / old) * 100)
            offers.append(_offer(
                key=f"amz:{asin}", source="amazon" if fresh else "curated", origin="csv", asin=asin,
                niche=niche_id, title=(r.get("titolo") or "").strip(), url=_link(r, asin, tag),
                image=(r.get("immagine") or "").strip(),
                price=price if fresh else None, old_price=old if fresh else None,
                discount=disc, note=(r.get("nota") or "").strip(), manual_price=fresh,
                preview_url=amazon_link(asin, tag), price_date=d.strftime("%d/%m") if fresh else ""))
    print(f"[csv] {len(offers)} prodotti candidati")
    return offers
# --------------------------------------------------------------------------- eBay Browse API
def _ebay_token(cid, secret):
    auth = base64.b64encode(f"{cid}:{secret}".encode()).decode()
    r = requests.post("https://api.ebay.com/identity/v1/oauth2/token", timeout=20,
                      headers={"Authorization": f"Basic {auth}",
                               "Content-Type": "application/x-www-form-urlencoded"},
                      data={"grant_type": "client_credentials",
                            "scope": "https://api.ebay.com/oauth/api_scope"})
    r.raise_for_status()
    return r.json()["access_token"]
def from_ebay():
    cid, secret, campaign = (os.getenv("EBAY_CLIENT_ID"), os.getenv("EBAY_CLIENT_SECRET"),
                             os.getenv("EBAY_CAMPAIGN_ID"))
    if not (cid and secret and campaign):
        return []
    try:
        token = _ebay_token(cid, secret)
    except Exception as e:
        print(f"[ebay] token non ottenuto: {e}")
        return []
    headers = {"Authorization": f"Bearer {token}", "X-EBAY-C-MARKETPLACE-ID": "EBAY_IT",
               "X-EBAY-C-ENDUSERCTX": f"affiliateCampaignId={campaign}"}
    offers = []
    for niche_id, niche in config.NICHES.items():
        for q in niche.get("ebay_queries", [])[:2]:
            try:
                r = requests.get("https://api.ebay.com/buy/browse/v1/item_summary/search", timeout=20,
                                 headers=headers,
                                 params={"q": q, "limit": 20,
                                         "filter": "buyingOptions:{FIXED_PRICE},conditions:{NEW}"})
                r.raise_for_status()
            except Exception as e:
                print(f"[ebay] {q}: {e}")
                continue
            for it in r.json().get("itemSummaries", []):
                mp = it.get("marketingPrice") or {}
                disc = mp.get("discountPercentage")
                if not disc:
                    continue
                url = it.get("itemAffiliateWebUrl") or it.get("itemWebUrl")
                offers.append(_offer(
                    key=f"ebay:{it['itemId']}", source="ebay", origin="ebay", niche=niche_id,
                    title=it.get("title", ""), url=url, image=(it.get("image") or {}).get("imageUrl", ""),
                    price=float(it["price"]["value"]),
                    old_price=float(mp.get("originalPrice", {}).get("value", 0)) or None,
                    discount=int(float(disc)), price_date=today_label()))
            time.sleep(0.5)
    print(f"[ebay] trovate {len(offers)} offerte")
    return offers
def collect_all(tag, wanted=None, skip_keys=None, accept=None, state=None):
    offers = from_amazon_api(tag, wanted, skip_keys, accept, state)
    if not offers:                       # finché non c'è l'API usa la lista CSV
        offers = from_curated_csv(tag)
    offers += from_ebay()
    return offers
