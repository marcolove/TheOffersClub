"""
Classifiche automatiche e aggiornamento prezzi del sito (solo con la Creators API attiva).
 - data/classifiche.json : prodotti scelti per ogni classifica con "auto: si"
 - data/prices.json      : prezzi aggiornati dei prodotti mostrati sul sito
Come viene scelto un prodotto per la classifica:
 1. ricerca Amazon con le parole "amazon:" della classifica (più pagine, ordinate per valutazioni,
    solo prodotti da MIN_RATING stelle in su); se i candidati sono pochi, altre ricerche con le
    parole "cerca:";
 2. scarta prodotti fuori fascia di prezzo e ACCESSORI/RICAMBI. Una parola di "escludi:" scarta il
    prodotto solo se è l'oggetto principale del titolo (compare PRIMA del nome del prodotto, o il
    nome del prodotto non c'è): "Orologio con cinturino in pelle" resta, "Cinturino per orologio" no.
    Le frasi di più parole (es. "solo corpo", "senza batteria") e i marcatori di ricambio
    (ricambio, compatibile con...) scartano sempre;
 3. punteggio = posizione nei risultati (ordinati per valutazioni) + bonus posizione nelle vendite;
 4. massimo 2 prodotti dello stesso marchio, poi i primi RANK_SIZE (10).
Se una classifica trova meno di RANK_MIN_ITEMS prodotti si tiene la precedente e si riprova
il giorno dopo (non dopo RANK_REFRESH_DAYS).
La Creators API non restituisce stelle né numero di recensioni: il filtro e l'ordinamento per
valutazioni li fa Amazon nella ricerca.
"""
import json
import math
import os
import re
from datetime import datetime, timedelta, timezone

import config
from bot import sources

ROOT = os.path.dirname(os.path.dirname(__file__))
RANKS = os.path.join(ROOT, "data", "classifiche.json")
PRICES = os.path.join(ROOT, "data", "prices.json")

# Marcatori che indicano sempre un ricambio/accessorio, ovunque compaiano nel titolo
ALWAYS_EXCLUDE = ["ricambio", "ricambi", "compatibile con", "compatibili con", "adatto per",
                  "adatta per", "cover per", "custodia per", "pellicola", "ricondizionato", "usato"]


def load(path):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def _norm(t):
    return " " + re.sub(r"[^\w]+", " ", (t or "").lower()).strip() + " "


def _find(t, word):
    """Posizione della parola/frase nel titolo normalizzato (a parole intere), -1 se assente."""
    w = _norm(word).strip()
    if not w:
        return -1
    i = t.find(" " + w + " ")
    if i < 0 and len(w) > 4:                        # plurali e varianti: "filtri" / "filtro"
        i = t.find(" " + w[:-1])
    return i


def _main_pos(t, search):
    """Prima posizione del nome del prodotto. Una parola di 'cerca' vale se tutte le sue parole
    sono nel titolo (es. "monitor 27" trova "Monitor Samsung 27\\"")."""
    best = -1
    for s in search:
        toks = _norm(s).split()
        if toks and all(_find(t, k) >= 0 for k in toks):
            p = _find(t, toks[0])
            best = p if best < 0 else min(best, p)
    return best


def is_accessory(title, search, exclude):
    t = _norm(title)
    main = _main_pos(t, search) if search else 0
    if search and main < 0:                         # non è il prodotto della classifica
        return True
    for w in ALWAYS_EXCLUDE:
        if _find(t, w) >= 0:
            return True
    for w in exclude:
        p = _find(t, w)
        if p < 0:
            continue
        if " " in w.strip():                        # frase (es. "solo corpo"): scarta sempre
            return True
        if p < main:                                # l'accessorio viene prima: è l'oggetto principale
            return True
    return False


def _score(p):
    s = 1 - min(p.get("position", 30), 30) / 30                 # 1 = primo risultato
    rank = p.get("sales_rank")
    if rank and rank > 0:
        s += 0.6 * (1 - min(math.log10(rank), 6) / 6)          # più venduto = bonus più alto
    return round(s, 4)


def _auto_rankings():
    from bot import site                           # import qui: evita dipendenze circolari
    return [a for a in site.load_articles("classifiche", "") if a.get("auto")]


def _due(entry, now, days):
    """Da rifare? Vuota/fallita: dopo 1 giorno. Riuscita: dopo RANK_REFRESH_DAYS."""
    ok = bool(entry.get("items"))
    last = entry.get("tried") or entry.get("updated") or ""
    if not last:
        return True
    try:
        last = datetime.fromisoformat(last)
    except ValueError:
        return True
    return last < now - timedelta(days=days if ok else 1)


def build_one(tag, a, size):
    """Candidati validi per una classifica (ordinati), con più ricerche se servono."""
    queries = [a.get("amazon") or (a["search"][0] if a["search"] else a["title"])]
    queries += [q for q in a.get("search", []) if q and q not in queries][:2]
    ok, seen = [], set()
    for q in queries:
        for p in sources.amazon_search_ranked(tag, q, a["niche"]):
            if p["asin"] in seen:
                continue
            seen.add(p["asin"])
            if a.get("min_price") and p["price"] < a["min_price"]:
                continue
            if a.get("max_price") and p["price"] > a["max_price"]:
                continue
            if is_accessory(p["title"], a.get("search", []), a.get("exclude", [])):
                continue
            p["score"] = _score(p)
            ok.append(p)
        if len(ok) >= size * 2:                     # abbastanza candidati: niente altre ricerche
            break
    ok.sort(key=lambda p: p["score"], reverse=True)
    chosen, brands = [], {}
    for p in ok:
        b = (p.get("brand") or "").lower()
        if b and brands.get(b, 0) >= 2:
            continue
        brands[b] = brands.get(b, 0) + 1
        chosen.append(p)
        if len(chosen) >= size:
            break
    return chosen, len(seen), len(ok)


def update(tag, now=None):
    """Ricalcola le classifiche da fare (al massimo RANKS_PER_RUN per giro): prima quelle vuote."""
    if not sources.api_available(tag):
        return
    now = now or datetime.now(timezone.utc)
    data = load(RANKS)
    days = getattr(config, "RANK_REFRESH_DAYS", 7)
    size = getattr(config, "RANK_SIZE", 10)
    min_items = getattr(config, "RANK_MIN_ITEMS", 5)
    todo = []
    for a in _auto_rankings():
        entry = data.get(a["slug"], {})
        if _due(entry, now, days):
            todo.append((bool(entry.get("items")), entry.get("tried") or entry.get("updated") or "", a))
    todo.sort(key=lambda x: (x[0], x[1]))           # vuote prima, poi le più vecchie
    for _, _, a in todo[:getattr(config, "RANKS_PER_RUN", 1)]:
        chosen, n_found, n_ok = build_one(tag, a, size)
        entry = data.setdefault(a["slug"], {})
        entry["tried"] = now.isoformat()
        if len(chosen) >= min_items:
            entry.update({"updated": now.isoformat(), "items": chosen})
            cache = load(PRICES)
            for p in chosen:                         # i prezzi appena letti valgono come aggiornamento
                cache[p["asin"]] = {"price": p["price"], "old_price": p["old_price"],
                                    "discount": p["discount"], "at": now.isoformat()}
            save(PRICES, cache)
            print(f"[classifiche] {a['slug']}: {len(chosen)} prodotti "
                  f"(da {n_found} trovati, {n_ok} validi)")
        else:
            print(f"[classifiche] {a['slug']}: solo {len(chosen)} validi su {n_found} trovati: "
                  f"tengo la precedente, riprovo domani")
    save(RANKS, data)


def refresh_prices(tag, history, state, now=None):
    """Aggiorna i prezzi dei prodotti mostrati sul sito, al massimo ogni PRICE_REFRESH_HOURS ore."""
    if not sources.api_available(tag):
        return
    now = now or datetime.now(timezone.utc)
    last = state.get("last_price_refresh", "")
    if last and datetime.fromisoformat(last) > now - timedelta(hours=getattr(config, "PRICE_REFRESH_HOURS", 6)):
        return
    asins = []
    for r in load(RANKS).values():
        asins += [p["asin"] for p in r.get("items", [])]
    asins += [o["asin"] for o in history if o.get("asin") and o.get("source") in ("amazon", "curated")]
    asins = list(dict.fromkeys(asins))[:getattr(config, "PRICE_REFRESH_MAX_ASINS", 300)]
    details = sources.amazon_offer_details(asins, tag)
    if not details:
        return
    cache = load(PRICES)
    for asin, d in details.items():
        if d is None:
            cache[asin] = {"gone": True, "at": now.isoformat()}
        else:
            cache[asin] = {"price": d["price"], "old_price": d["old_price"], "discount": d["discount"],
                           "at": now.isoformat()}
    limit = (now - timedelta(days=30)).isoformat()
    cache = {k: v for k, v in cache.items() if v.get("at", "") > limit}
    save(PRICES, cache)
    state["last_price_refresh"] = now.isoformat()
    print(f"[prezzi] aggiornati {len(details)} prodotti del sito")
