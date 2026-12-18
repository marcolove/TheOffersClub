"""Genera il sito statico (cartella public/).
Grafica: parte alta (intestazione, presentazione, iscrizione al canale) e footer su sfondo scuro
neon; contenuti (offerte, classifiche, testi) su sfondo chiaro.
Immagini (site_assets/img/): <logo>-192.webp e <logo>-400.webp (icone), <logo>-banner.webp
(rettangolari, facoltative: se ci sono compaiono in alto nella home e nelle pagine dei canali).
Struttura:
  /                              home: offerte top, canali (+ canale generale), classifiche, guide
  /<slug-canale>/                offerte del canale + classifiche e guide del canale
  /classifiche/                  elenco classifiche
  /classifiche/<slug>/           classifica (content/classifiche/*.md) + offerte attive collegate
  /guide/                        elenco guide
  /guide/<slug>/                 guida (content/guide/*.md) + offerte attive collegate
  /come-funziona/                come selezioniamo le offerte + affiliazione
  sitemap.xml, robots.txt, 404.html
I file .md possono avere un'intestazione tra due righe "---":
  titolo: I migliori trapani avvitatori economici
  descrizione: frase per Google (max ~155 caratteri)
  canale: utensili                      (id della nicchia in config.NICHES)
  cerca: trapano avvitatore, avvitatore a batteria     (parole: offerte attive e filtro classifica)
  auto: si                              (classifica compilata dal bot con la Creators API)
  amazon: trapano avvitatore batteria   (ricerca Amazon per la classifica automatica)
  prezzo_min: 30   prezzo_max: 150      (facoltativi)
  escludi: solo corpo, senza batteria   (parole che escludono un prodotto dalla classifica)
  bozza: si                             (facoltativo: pagina non pubblicata)
  prodotti:                             (facoltativo: classifica scritta a mano)
  - ASIN | Nome prodotto | Perché è in classifica
Nel testo, la sezione "## Domande frequenti" (con le domande come "### Domanda?" e la risposta
sotto) viene tolta dal testo e mostrata in fondo alla pagina come FAQ, anche per Google (FAQPage).
"""
import html
import json
import os
import re
import shutil
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import config
ROOT = os.path.dirname(os.path.dirname(__file__))
OUT = os.path.join(ROOT, "public")
CONTENT = os.path.join(ROOT, "content")
ASSETS = os.path.join(ROOT, "site_assets")
DATA = os.path.join(ROOT, "data")
e = html.escape
ROME = ZoneInfo("Europe/Rome")
MIN_WORDS_INDEX = 250          # pagine editoriali più corte (e senza prodotti) restano noindex
# Correzioni automatiche dei testi delle classifiche già scritte: la Creators API non fornisce
# il numero di recensioni, quindi non lo citiamo tra i criteri.
TEXT_FIXES = [(", al numero di recensioni", "")]
# ------------------------------------------------------------------ utilità
def eur(x):
    return f"{x:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")
def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
def load_json(name):
    try:
        return json.load(open(os.path.join(DATA, name), encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}
def unique(history):
    """Una sola card per prodotto: la più recente (history è già in ordine dal più nuovo)."""
    seen, out = set(), []
    for o in history:
        k = o.get("key")
        if not k or k in seen or o.get("niche") not in config.NICHES:
            continue
        seen.add(k)
        out.append(o)
    return out
def img(name, size=192):
    return f"img/{name}-{size}.webp"
def has_banner(name):
    return os.path.exists(os.path.join(ASSETS, "img", f"{name}-banner.webp"))
def amazon_link(asin, tag):
    return f"https://www.amazon.it/dp/{asin}?tag={tag}"
def tg_link(channel):
    return f"https://t.me/{channel.lstrip('@')}"
def _num(s):
    try:
        return float(str(s).replace(",", ".")) if str(s).strip() else None
    except ValueError:
        return None
def fmt_when(iso):
    try:
        return datetime.fromisoformat(iso).astimezone(ROME).strftime("%d/%m alle %H:%M")
    except (TypeError, ValueError):
        return ""
def stars_txt():
    r = getattr(config, "MIN_RATING", 0) or 0
    return f"{int(r)} stelle" if r else ""
class Prices:
    """Prezzo da mostrare: solo se rilevato nelle ultime PRICE_MAX_AGE_HOURS ore.
    Fonte: data/prices.json (aggiornato dal bot con la Creators API) o il prezzo del post."""
    def __init__(self):
        self.cache = load_json("prices.json")
        self.limit = (datetime.now(timezone.utc)
                      - timedelta(hours=getattr(config, "PRICE_MAX_AGE_HOURS", 24))).isoformat()
    def get(self, asin=None, o=None):
        c = self.cache.get(asin) if asin else None
        if c and c.get("at", "") > self.limit:
            if c.get("gone"):
                return None
            return {"price": c["price"], "old_price": c.get("old_price"),
                    "discount": c.get("discount"), "at": c["at"]}
        if o and o.get("price") and not o.get("price_expired") and o.get("seen", "") > self.limit:
            return {"price": o["price"], "old_price": o.get("old_price"),
                    "discount": o.get("discount"), "at": o.get("seen")}
        return None
# ------------------------------------------------------------------ markdown
def parse_md(text):
    """Restituisce (meta, corpo). meta["prodotti"] = lista di (asin, nome, nota)."""
    meta, body = {"prodotti": []}, text
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end:
            key = None
            for l in lines[1:end]:
                s = l.strip()
                if not s or s.startswith("#"):
                    continue
                if s.startswith("- ") and key == "prodotti":
                    parts = [p.strip() for p in s[2:].split("|")]
                    if parts and re.fullmatch(r"[A-Z0-9]{10}", parts[0]):
                        parts += ["", ""]
                        meta["prodotti"].append((parts[0], parts[1], parts[2]))
                    continue
                if ":" in s:
                    key, val = s.split(":", 1)
                    key = key.strip().lower()
                    if key != "prodotti":
                        meta[key] = val.strip()
            body = "\n".join(lines[end + 1:])
    return meta, body
def inline(s, tag):
    s = e(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    def link(m):
        url = m.group(2).replace("{{TAG}}", tag)
        rel = ' rel="sponsored nofollow noopener" target="_blank"' if "amazon." in url or "amzn" in url else ""
        return f'<a href="{e(url)}"{rel}>{m.group(1)}</a>'
    return re.sub(r"\[(.+?)\]\((.+?)\)", link, s)
def md_to_html(md, tag=""):
    """Markdown semplice: titoli ##/###, elenchi, grassetto, link, paragrafi. Il # iniziale si salta."""
    out, in_list = [], False
    for line in md.splitlines():
        s = line.strip()
        if s.startswith(("- ", "* ")):
            if not in_list:
                out.append("<ul>"); in_list = True
            out.append(f"<li>{inline(s[2:], tag)}</li>"); continue
        if in_list:
            out.append("</ul>"); in_list = False
        if s.startswith("### "):
            out.append(f"<h3>{inline(s[4:], tag)}</h3>")
        elif s.startswith("## "):
            out.append(f"<h2>{inline(s[3:], tag)}</h2>")
        elif s.startswith("# "):
            continue
        elif s:
            out.append(f"<p>{inline(s, tag)}</p>")
    if in_list:
        out.append("</ul>")
    return "\n".join(out)
def split_faq(body):
    """Toglie dal testo la sezione "## Domande frequenti" e restituisce (testo_senza_faq, [(domanda, risposta)]).
    Le domande sono i titoli "### ...", la risposta è il testo sotto."""
    lines = body.splitlines()
    out, faq, i, n = [], [], 0, len(lines)
    while i < n:
        if re.match(r"^##\s+domande frequenti\s*$", lines[i].strip(), re.I):
            i += 1
            q, ans = None, []
            while i < n and not lines[i].strip().startswith("## "):
                s = lines[i].strip()
                if s.startswith("### "):
                    if q and ans:
                        faq.append((q, " ".join(ans)))
                    q, ans = s[4:].strip(), []
                elif s and q:
                    ans.append(s)
                i += 1
            if q and ans:
                faq.append((q, " ".join(ans)))
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out), faq
def md_title(md, fallback):
    for l in md.splitlines():
        s = l.strip()
        if s.startswith("# "):
            return s[2:].strip()
        if s.startswith("## "):
            return s[3:].strip()
    return fallback
def first_paragraph(md):
    for l in md.splitlines():
        s = l.strip()
        if s and not s.startswith(("#", "-", "*")):
            return re.sub(r"\[(.+?)\]\(.+?\)", r"\1", s).replace("**", "")
    return ""
def _words(s):
    return [w.strip().lower() for w in (s or "").split(",") if w.strip()]
def load_articles(kind, tag=""):
    """Legge content/<kind>/*.md e restituisce le pagine pubblicabili."""
    folder = os.path.join(CONTENT, kind)
    items = []
    if not os.path.isdir(folder):
        return items
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith(".md") or fn.startswith("_"):
            continue
        raw = open(os.path.join(folder, fn), encoding="utf-8").read()
        for old, new in TEXT_FIXES:
            raw = raw.replace(old, new)
        meta, body = parse_md(raw)
        if meta.get("bozza", "").lower() in ("si", "sì", "true", "1"):
            continue
        body, faq = split_faq(body)
        slug = fn[:-3]
        title = meta.get("titolo") or md_title(body, slug.replace("-", " ").capitalize())
        niche = meta.get("canale", "")
        faq_words = len(re.findall(r"\w+", " ".join(q + " " + r for q, r in faq)))
        items.append({
            "kind": kind, "slug": slug, "title": title, "body": body, "faq": faq,
            "desc": (meta.get("descrizione") or first_paragraph(body))[:158],
            "niche": niche if niche in config.NICHES else "",
            "search": _words(meta.get("cerca")),
            "exclude": _words(meta.get("escludi")),
            "auto": meta.get("auto", "").lower() in ("si", "sì", "true", "1"),
            "amazon": meta.get("amazon", ""),
            "min_price": _num(meta.get("prezzo_min", "")),
            "max_price": _num(meta.get("prezzo_max", "")),
            "products": meta["prodotti"],
            "words": len(re.findall(r"\w+", body)) + faq_words,
            "mtime": datetime.fromtimestamp(os.path.getmtime(os.path.join(folder, fn)), timezone.utc),
        })
    return items
# ------------------------------------------------------------------ SEO
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
        "settembre", "ottobre", "novembre", "dicembre"]
# Crawler dei motori di ricerca e degli assistenti AI (ChatGPT, Perplexity, Claude, Gemini,
# Copilot/Bing, Apple): esplicitamente ammessi in robots.txt quando il sito è indicizzabile.
AI_BOTS = ["Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User", "GPTBot", "PerplexityBot",
           "Perplexity-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "Google-Extended",
           "Applebot", "Applebot-Extended", "DuckAssistBot", "MistralAI-User", "YandexBot"]
def month_year(dt=None):
    dt = (dt or datetime.now(ROME)).astimezone(ROME)
    return f"{MESI[dt.month - 1]} {dt.year}"
def indexable_site():
    return bool(getattr(config, "SITE_INDEXABLE", False))
def site_base(site_url):
    """Indirizzo del sito: dominio definitivo (SITE_DOMAIN in config.py) se impostato, altrimenti
    quello passato dal workflow (GitHub Pages)."""
    dom = (getattr(config, "SITE_DOMAIN", "") or "").strip().strip("/")
    if dom:
        dom = re.sub(r"^https?://", "", dom)
        return f"https://{dom}"
    return (site_url or "").rstrip("/")
def plain(t, n=None):
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t or "")).strip()
    return t[:n].rsplit(" ", 1)[0] + "…" if n and len(t) > n else t
def short_name(title, n=70):
    """Nome prodotto leggibile dai titoli Amazon (lunghissimi)."""
    t = (title or "").strip()
    for sep in (" - ", " | ", ", ", " – ", " con "):
        i = t.find(sep)
        if 20 <= i <= n:
            return t[:i].strip()
    return plain(t, n)
# ------------------------------------------------------------------ layout
class Site:
    def __init__(self, site_url, tag):
        self.url = site_base(site_url)
        self.tag = tag
        self.sitemap = []               # (url, lastmod)
        self.prices = Prices()
    def abs(self, path):
        return f"{self.url}/{path.lstrip('/')}"
    def extra_meta(self, kind, lastmod):
        out = []
        g = getattr(config, "GOOGLE_VERIFICATION", "")
        b = getattr(config, "BING_VERIFICATION", "")
        if g:
            out.append(f'<meta name="google-site-verification" content="{e(g)}">')
        if b:
            out.append(f'<meta name="msvalidate.01" content="{e(b)}">')
        if kind == "article" and lastmod:
            out.append(f'<meta property="article:modified_time" content="{lastmod.isoformat()}">')
        return "".join(out)
    def org(self):
        h = config.HUB
        chans = [tg_link(h["channel"])] + [tg_link(n["channel"]) for n in config.NICHES.values()]
        if getattr(config, "WHATSAPP_CHANNEL_LINK", ""):
            chans.append(config.WHATSAPP_CHANNEL_LINK)
        return {"@type": "Organization", "@id": self.abs("#org"), "name": config.BRAND,
                "url": self.abs(""), "logo": self.abs(img(h["logo"], 400)), "sameAs": chans}
    def head_nav(self, active=""):
        items = []
        for nid, n in config.NICHES.items():
            cls = ' class="on"' if nid == active else ""
            items.append(f'<a{cls} style="--c:{n["color"]}" href="{self.abs(n["slug"] + "/")}">'
                         f'<img src="{self.abs(img(n["logo"]))}" alt="" width="26" height="26">'
                         f'<span>{e(n["name"])}</span></a>')
        for key, label in (("classifiche", "🏆 Classifiche"), ("guide", "📚 Guide")):
            cls = ' class="on"' if active == key else ""
            items.append(f'<a{cls} href="{self.abs(key + "/")}"><span>{label}</span></a>')
        return "".join(items)
    def page(self, path, title, desc, body, active="", color=None, crumbs=None,
             index=True, schema=None, lastmod=None, intro="", og=None, kind="website"):
        """intro = parte alta su sfondo scuro; body = contenuti su sfondo chiaro."""
        url = self.abs(path)
        color = color or config.HUB["color"]
        og_img = self.abs(og or "img/og.jpg")
        indexable = getattr(config, "SITE_INDEXABLE", False) and index
        robots = ("index,follow,max-snippet:-1,max-image-preview:large,max-video-preview:-1"
                  if indexable else "noindex,follow")
        schemas = schema if isinstance(schema, list) else ([schema] if schema else [])
        ld = []
        if crumbs:
            ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList",
                       "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": c[0],
                                            "item": self.abs(c[1])} for i, c in enumerate(crumbs)]})
        ld += schemas
        ld_html = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>'
                          for x in ld)
        bc = ""
        if crumbs:
            parts = [f'<a href="{self.abs(c[1])}">{e(c[0])}</a>' for c in crumbs[:-1]]
            parts.append(f"<span>{e(crumbs[-1][0])}</span>")
            bc = f'<nav class="crumbs" aria-label="Percorso">{" › ".join(parts)}</nav>'
        if indexable and path != "404.html":
            self.sitemap.append((url, (lastmod or datetime.now(timezone.utc)).strftime("%Y-%m-%d")))
        light = f'<div class="light"><div class="wrap">{body}</div></div>' if body else ""
        hub = config.HUB
        return f"""<!doctype html><html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}"><link rel="canonical" href="{url}">
<meta name="theme-color" content="#0a0614">
<link rel="alternate" hreflang="it-IT" href="{url}"><link rel="alternate" hreflang="x-default" href="{url}">
{self.extra_meta(kind, lastmod)}
<meta property="og:type" content="{kind}"><meta property="og:site_name" content="{e(config.BRAND)}">
<meta property="og:locale" content="it_IT">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{og_img}">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{og_img}">
<link rel="preconnect" href="https://m.media-amazon.com" crossorigin>
<link rel="alternate" type="text/plain" title="LLMs.txt" href="{self.abs('llms.txt')}">
<link rel="icon" href="{self.abs('img/favicon.png')}"><link rel="apple-touch-icon" href="{self.abs('img/apple-touch-icon.png')}">
<link rel="stylesheet" href="{self.abs('style.css')}">{ld_html}
</head><body style="--accent:{color}">
<header class="top"><div class="wrap top-in">
<a class="brand" href="{self.abs('')}"><img src="{self.abs(img(hub['logo']))}" alt="{e(config.BRAND)}" width="42" height="42">
<span>The<b>Offers</b>Club</span></a>
<a class="btn btn-tg small" href="{tg_link(hub['channel'])}">Telegram</a>
</div><nav class="wrap nav">{self.head_nav(active)}</nav></header>
<main><div class="intro"><div class="wrap">{bc}{intro}</div></div>{light}</main>
<footer class="foot"><div class="wrap">
<div class="foot-grid">
<div><a class="brand" href="{self.abs('')}"><img src="{self.abs(img(hub['logo']))}" alt="" width="40" height="40"><span>The<b>Offers</b>Club</span></a>
<p>{e(config.SITE_TAGLINE)}</p></div>
<div><h4>Canali</h4>{''.join(f'<a href="{self.abs(n["slug"] + "/")}">{e(n["name"])}</a>' for n in config.NICHES.values())}</div>
<div><h4>Approfondimenti</h4><a href="{self.abs('classifiche/')}">Classifiche</a><a href="{self.abs('guide/')}">Guide all'acquisto</a>
<a href="{self.abs('come-funziona/')}">Come selezioniamo le offerte</a></div>
<div><h4>Telegram</h4><a href="{tg_link(hub['channel'])}">{e(hub.get('short', hub['name']))}</a>
{''.join(f'<a href="{tg_link(n["channel"])}">{e(n["name"])}</a>' for n in config.NICHES.values())}</div>
</div>
<p class="disc">{e(config.DISCLOSURE)}</p>
<p class="copy">© {datetime.now().year} {e(config.BRAND)}</p>
</div></footer></body></html>"""
    # -------------------------------------------------------------- componenti
    def price_html(self, pr):
        """(badge, riga prezzo, riga data) per un prezzo valido, oppure il ripiego senza prezzo."""
        if not pr:
            return "", '<span class="p muted">Prezzo aggiornato su Amazon</span>', ""
        d = pr.get("discount") or 0
        badge = f'<span class="badge{" hot" if d >= 35 else ""}">-{d}%</span>' if d else ""
        line = f'<span class="p">{eur(pr["price"])}</span>'
        if pr.get("old_price") and pr["old_price"] > pr["price"]:
            line += f' <s>{eur(pr["old_price"])}</s>'
            line += f' <span class="save">risparmi {eur(pr["old_price"] - pr["price"])}</span>'
        when = fmt_when(pr.get("at"))
        stamp = f'<p class="t">Prezzo rilevato il {when}: può cambiare</p>' if when else ""
        return badge, line, stamp
    def picture(self, src, alt, logo):
        src = (src or "").strip()
        if src.startswith("http"):
            return f'<img loading="lazy" src="{e(src)}" alt="{e(alt[:90])}" onerror="this.style.display=\'none\'">'
        return f'<img loading="lazy" class="ph" src="{self.abs(img(logo))}" alt="">'
    def card(self, o):
        n = config.NICHES[o["niche"]]
        pr = self.prices.get(o.get("asin"), o)
        badge, price, stamp = self.price_html(pr)
        note = f'<p class="n">{e(o["note"])}</p>' if o.get("note") else ""
        label = "Vedi offerta" if pr else "Vedi prezzo"
        return (f'<article class="card" style="--c:{n["color"]}"><div class="pic">'
                f'{self.picture(o.get("image"), o["title"], n["logo"])}{badge}</div>'
                f'<div class="body"><span class="tag">{n["emoji"]} {e(n["name"])}</span>'
                f'<h3>{e(o["title"][:110])}</h3>{note}<p class="pr">{price}</p>{stamp}'
                f'<a class="btn" rel="sponsored nofollow noopener" target="_blank" href="{e(o["url"])}">{label}</a>'
                f'</div></article>')
    def grid(self, offers, empty="Nuove offerte in arrivo: iscriviti al canale per riceverle subito."):
        if not offers:
            return f'<p class="empty">{e(empty)}</p>'
        return '<div class="grid">' + "".join(self.card(o) for o in offers) + "</div>"
    def join(self, niche=None):
        if niche:
            ch, logo, color = niche["channel"], niche["logo"], niche["color"]
            txt, btn = f"Le offerte {e(niche['name'])} arrivano prima su Telegram.", "Unisciti al canale"
        else:
            h = config.HUB
            ch, logo, color = h["channel"], h["logo"], h["color"]
            txt, btn = "Le offerte migliori di ogni categoria arrivano prima su Telegram.", "Entra nel club"
        folder = (f'<a class="btn ghost" href="{config.TELEGRAM_FOLDER_LINK}">Tutti i canali</a>'
                  if config.TELEGRAM_FOLDER_LINK else "")
        return (f'<aside class="join" style="--c:{color}"><img src="{self.abs(img(logo))}" alt="" width="64" height="64">'
                f'<div class="join-t"><strong>{txt}</strong><p>Gratis, senza spam, si esce con un clic.</p></div>'
                f'<div class="join-b"><a class="btn btn-tg" href="{tg_link(ch)}">{btn}</a>{folder}</div></aside>')
    def hub_tile(self):
        """Riquadro del canale generale, sotto i canali tematici (porta al canale Telegram)."""
        h = config.HUB
        return (f'<a class="tile tile-hub" style="--c:{h["color"]}" href="{tg_link(h["channel"])}">'
                f'<img src="{self.abs(img(h["logo"], 400))}" alt="{e(h["name"])}" width="110" height="110">'
                f'<div class="hub-t"><strong>Canale generale · {e(h.get("short", config.BRAND))}</strong>'
                f'<span>Solo gli sconti migliori di tutte le categorie, dal {config.HUB_MIN_DISCOUNT}% in su.</span>'
                f'<em>Unisciti su Telegram →</em></div></a>')
    def art_links(self, arts, title):
        if not arts:
            return ""
        li = "".join(
            f'<a class="art" style="--c:{config.NICHES[a["niche"]]["color"] if a["niche"] else config.HUB["color"]}" '
            f'href="{self.abs(a["kind"] + "/" + a["slug"] + "/")}"><span class="k">'
            f'{"🏆 Classifica" if a["kind"] == "classifiche" else "📚 Guida"}</span><strong>{e(a["title"])}</strong>'
            f'<span class="d">{e(a["desc"])}</span></a>' for a in arts)
        return f'<section><h2>{e(title)}</h2><div class="arts">{li}</div></section>'
def matching_offers(history, art, prices, limit=6):
    """Offerte attive (con prezzo valido) collegate a una classifica/guida."""
    if not art["search"]:
        return []
    out = []
    for o in history:
        pr = prices.get(o.get("asin"), o)
        if not pr:
            continue
        if art["niche"] and o.get("niche") != art["niche"]:
            continue
        t = o.get("title", "").lower()
        if not any(w in t for w in art["search"]) or any(w in t for w in art["exclude"]):
            continue
        if art["max_price"] and pr["price"] > art["max_price"]:
            continue
        out.append((pr.get("discount") or 0, o))
    out.sort(key=lambda x: x[0], reverse=True)
    return [o for _, o in out[:limit]]
def _dt(iso):
    try:
        return datetime.fromisoformat(iso) if iso else None
    except ValueError:
        return None
def seo_title(a):
    """Titolo per Google/AI: le classifiche automatiche dicono il mese di aggiornamento."""
    t = a["title"]
    if a["kind"] == "classifiche" and a.get("auto_items") and not re.search(r"20\d\d", t):
        t = f"{t} ({month_year(_dt(a.get('auto_updated')))})"
    return f"{t} | {config.BRAND}"
def _pick(a, options):
    """Sceglie una variante di frase in modo stabile (dipende dallo slug della pagina): pagine diverse
    usano formulazioni diverse, ma la stessa pagina resta uguale a ogni build."""
    return options[sum(ord(c) for c in a["slug"]) % len(options)]
def _subject(title):
    """'I migliori zaini per tutti i giorni' -> 'gli zaini per tutti i giorni'."""
    m = re.match(r"^(i|le|gli)\s+migliori\s+", title, flags=re.I)
    subject = title[m.end():].strip() if m else title
    art = m.group(1).lower() if m else ""
    if art == "i" and re.match(r"(?i)[aeiouàèéìòù]|z|gn|ps|x|y|s[^aeiouàèéìòù\W]", subject):
        art = "gli"                                      # "gli zaini", "gli SSD", "gli auricolari"
    return f"{art} {subject}" if art else subject
def rank_summary(s, a, P, stars):
    """Riquadro "In breve" e FAQ. Le domande scritte a mano nel .md ("## Domande frequenti") valgono
    per ogni pagina; per le classifiche automatiche si aggiungono domande generate dai dati reali
    (primi tre prodotti, criteri, prezzi), con formulazioni che cambiano da pagina a pagina.
    Restituisce (html_in_breve, html_faq, schema_faq)."""
    qa = list(a.get("faq") or [])
    items = a.get("auto_items") or []
    box = ""
    if a["kind"] == "classifiche" and items:
        upd = _dt(a.get("auto_updated")) or a["mtime"]
        when = f"{upd.astimezone(ROME):%d/%m/%Y}"
        subject = _subject(a["title"])                    # "le friggitrici ad aria"
        top = items[:3]
        prices = [(P.get(p["asin"]) or {}).get("price") or p.get("price") for p in items]
        prices = [x for x in prices if x]
        rng = f"da {eur(min(prices))} a {eur(max(prices))}" if prices else ""
        crit = (f"valutazione media di almeno {stars}, " if stars else "") + \
            "valutazioni dei clienti e vendite su Amazon" + \
            (f", fascia di prezzo {eur(a['min_price'])}–{eur(a['max_price'])}" if a["min_price"] and a["max_price"] else "")
        lis = "".join(f'<li><a href="#p{i}">{e(short_name(p["title"]))}</a></li>' for i, p in enumerate(top, 1))
        intro = _pick(a, [f"Classifica aggiornata il {when}. Ai primi posti tra {subject}:",
                          f"Situazione al {when}: i modelli in testa tra {subject}.",
                          f"Aggiornata il {when}, ecco chi guida la classifica tra {subject}:"])
        price_line = _pick(a, [
            f"Prezzi dei {len(items)} prodotti in classifica: {rng} (rilevati su Amazon, possono cambiare).",
            f"I {len(items)} prodotti in classifica costano {rng}, secondo l'ultimo controllo su Amazon: i prezzi possono variare.",
            f"Per i {len(items)} prodotti scelti servono {rng} (ultima rilevazione su Amazon, prezzi variabili)."]) if rng else ""
        box = (f'<aside class="tldr"><strong>In breve</strong><p>{e(intro)}</p><ol>{lis}</ol>'
               + (f'<p>{e(price_line)}</p>' if price_line else "")
               + f'<p class="muted small">Criteri: {e(crit)}. Niente ricambi o accessori, massimo due prodotti per marchio.</p></aside>')
        names = [short_name(top[0]["title"], 90)] + [short_name(p["title"], 70) for p in top[1:]]
        tail = (f" Seguono {names[1]}" if len(names) > 1 else "") + (f" e {names[2]}." if len(names) > 2 else ".")
        qa.append(_pick(a, [
            (f"Qual è il prodotto migliore tra {subject}?",
             f"Al primo posto della nostra classifica, aggiornata il {when}, c'è {names[0]}.{tail}"),
            (f"Quale modello è al primo posto tra {subject}?",
             f"Oggi, secondo la nostra classifica del {when}, guida {names[0]}.{tail}"),
            (f"Cosa conviene comprare tra {subject}?",
             f"Tra i prodotti che abbiamo selezionato il {when} il più apprezzato è {names[0]}.{tail} "
             "Prima di scegliere confronta le caratteristiche con le tue esigenze."),
        ]))
        days = getattr(config, "RANK_REFRESH_DAYS", 7)
        qa.append(_pick(a, [
            ("Come è stata fatta questa classifica?",
             f"I prodotti sono scelti in automatico tra quelli disponibili su Amazon.it in base a: {crit}. "
             f"Sono esclusi ricambi e accessori e ci sono al massimo due prodotti dello stesso marchio. "
             f"La classifica si aggiorna ogni {days} giorni."),
            ("Con quali criteri scegliete i prodotti?",
             f"Partiamo dalle ricerche su Amazon.it e teniamo conto di {crit}. Escludiamo ricambi e accessori "
             f"e non mettiamo più di due prodotti per marchio. Ogni {days} giorni la classifica viene ricalcolata."),
            ("Ogni quanto si aggiorna la classifica?",
             f"Ogni {days} giorni circa. I prodotti vengono ricalcolati in base a {crit}, "
             "senza ricambi né accessori e con al massimo due articoli per marchio."),
        ]))
        if rng:
            qa.append(_pick(a, [
                (f"Quanto costano {subject}?",
                 f"Nella nostra classifica i prezzi vanno {rng}, secondo l'ultimo controllo su Amazon. "
                 "Gli sconti attivi compaiono nella sezione delle offerte collegate."),
                (f"Quanto bisogna spendere per {subject}?",
                 f"I prodotti selezionati oggi costano {rng}. I prezzi cambiano spesso: "
                 "controlla sempre quello aggiornato sulla pagina del prodotto."),
                (f"Che prezzi hanno {subject}?",
                 f"Al momento si va {rng}, secondo l'ultima rilevazione su Amazon. "
                 "Le offerte attive sono elencate più sotto."),
            ]))
    if not qa:
        return "", "", None
    title = _pick(a, ["Domande frequenti", "Dubbi e domande comuni", "Le risposte alle domande più frequenti"])
    faq_html = (f'<section class="faq"><h2>{e(title)}</h2>'
                + "".join(f"<details><summary>{e(q)}</summary><p>{e(r)}</p></details>" for q, r in qa)
                + "</section>")
    faq_ld = {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in qa]}
    return box, faq_html, faq_ld
def recent(history, prices):
    """Sul sito solo offerte degli ultimi SITE_MAX_AGE_DAYS giorni e ancora attive:
    via le terminate o tornate sotto lo sconto minimo (i prodotti del CSV restano)."""
    days = getattr(config, "SITE_MAX_AGE_DAYS", 3)
    limit = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    out = []
    for o in history:
        if o.get("seen", "") < limit:
            continue
        if o.get("origin") != "csv":
            pr = prices.get(o.get("asin"), o)
            if not pr or (pr.get("discount") or 0) < config.MIN_DISCOUNT:
                continue
        out.append(o)
    return out
# ------------------------------------------------------------------ pagine
def build(history, site_url, tag=""):
    s = Site(site_url, tag)
    n_all = len(unique(history))
    history = recent(unique(history), s.prices)
    print(f"[sito] offerte mostrate: {len(history)} (scartate {n_all - len(history)} vecchie o terminate)")
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copy(os.path.join(ASSETS, "style.css"), os.path.join(OUT, "style.css"))
    if os.path.isdir(os.path.join(ASSETS, "img")):
        shutil.copytree(os.path.join(ASSETS, "img"), os.path.join(OUT, "img"))
    today = datetime.now(ROME).strftime("%d/%m/%Y")
    auto_data = load_json("classifiche.json")
    ranks = load_articles("classifiche", tag)
    guides = load_articles("guide", tag)
    for a in ranks:
        a["auto_items"] = auto_data.get(a["slug"], {}).get("items", []) if a["auto"] else []
        a["auto_updated"] = auto_data.get(a["slug"], {}).get("updated", "")
    for a in ranks + guides:
        a["indexable"] = bool(a["products"] or a.get("auto_items")) or a["words"] >= MIN_WORDS_INDEX
    arts = ranks + guides
    P = s.prices
    def disc(o):
        return (P.get(o.get("asin"), o) or {}).get("discount") or 0
    # ---------------- Home
    top = sorted([o for o in history if disc(o) >= config.HUB_MIN_DISCOUNT], key=disc, reverse=True)[:8]
    tiles = "".join(
        f'<a class="tile" style="--c:{n["color"]}" href="{s.abs(n["slug"] + "/")}">'
        f'<img src="{s.abs(img(n["logo"], 400))}" alt="{e(n["name"])}" width="150" height="150">'
        f'<strong>{e(n["name"])}</strong><span>{e(n["pinned_desc"][:90].rsplit(" ", 1)[0])}…</span></a>'
        for n in config.NICHES.values()) + s.hub_tile()
    latest = ""
    for nid, n in config.NICHES.items():
        offers = [o for o in history if o["niche"] == nid][:4]
        if offers:
            latest += (f'<section class="band" style="--c:{n["color"]}"><div class="band-h"><h2>{n["emoji"]} {e(n["name"])}</h2>'
                       f'<a href="{s.abs(n["slug"] + "/")}">Tutte →</a></div>{s.grid(offers)}</section>')
    hub_logo = config.HUB["logo"]
    if has_banner(hub_logo):
        hero_pic = f'<img class="bn" src="{s.abs(f"img/{hub_logo}-banner.webp")}" alt="{e(config.BRAND)}" width="1200" height="800">'
        hero_cls = "hero wide"
    else:
        hero_pic = f'<img src="{s.abs(img(hub_logo, 400))}" alt="{e(config.BRAND)}" width="210" height="210">'
        hero_cls = "hero"
    hero = (f'<section class="{hero_cls}"><div class="hero-t"><h1>Le migliori offerte di oggi, <span>scelte una per una</span></h1>'
            f'<p>{e(config.SITE_DESCRIPTION)} Aggiornato il {today}.</p>'
            f'<div class="hero-b"><a class="btn btn-tg" href="{tg_link(config.HUB["channel"])}">Entra nel club su Telegram</a>'
            f'<a class="btn ghost" href="#canali">Scegli la categoria</a></div></div>{hero_pic}</section>')
    body = ((f'<section><h2>🔥 Sconti top di oggi</h2>{s.grid(top)}</section>' if top else "")
            + f'<section id="canali"><h2>Scegli il tuo canale</h2><div class="tiles">{tiles}</div></section>'
            + latest
            + s.art_links(ranks[:8], "🏆 Classifiche")
            + s.art_links(guides[:6], "📚 Guide all'acquisto")
            + s.join())
    org = {"@context": "https://schema.org", "@graph": [
        s.org(),
        {"@type": "WebSite", "@id": s.abs("#website"), "url": s.abs(""), "name": config.BRAND,
         "description": config.SITE_DESCRIPTION, "inLanguage": "it-IT", "publisher": {"@id": s.abs("#org")}}]}
    write(os.path.join(OUT, "index.html"),
          s.page("", config.SITE_TITLE, config.SITE_DESCRIPTION, body, schema=org, intro=hero))
    # ---------------- Pagine canale
    for nid, n in config.NICHES.items():
        offers = [o for o in history if o["niche"] == nid][:config.SITE_OFFERS_PER_PAGE]
        offers.sort(key=disc, reverse=True)
        mine = [a for a in arts if a["niche"] == nid]
        txt = (f'<div class="cat-t"><h1>{e(n["seo_title"])}</h1><p>{e(n["seo_intro"])}</p>'
               f'<p class="upd">Aggiornato il {today} · sconto minimo {config.MIN_DISCOUNT}%</p></div>')
        og = None
        if has_banner(n["logo"]):
            og = f'img/{n["logo"]}-banner.webp'
            head = (f'<section class="cat-h wide" style="--c:{n["color"]}">{txt}'
                    f'<img class="bn" src="{s.abs(og)}" alt="{e(n["name"])}" width="1200" height="800"></section>')
        else:
            head = (f'<section class="cat-h" style="--c:{n["color"]}"><img src="{s.abs(img(n["logo"], 400))}" alt="" '
                    f'width="130" height="130">{txt}</section>')
        body = (f'<section><h2>Offerte attive</h2>{s.grid(offers)}</section>'
                + s.art_links([a for a in mine if a["kind"] == "classifiche"], f"🏆 Classifiche {n['name']}")
                + s.art_links([a for a in mine if a["kind"] == "guide"], f"📚 Guide {n['name']}"))
        write(os.path.join(OUT, n["slug"], "index.html"),
              s.page(n["slug"] + "/", f"{n['seo_title']} | {config.BRAND}", n["seo_intro"], body,
                     active=nid, color=n["color"], intro=head + s.join(n), og=og,
                     schema={"@context": "https://schema.org", "@type": "CollectionPage",
                             "name": n["seo_title"], "description": n["seo_intro"], "url": s.abs(n["slug"] + "/"),
                             "inLanguage": "it-IT", "dateModified": datetime.now(timezone.utc).isoformat(),
                             "isPartOf": {"@type": "WebSite", "name": config.BRAND, "url": s.abs("")}},
                     crumbs=[("Home", ""), (n["name"], n["slug"] + "/")]))
    # ---------------- Classifiche e guide
    stars = stars_txt()
    for a in arts:
        n = config.NICHES.get(a["niche"])
        color = n["color"] if n else config.HUB["color"]
        logo = n["logo"] if n else config.HUB["logo"]
        path = f'{a["kind"]}/{a["slug"]}/'
        label = "Classifiche" if a["kind"] == "classifiche" else "Guide"
        crumbs = [("Home", ""), (label, a["kind"] + "/")]
        if n:
            crumbs = [("Home", ""), (n["name"], n["slug"] + "/"), (label, a["kind"] + "/")]
        crumbs.append((a["title"], path))
        # elenco della classifica: automatico (bot + API) oppure scritto a mano
        rows, items_ld = [], []
        if a.get("auto_items"):
            for i, p in enumerate(a["auto_items"], 1):
                pr = P.get(p["asin"])
                badge, price, stamp = s.price_html(pr)
                btn = "Vedi offerta" if pr and pr.get("discount") else "Vedi su Amazon"
                rows.append(f'<li id="p{i}"><span class="num">{i}</span><div class="rpic">{s.picture(p.get("image"), p["title"], logo)}{badge}</div>'
                            f'<div class="rtxt"><h3>{e(p["title"][:120])}</h3><p class="pr">{price}</p>{stamp}</div>'
                            f'<a class="btn" rel="sponsored nofollow noopener" target="_blank" href="{e(p["url"])}">{btn}</a></li>')
                li = {"@type": "ListItem", "position": i, "name": short_name(p["title"], 110),
                      "url": s.abs(path) + f"#p{i}"}
                if p.get("image"):
                    li["image"] = p["image"]
                items_ld.append(li)
        elif a["products"]:
            by_asin = {o.get("asin"): o for o in history if o.get("asin")}
            for i, (asin, name, why) in enumerate(a["products"], 1):
                o = by_asin.get(asin)
                pr = P.get(asin, o)
                badge, price, stamp = s.price_html(pr)
                url = o["url"] if o else amazon_link(asin, tag)
                why_html = f'<p class="n">{e(why)}</p>' if why else ""
                btn = "Vedi offerta" if pr else "Vedi su Amazon"
                rows.append(f'<li id="p{i}"><span class="num">{i}</span><div class="rpic">{s.picture(o.get("image") if o else "", name, logo)}{badge}</div>'
                            f'<div class="rtxt"><h3>{e(name or asin)}</h3>{why_html}<p class="pr">{price}</p>{stamp}</div>'
                            f'<a class="btn" rel="sponsored nofollow noopener" target="_blank" href="{e(url)}">{btn}</a></li>')
                items_ld.append({"@type": "ListItem", "position": i, "name": name or asin,
                                 "url": s.abs(path) + f"#p{i}"})
        plist = ""
        subject = _subject(a["title"])
        if rows:
            upd = fmt_when(a.get("auto_updated")) if a.get("auto_items") else ""
            crit = f"prodotti da {stars} in su, " if stars else ""
            note = (f'<p class="muted small">Classifica aggiornata il {upd}: {crit}ordinati per valutazioni '
                    f'dei clienti e vendite su Amazon, nella fascia di prezzo indicata.</p>') if upd else ""
            rank_h = _pick(a, [f"🏆 I {len(rows)} migliori secondo noi",
                               f"🏆 La classifica: {len(rows)} prodotti scelti per te",
                               f"🏆 Top {len(rows)} tra {subject}"])
            plist = (f'<section class="rank-box" id="classifica"><h2>{e(rank_h)}</h2>{note}'
                     f'<ol class="rank">{"".join(rows)}</ol></section>')
        elif a["kind"] == "classifiche":
            plist = ('<section class="soon"><h2>🏆 La classifica</h2><p>I prodotti della classifica vengono '
                     'selezionati e aggiornati in automatico: saranno qui a breve. Nel frattempo trovi qui sopra '
                     'i criteri per scegliere e, qui sotto, le offerte attive quando ci sono.</p></section>')
        live = matching_offers(history, a, P)
        live_h = _pick(a, ["🔥 Offerte attive collegate", "🔥 Offerte in corso su prodotti simili",
                           "🔥 Sconti attivi su questi prodotti"])
        live_html = (f'<section class="live-box"><h2>{live_h}</h2>'
                     "<p class=\"muted\">Compaiono solo quando c'è uno sconto reale.</p>"
                     f'{s.grid(live)}</section>') if live else ""
        related = [x for x in arts if x is not a and x["niche"] == a["niche"]][:4]
        summary, faq_html, faq_ld = rank_summary(s, a, P, stars)
        upd_dt = max(a["mtime"], _dt(a.get("auto_updated")) or a["mtime"])
        kind_label = "🏆 Classifica" if a["kind"] == "classifiche" else "📚 Guida all'acquisto"
        intro = (f'<header class="post-h" style="--c:{color}">'
                 f'<span class="k">{kind_label}</span>'
                 f'<h1>{e(a["title"])}</h1><p class="lead">{e(a["desc"])}</p>'
                 f'<p class="upd">Aggiornato il {upd_dt.astimezone(ROME):%d/%m/%Y}</p></header>')
        # i link interni scritti nei .md come "/pagina/" diventano assoluti (dominio definitivo)
        prose = md_to_html(a["body"], tag).replace('href="/', f'href="{s.url}/')
        body = (f'<article class="post" style="--c:{color}">'
                + summary
                + f'<div class="prose">{prose}</div>'
                + plist + live_html + faq_html
                + "</article>" + s.join(n) + s.art_links(related, "Leggi anche"))
        art_ld = {"@type": "Article", "headline": a["title"][:110], "description": a["desc"],
                  "inLanguage": "it-IT", "url": s.abs(path), "mainEntityOfPage": s.abs(path),
                  "datePublished": a["mtime"].isoformat(), "dateModified": upd_dt.isoformat(),
                  "author": {"@id": s.abs("#org")}, "publisher": s.org(),
                  "image": s.abs(f"img/{logo}-banner.webp" if has_banner(logo) else "img/og.jpg")}
        graph = [art_ld]
        if items_ld:
            graph.append({"@type": "ItemList", "name": a["title"], "numberOfItems": len(items_ld),
                          "itemListOrder": "https://schema.org/ItemListOrderDescending",
                          "itemListElement": items_ld})
        if faq_ld:
            graph.append(faq_ld)
        schema = {"@context": "https://schema.org", "@graph": graph}
        og = f"img/{logo}-banner.webp" if has_banner(logo) else None
        write(os.path.join(OUT, a["kind"], a["slug"], "index.html"),
              s.page(path, seo_title(a), a["desc"], body, active=a["kind"],
                     color=color, crumbs=crumbs, index=a["indexable"], schema=schema, lastmod=upd_dt,
                     intro=intro, og=og, kind="article"))
        a["upd_dt"] = upd_dt
    for kind, label, lead, lst in (
            ("classifiche", "Classifiche", "I prodotti migliori per categoria e fascia di prezzo, con le offerte attive.", ranks),
            ("guide", "Guide all'acquisto", "Cosa guardare prima di comprare: spiegato semplice.", guides)):
        groups = ""
        for nid, n in config.NICHES.items():
            groups += s.art_links([a for a in lst if a["niche"] == nid], f'{n["emoji"]} {n["name"]}')
        groups += s.art_links([a for a in lst if not a["niche"]], "Altro")
        top_html = f'<section class="post-h"><h1>{label}</h1><p class="lead">{e(lead)}</p></section>'
        body = (groups or '<p class="empty">In arrivo.</p>') + s.join()
        write(os.path.join(OUT, kind, "index.html"),
              s.page(kind + "/", f"{label} | {config.BRAND}", lead, body, active=kind,
                     crumbs=[("Home", ""), (label, kind + "/")], index=bool(lst), intro=top_html))
    # ---------------- Come funziona
    rating_li = (f"<li>Le offerte trovate in automatico hanno una valutazione media di almeno "
                 f"<strong>{stars}</strong> su Amazon.</li>") if stars else ""
    rank_crit = f"tra i prodotti da {stars} in su, " if stars else ""
    how_intro = ('<header class="post-h"><h1>Come selezioniamo le offerte</h1>'
                 '<p class="lead">Criteri, automazione e affiliazione, spiegati in modo trasparente.</p></header>')
    how = f"""<article class="post"><div class="prose">
<p>{e(config.BRAND)} segnala ogni giorno prodotti in sconto su Amazon, divisi per categoria, sul sito e sui canali Telegram.</p>
<h2>Le offerte</h2><ul>
<li>Nei canali tematici pubblichiamo solo offerte con almeno il <strong>{config.MIN_DISCOUNT}% di sconto</strong>; nel canale generale solo quelle dal <strong>{config.HUB_MIN_DISCOUNT}%</strong> in su.</li>
{rating_li}
<li>Scartiamo ricambi, accessori generici e prodotti sotto una soglia minima di prezzo e di risparmio.</li>
<li>Lo stesso prodotto non viene ripubblicato prima di {config.REPOST_AFTER_DAYS} giorni.</li>
<li>Sul sito un prezzo compare solo se è stato rilevato nelle ultime {config.PRICE_MAX_AGE_HOURS} ore, con data e ora del controllo.</li>
<li>Quando un'offerta finisce, lo segnaliamo sul post.</li></ul>
<h2>Le classifiche</h2><p>Le classifiche si aggiornano in automatico ogni settimana: i prodotti vengono scelti {rank_crit}in base alle valutazioni dei clienti, alle vendite su Amazon e alla fascia di prezzo della classifica. Non includiamo ricambi né accessori, e al massimo due prodotti dello stesso marchio. I testi con i criteri di scelta sono scritti a mano.</p>
<h2>Affiliazione</h2><p>{e(config.DISCLOSURE)} Per te il prezzo non cambia, e la posizione in classifica non dipende dalla commissione.</p></div></article>"""
    write(os.path.join(OUT, "come-funziona", "index.html"),
          s.page("come-funziona/", f"Come selezioniamo le offerte | {config.BRAND}",
                 "Criteri di selezione delle offerte e delle classifiche, automazione e affiliazione Amazon.", how,
                 intro=how_intro, crumbs=[("Home", ""), ("Come funziona", "come-funziona/")]))
    # ---------------- 404, sitemap, robots
    write(os.path.join(OUT, "404.html"),
          s.page("404.html", f"Pagina non trovata | {config.BRAND}", "Pagina non trovata", "", index=False,
                 intro="<section class=\"post-h\"><h1>Pagina non trovata</h1><p class=\"lead\">L'offerta potrebbe essere terminata.</p>"
                       f'<a class="btn btn-tg" href="{s.abs("")}">Torna alle offerte</a></section>'))
    sm = "".join(f"<url><loc>{u}</loc><lastmod>{d}</lastmod></url>" for u, d in s.sitemap)
    write(os.path.join(OUT, "sitemap.xml"),
          f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    if indexable_site():
        rob = "".join(f"User-agent: {b}\nAllow: /\n\n" for b in AI_BOTS)
        rob += f"User-agent: *\nAllow: /\n\nSitemap: {s.abs('sitemap.xml')}\n"
    else:                                              # indirizzo provvisorio: niente indicizzazione
        rob = "User-agent: *\nAllow: /\n"
    write(os.path.join(OUT, "robots.txt"), rob)
    write(os.path.join(OUT, "llms.txt"), llms_txt(s, ranks, guides))
    dom = (getattr(config, "SITE_DOMAIN", "") or "").strip()
    if dom:                                            # dominio definitivo su GitHub Pages
        write(os.path.join(OUT, "CNAME"), re.sub(r"^https?://", "", dom).strip("/") + "\n")
    key = getattr(config, "INDEXNOW_KEY", "")
    if key:
        write(os.path.join(OUT, f"{key}.txt"), key)
    gsc = os.getenv("GOOGLE_VERIFICATION_FILE", "")      # es. google1234abcd.html
    if gsc:
        write(os.path.join(OUT, gsc), f"google-site-verification: {gsc}")
    write(os.path.join(OUT, ".nojekyll"), "")
    print(f"[sito] generate {len(s.sitemap)} pagine indicizzabili, {len(arts)} articoli in public/")
# ------------------------------------------------------------------ llms.txt e IndexNow
def llms_txt(s, ranks, guides):
    """Guida al sito per gli assistenti AI (formato llms.txt): cosa c'è e dove."""
    L = [f"# {config.BRAND}", "", f"> {config.SITE_DESCRIPTION}", "",
         f"{config.BRAND} è un sito italiano di offerte Amazon. Ogni giorno seleziona prodotti con sconto "
         f"reale (almeno {config.MIN_DISCOUNT}% nelle categorie, {config.HUB_MIN_DISCOUNT}% nel canale generale), "
         "escludendo ricambi e accessori generici. Pubblica classifiche dei prodotti migliori per categoria, "
         "aggiornate in automatico, e guide all'acquisto. I link verso Amazon sono link di affiliazione.", "",
         "## Categorie (offerte attive)"]
    for n in config.NICHES.values():
        L.append(f"- [{n['seo_title']}]({s.abs(n['slug'] + '/')}): {n['seo_intro']}")
    if ranks:
        L += ["", "## Classifiche"]
        for a in ranks:
            d = a.get("upd_dt")
            when = f" (aggiornata il {d.astimezone(ROME):%d/%m/%Y})" if d and a.get("auto_items") else ""
            L.append(f"- [{a['title']}]({s.abs('classifiche/' + a['slug'] + '/')}){when}: {a['desc']}")
    if guides:
        L += ["", "## Guide all'acquisto"]
        L += [f"- [{a['title']}]({s.abs('guide/' + a['slug'] + '/')}): {a['desc']}" for a in guides]
    L += ["", "## Informazioni",
          f"- [Come selezioniamo le offerte]({s.abs('come-funziona/')}): criteri, aggiornamenti e affiliazione",
          f"- [Canale Telegram]({tg_link(config.HUB['channel'])}): le offerte in tempo reale", ""]
    return "\n".join(L)
def indexnow(site_url=""):
    """Avvisa Bing (che alimenta anche la ricerca di ChatGPT e Copilot), Yandex e altri motori
    IndexNow delle pagine del sito. Da lanciare DOPO la pubblicazione: python -m bot.site --indexnow"""
    import requests
    key = getattr(config, "INDEXNOW_KEY", "")
    if not (key and indexable_site()):
        print("[indexnow] saltato (serve INDEXNOW_KEY e SITE_INDEXABLE = True)")
        return
    base = site_base(site_url or os.getenv("SITE_URL", ""))
    try:
        xml = open(os.path.join(OUT, "sitemap.xml"), encoding="utf-8").read()
    except FileNotFoundError:
        print("[indexnow] sitemap.xml non trovata")
        return
    urls = re.findall(r"<loc>(.+?)</loc>", xml)[:10000]
    host = re.sub(r"^https?://", "", base).split("/")[0]
    try:
        r = requests.post("https://api.indexnow.org/indexnow", timeout=30, json={
            "host": host, "key": key, "keyLocation": f"{base}/{key}.txt", "urlList": urls})
        print(f"[indexnow] {len(urls)} pagine inviate: risposta {r.status_code}")
    except Exception as ex:
        print(f"[indexnow] errore: {ex}")
if __name__ == "__main__":
    import sys
    if "--indexnow" in sys.argv:
        indexnow()
