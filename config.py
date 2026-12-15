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
PEAK_MAX_POSTS = 2                           # post massimi per canale a giro nelle ore di punta
OFFPEAK_POST_CHANCE = 0.4                    # fuori punta: probabilità di pubblicare a ogni giro
# ------------------------------------------------------------------ Parole chiave prioritarie
# Le parole in "top_keywords" di ogni nicchia vengono cercate TOP_KEYWORD_WEIGHT volte più spesso
# (prodotti che vendono di più: consumabili, marchi noti). Non cambiano l'equilibrio tra canali.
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
HUB_PEAK_POSTS = 2                           # post massimi del General a giro nelle ore di punta
HUB_SEARCHES_PER_ROUND = 6                   # ricerche massime a giro per il General
# Peso delle nicchie nella ricerca del General (più alto = cercata più spesso).
# 25+25+25+11+11+3 = 100: moda, tech e casa alla pari; persona e utensili dopo; bimbi pochissimo.
HUB_NICHE_WEIGHTS = {"moda": 25, "tech": 25, "casa": 25, "persona": 11, "utensili": 11, "bimbi": 3}
# Parole chiave EXTRA del General, in aggiunta a quelle della nicchia: categorie ampie e
# prodotti/marchi di fascia medio-alta, dove i -50% e oltre sono più frequenti e credibili.
HUB_KEYWORDS = {
    "moda": [
        "orologio uomo", "orologio donna", "orologio cronografo", "orologio automatico",
        "orologio fossil", "orologio michael kors", "orologio emporio armani", "orologio tissot",
        "orologio seiko", "orologio citizen", "orologio casio edifice", "bracciale donna argento",
        "collana donna", "orecchini donna", "gioielli pandora", "gioielli swarovski",
        "borsa donna pelle", "borsa a mano donna", "zaino uomo", "zaino porta pc",
        "portafoglio donna", "portafoglio uomo", "cintura uomo", "cintura donna pelle",
        "occhiali da sole uomo", "occhiali da sole donna", "valigia bagaglio a mano",
        "borsone da viaggio", "sciarpa cashmere", "guanti pelle",
        "giacca uomo invernale", "piumino leggero", "parka donna", "cappotto uomo",
        "maglione uomo lana", "cardigan donna", "felpa con cappuccio", "camicia donna",
        "jeans uomo", "jeans donna", "tuta sportiva", "abbigliamento running",
        "giacca softshell", "pile uomo",
        "sneakers uomo", "sneakers donna", "stivali donna", "scarpe eleganti uomo",
        "scarponcini uomo", "scarpe trekking", "pantofole donna", "scarpe tommy hilfiger",
        "scarpe puma", "scarpe reebok", "scarpe adidas", "scarpe nike",
    ],
    "tech": [
        "cuffie wireless", "cuffie over ear", "auricolari noise cancelling", "auricolari sport",
        "speaker bluetooth portatile", "soundbar con subwoofer", "giradischi", "smart tv 4k",
        "tv oled", "proiettore 4k", "videocamera sorveglianza", "telecamera blink",
        "campanello smart", "ring video doorbell",
        "caricatore gan", "caricatore belkin", "caricatore anker", "power bank anker",
        "caricatore wireless magsafe", "caricatore auto usb c", "hub usb c", "stazione di ricarica",
        "notebook ultrabook", "chromebook", "monitor 4k", "monitor curvo", "ssd samsung",
        "ssd crucial", "hard disk portatile", "chiavetta usb 256gb", "scheda microsd",
        "mouse logitech", "tastiera logitech", "stampante hp", "stampante laser",
        "ventole pc rgb", "dissipatore cpu", "router tp-link",
        "kindle", "echo show", "fire tv", "tablet samsung", "ipad", "apple watch",
        "smartwatch garmin", "fitbit", "smartphone samsung", "smartphone xiaomi",
        "drone con fotocamera", "action camera", "gimbal smartphone", "luce led video",
        "lampada smart", "controller ps5", "gioco ps5", "gioco nintendo switch",
    ],
    "casa": [
        "robot aspirapolvere lavapavimenti", "aspirapolvere roborock", "aspirapolvere dreame",
        "aspirapolvere dyson", "aspirapolvere hoover", "lavapavimenti senza fili",
        "scopa elettrica", "aspirabriciole", "pulitore vapore",
        "pentola lagostina", "padella tefal", "set pentole acciaio", "casseruola",
        "pentola a pressione", "set coltelli", "tagliere", "macchina caffè de'longhi",
        "macchina caffè lavazza", "nespresso", "friggitrice ad aria ninja",
        "friggitrice ad aria philips", "robot da cucina moulinex", "impastatrice",
        "forno microonde", "frullatore ad alta potenza", "macchina del pane", "gelatiera",
        "bistecchiera elettrica", "piastra per waffle", "spremiagrumi elettrico",
        "bicchieri cristallo", "servizio piatti", "tazze caffè",
        "coperta elettrica", "scaldasonno", "termoventilatore", "stufa elettrica",
        "radiatore a olio", "ventilatore da tavolo", "deumidificatore de'longhi",
        "purificatore aria xiaomi", "lampada da tavolo", "lampada da terra",
        "plaid", "trapunta", "asciugamani cotone", "accappatoio",
        "detersivo dash", "fairy platinum", "finish quantum", "dixan", "lenor",
        "scottex", "regina carta", "swiffer", "vileda",
    ],
    "persona": [
        "regolabarba braun", "rasoio philips", "rasoio braun serie 9", "epilatore braun",
        "spazzolino oral-b", "spazzolino philips sonicare", "idropulsore waterpik",
        "asciugacapelli dyson", "piastra ghd", "piastra capelli ceramica",
        "spazzola lisciante", "arricciacapelli automatico",
        "mascara maybelline", "rossetto l'oréal", "fondotinta estée lauder",
        "crema viso clinique", "crema la roche posay", "siero viso vichy",
        "detergente viso cerave", "skincare coreana", "profumo uomo eau de toilette",
        "profumo donna eau de parfum", "cofanetto regalo donna", "cofanetto regalo uomo",
        "gel doccia", "crema mani", "integratore multivitaminico", "vitamina d",
        "omega 3", "magnesio potassio", "bilancia smart", "massaggiatore cervicale",
        "termometro digitale", "fascia elastica fitness", "tappetino yoga",
    ],
    "utensili": [
        "trapano bosch", "avvitatore makita", "avvitatore dewalt", "kit utensili a batteria",
        "smerigliatrice bosch", "set inserti avvitatore", "set punte trapano",
        "cassetta attrezzi completa", "set chiavi combinate", "set cacciaviti precisione",
        "pinze", "metro a nastro", "livella laser bosch", "rilevatore",
        "wd-40", "nastro americano", "colla", "silicone",
        "torcia led ricaricabile", "lampada da lavoro led", "lampada frontale",
        "generatore portatile", "stazione di alimentazione portatile", "pannello solare portatile",
        "prolunga elettrica", "multipresa", "scaletta", "carrello pieghevole",
        "idropulitrice kärcher", "aspiratore kärcher", "tubo da giardino", "irrigatore",
        "luci solari giardino", "barbecue", "gazebo",
    ],
    "bimbi": [
        "seggiolone evolutivo", "passeggino chicco", "seggiolino auto chicco",
        "baby monitor philips avent", "tiralatte medela", "biberon philips avent",
        "cuffie per bambini", "lego technic", "lego city", "playmobil",
        "gioco da tavolo famiglia", "monopattino elettrico ragazzi", "zaino scuola invicta",
        "tablet per bambini", "orologio bambini",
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
AMAZON_KEYWORD_MEMORY = 40                   # non ripete le ultime N parole chiave cercate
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
# Ogni nicchia ha lo STESSO numero di parole chiave (60) e di top_keywords (12): il bot sceglie
# le ricerche a caso tra tutte, quindi così ogni canale viene cercato con la stessa frequenza.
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
        "min_price": 10,
        "min_saving": 5,                          # risparmio minimo in euro
        "top_keywords": ["cuffie bluetooth", "auricolari true wireless", "ssd esterno", "powerbank",
                         "echo dot", "fire tv stick", "smartwatch", "mouse wireless", "tablet",
                         "smartphone", "caricatore usb c gan", "presa smart"],
        "exclude_words": ["cavo usb", "cavo hdmi", "cavo di ricarica", "cavi usb", "custodia",
                          "supporto per", "adattatore", "protezione schermo"],
        "keywords": [
            # PC e componenti
            "notebook", "laptop gaming", "mini pc", "pc desktop", "monitor 27 pollici",
            "monitor gaming 144hz", "ssd nvme 1tb", "ssd esterno", "hard disk esterno",
            "memoria ram ddr5", "scheda video", "alimentatore pc",
            # Periferiche
            "mouse gaming", "mouse wireless", "tastiera meccanica", "tastiera wireless",
            "webcam", "microfono usb", "docking station usb c", "stampante multifunzione",
            "stampante 3d",
            # Audio
            "cuffie bluetooth", "cuffie noise cancelling", "auricolari true wireless",
            "cuffie gaming", "soundbar", "cassa bluetooth",
            # Smartphone e tablet
            "smartphone", "tablet", "ebook reader", "caricatore usb c gan", "powerbank",
            "caricatore wireless",
            # Smart home e rete
            "router wifi 6", "mesh wifi", "ripetitore wifi", "videocamera sorveglianza wifi",
            "videocitofono smart", "lampadina smart", "presa smart", "termostato smart",
            "echo dot", "fire tv stick",
            # Wearable e foto
            "smartwatch", "smartband", "action cam", "fotocamera mirrorless", "drone",
            # Gaming
            "console", "controller wireless", "nintendo switch", "ps5", "xbox series",
            "sedia gaming", "visore vr",
            # TV
            "smart tv 55 pollici", "smart tv 65 pollici", "proiettore", "supporto tv da parete",
            "chromecast",
        ],
        "ebay_queries": ["ssd nvme", "monitor 27", "cuffie bluetooth", "smartwatch",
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
        "top_keywords": ["capsule lavastoviglie", "detersivo lavatrice", "capsule lavatrice",
                         "ammorbidente", "carta igienica", "capsule caffè", "cialde caffè",
                         "friggitrice ad aria", "robot aspirapolvere", "aspirapolvere senza fili",
                         "pile alcaline", "sacchetti spazzatura"],
        "exclude_words": ["sacchetti per", "spazzole", "panni", "mop di ricambio", "testine"],
        "keywords": [
            # Piccoli elettrodomestici cucina
            "friggitrice ad aria", "macchina caffè espresso", "macchina caffè capsule",
            "macchina caffè automatica", "montalatte", "bollitore elettrico", "tostapane",
            "frullatore", "frullatore a immersione", "robot da cucina", "planetaria",
            "estrattore di succo", "macchina sottovuoto", "forno microonde", "fornetto elettrico",
            "multicooker", "macinacaffè",
            # Pentole e accessori
            "set pentole antiaderenti", "padella antiaderente", "set coltelli cucina",
            "contenitori ermetici", "bilancia da cucina", "borraccia termica",
            # Pulizia
            "robot aspirapolvere", "aspirapolvere senza fili", "lavapavimenti",
            "pulitore a vapore", "lavavetri elettrico",
            # Clima e aria
            "deumidificatore", "purificatore d'aria", "condizionatore portatile",
            "ventilatore a colonna", "stufetta elettrica", "umidificatore",
            # Bucato e stiro
            "ferro da stiro a vapore", "ferro con caldaia", "stiratore verticale",
            # Arredo e comfort
            "materasso memory", "cuscino memory", "set lenzuola", "piumone",
            "luci led striscia",
            # Consumabili (si vendono molto)
            "detersivo lavatrice", "capsule lavatrice", "ammorbidente", "smacchiatore bucato",
            "capsule lavastoviglie", "brillantante lavastoviglie", "detersivo piatti",
            "detergente pavimenti", "sgrassatore", "carta igienica", "rotoli carta cucina",
            "sacchetti spazzatura", "capsule caffè", "cialde caffè", "caffè in grani",
            "capsule nespresso compatibili", "filtri caraffa", "pile alcaline",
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
        "top_keywords": ["avvitatore a batteria", "trapano avvitatore", "bosch professional avvitatore",
                         "makita avvitatore", "einhell power x-change kit", "set chiavi a bussola",
                         "valigetta attrezzi", "idropulitrice", "compressore auto",
                         "avviatore emergenza auto", "livella laser", "tagliaerba a batteria"],
        "exclude_words": ["set di dischi", "set dischi", "dischi da taglio", "dischi abrasivi",
                          "set di punte", "set punte", "inserti", "lame di ricambio",
                          "spazzole carbone"],
        "keywords": [
            # Elettroutensili
            "avvitatore a batteria", "trapano avvitatore", "trapano a percussione",
            "tassellatore", "avvitatore a impulsi", "chiave a impulsi",
            "smerigliatrice angolare", "levigatrice orbitale", "multiutensile oscillante",
            "sega circolare", "seghetto alternativo", "sega a gattuccio", "troncatrice",
            "pistola termica", "pistola colla a caldo", "pistola per verniciare",
            # Saldatura
            "saldatrice inverter", "saldatrice a filo continuo", "saldatore a stagno",
            "stazione saldante", "maschera per saldatura",
            # Compressori, idropulitrici, aspiratori
            "compressore", "compressore portatile", "idropulitrice", "aspiratore solidi liquidi",
            # Misura e laser
            "livella laser", "metro laser", "multimetro digitale",
            # Attrezzi manuali
            "set cacciaviti", "set chiavi a bussola", "chiave dinamometrica",
            "cassetta attrezzi", "carrello porta attrezzi", "valigetta attrezzi", "morsa da banco",
            # Giardino
            "tagliaerba a batteria", "decespugliatore", "tagliasiepi", "motosega a batteria",
            "soffiatore foglie", "robot tagliaerba", "potatore telescopico",
            # Auto e officina
            "avviatore emergenza auto", "caricabatterie auto", "compressore auto",
            "cric idraulico", "lucidatrice auto", "aspirapolvere auto",
            # Kit e marchi (sempre abbinati a un prodotto, per evitare i ricambi)
            "kit batteria caricatore", "bosch professional trapano", "bosch professional avvitatore",
            "makita trapano", "makita avvitatore", "dewalt trapano", "dewalt avvitatore",
            "einhell power x-change kit", "ryobi one+ kit", "milwaukee avvitatore",
            "metabo avvitatore", "parkside kit",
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
        "top_keywords": ["spazzolino elettrico", "rasoio elettrico", "regolabarba", "asciugacapelli",
                         "piastra capelli", "profumo donna", "profumo uomo", "mascara",
                         "crema viso antirughe", "shampoo professionale",
                         "kerastase", "proteine whey"],
        "exclude_words": ["testine", "lame di ricambio", "beccucci", "campione", "tester",
                          "flacone vuoto", "flaconi vuoti", "dispenser vuoto"],
        "keywords": [
            # Rasatura, depilazione e styling (10)
            "rasoio elettrico", "regolabarba", "tagliacapelli", "epilatore", "luce pulsata",
            "asciugacapelli", "piastra capelli", "arricciacapelli", "spazzola asciugacapelli",
            "styler multifunzione capelli",
            # Haircare, anche fascia alta (10)
            "shampoo", "balsamo capelli", "maschera capelli", "olio per capelli",
            "shampoo professionale", "kerastase", "olaplex", "davines", "shampoo anticaduta",
            "tinta capelli",
            # Skincare viso (10)
            "crema viso antirughe", "siero viso", "siero vitamina c", "retinolo",
            "contorno occhi", "maschera viso", "detergente viso", "acqua micellare",
            "crema solare viso spf 50", "la roche posay",
            # Trucco e unghie (12)
            "fondotinta", "correttore", "cipria", "palette ombretti", "mascara", "eyeliner",
            "rossetto", "matita sopracciglia", "set pennelli trucco", "kit trucco",
            "smalto semipermanente", "lampada uv unghie",
            # Corpo e profumi (8)
            "crema corpo", "crema anticellulite", "deodorante donna", "deodorante uomo",
            "profumo donna", "profumo uomo", "cofanetto profumo", "kit cura barba",
            # Igiene orale (3)
            "spazzolino elettrico", "idropulsore dentale", "kit sbiancamento denti",
            # Salute e integratori (7)
            "misuratore di pressione", "bilancia pesapersone smart", "pistola massaggiante",
            "proteine whey", "creatina", "integratore magnesio", "collagene",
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
        "top_keywords": ["nike air force 1", "adidas superstar", "new balance 574", "levi's 501",
                         "calvin klein boxer", "tommy hilfiger polo", "the north face giacca",
                         "piumino donna", "crocs", "ugg stivali", "orologio casio",
                         "occhiali da sole ray-ban"],
        "exclude_words": ["lacci", "solette", "plantari", "gruccia", "grucce", "appendiabiti",
                          "custodia", "spazzola per scarpe", "lucido per scarpe", "cinturino di ricambio"],
        "keywords": [
            # Sneakers e scarpe (18)
            "nike air force 1", "nike air max", "adidas superstar", "adidas stan smith",
            "new balance 574", "puma sneakers", "converse chuck taylor", "vans old skool",
            "skechers donna", "geox uomo", "timberland scarponcini", "dr martens stivali",
            "crocs", "birkenstock", "scarpe running uomo", "scarpe running donna", "asics gel",
            "ugg stivali",
            # Uomo (14)
            "levi's 501", "levi's jeans uomo", "tommy hilfiger polo", "ralph lauren polo",
            "lacoste polo", "calvin klein boxer", "calvin klein t-shirt", "the north face giacca",
            "columbia giacca", "piumino uomo", "felpa nike", "felpa champion",
            "pantaloni tuta adidas", "camicia uomo",
            # Donna (11)
            "levi's jeans donna", "piumino donna", "cappotto donna", "vestito donna",
            "leggings sportivi donna", "reggiseno sportivo", "pigiama donna", "maglione donna",
            "guess borsa", "michael kors borsa", "borsa a tracolla donna",
            # Accessori (10)
            "zaino eastpak", "zaino the north face", "orologio casio", "orologio fossil",
            "occhiali da sole ray-ban", "portafoglio uomo pelle", "cintura uomo pelle",
            "cappello new era", "sciarpa", "guanti invernali",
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
        "top_keywords": ["pannolini pampers", "salviette umidificate bambini", "tiralatte elettrico",
                         "sterilizzatore biberon", "seggiolone pappa", "seggiolino auto isofix",
                         "passeggino leggero", "baby monitor", "termometro infrarossi bambini",
                         "aspiratore nasale elettrico", "marsupio neonato", "cancelletto sicurezza"],
        "exclude_words": ["tettarelle", "adesivi per", "copertura per", "fodera per",
                          "zanzariera per", "parasole per", "beccucci", "filtri di ricambio"],
        "keywords": [
            # Pannolini e igiene (10)
            "pannolini pampers", "pannolini huggies", "pannolini taglia 4", "mutandine pannolino",
            "salviette umidificate bambini", "crema cambio pannolino", "bagnoschiuma bambini",
            "fasciatoio", "vaschetta bagnetto", "cambio pannolino portatile",
            # Salute (6)
            "termometro infrarossi bambini", "aspiratore nasale elettrico", "umidificatore cameretta",
            "aerosol bambini", "spazzolino elettrico bambini", "riduttore wc",
            # Pappa e allattamento (10)
            "tiralatte elettrico", "biberon anticolica", "scaldabiberon", "sterilizzatore biberon",
            "cuscino allattamento", "seggiolone pappa", "robot cucina neonato",
            "piatto ventosa bambini", "bavaglini silicone", "borraccia bambini",
            # Passeggio e auto (9)
            "passeggino leggero", "trio passeggino", "seggiolino auto isofix",
            "seggiolino auto gruppo 2 3", "marsupio neonato", "fascia porta bebè",
            "borsa fasciatoio zaino", "dispositivo antiabbandono", "specchietto auto neonato",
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
