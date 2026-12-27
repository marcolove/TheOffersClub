"""
Controlli di qualità comuni a canali Telegram e sito (solo offerte trovate in automatico:
i prodotti messi a mano nel CSV non vengono filtrati).
 - sconti non credibili: marchio sconosciuto con sconto oltre UNKNOWN_BRAND_MAX_DISCOUNT%,
   oppure qualsiasi sconto oltre MAX_DISCOUNT%;
 - prodotti tecnologici datati (processori e memorie di molte generazioni fa);
 - moda: taglia letta dal titolo Amazon (es. "..., Blu, XXS"). Le taglie estreme non vanno nel
   General né negli "Sconti top" del sito; nel canale Moda il post dice per quale taglia vale il prezzo;
 - titoli accorciati sull'ultima parola intera, con "…";
 - varietà: tipo di prodotto (cuffie, smartwatch, avviatore...) letto dal titolo. Nei tipi pieni di
   prodotti generici (BRAND_REQUIRED_TYPES) passano solo i marchi noti; in ogni canale lo stesso
   tipo non esce più di una volta ogni SAME_TYPE_HOURS ore e i prodotti quasi identici a uno già
   pubblicato negli ultimi SIMILAR_DAYS giorni vengono scartati.
Valori modificabili da config.py (facoltativi): KNOWN_BRANDS (marchi da aggiungere all'elenco),
UNKNOWN_BRAND_MAX_DISCOUNT, MAX_DISCOUNT, OLD_TECH_WORDS, EXTREME_SIZES, BRAND_REQUIRED_TYPES,
SAME_TYPE_HOURS, SIMILAR_DAYS, SIMILAR_THRESHOLD.
"""
import re
from datetime import timedelta
import config
UNKNOWN_BRAND_MAX_DISCOUNT = getattr(config, "UNKNOWN_BRAND_MAX_DISCOUNT", 60)
MAX_DISCOUNT = getattr(config, "MAX_DISCOUNT", 85)
# Marchi noti: sotto UNKNOWN_BRAND_MAX_DISCOUNT% passano tutti, sopra solo questi
# Marchi noti (separati da virgola): sotto UNKNOWN_BRAND_MAX_DISCOUNT% passano tutti, sopra solo
# questi. Il confronto si fa sul marchio indicato da Amazon (o sulle prime parole del titolo).
BRANDS = """
nike, adidas, new balance, puma, reebok, converse, vans, skechers, geox, timberland, dr martens,
dr. martens, crocs, birkenstock, asics, ugg, levi's, levis, tommy hilfiger, calvin klein,
ralph lauren, polo ralph lauren, lacoste, the north face, columbia, champion, guess, michael kors,
emporio armani, armani exchange, hugo boss, boss, fossil, casio, seiko, citizen, tissot, swatch,
pandora, swarovski, ray-ban, oakley, eastpak, samsonite, new era, superdry, napapijri,
jack & jones, vero moda, pepe jeans, diesel, gant, k-way, invicta,
apple, samsung, xiaomi, redmi, anker, soundcore, belkin, ugreen, baseus, logitech, hp, tp-link,
amazon, kindle, ring, blink, eufy, tapo, garmin, fitbit, sony, bose, jbl, philips, lg, crucial,
western digital, wd, sandisk, kingston, lenovo, asus, acer, msi, dell, huawei, honor, oneplus,
google, nintendo, playstation, xbox, microsoft, razer, hyperx, corsair, steelseries, sennheiser,
marshall, dji, gopro, canon, nikon, epson, brother, netgear, avm, fritz!, meross, govee, oppo,
realme, motorola, beats, jabra, audio-technica, teufel,
de'longhi, delonghi, lavazza, nespresso, ninja, moulinex, tefal, lagostina, roborock, dreame,
dyson, hoover, rowenta, kenwood, kitchenaid, bialetti, smeg, imetec, ariete, braun, bosch,
siemens, electrolux, cecotec, ecovacs, irobot, vileda, swiffer, dash, fairy, finish, dixan, lenor,
scottex, regina, pampers, huggies, duracell, energizer, polti, vorwerk, severin, russell hobbs,
princess, krups, melitta, illy, kimbo, borbone, brita, wmf, zwilling, pyrex, emsa, tupperware,
stanley, thermos, joseph joseph,
makita, dewalt, einhell, ryobi, milwaukee, metabo, parkside, black+decker, black & decker, worx,
karcher, kärcher, hikoki, festool, fein, wd-40, gardena, stihl, husqvarna, wera, wiha, beta,
knipex, usag, fervi, valex, vigor, tesa, loctite, noco, osram, michelin,
oral-b, sonicare, waterpik, ghd, remington, babyliss, l'oréal, l'oreal, loreal, maybelline,
estée lauder, estee lauder, clinique, la roche-posay, la roche posay, vichy, cerave, nivea,
garnier, kerastase, kérastase, olaplex, davines, wella, pantene, dove, neutrogena, bioderma,
avène, avene, eucerin, collistar, nyx, kiko, essence, revlon, lancôme, lancome, dior, chanel,
versace, paco rabanne, yves saint laurent, gillette, myprotein, prozis, esn, optimum nutrition,
omron, beurer, withings, theragun,
chicco, philips avent, avent, medela, mam, tommee tippee, nuk, cybex, joie, peg perego, inglesina,
britax, lego, playmobil, mattel, hasbro, fisher-price, vtech, clementoni, ravensburger, brevi,
foppapedretti, bebe confort, maxi-cosi, nuna, babybjörn, ergobaby, nanit, owlet,
amazfit, polar, suunto, coros, edifier, skullcandy, shokz, jlab, nothing, ctek, xtar, nitecore
"""
KNOWN = {b.strip().lower() for b in BRANDS.replace("\n", " ").split(",") if b.strip()}
KNOWN |= {b.strip().lower() for b in getattr(config, "KNOWN_BRANDS", []) if b and b.strip()}
_BRAND_RX = re.compile(r"(?<![\w])(" + "|".join(re.escape(b) for b in sorted(KNOWN, key=len, reverse=True))
                       + r")(?![\w])", re.IGNORECASE)
_DEFAULT_OLD = [r"core\s*m[357]\b", r"m3-6y30", r"\bceleron\b", r"\bpentium\b", r"intel\s*atom",
                r"\batom\s*(?:x\d|z\d)", r"\bddr3\b", r"\bi[3579]-[2-7]\d{3}[a-z]{0,2}\b",
                r"windows\s*(?:7|8|8\.1)\b"]
OLD_TECH_RX = re.compile("|".join(getattr(config, "OLD_TECH_WORDS", _DEFAULT_OLD)), re.IGNORECASE)
EXTREME_SIZES = set(s.upper() for s in getattr(config, "EXTREME_SIZES", [
    "XXXS", "3XS", "XXS", "XXXL", "3XL", "4XL", "5XL", "6XL", "XXXXL"]))
_SIZE_RX = re.compile(r"^(?:taglia\s*:?\s*)?(XXXXL|XXXS|XXXL|XXS|XXL|XS|XL|S|M|L|[2-6]XL|[2-4]XS)$", re.I)
_SHOE_RX = re.compile(r"^(?:EU\s*)?(\d{2}(?:[.,]5)?|\d{2}\s*[1-2]/3)(?:\s*EU)?$", re.I)
def _brand_text(o):
    """Marchio dell'offerta: campo "brand" dell'API, altrimenti le prime parole del titolo."""
    b = (o.get("brand") or "").strip()
    if b:
        return b
    return " ".join((o.get("title") or "").split()[:2])
def brand_known(o):
    return bool(_BRAND_RX.search(_brand_text(o)))
def why_rejected(o):
    """Motivo per cui un'offerta automatica non va pubblicata ("" = va bene)."""
    if o.get("origin") == "csv":
        return ""
    d = o.get("discount") or 0
    if d > MAX_DISCOUNT:
        return f"sconto del {d}% non credibile"
    if d > UNKNOWN_BRAND_MAX_DISCOUNT and not brand_known(o):
        return f"marchio poco noto ({_brand_text(o)[:30]}) con sconto del {d}%"
    if OLD_TECH_RX.search(o.get("title") or ""):
        return "prodotto tecnologico datato"
    t = type_of(o)
    if t in BRAND_REQUIRED_TYPES and not brand_known(o):
        return f"{t} di marca poco nota ({_brand_text(o)[:30]})"
    return ""
def size_of(o):
    """Taglia scritta in fondo al titolo Amazon (es. "..., Bianco (Bianco), 3XL"), "" se non c'è."""
    if o.get("niche") != "moda":
        return ""
    last = (o.get("title") or "").rsplit(",", 1)[-1].strip()
    m = _SIZE_RX.match(last)
    if m:
        return m.group(1).upper()
    m = _SHOE_RX.match(last)
    return f"EU {m.group(1)}" if m else ""
def extreme_size(o):
    s = size_of(o)
    if not s:
        return False
    if s.startswith("EU "):
        try:
            n = float(s[3:].replace(",", ".").split()[0])
        except ValueError:
            return False
        return n < 36 or n > 46
    return s in EXTREME_SIZES
def size_note(o):
    s = size_of(o)
    return f"Prezzo per la taglia {s}: altre taglie e colori possono costare di più" if s else ""
def clip(t, n):
    """Accorcia sull'ultima parola intera e aggiunge "…" (mai parole tagliate a metà)."""
    t = re.sub(r"\s+", " ", t or "").strip()
    if len(t) <= n:
        return t
    cut = t[:n - 1]
    if " " in cut:
        cut = cut[:cut.rfind(" ")]
    return cut.rstrip(" ,;:-–|/(") + "…"
# ------------------------------------------------------------------ varietà dei post
# Tipi di prodotto: (nome, parole che lo riconoscono nel titolo o nella parola chiave).
# Vince il primo che corrisponde, quindi i più specifici vanno prima.
PRODUCT_TYPES = [
    ("robot aspirapolvere", ["robot aspirapolvere", "robot lavapavimenti", "robot vacuum"]),
    ("robot tagliaerba", ["robot tagliaerba", "robot rasaerba"]),
    ("avviatore", ["avviatore", "jump starter", "booster batteria", "avviamento di emergenza"]),
    ("compressore", ["compressore", "gonfiatore"]),
    ("smartwatch", ["smartwatch", "smart watch", "smartband", "fitness tracker", "orologio fitness",
                    "orologio intelligente", "activity tracker"]),
    ("cuffie", ["cuffie", "auricolari", "earbuds", "headphones", "headset", "cuffiette"]),
    ("cassa bluetooth", ["cassa bluetooth", "speaker bluetooth", "altoparlante bluetooth", "soundbar"]),
    ("powerbank", ["power bank", "powerbank", "batteria esterna", "batteria portatile"]),
    ("caricatore", ["caricatore", "alimentatore usb", "stazione di ricarica"]),
    ("videocamera", ["telecamera", "videocamera sorveglianza", "videocamera wifi", "ip camera",
                     "baby monitor"]),
    ("lampadina smart", ["lampadina smart", "lampadina wifi", "striscia led", "luci led"]),
    ("torcia", ["torcia", "lampada frontale", "lampada da lavoro"]),
    ("mouse", ["mouse"]), ("tastiera", ["tastiera"]), ("monitor", ["monitor"]),
    ("ssd", ["ssd", "hard disk", "chiavetta usb", "microsd"]),
    ("notebook", ["notebook", "laptop", "portatile pc", "chromebook"]),
    ("tablet", ["tablet"]), ("smartphone", ["smartphone", "cellulare"]),
    ("friggitrice", ["friggitrice"]), ("macchina caffè", ["macchina caffè", "macchina da caffè", "macchina per caffè"]),
    ("aspirapolvere", ["aspirapolvere", "scopa elettrica", "aspirabriciole"]),
    ("trapano", ["trapano", "avvitatore", "tassellatore"]),
    ("smerigliatrice", ["smerigliatrice"]), ("idropulitrice", ["idropulitrice"]),
    ("spazzolino", ["spazzolino", "idropulsore"]), ("rasoio", ["rasoio", "regolabarba", "tagliacapelli"]),
    ("piastra capelli", ["piastra", "arricciacapelli", "spazzola lisciante"]),
    ("asciugacapelli", ["asciugacapelli", "phon"]),
    ("profumo", ["eau de parfum", "eau de toilette", "profumo"]),
    ("sneakers", ["sneakers", "scarpe da ginnastica", "scarpe running"]),
    ("orologio", ["orologio"]), ("zaino", ["zaino"]), ("valigia", ["valigia", "trolley"]),
    ("piumino", ["piumino", "giacca", "parka", "cappotto"]),
]
_TYPE_RX = [(name, re.compile(r"(?<![\w])(" + "|".join(re.escape(w) for w in words) + r")", re.I))
            for name, words in PRODUCT_TYPES]
BRAND_REQUIRED_TYPES = set(getattr(config, "BRAND_REQUIRED_TYPES", ["cuffie", "smartwatch", "powerbank"]))
SAME_TYPE_HOURS = getattr(config, "SAME_TYPE_HOURS", 12)
SIMILAR_DAYS = getattr(config, "SIMILAR_DAYS", 7)
SIMILAR_THRESHOLD = getattr(config, "SIMILAR_THRESHOLD", 0.5)
_STOP = {"di", "da", "con", "per", "e", "il", "la", "le", "lo", "gli", "i", "in", "a", "the", "and", "with",
         "for", "uomo", "donna", "nero", "bianco", "blu", "grigio", "rosso", "colore", "pezzi", "pz", "set"}
def type_of_text(text):
    """Tipo di prodotto di un titolo o di una parola chiave ("" se non riconosciuto)."""
    head = (text or "")[:90]                         # il tipo è all'inizio del titolo, non negli accessori
    for name, rx in _TYPE_RX:
        if rx.search(head):
            return name
    return ""
def type_of(o):
    return type_of_text(o.get("title") or "")
def _tokens(title):
    words = re.findall(r"[a-zà-ÿ0-9]+", (title or "").lower())
    return {w for w in words if len(w) > 2 and w not in _STOP and not w.isdigit()}
def similarity(a, b):
    """Somiglianza tra due titoli (0-1): parole in comune / parole del titolo più corto."""
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / min(len(ta), len(tb))
class Variety:
    """Ricorda gli ultimi post di ogni canale (state["recent_posts"]) per evitare ripetizioni."""
    def __init__(self, state, now):
        self.now = now
        limit = (now - timedelta(days=max(SIMILAR_DAYS, 1))).isoformat()
        self.posts = [p for p in state.get("recent_posts", []) if p.get("at", "") > limit][-1500:]
        state["recent_posts"] = self.posts
    def why_not(self, chat, o):
        """Motivo per cui il post ripeterebbe qualcosa di recente nel canale ("" = va bene)."""
        if o.get("origin") == "csv":
            return ""
        t = type_of(o)
        type_limit = (self.now - timedelta(hours=SAME_TYPE_HOURS)).isoformat()
        for p in self.posts:
            if p["chat"] != chat:
                continue
            if t and p.get("type") == t and p["at"] > type_limit:
                return f"tipo '{t}' già pubblicato nelle ultime {SAME_TYPE_HOURS} ore"
            if similarity(o.get("title"), p.get("title")) >= SIMILAR_THRESHOLD:
                return "quasi identico a un post recente"
        return ""
    def blocked_types(self, chat):
        type_limit = (self.now - timedelta(hours=SAME_TYPE_HOURS)).isoformat()
        return {p["type"] for p in self.posts if p["chat"] == chat and p.get("type") and p["at"] > type_limit}
    def add(self, chat, o):
        self.posts.append({"chat": chat, "type": type_of(o), "title": (o.get("title") or "")[:150],
                           "at": self.now.isoformat()})
