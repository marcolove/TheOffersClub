"""
CONFIGURAZIONE PRINCIPALE
Modifica solo questo file per cambiare nomi, canali, nicchie, orari e parole chiave.
I dati sensibili (token, chiavi) NON vanno qui: vanno nei Secrets di GitHub.
"""
BRAND = "TheOffersClub"                      # nome del brand (usato su sito e post)
SITE_TITLE = "TheOffersClub – Le migliori offerte del giorno"
SITE_TAGLINE = "Solo sconti veri, scelti ogni giorno."
SITE_DESCRIPTION = ("Offerte Amazon selezionate ogni giorno su tecnologia, casa e cucina, utensili, "
                    "cura della persona, moda e bambini, con classifiche e guide all'acquisto.")
# False finché il sito è sull'indirizzo gratuito di GitHub: Google non lo indicizza.
# Mettere True SOLO dopo aver collegato il dominio definitivo (es. theoffersclub.it).
SITE_INDEXABLE = True
# Dominio definitivo (es. "theoffersclub.it"): crea il file CNAME e usa questo indirizzo in
# canonical, sitemap e llms.txt. Vuoto = indirizzo di GitHub Pages.
SITE_DOMAIN = "theoffersclub.it"
GOOGLE_VERIFICATION = ""                     # codice meta di Google Search Console (facoltativo)
BING_VERIFICATION = ""                       # codice meta di Bing Webmaster Tools (facoltativo)
INDEXNOW_KEY = "c351ac0e2029bc1c6890a6a4635059d8"                            # chiave IndexNow (32 caratteri), per avvisare Bing delle pagine nuove
SITE_MAX_AGE_DAYS = 3                        # il sito mostra solo le offerte degli ultimi N giorni
TELEGRAM_FOLDER_LINK = ""                    # es. "https://t.me/addlist/XXXX" (cartella con tutti i canali)
WHATSAPP_CHANNEL_LINK = ""                   # es. "https://whatsapp.com/channel/XXXX" (facoltativo)
# ------------------------------------------------------------------ Messaggio fissato del General
# {hub} e {min} vengono sostituiti da HUB_MIN_DISCOUNT e MIN_DISCOUNT (si aggiornano da soli)
HUB_DESCRIPTION = ("Qui trovi solo le offerte più forti di ogni categoria, con sconti dal {hub}% in su.\n"
                   "Nei canali tematici trovi tutte le offerte del tema, con sconti dal {min}% in su: "
                   "iscriviti a quelli che ti interessano.")
SHOW_SITE_IN_PINNED = True                   # link al sito nei messaggi fissati (Hub e canali)
# ------------------------------------------------------------------ Orari (ora italiana)
# Il bot pubblica solo tra MIN_HOUR e MAX_HOUR compresi (es. 8 e 22 = dalle 8:00 alle 22:59).
MIN_HOUR = 8
MAX_HOUR = 22
# ------------------------------------------------------------------ Fasce orarie di punta
# Nelle ore di punta il bot pubblica di più, nelle altre meno (ora italiana).
PEAK_HOURS = [12, 13, 19, 20, 21]            # pranzo e sera
PEAK_MAX_POSTS = 1                           # post massimi per canale a giro nelle ore di punta
OFFPEAK_POST_CHANCE = 0.4                    # fuori punta: probabilità di pubblicare a ogni giro
# ------------------------------------------------------------------ Parole chiave prioritarie
# Le parole in "top_keywords" di ogni nicchia vengono cercate TOP_KEYWORD_WEIGHT volte più spesso.
# Sono scelte per tipo di prodotto diverso (un solo "top" per tipo) e quasi sempre con il marchio:
# così le ricerche frequenti non riportano sempre gli stessi prodotti generici.
TOP_KEYWORD_WEIGHT = 3
# ------------------------------------------------------------------ Quantità e filtri
# Con un giro ogni 30 minuti (cron-job.org) e 0-1 post per canale a giro:
# circa 10-15 post al giorno per canale tematico; il General ha una ricerca sua (sconto >= HUB_MIN_DISCOUNT).
MIN_POSTS_PER_NICHE_PER_RUN = 0              # post per canale a ogni giro: da...
MAX_POSTS_PER_NICHE_PER_RUN = 1              # ...a (numero casuale)
REPOST_AFTER_DAYS = 10                       # non ripubblicare lo stesso prodotto prima di N giorni
MIN_DISCOUNT = 30                            # sconto minimo % nei canali tematici
MIN_SAVING_VALUE = 5                         # risparmio minimo in euro (-1 = disattivato); per nicchia: "min_saving"
HUB_MIN_DISCOUNT = 50                        # sconto minimo % delle offerte del General (ricerca indipendente)
HUB_POSTS_PER_RUN = 1                        # post massimi del General a giro (fuori punta)
HUB_PEAK_POSTS = 1                           # post massimi del General a giro nelle ore di punta
HUB_SEARCHES_PER_ROUND = 6                   # ricerche massime a giro per il General
# ------------------------------------------------------------------ Qualità e varietà (bot/quality.py)
UNKNOWN_BRAND_MAX_DISCOUNT = 60              # oltre questo sconto passano solo i marchi noti
MAX_DISCOUNT = 85                            # oltre questo sconto: scartato sempre (non credibile)
BRAND_REQUIRED_TYPES = ["cuffie", "smartwatch", "powerbank"]   # tipi dove passano solo i marchi noti
SAME_TYPE_HOURS = 12                         # lo stesso tipo di prodotto non riesce nello stesso canale per N ore
SIMILAR_DAYS = 7                             # niente prodotti quasi identici a un post degli ultimi N giorni
SIMILAR_THRESHOLD = 0.5                      # quanto devono somigliare i titoli (0-1) per essere "quasi identici"
# Marchi noti in aggiunta all'elenco di bot/quality.py
KNOWN_BRANDS = ["cosori", "instant pot", "salomon", "hoka", "on running", "merrell", "caleffi",
                "bormioli rocco", "villeroy & boch", "meta", "philips hue", "tado", "netatmo",
                "bticino", "aqara", "sonos", "amazon basics", "intenso", "verbatim", "seagate",
                "elgato", "trust", "silvercrest", "dremel", "tineco", "ledlenser", "petzl", "ecoflow", "colmar", "rothenberger", "ingco",
                "foreo", "the ordinary", "rilastil", "somatoline", "uriage",
                "cosrx", "erborian", "clarins", "shiseido", "lancaster", "mustela",
                "suavinex", "pigeon", "baby jogger", "graco", "kinderkraft"]
# Peso delle nicchie nella ricerca del General (più alto = cercata più spesso).
# 25+25+25+11+11+3 = 100: moda, tech e casa alla pari; persona e utensili dopo; bimbi pochissimo.
HUB_NICHE_WEIGHTS = {"moda": 25, "tech": 25, "casa": 25, "persona": 11, "utensili": 11, "bimbi": 3}
# Parole chiave EXTRA del General, in aggiunta a quelle della nicchia: prodotti e marchi di fascia
# medio-alta, dove i -50% e oltre sono più frequenti e credibili (niente categorie generiche).
HUB_KEYWORDS = {
    "moda": [
        "orologio fossil", "orologio michael kors", "orologio emporio armani", "orologio tissot",
        "orologio seiko", "orologio citizen", "orologio casio edifice", "orologio guess",
        "bracciale pandora", "orecchini pandora", "collana swarovski", "gioielli swarovski",
        "borsa guess", "borsa michael kors", "borsa calvin klein", "zaino the north face",
        "zaino porta pc samsonite", "portafoglio tommy hilfiger", "cintura calvin klein",
        "occhiali da sole ray-ban", "occhiali da sole oakley", "valigia samsonite",
        "borsone da viaggio eastpak", "giacca the north face", "piumino colmar", "parka napapijri",
        "giacca k-way", "felpa nike", "felpa adidas", "felpa tommy hilfiger", "maglione ralph lauren",
        "camicia ralph lauren", "polo lacoste", "jeans levi's", "tuta adidas", "pile columbia",
        "sneakers nike", "sneakers adidas", "sneakers new balance", "sneakers puma",
        "scarpe trekking salomon", "scarpe running asics", "stivali timberland", "pantofole ugg",
    ],
    "tech": [
        "cuffie sony", "cuffie bose", "auricolari jbl", "auricolari samsung galaxy buds",
        "cassa bluetooth jbl", "soundbar con subwoofer samsung", "giradischi audio-technica",
        "smart tv 4k samsung", "smart tv lg", "tv oled", "proiettore 4k", "telecamera tapo",
        "telecamera blink", "videocitofono ring", "caricatore anker", "caricatore ugreen",
        "power bank anker", "caricatore wireless belkin", "hub usb c anker", "notebook asus",
        "notebook lenovo", "chromebook", "monitor 4k", "monitor curvo samsung", "ssd samsung",
        "ssd crucial", "hard disk portatile seagate", "chiavetta usb sandisk", "scheda microsd samsung",
        "mouse logitech", "tastiera logitech", "stampante hp", "stampante laser brother",
        "router tp-link", "kindle", "echo show", "fire tv stick 4k", "tablet samsung galaxy tab",
        "ipad", "apple watch", "smartwatch garmin", "smartphone samsung galaxy", "smartphone xiaomi",
        "drone dji", "action cam gopro", "controller ps5", "giochi ps5", "giochi nintendo switch",
    ],
    "casa": [
        "robot aspirapolvere lavapavimenti roborock", "robot aspirapolvere dreame",
        "aspirapolvere dyson", "aspirapolvere hoover", "lavapavimenti senza fili tineco",
        "scopa elettrica rowenta", "aspirabriciole black+decker", "pulitore a vapore polti",
        "pentola lagostina", "padella tefal", "set pentole wmf", "pentola a pressione lagostina",
        "set coltelli zwilling", "macchina caffè de'longhi", "macchina caffè lavazza",
        "macchina caffè nespresso", "friggitrice ad aria ninja", "friggitrice ad aria philips",
        "robot da cucina moulinex", "planetaria kenwood", "forno microonde samsung",
        "frullatore ad alta potenza", "macchina del pane", "gelatiera de'longhi",
        "spremiagrumi braun", "bicchieri bormioli rocco", "servizio piatti villeroy & boch",
        "coperta elettrica imetec", "termoventilatore de'longhi", "radiatore a olio de'longhi",
        "deumidificatore de'longhi", "purificatore aria xiaomi", "trapunta caleffi",
        "asciugamani caleffi", "detersivo dash", "fairy platinum", "finish quantum", "dixan",
        "lenor", "scottex", "regina carta", "swiffer", "vileda",
    ],
    "persona": [
        "regolabarba braun", "rasoio philips", "rasoio braun serie 9", "epilatore braun",
        "luce pulsata philips lumea", "spazzolino oral-b", "spazzolino philips sonicare",
        "idropulsore waterpik", "asciugacapelli dyson", "piastra ghd", "piastra babyliss",
        "arricciacapelli babyliss", "spazzola asciugacapelli rowenta", "mascara maybelline",
        "rossetto l'oréal", "fondotinta estée lauder", "crema viso clinique",
        "crema la roche posay", "siero viso vichy", "detergente viso cerave",
        "profumo uomo eau de toilette", "profumo donna eau de parfum", "cofanetto regalo donna",
        "cofanetto regalo uomo", "gel doccia nivea", "crema mani neutrogena",
        "integratore multivitaminico", "proteine whey myprotein", "bilancia smart withings",
        "massaggiatore beurer", "misuratore di pressione omron", "termometro braun",
    ],
    "utensili": [
        "trapano bosch", "avvitatore makita", "avvitatore dewalt", "kit utensili a batteria einhell",
        "smerigliatrice bosch", "set inserti avvitatore wera", "set punte trapano bosch",
        "cassetta attrezzi completa", "set chiavi combinate beta", "set cacciaviti wera",
        "pinze knipex", "metro stanley", "livella laser bosch", "rilevatore bosch",
        "wd-40", "colla loctite", "torcia led ledlenser", "lampada frontale petzl",
        "stazione di alimentazione portatile ecoflow", "pannello solare portatile",
        "idropulitrice kärcher", "aspiratore kärcher", "tubo da giardino gardena",
        "irrigatore gardena", "tagliasiepi bosch", "decespugliatore a batteria",
        "dremel multiutensile", "scala in alluminio",
    ],
    "bimbi": [
        "seggiolone evolutivo", "passeggino chicco", "seggiolino auto chicco", "seggiolino auto cybex",
        "baby monitor philips avent", "tiralatte medela", "biberon philips avent",
        "lego technic", "lego city", "playmobil", "gioco da tavolo famiglia",
        "zaino scuola invicta", "tablet per bambini", "orologio gps bambini",
    ],
}
MIN_RATING = 4.0                             # valutazione minima Amazon (offerte automatiche)
LAMPO_MIN_DISCOUNT = 60                      # non usato (canale Lampo chiuso)
PRICE_MAX_AGE_HOURS = 24                     # il sito non mostra prezzi più vecchi di N ore (regola Amazon)
EXPIRE_AUTO_HOURS = 0                        # 0 = i post del CSV non scadono mai da soli
TRACK_DAYS = 3                               # giorni in cui il bot ricontrolla i post via API
AMAZON_MAX_SEARCHES_PER_ROUND = 30            # tetto di ricerche per giro (solo canali che devono pubblicare)
AMAZON_TRIES_PER_NICHE = 3                   # se una ricerca non dà offerte utili, riprova con un'altra parola
AMAZON_MAX_PAGE = 5                          # pagina dei risultati scelta a caso tra 1 e N (prodotti sempre diversi)
AMAZON_KEYWORD_MEMORY = 60                   # non ripete le ultime N parole chiave cercate
PRIME_BUTTON = True                          # bottone "Prova Prime gratis" (solo con POST_STYLE = "bottoni")
SITE_OFFERS_PER_PAGE = 60                    # offerte per pagina del sito
# ------------------------------------------------------------------ Classifiche automatiche (con API)
# Ogni classifica in content/classifiche/ con "auto: si" viene compilata dal bot con i prodotti
# migliori trovati su Amazon (valutazioni, numero di recensioni, posizione in classifica vendite,
# prezzo nella fascia indicata). Funziona solo quando sono attive le credenziali Creators API.
RANK_REFRESH_DAYS = 7                        # ogni classifica si rifà ogni N giorni
RANKS_PER_RUN = 2                            # classifiche ricalcolate a ogni giro (30 classifiche = circa 8 ore)
RANK_SIZE = 10                               # prodotti per classifica
RANK_MIN_ITEMS = 5                           # sotto questo numero si tiene la classifica precedente (riprova domani)
RANK_PAGES = 3                               # pagine di risultati Amazon per ricerca (10 prodotti l'una)
# Aggiornamento prezzi del sito (offerte e classifiche): al massimo una volta ogni N ore,
# così i prezzi mostrati non superano mai PRICE_MAX_AGE_HOURS.
PRICE_REFRESH_HOURS = 6
PRICE_REFRESH_MAX_ASINS = 300                # 10 ASIN per richiesta: 300 = 30 richieste per aggiornamento
# Filtro "prodotti veri" (solo offerte automatiche da API Amazon / eBay, non il CSV):
# per ogni nicchia "min_price" = prezzo minimo in euro, "exclude_words" = parole che, se
# compaiono nel titolo, fanno scartare il prodotto (ricambi, accessori). L'elenco generale
# (ricambio, compatibile con, adatto per, cover per, pellicola, usato...) è già nel bot.
# Parole chiave: per ogni tipo di prodotto al massimo 2-3 ricerche, quasi sempre con il marchio
# (es. "cuffie sony", non "cuffie bluetooth"): le ricerche generiche riportano soprattutto prodotti
# senza marca, tutti uguali. Ogni nicchia ha 12 top_keywords, ognuna di un tipo diverso.
# "post_note" (facoltativo) = riga aggiunta ai post del canale quando il prodotto non ha già una nota.
HUB = {
    "channel": "@theoffersclub_hub",         # canale General (offerte dal 50% in su)
    "name": "TheOffersClub – Le migliori offerte",
    "short": "TheOffersClub",                # nome breve per i bottoni del sito
    "color": "#c04dff",                      # colori del brand sul sito (viola e azzurro neon)
    "color2": "#2fa8ff",
    "logo": "hub",                           # immagine site_assets/img/hub-*.webp
}
LAMPO = {
    "enabled": False,                        # canale chiuso: gli sconti top escono nel General con 🔥
    "channel": "@theoffersclub_lampo",
}
# Le nicchie: una = un canale Telegram + una pagina del sito
# "color" e "logo" = colore e immagine del canale sul sito (site_assets/img/<logo>-*.webp)
NICHES = {
    "tech": {
        "name": "Tech & Gaming",
        "pinned_desc": "PC, monitor, SSD, cuffie, smartphone, smart home, console e accessori gaming: solo offerte con sconto reale, selezionate ogni giorno.",
        "color": "#2fa8ff",
        "logo": "tech",
        "emoji": "💻",
        "channel": "@TheOffersClub_Tech",
        "slug": "offerte-tecnologia",
        "seo_title": "Offerte tecnologia e gaming di oggi",
        "seo_intro": "Le migliori offerte del giorno su PC, monitor, SSD, cuffie, smartphone, smart home e console, aggiornate più volte al giorno.",
        "amazon_search_index": "All",
        "min_price": 15,
        "min_saving": 5,                          # risparmio minimo in euro
        "top_keywords": ["ssd esterno samsung", "auricolari soundcore", "tablet samsung galaxy tab", "echo dot",
                         "fire tv stick", "kindle", "mouse logitech", "smart tv 55 pollici",
                         "monitor 27 pollici", "powerbank anker", "smartphone samsung galaxy",
                         "console nintendo switch"],
        "exclude_words": ["cavo usb", "cavo hdmi", "cavo di ricarica", "cavi usb", "custodia",
                          "supporto per", "adattatore", "protezione schermo", "cinturino",
                          "cinturini", "copertura per", "sticker", "gommini", "ricambio cuscinetti"],
        "keywords": [
            # PC e componenti (18)
            "notebook lenovo", "notebook asus", "notebook hp", "macbook air", "laptop gaming",
            "mini pc", "monitor 27 pollici", "monitor gaming 144hz", "monitor samsung", "monitor lg",
            "ssd nvme samsung", "ssd nvme crucial", "ssd esterno samsung", "hard disk esterno western digital",
            "memoria ram ddr5", "scheda video", "chiavetta usb sandisk", "scheda microsd sandisk",
            # Periferiche (10)
            "mouse logitech", "mouse gaming razer", "tastiera logitech", "tastiera meccanica",
            "webcam logitech", "microfono usb", "docking station usb c", "stampante multifunzione hp",
            "stampante laser brother", "tavoletta grafica",
            # Audio (9)
            "cuffie sony", "cuffie bose", "auricolari soundcore", "auricolari samsung galaxy buds",
            "airpods", "radio dab", "soundbar samsung", "cassa bluetooth jbl",
            "cassa bluetooth marshall",
            # Smartphone, tablet e ricarica (10)
            "smartphone samsung galaxy", "smartphone xiaomi", "iphone", "google pixel",
            "tablet samsung galaxy tab", "ipad", "kindle", "powerbank anker", "caricatore anker",
            "caricatore wireless belkin",
            # Smart home e rete (11)
            "router wifi 6", "sistema mesh wifi", "ripetitore wifi tp-link", "telecamera wifi tapo",
            "videocitofono ring", "lampadina smart philips hue", "presa smart", "termostato smart",
            "echo dot", "echo show", "fire tv stick",
            # Wearable e foto (7)
            "smartwatch garmin", "smartwatch samsung galaxy watch", "apple watch", "smartband xiaomi",
            "action cam gopro", "fotocamera mirrorless", "drone dji",
            # Gaming (7)
            "console nintendo switch", "ps5", "controller ps5", "xbox series", "giochi ps5",
            "sedia gaming", "visore vr meta quest",
            # TV (5)
            "smart tv 55 pollici", "smart tv 65 pollici", "tv oled", "proiettore", "chromecast",
        ],
        "ebay_queries": ["ssd nvme", "monitor 27", "cuffie sony", "smartwatch garmin",
                         "notebook", "router wifi"],
    },
    "casa": {
        "name": "Casa & Cucina",
        "pinned_desc": "Piccoli elettrodomestici, pulizia, clima, pentole e le scorte per la casa (detersivi, capsule caffè, carta) in sconto, selezionati ogni giorno.",
        "color": "#5cff3a",
        "logo": "casa",
        "emoji": "🏠",
        "channel": "@theoffersclub_casa",
        "slug": "offerte-casa-cucina",
        "seo_title": "Offerte casa e cucina di oggi",
        "seo_intro": "Friggitrici ad aria, robot aspirapolvere, macchine da caffè, pulizia e scorte per la casa in sconto, selezionati ogni giorno.",
        "amazon_search_index": "All",
        "min_price": 10,
        "min_saving": 3,                          # risparmio minimo in euro
        "top_keywords": ["capsule lavastoviglie finish", "detersivo lavatrice dash", "carta igienica",
                         "capsule caffè", "caffè in grani", "friggitrice ad aria ninja",
                         "robot aspirapolvere roborock", "macchina caffè de'longhi",
                         "aspirapolvere senza fili dyson", "pile duracell", "padella tefal",
                         "borraccia termica"],
        "exclude_words": ["sacchetti per", "spazzole", "panni", "mop di ricambio", "testine",
                          "kit accessori", "accessori per", "ricambi per", "spazzola laterale",
                          "guarnizione per"],
        "keywords": [
            # Piccoli elettrodomestici cucina (18)
            "friggitrice ad aria ninja", "friggitrice ad aria philips", "friggitrice ad aria cosori",
            "macchina caffè de'longhi", "macchina caffè automatica", "macchina caffè nespresso",
            "macchina caffè lavazza a modo mio", "montalatte", "bollitore elettrico", "tostapane",
            "frullatore a immersione braun", "robot da cucina", "planetaria kenwood",
            "estrattore di succo", "macchina sottovuoto", "forno microonde", "multicooker",
            "macinacaffè",
            # Pentole e accessori (8)
            "padella tefal", "set pentole lagostina", "pentola a pressione", "set coltelli cucina",
            "contenitori ermetici", "bilancia da cucina", "borraccia termica", "moka bialetti",
            # Pulizia (7)
            "robot aspirapolvere roborock", "robot aspirapolvere dreame", "aspirapolvere senza fili dyson",
            "scopa elettrica rowenta", "lavapavimenti", "pulitore a vapore polti", "lavavetri kärcher",
            # Clima e aria (7)
            "deumidificatore", "purificatore d'aria", "stufetta elettrica", "termoventilatore",
            "radiatore a olio", "umidificatore", "coperta elettrica",
            # Bucato e stiro (4)
            "ferro da stiro con caldaia", "ferro da stiro a vapore", "stiratore verticale",
            "stendibiancheria",
            # Arredo e comfort (6)
            "materasso memory", "cuscino memory", "set lenzuola", "piumone", "plaid", "lampada da terra",
            # Consumabili, si vendono molto (16)
            "capsule lavastoviglie finish", "detersivo lavatrice dash", "capsule lavatrice",
            "ammorbidente lenor", "smacchiatore", "detersivo piatti fairy", "sgrassatore",
            "carta igienica", "rotoli carta cucina scottex", "sacchetti spazzatura", "capsule caffè",
            "cialde caffè borbone", "caffè in grani", "capsule nespresso compatibili",
            "filtri caraffa brita", "pile duracell",
        ],
        "ebay_queries": ["friggitrice ad aria", "robot aspirapolvere", "macchina caffè",
                         "aspirapolvere senza fili", "set pentole"],
    },
    "utensili": {
        "name": "Utensili & Fai da te",
        "pinned_desc": "Trapani, avvitatori, saldatrici, attrezzi manuali, giardino e auto dei migliori marchi: solo kit completi e prodotti veri, niente ricambi.",
        "color": "#ff8a00",
        "logo": "utensili",
        "emoji": "🔧",
        "channel": "@theoffersclub_Utensili",
        "slug": "offerte-utensili-fai-da-te",
        "seo_title": "Offerte utensili e fai da te di oggi",
        "seo_intro": "Avvitatori, trapani, saldatrici, smerigliatrici, set di attrezzi, giardino e auto di Bosch, Makita, Einhell, DeWalt e altri marchi, in sconto oggi.",
        "amazon_search_index": "All",
        "min_price": 15,
        "min_saving": 5,                          # risparmio minimo in euro
        "top_keywords": ["trapano avvitatore bosch", "saldatrice inverter", "einhell power x-change kit",
                         "set chiavi a bussola", "valigetta attrezzi", "idropulitrice kärcher",
                         "livella laser bosch", "tagliaerba a batteria", "smerigliatrice angolare",
                         "wd-40", "torcia led ricaricabile", "multimetro digitale"],
        "exclude_words": ["set di dischi", "set dischi", "dischi da taglio", "dischi abrasivi",
                          "set di punte", "set punte", "inserti", "lame di ricambio",
                          "spazzole carbone", "batteria di ricambio", "batteria per avvitatore",
                          "batteria per trapano", "batterie per", "lama per", "lame per",
                          "disco per", "dischi per", "filo per decespugliatore", "testina per"],
        "keywords": [
            # Elettroutensili (18)
            "trapano avvitatore bosch", "avvitatore makita", "trapano avvitatore dewalt",
            "einhell power x-change kit", "trapano a percussione", "tassellatore bosch",
            "avvitatore a impulsi", "smerigliatrice angolare", "levigatrice orbitale",
            "multiutensile oscillante", "sega circolare", "seghetto alternativo", "troncatrice",
            "pistola termica", "pistola colla a caldo", "ryobi one+ kit", "milwaukee avvitatore",
            "parkside kit",
            # Saldatura (4)
            "saldatrice inverter", "saldatrice a filo continuo", "saldatore a stagno",
            "maschera per saldatura automatica",
            # Compressori, idropulitrici, aspiratori (4)
            "compressore", "idropulitrice kärcher", "idropulitrice bosch", "aspiratore solidi liquidi",
            # Misura e laser (4)
            "livella laser bosch", "metro laser", "multimetro digitale", "rilevatore bosch",
            # Attrezzi manuali (9)
            "set cacciaviti wera", "set chiavi a bussola", "chiave dinamometrica",
            "cassetta attrezzi completa", "valigetta attrezzi", "pinze knipex", "metro a nastro stanley",
            "morsa da banco", "carrello porta attrezzi",
            # Fai da te e casa (6)
            "wd-40", "nastro americano", "silicone sigillante", "colla loctite", "scala in alluminio",
            "prolunga avvolgicavo",
            # Luce ed energia (5)
            "torcia led ricaricabile", "lampada da lavoro led", "lampada frontale",
            "stazione di alimentazione portatile", "generatore inverter",
            # Giardino (10)
            "tagliaerba a batteria", "robot tagliaerba", "decespugliatore", "tagliasiepi",
            "motosega a batteria", "soffiatore foglie", "potatore telescopico", "forbici da potatura",
            "tubo da giardino", "irrigatore",
            # Auto e officina (6)
            "avviatore emergenza auto", "compressore auto portatile", "caricabatterie auto ctek",
            "lucidatrice auto", "aspirapolvere auto", "cric idraulico",
        ],
        "ebay_queries": ["avvitatore batteria", "saldatrice inverter", "set attrezzi",
                         "smerigliatrice", "idropulitrice", "tagliaerba batteria"],
    },
    "persona": {
        "name": "Cura Persona & Salute",
        "pinned_desc": "Trucco, skincare, shampoo e maschere professionali, profumi, piastre, rasoi, spazzolini elettrici e integratori in sconto, selezionati ogni giorno.",
        "color": "#ff2d55",
        "logo": "persona",
        "emoji": "🧴",
        "emojis": ["🧴", "🪒", "💆", "🦷", "💄", "💅", "💋", "🧼", "💪", "🌿", "✨", "🩺"],
        "channel": "@theoffersclub_persona",
        "slug": "offerte-cura-persona",
        "seo_title": "Offerte cura della persona, beauty e salute di oggi",
        "seo_intro": "Trucco, skincare, shampoo e maschere professionali, profumi, piastre, rasoi, spazzolini elettrici e integratori in sconto, selezionati ogni giorno.",
        "amazon_search_index": "All",
        "min_price": 6,
        "min_saving": 2,                          # risparmio minimo in euro
        "top_keywords": ["spazzolino elettrico oral-b", "rasoio elettrico braun", "luce pulsata philips lumea",
                         "asciugacapelli dyson", "piastra capelli ghd", "profumo donna", "siero vitamina c",
                         "mascara maybelline", "crema viso antirughe", "shampoo kerastase",
                         "proteine whey", "detergente viso cerave"],
        "exclude_words": ["testine", "lame di ricambio", "beccucci", "campione", "tester",
                          "flacone vuoto", "flaconi vuoti", "dispenser vuoto", "ricarica per",
                          "pettine di ricambio", "testina di ricambio"],
        "keywords": [
            # Rasatura, depilazione e styling (12)
            "rasoio elettrico braun", "rasoio elettrico philips", "regolabarba philips", "tagliacapelli",
            "epilatore braun", "luce pulsata philips lumea", "asciugacapelli dyson", "asciugacapelli",
            "piastra capelli ghd", "piastra capelli", "arricciacapelli", "spazzola asciugacapelli",
            # Haircare (8)
            "shampoo kerastase", "olaplex", "davines", "maschera capelli", "olio per capelli",
            "shampoo anticaduta", "balsamo capelli", "tinta capelli",
            # Skincare viso (10)
            "crema viso antirughe", "siero viso", "siero vitamina c", "retinolo", "contorno occhi",
            "detergente viso cerave", "acqua micellare", "crema solare viso spf 50", "la roche posay",
            "skincare coreana",
            # Trucco e unghie (10)
            "fondotinta", "correttore", "mascara maybelline", "palette ombretti", "eyeliner",
            "rossetto", "matita sopracciglia", "set pennelli trucco", "smalto semipermanente",
            "lampada uv unghie",
            # Corpo e profumi (8)
            "crema corpo", "deodorante", "gel doccia", "profumo donna", "profumo uomo",
            "cofanetto profumo", "kit cura barba", "crema mani",
            # Igiene orale (4)
            "spazzolino elettrico oral-b", "spazzolino philips sonicare", "idropulsore dentale",
            "dentifricio",
            # Salute e fitness (14)
            "misuratore di pressione omron", "bilancia pesapersone smart", "pistola massaggiante",
            "massaggiatore cervicale", "termometro digitale", "proteine whey", "creatina",
            "integratore magnesio", "collagene", "vitamina d", "omega 3", "multivitaminico",
            "tappetino yoga", "manubri regolabili",
        ],
        "ebay_queries": ["rasoio elettrico", "spazzolino elettrico", "asciugacapelli",
                         "profumo donna", "piastra capelli", "palette trucco"],
    },
    "moda": {
        "name": "Moda & Scarpe",
        "pinned_desc": "Sneakers, scarpe, abbigliamento uomo e donna, borse, zaini, orologi e occhiali dei marchi più amati, in sconto e selezionati ogni giorno.",
        "color": "#ffc21a",
        "logo": "moda",
        "emoji": "👟",
        "emojis": ["👟", "👠", "👕", "👖", "🧥", "👗", "👜", "🎒", "⌚", "🕶️", "🧢", "🧣"],
        "channel": "@theoffersclub_moda",
        "slug": "offerte-moda-scarpe",
        "seo_title": "Offerte moda, scarpe e accessori di oggi",
        "seo_intro": "Sneakers Nike, Adidas e New Balance, jeans, giacche, piumini, borse, zaini, orologi e occhiali in sconto, selezionati ogni giorno.",
        "amazon_search_index": "All",
        "min_price": 15,
        "min_saving": 5,                          # risparmio minimo in euro
        # Su moda lo sconto spesso vale solo per alcune taglie/colori: lo diciamo nel post
        "post_note": "Prezzo e sconto possono variare in base a taglia e colore",
        "top_keywords": ["nike air force 1", "levi's 501", "calvin klein boxer", "tommy hilfiger polo",
                         "the north face giacca", "crocs", "ugg stivali", "orologio casio",
                         "occhiali da sole ray-ban", "zaino eastpak", "bracciale pandora", "felpa nike"],
        "exclude_words": ["lacci", "solette", "plantari", "gruccia", "grucce", "appendiabiti",
                          "custodia", "spazzola per scarpe", "lucido per scarpe", "cinturino di ricambio",
                          "kit pulizia scarpe", "scatola porta"],
        "keywords": [
            # Sneakers e scarpe (24)
            "nike air force 1", "nike air max", "nike dunk", "adidas superstar", "adidas stan smith",
            "adidas samba", "adidas gazelle", "new balance 574", "new balance 530", "puma sneakers",
            "converse chuck taylor", "vans old skool", "skechers donna", "geox uomo",
            "timberland scarponcini", "dr martens stivali", "crocs", "birkenstock",
            "scarpe running asics", "scarpe running hoka", "scarpe trekking salomon", "scarponi trekking",
            "ugg stivali", "scarpe running donna",
            # Uomo (16)
            "levi's 501", "levi's jeans uomo", "tommy hilfiger polo", "ralph lauren polo",
            "lacoste polo", "calvin klein boxer", "calvin klein t-shirt", "the north face giacca",
            "columbia giacca", "superdry giacca", "k-way giacca", "piumino uomo", "felpa nike",
            "felpa napapijri", "pantaloni tuta adidas", "camicia uomo",
            # Donna (11)
            "levi's jeans donna", "piumino donna", "cappotto donna", "vestito donna",
            "leggings sportivi donna", "reggiseno sportivo", "pigiama donna", "maglione donna",
            "guess borsa", "michael kors borsa", "borsa a tracolla donna",
            # Accessori e gioielli (14)
            "zaino eastpak", "zaino the north face", "orologio casio", "orologio fossil",
            "orologio guess", "occhiali da sole ray-ban", "occhiali da sole oakley",
            "portafoglio uomo pelle", "cintura uomo pelle", "cappello new era", "bracciale pandora",
            "collana swarovski", "sciarpa", "guanti invernali",
            # Altro (7)
            "calzini sportivi", "intimo termico", "giacca a vento", "costume da bagno",
            "valigia trolley", "samsonite trolley", "pigiama uomo",
        ],
        "ebay_queries": ["sneakers nike", "adidas superstar", "piumino", "zaino",
                         "orologio casio", "levi's 501"],
    },
    "bimbi": {
        "name": "Bimbi & Giocattoli",
        "pinned_desc": "Tutto per neonati e bambini: pannolini, pappa e allattamento, passeggini, seggiolini auto, nanna, salute e sicurezza in casa, più qualche gioco educativo. In sconto, selezionati ogni giorno.",
        "color": "#c8cfe0",
        "logo": "bimbi",
        "emoji": "👶",
        "emojis": ["👶", "🍼", "🚼", "🧸", "🛁", "🧷", "🌙", "🚗", "🧴", "🩺", "⭐", "🧩"],
        "channel": "@theoffersclub_bimbi",
        "slug": "offerte-bimbi-giocattoli",
        "seo_title": "Offerte neonati e bambini di oggi",
        "seo_intro": "Pannolini, tiralatte, sterilizzatori, seggioloni, passeggini, seggiolini auto, baby monitor e prodotti per la sicurezza dei bambini in sconto, selezionati ogni giorno.",
        "amazon_search_index": "All",
        "min_price": 8,
        "min_saving": 2,                          # risparmio minimo in euro
        "top_keywords": ["pannolini pampers", "salviette umidificate pampers", "tiralatte medela",
                         "sterilizzatore biberon philips avent", "seggiolone pappa",
                         "seggiolino auto isofix", "passeggino leggero", "baby monitor",
                         "termometro infrarossi bambini", "aspiratore nasale elettrico",
                         "marsupio neonato", "cancelletto sicurezza"],
        "exclude_words": ["tettarelle", "adesivi per", "copertura per", "fodera per",
                          "zanzariera per", "parasole per", "beccucci", "filtri di ricambio",
                          "parapioggia per", "coprigambe per", "ricambio per"],
        "keywords": [
            # Pannolini e igiene (10)
            "pannolini pampers", "pannolini huggies", "pannolini taglia 4", "mutandine pannolino",
            "salviette umidificate pampers", "crema cambio pannolino", "bagnoschiuma bambini",
            "fasciatoio", "vaschetta bagnetto", "cambio pannolino portatile",
            # Salute (6)
            "termometro infrarossi bambini", "aspiratore nasale elettrico", "umidificatore cameretta",
            "aerosol bambini", "spazzolino elettrico bambini", "riduttore wc",
            # Pappa e allattamento (11)
            "tiralatte medela", "tiralatte elettrico", "biberon philips avent", "scaldabiberon",
            "sterilizzatore biberon philips avent", "cuscino allattamento", "seggiolone pappa",
            "robot cucina neonato", "piatto ventosa bambini", "bavaglini silicone", "borraccia bambini",
            # Passeggio e auto (11)
            "passeggino leggero", "passeggino cybex", "trio passeggino", "seggiolino auto isofix",
            "seggiolino auto cybex", "seggiolino auto gruppo 2 3", "marsupio neonato",
            "fascia porta bebè", "borsa fasciatoio zaino", "dispositivo antiabbandono",
            "specchietto auto neonato",
            # Nanna (8)
            "baby monitor", "baby monitor video", "culla neonato", "lettino co-sleeping",
            "sacco nanna", "lampada notturna bambini", "lettino da viaggio", "materasso lettino",
            # Sicurezza in casa (4)
            "cancelletto sicurezza", "paraspigoli", "copriprese bambini", "blocca ante cassetti",
            # Crescita e scuola (5)
            "vasino", "zaino scuola bambini", "porta merenda bambini", "orologio gps bambini",
            "sgabello bagno bambini",
            # Gioco e sviluppo (8)
            "palestrina neonato", "gioco educativo montessori", "libri tattili neonato",
            "lego duplo", "lego", "giochi da tavolo", "bicicletta senza pedali",
            "monopattino bambini",
        ],
        "ebay_queries": ["pannolini pampers", "passeggino", "seggiolino auto", "baby monitor",
                         "tiralatte", "seggiolone"],
    },
}
# Parole nel titolo che fanno aggiungere l'avviso "batteria non inclusa"
NO_BATTERY_HINTS = ["senza batteria", "solo corpo", "body only", "batteria non inclusa", "tool only"]
DISCLOSURE = ("In qualità di Affiliato Amazon ricevo un guadagno dagli acquisti idonei. "
              "I prezzi possono cambiare: verifica sempre sulla pagina del prodotto.")
