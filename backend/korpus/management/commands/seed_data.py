from django.core.management.base import BaseCommand

from korpus.models import Monument, SiteSettings

# Demo ma'lumotlar — haqiqiy yodgorliklardan qisqa parchalar bilan.
# Rasmlar Wikimedia Commons'dan (Special:FilePath barqaror havolalar).
IMG = "https://commons.wikimedia.org/wiki/Special:FilePath/"

MONUMENTS = [
    # ── Koʻktürk (runik) tosh bitiklari ──────────────────────────────────────
    {
        "title": "Tonyuquq bitigi",
        "title_original": "𐱃𐰆𐰪𐰸𐰸",
        "year": 716, "year_end": 720,
        "location": "Moʻg'uliston, Nalayh tumani",
        "script": "koktürk", "category": "bitiglar", "language": "Koʻhna turkiy",
        "description": (
            "Ikkinchi Koʻktürk xoqonligining davlat arbobi va sarkardasi dono Toʻnyuquq "
            "oʻz tilidan yozdirgan yodgorlik. Ikki toshdan iborat bitikda xoqonlikning "
            "qayta tiklanishi va yurishlari hikoya qilinadi."
        ),
        "significance": (
            "Oʻz tilidan hikoya qilingan yagona bitik — turkiy memuar (esdalik) janrining "
            "ilk namunasi. Tili sodda, xalq maqollariga boy."
        ),
        "full_text": "𐰋𐰃𐰠𐰏𐰀 𐱃𐰆𐰪𐰸𐰸 𐰋𐰤 𐰇𐰔𐰢 𐱃𐰉𐰍𐰲 𐰃𐰠𐰭𐰀 𐰶𐰃𐰞𐰦𐰢\n𐱅𐰇𐰼𐰚 𐰉𐰆𐰑𐰣 𐱃𐰉𐰍𐰲𐰴𐰀 𐰚𐰇𐰼𐰇𐰼 𐰼𐱅𐰃",
        "transliteration": "Bilgä Toñuquq ben özüm Tabγač eliŋä qïlïntïm.\nTürk bodun Tabγačqa körür erti.",
        "translation": (
            "Men — dono Toʻnyuquq. Oʻzim Tabgʻach (Xitoy) yurtida voyaga yetdim.\n"
            "Turk xalqi (u paytda) Tabgʻachga qaram edi."
        ),
        "image": IMG + "Bilge%20Tonyukuk%20-%20Orkhon%20Inscriptions.jpeg?width=800",
        "researchers": ["V.V. Radlov", "S.Ye. Malov", "H.N. Orkun"],
        "bibliography": [
            "Radloff W. (1899). Die alttürkischen Inschriften der Mongolei. Zweite Folge.",
            "Малов С.Е. (1951). Памятники древнетюркской письменности.",
            "Aydın E. (2019). Türklerin Bilge Atası Tonyukuk.",
        ],
        "tags": ["Koʻktürk", "runik", "memuar", "Moʻg'uliston"],
        "views": 245, "word_count": 312, "line_count": 62,
        "importance": 5, "featured": True,
    },
    {
        "title": "Kültigin bitigi",
        "title_original": "𐰚𐰇𐰠 𐱅𐰃𐰏𐰤",
        "year": 732, "year_end": None,
        "location": "Moʻg'uliston, Arxangay viloyati",
        "script": "koktürk", "category": "bitiglar", "language": "Koʻhna turkiy",
        "description": (
            "Ikkinchi Koʻktürk xoqonligining buyuk sarkardasi Kultegin sharafiga akasi "
            "Bilga xoqon oʻrnattirgan ulkan marmar bitik. Turkiy xalqlar tarixi, tili va "
            "davlatchiligi haqidagi eng muhim manbalardan biri."
        ),
        "significance": (
            "Turkiy adabiy tilning mumtoz yodgorligi. 1893-yili V. Tomsen aynan shu "
            "bitik matni asosida runik yozuvni oʻqish kalitini topgan."
        ),
        "full_text": (
            "𐰇𐰔𐰀 𐰚𐰇𐰚 𐱅𐰭𐰼𐰃 𐰽𐰺𐰀 𐰖𐰍𐰔 𐰘𐰃𐰼 𐰶𐰃𐰞𐰦𐰸𐰑𐰀 𐰚𐰃𐰤 𐰺𐰀 𐰚𐰃𐰾𐰃 𐰆𐰍𐰞𐰃 𐰶𐰃𐰞𐰣𐰢𐰾\n"
            "𐰚𐰃𐰾𐰃 𐰆𐰍𐰞𐰃𐰦𐰀 𐰇𐰔𐰀 𐰲𐰈𐰢 𐰯𐰢 𐰉𐰆𐰢𐰣 𐰴𐰍𐰣 𐰃𐰾𐱅𐰢𐰃 𐰴𐰍𐰣 𐰆𐰞𐰺𐰢𐰾"
        ),
        "transliteration": (
            "Üzä kök täŋri asra yaγïz yer qïlïntuqda ekin ara kişi oγlï qïlïnmïş.\n"
            "Kişi oγlïnta üzä ečüm apam Bumïn qaγan İstämi qaγan olurmïş."
        ),
        "translation": (
            "Yuqorida koʻk osmon, pastda qoʻng'ir yer yaratilganda, ikkisi orasida inson bolalari yaratilgan.\n"
            "Inson bolalari uzra ota-bobolarim Bumin xoqon (va) Istami xoqon taxtga oʻtirgan."
        ),
        "image": IMG + "Kultigin%20Monument%20of%20Orkhon%20Inscriptions.jpeg?width=800",
        "researchers": ["V. Tomsen", "V.V. Radlov", "T. Tekin"],
        "bibliography": [
            "Thomsen V. (1896). Inscriptions de l'Orkhon déchiffrées.",
            "Tekin T. (1968). A Grammar of Orkhon Turkic.",
            "Радлов В.В. (1894–1895). Атлас древностей Монголии.",
        ],
        "tags": ["Koʻktürk", "Orxun", "xoqonlik", "runik"],
        "views": 389, "word_count": 524, "line_count": 94,
        "importance": 5, "featured": True,
    },
    {
        "title": "Bilge Xoqon bitigi",
        "title_original": "𐰋𐰃𐰠𐰏𐰀 𐰴𐰍𐰣",
        "year": 735, "year_end": None,
        "location": "Moʻg'uliston, Arxangay viloyati",
        "script": "koktürk", "category": "bitiglar", "language": "Koʻhna turkiy",
        "description": (
            "Ikkinchi Koʻktürk xoqonligi hukmdori Bilga xoqon vafotidan soʻng oʻg'li "
            "oʻrnattirgan yodgorlik. Xoqonning xalqqa murojaati, davlat birligi va "
            "ibrat haqidagi oʻgitlari bitilgan."
        ),
        "significance": (
            "Xoqonning xalqqa murojaati turkiy notiqlik san'atining choʻqqisi sanaladi; "
            "Kultegin bitigi bilan birga Oʻrxun vodiysidagi yaxlit majmuani tashkil etadi."
        ),
        "full_text": (
            "𐱅𐰭𐰼𐰃 𐱅𐰏 𐱅𐰭𐰼𐰃𐰓𐰀 𐰉𐰆𐰞𐰢𐰾 𐱅𐰇𐰼𐰚 𐰋𐰃𐰠𐰏𐰀 𐰴𐰍𐰣 𐰉𐰆 𐰇𐰓𐰚𐰀 𐰆𐰞𐰺𐱃𐰢\n"
            "𐰽𐰉𐰢𐰣 𐱅𐰇𐰚𐱅𐰃 𐰾𐰃𐰓𐰏𐰠"
        ),
        "transliteration": (
            "Täŋri täg täŋridä bolmïş Türk Bilgä qaγan bu ödkä olurtum.\n"
            "Sabïmïn tükäti eşidgil!"
        ),
        "translation": (
            "Osmon yanglig', osmonda boʻlgan (tugʻilgan) Turk Bilga xoqon — bu taxtga oʻtirdim.\n"
            "Soʻzimni oxirigacha eshitgin!"
        ),
        "image": IMG + "Bilge%20Khagan%20monument%20Mongolia.JPG?width=800",
        "researchers": ["V. Tomsen", "H.N. Orkun", "T. Tekin"],
        "bibliography": [
            "Orkun H.N. (1936–1941). Eski Türk Yazıtları I–IV.",
            "Tekin T. (1988). Orhon Yazıtları.",
        ],
        "tags": ["Koʻktürk", "Orxun", "xoqon", "runik"],
        "views": 312, "word_count": 487, "line_count": 88,
        "importance": 5, "featured": True,
    },
    {
        "title": "Ongin bitigi",
        "title_original": "Ongin",
        "year": 720, "year_end": None,
        "location": "Moʻg'uliston, Oʻvorxangay viloyati",
        "script": "koktürk", "category": "bitiglar", "language": "Koʻhna turkiy",
        "description": (
            "Ongin daryosi boʻyidan topilgan runik bitik. Ikkinchi xoqonlik davri "
            "zodagonlaridan biri va uning otasi xotirasiga oʻrnatilgan."
        ),
        "significance": (
            "Xoqonlik tiklanishi davridagi harbiy voqealarni mahalliy bek nigohidan "
            "yorituvchi kam sonli manbalardan biri."
        ),
        "full_text": "𐰲𐰈𐰢𐰔 𐰯𐰢𐰔 𐰖𐰢𐰃 𐰴𐰍𐰣 𐱃𐰈𐰼𐱅 𐰉𐰆𐰞𐰭𐰍 𐰶𐰃𐰽𐰢𐰾 𐰖𐰃𐰍𐰢𐰾 𐰖𐰖𐰢𐰾 𐰉𐰽𐰢𐰾",
        "transliteration": "Ečümiz apamïz Yamï qaγan tört buluŋuγ qïsmïş, yïγmïş, yaymïş, basmïş.",
        "translation": "Ota-bobomiz Yami xoqon toʻrt tarafni siqib (boʻysundirib), yigʻib, yoyib, bosib olgan.",
        "image": IMG + "Ongi2.jpg?width=800",
        "researchers": ["G. Klouson", "V.V. Radlov", "E. Trijarski"],
        "bibliography": [
            "Clauson G. (1957). The Ongin Inscription. JRAS.",
            "Радлов В.В. (1895). Атлас древностей Монголии.",
        ],
        "tags": ["Koʻktürk", "runik", "Moʻg'uliston"],
        "views": 98, "word_count": 154, "line_count": 12,
        "importance": 3, "featured": False,
    },
    {
        "title": "Kul-chur bitigi (Ixe-Xushotu)",
        "title_original": "Küli Čor",
        "year": 724, "year_end": None,
        "location": "Moʻg'uliston, Toʻv viloyati",
        "script": "koktürk", "category": "bitiglar", "language": "Koʻhna turkiy",
        "description": (
            "Tardush qabilalarini boshqargan sarkarda Kul-chur xotirasiga oʻrnatilgan "
            "runik bitik. Ixe-Xushotu degan joydan topilgan."
        ),
        "significance": (
            "Xoqonlikning gʻarbiy qanoti (Tardush) boshqaruvi haqida ma'lumot beruvchi "
            "asosiy epigrafik manba."
        ),
        "full_text": "𐱃𐰺𐰑𐰆𐰾 𐰉𐰆𐰑𐰣𐰍 𐰃𐱅𐰃 𐰚𐰇𐰠 𐰲𐰆𐰺",
        "transliteration": "Tarduš bodunïγ eti Kül čor…",
        "translation": "Kul-chur Tardush xalqini (boshqarib) tartibga soldi…",
        "image": IMG + "Kuli%20Chur%20inscription.jpg?width=800",
        "researchers": ["V. Kotvich", "A.N. Samoylovich"],
        "bibliography": [
            "Kotwicz W., Samoïlovitch A. (1928). Le monument turc d'Ikhe-khuchotu en Mongolie centrale.",
        ],
        "tags": ["Koʻktürk", "runik", "Tardush"],
        "views": 87, "word_count": 196, "line_count": 29,
        "importance": 3, "featured": False,
    },
    {
        "title": "Bugut bitigi",
        "title_original": "Bugut",
        "year": 584, "year_end": None,
        "location": "Moʻg'uliston, Arxangay viloyati",
        "script": "sogd", "category": "bitiglar", "language": "Soʻg'd tili",
        "description": (
            "Birinchi Koʻktürk xoqonligi davridan qolgan eng qadimgi tosh bitik. "
            "Taspar xoqon xotirasiga oʻrnatilgan boʻlib, matni soʻg'd tilida bitilgan."
        ),
        "significance": (
            "Toshning uch tarafi soʻg'dcha, bir tarafi brahma yozuvida — ilk xoqonlik "
            "davrida soʻg'd tili rasmiy diplomatiya tili boʻlganining yorqin dalili."
        ),
        "full_text": "(Soʻg'd tilida, ilmiy transliteratsiyada)\n…βγy mγʾn tykyn…",
        "transliteration": "…baγi Maγan tegin…",
        "translation": "…ilohiy Magʻan-tegin…",
        "image": IMG + "Bugut.jpg?width=800",
        "researchers": ["V.A. Livshits", "S.G. Klyashtorniy", "Y. Yoshida"],
        "bibliography": [
            "Kljaštornyj S.G., Livšic V.A. (1972). The Sogdian Inscription of Bugut Revised. AOH 26.",
        ],
        "tags": ["Soʻg'd", "birinchi xoqonlik", "Moʻg'uliston"],
        "views": 178, "word_count": 148, "line_count": 24,
        "importance": 4, "featured": False,
    },
    {
        "title": "Tariat (Terxin) bitigi",
        "title_original": "Tariat",
        "year": 753, "year_end": None,
        "location": "Moʻg'uliston, Arxangay viloyati",
        "script": "koktürk", "category": "bitiglar", "language": "Koʻhna turkiy",
        "description": (
            "Uygʻur xoqonligi asoschisi Eletmish Bilga xoqon oʻrnattirgan runik bitik. "
            "Terxin daryosi boʻyidan 1969–1970-yillarda topilgan."
        ),
        "significance": (
            "Uygʻur xoqonligining ilk davri, qabilalar joylashuvi va boshqaruv tizimi "
            "haqida noyob ma'lumotlar beradi."
        ),
        "full_text": "𐱅𐰭𐰼𐰃𐰓𐰀 𐰉𐰆𐰞𐰢𐰾 𐰃𐰠 𐰃𐱅𐰢𐰾 𐰋𐰃𐰠𐰏𐰀 𐰴𐰍𐰣 𐰉𐰈𐰓𐰚𐰀 𐰆𐰞𐰺𐱃𐰢",
        "transliteration": "Täŋridä bolmïş El etmiş Bilgä qaγan bödkä olurtum.",
        "translation": "Osmonda boʻlgan (osmon yorlaqagan), el (davlat) tuzgan Dono xoqon — bu taxtga oʻtirdim.",
        "image": "",
        "researchers": ["M. Shinexuu", "S.G. Klyashtorniy", "T. Tekin"],
        "bibliography": [
            "Tekin T. (1983). The Tariat (Terkhin) Inscription. AOH 37.",
            "Кляшторный С.Г. (1980). Терхинская надпись.",
        ],
        "tags": ["Uygʻur xoqonligi", "runik", "Moʻg'uliston"],
        "views": 121, "word_count": 235, "line_count": 30,
        "importance": 4, "featured": False,
    },
    {
        "title": "Shine-Usu bitigi",
        "title_original": "Šine-Usu",
        "year": 759, "year_end": None,
        "location": "Moʻg'uliston, Zavxan viloyati",
        "script": "koktürk", "category": "bitiglar", "language": "Koʻhna turkiy",
        "description": (
            "Uygʻur xoqoni Moʻyin-chur (Bayan-choʻr) xotirasiga oʻrnatilgan, runik "
            "yozuvdagi eng yirik bitiklardan biri (50 qatordan ortiq). Xoqonning harbiy "
            "yurishlari yilma-yil bayon etilgan."
        ),
        "significance": (
            "Uygʻur xoqonligi tarixining birlamchi yilnomasi; Koʻktürk yozuvi uygʻurlar "
            "davrida ham davom etganini koʻrsatadi."
        ),
        "full_text": "𐱅𐰭𐰼𐰃𐰓𐰀 𐰉𐰆𐰞𐰢𐰾 𐰃𐰠 𐰃𐱅𐰢𐰾 𐰋𐰃𐰠𐰏𐰀 𐰴𐰍𐰣",
        "transliteration": "Täŋridä bolmïş El etmiş Bilgä qaγan…",
        "translation": "Osmonda boʻlgan, el (davlat) tuzgan Dono xoqon…",
        "image": IMG + "Tamgha%20on%20the%20monument%20of%20Shine%20Usus%20-%20southern%20side%20below.png?width=800",
        "researchers": ["G.J. Ramstedt", "T. Moriyasu", "A. Ochir"],
        "bibliography": [
            "Ramstedt G.J. (1913). Zwei uigurische Runeninschriften in der Nord-Mongolei.",
            "Moriyasu T., Ochir A. (1999). Provisional Report of Researches on Historical Sites and Inscriptions in Mongolia.",
        ],
        "tags": ["Uygʻur xoqonligi", "runik", "yilnoma"],
        "views": 156, "word_count": 396, "line_count": 68,
        "importance": 4, "featured": False,
    },
    {
        "title": "Suji bitigi",
        "title_original": "Suji",
        "year": 840, "year_end": None,
        "location": "Moʻg'uliston, Suji dovoni",
        "script": "koktürk", "category": "bitiglar", "language": "Koʻhna turkiy",
        "description": (
            "Qirgʻizlar uygʻur xoqonligini yenggan davrga (IX asr oʻrtasi) oid runik "
            "bitik. Muallif oʻz nasl-nasabi va boyligi haqida faxr bilan yozadi."
        ),
        "significance": (
            "Qirgʻiz davri runik yozuvining Moʻg'ulistondagi nodir namunasi; oddiy "
            "zodagon hayotini oʻz tilidan hikoya qiladi."
        ),
        "full_text": (
            "𐰆𐰖𐰍𐰺 𐰘𐰃𐰼𐰃𐰦𐰀 𐰖𐰍𐰞𐰴𐰺 𐰴𐰣 𐱃𐰀 𐰚𐰠𐱅𐰢\n"
            "𐰶𐰃𐰺𐰶𐰃𐰔 𐰆𐰍𐰞𐰃 𐰢𐰤 𐰉𐰆𐰖𐰞𐰀 𐰸𐰆𐱃𐰞𐰆𐰍 𐰖𐰺𐰍𐰣 𐰢𐰤"
        ),
        "transliteration": (
            "Uyγur yerintä Yaγlaqar qan ata keltim.\n"
            "Qïrqïz oγlï men. Boyla qutluγ yarγan men."
        ),
        "translation": (
            "Uygʻur yeridan Yagʻlaqar xon ota (avlodi boʻlib) keldim.\n"
            "Qirgʻiz oʻg'liman. Boyla Qutlug' Yargʻan (unvonli) men."
        ),
        "image": "",
        "researchers": ["G.J. Ramstedt", "S.Ye. Malov"],
        "bibliography": [
            "Ramstedt G.J. (1913). Zwei uigurische Runeninschriften in der Nord-Mongolei.",
            "Малов С.Е. (1959). Памятники древнетюркской письменности Монголии и Киргизии.",
        ],
        "tags": ["qirgʻiz", "runik", "Moʻg'uliston"],
        "views": 112, "word_count": 260, "line_count": 11,
        "importance": 3, "featured": False,
    },
    {
        "title": "Yenisey bitiklari",
        "title_original": "Yenisey",
        "year": 700, "year_end": 900,
        "location": "Sibir, Yenisey daryosi havzasi",
        "script": "koktürk", "category": "bitiglar", "language": "Koʻhna turkiy",
        "description": (
            "Yenisey havzasida topilgan 200 dan ortiq mayda tosh bitiklar toʻplami. "
            "Aksariyati marhum tilidan aytilgan vidolashuv — marsiya matnlaridir."
        ),
        "significance": (
            "Runik yozuvning Sibirdagi keng tarqalishini koʻrsatadi; turkiy marsiya "
            "(yigʻi) janrining eng qadimgi yozma namunalari."
        ),
        "full_text": "𐰸𐰆𐰖𐰑𐰀 𐰸𐰆𐰨𐰆𐰖𐰢𐰴𐰀 𐰇𐰔𐰓𐰀 𐰆𐰍𐰞𐰢𐰴𐰀 𐰋𐰇𐰚𐰢𐰓𐰢",
        "transliteration": "Quyda qunčuyïmqa, özdä oγlïmqa bökmädim.",
        "translation": "Uydagi malikamga (xotinimga), vodiydagi oʻg'limga toʻymay (ayrilib) ketdim.",
        "image": IMG + "Minusinsk%20stele.png?width=800",
        "researchers": ["V.V. Radlov", "S.Ye. Malov", "D.D. Vasilyev"],
        "bibliography": [
            "Малов С.Е. (1952). Енисейская письменность тюрков.",
            "Васильев Д.Д. (1983). Графический фонд памятников тюркской рунической письменности азиатского ареала.",
        ],
        "tags": ["Koʻktürk", "Sibir", "qirgʻiz", "marsiya"],
        "views": 201, "word_count": 230, "line_count": 45,
        "importance": 3, "featured": False,
    },
    {
        "title": "Talas bitiklari",
        "title_original": "Talas",
        "year": 700, "year_end": 900,
        "location": "Qirgʻiziston, Talas vodiysi",
        "script": "koktürk", "category": "bitiglar", "language": "Koʻhna turkiy",
        "description": (
            "Oʻrta Osiyoda — Talas vodiysida topilgan runik bitiklar guruhi. Qoya va "
            "qayroqtoshlarga oʻyilgan qisqa xotira matnlaridan iborat."
        ),
        "significance": (
            "Runik yozuv faqat Moʻg'uliston va Sibirda emas, Oʻrta Osiyoda ham keng "
            "qoʻllanilganining asosiy isboti."
        ),
        "full_text": "𐰆𐱃𐰆𐰔 𐰆𐰍𐰞𐰣 𐰽𐰍𐰑𐰲𐰞𐰺𐰃",
        "transliteration": "Otuz oγlan saγdïčlarï…",
        "translation": "Oʻttiz yigit — qadrdon (sogʻdich) doʻstlar…",
        "image": IMG + "Talas%20tas%20yazma%201.jpg?width=800",
        "researchers": ["V.A. Kallaur", "S.Ye. Malov", "Ch. Jumagulov"],
        "bibliography": [
            "Малов С.Е. (1959). Памятники древнетюркской письменности Монголии и Киргизии.",
            "Джумагулов Ч. (1963). Эпиграфика Киргизии.",
        ],
        "tags": ["Koʻktürk", "Oʻrta Osiyo", "Talas", "runik"],
        "views": 167, "word_count": 175, "line_count": 38,
        "importance": 3, "featured": False,
    },

    # ── Qoʻlyozma kitoblar ────────────────────────────────────────────────────
    {
        "title": "Irq Bitig",
        "title_original": "𐰃𐰺𐰴 𐰋𐰃𐱅𐰃𐰏",
        "year": 930, "year_end": None,
        "location": "Dunxuang, Xitoy (topilgan joyi)",
        "script": "koktürk", "category": "qollanmalar", "language": "Koʻhna turkiy",
        "description": (
            "«Ta'birnoma» — runik yozuvda qogʻozga bitilgan fol kitobi. 65 ta fol "
            "(irq)dan iborat; har biri kichik manzara bilan tasvirlanib, «yaxshi» yoki "
            "«yomon» deb yakunlanadi. Dunxuang gʻoridan topilgan."
        ),
        "significance": (
            "Runik yozuvda TOʻLIQ saqlanib qolgan yagona qoʻlyozma kitob (British "
            "Library, Or. 8212/161); koʻhna turkiy tasavvur va mifologiya xazinasi."
        ),
        "full_text": (
            "𐱅𐰤 𐰾𐰃 𐰢𐰤 𐰖𐰺𐰃𐰣 𐰚𐰃𐰲𐰀 𐰞𐱃𐰆𐰣 𐰇𐰼𐰏𐰃𐰤 𐰇𐰔𐰀 𐰆𐰞𐰆𐰺𐰆𐰯𐰣 𐰢𐰭𐰃𐰠𐰀𐰘𐰇𐰼 𐰢𐰤\n"
            "𐰨𐰀 𐰋𐰃𐰠𐰃𐰭𐰠𐰼 𐰓𐰏𐰇 𐰆𐰞"
        ),
        "transliteration": (
            "Tän si män. Yarïn kečä altun örgin üzä olurupan mäŋiläyür män.\n"
            "Anča biliŋlär: ädgü ol!"
        ),
        "translation": (
            "Men — Tan'si (Osmon oʻg'li). Ertayu kech oltin taxt uzra oʻtirib shodlanurmen.\n"
            "Shuni bilinglar: bu — yaxshi (fol)!  (1-irq)"
        ),
        "image": IMG + "Irk%20bitig%2007.jpg?width=800",
        "researchers": ["V. Tomsen", "A. Stayn", "T. Tekin"],
        "bibliography": [
            "Thomsen V. (1912). Dr. M.A. Stein's manuscripts in Turkish 'runic' script from Miran and Tun-huang. JRAS.",
            "Tekin T. (1993). Irk Bitig: The Book of Omens.",
        ],
        "tags": ["runik", "Dunxuang", "ta'birnoma", "mifologiya"],
        "views": 223, "word_count": 1650, "line_count": 104,
        "importance": 4, "featured": True,
    },
    {
        "title": "Xuastuanift",
        "title_original": "Xuāstvānīft",
        "year": 800, "year_end": 900,
        "location": "Turfon, Xitoy (topilgan joyi)",
        "script": "uygʻur", "category": "diniy", "language": "Koʻhna uygʻur",
        "description": (
            "Moniy dini e'tiqodchilari (tinglovchilar) uchun tuzilgan tavba duosi "
            "matni. Har boʻlim gunohlarni sanab, «Manastar hirza!» (gunohimni "
            "kechirgil) iltijosi bilan tugaydi."
        ),
        "significance": (
            "Koʻhna turkiy diniy nasrning eng yaxshi saqlangan namunasi; moniylik "
            "ta'limotining turkiy muhitdagi in'ikosini koʻrsatadi."
        ),
        "full_text": (
            "(Koʻhna uygʻur yozuvida; lotin transliteratsiyasi)\n"
            "Täŋrim, amtï ökünürmen, yazuqda boşunu ötünürmen.\n"
            "Manastar hirza!"
        ),
        "transliteration": (
            "Täŋrim, amtï ökünürmen, yazuqda boşunu ötünürmen.\n"
            "Manastar hirza!"
        ),
        "translation": (
            "Tangrim, endi tavba qilurmen, gunohdan forig' boʻlishni soʻrarmen.\n"
            "Manastar hirza! (Gunohimni kechirgil!)"
        ),
        "image": IMG + "Fragment%20of%20a%20leaf%20from%20a%20Uyghur-Manichaean%20Book%20%28MIK%20III%204959%29.png?width=800",
        "researchers": ["A. fon Le Kok", "V. Bang", "L.V. Dmitriyeva"],
        "bibliography": [
            "Le Coq A. von (1911). Chuastuanift, ein Sündenbekenntnis der manichäischen Auditores.",
            "Дмитриева Л.В. (1963). Хуастуанифт (введение, текст, перевод).",
        ],
        "tags": ["Uygʻur", "moniylik", "din", "Turfon"],
        "views": 176, "word_count": 2840, "line_count": 220,
        "importance": 4, "featured": False,
    },
    {
        "title": "Altun Yoruq",
        "title_original": "Altun önglüg yaruq yaltrïqlïγ sudur",
        "year": 930, "year_end": 960,
        "location": "Turfon, Xitoy (topilgan joyi)",
        "script": "uygʻur", "category": "diniy", "language": "Koʻhna uygʻur",
        "description": (
            "Buddaviylikning «Oltin yorug'» sutrasining koʻhna uygʻur tiliga qilingan "
            "keng hajmli tarjimasi («Oltin Yorug'»). Tarjimon — beshbaliqlik Singqu "
            "Seli Tutung."
        ),
        "significance": (
            "Koʻhna uygʻur buddaviy adabiyotining eng yirik yodgorligi; tarjima "
            "san'ati va boy diniy terminologiyasi bilan qimmatli."
        ),
        "full_text": (
            "(Koʻhna uygʻur yozuvida; transliteratsiya)\n"
            "Namo but, namo darm, namo saŋ!"
        ),
        "transliteration": "Namo but, namo darm, namo saŋ!",
        "translation": "Buddaga sigʻinaman, Ta'limotga sigʻinaman, Jamoaga sigʻinaman!",
        "image": IMG + "Han-Uyghur%20scripts%20Buddhist%20text%20from%20the%20Gaochang%20era.jpg?width=800",
        "researchers": ["V.V. Radlov", "S.Ye. Malov", "J. Kaya"],
        "bibliography": [
            "Радлов В.В., Малов С.Е. (1913–1917). Suvarṇaprabhāsa (Сутра золотого блеска).",
            "Kaya C. (1994). Uygurca Altun Yaruk: Giriş, Metin ve Dizin.",
        ],
        "tags": ["Uygʻur", "buddizm", "sutra", "Turfon"],
        "views": 189, "word_count": 18500, "line_count": 1240,
        "importance": 4, "featured": False,
    },
    {
        "title": "Turfon qoʻlyozmalari",
        "title_original": "Turfan Sammlung",
        "year": 800, "year_end": 1000,
        "location": "Turfon, Xitoy",
        "script": "uygʻur", "category": "qollanmalar", "language": "Koʻhna uygʻur",
        "description": (
            "Turfon vohasidan topilgan minglab qoʻlyozma parchalari: diniy matnlar "
            "bilan birga shartnomalar, xatlar, taqvim va tibbiy bitiklar. Kundalik "
            "hayotni aks ettiruvchi noyob toʻplam."
        ),
        "significance": (
            "Koʻhna uygʻur jamiyatining huquqiy va xoʻjalik hayotini hujjatlar orqali "
            "oʻrganish imkonini beradi — oʻrta asr turkiy «arxivi»."
        ),
        "full_text": (
            "(Xoʻjalik hujjatidan namuna; transliteratsiya)\n"
            "Yïlan yïl bešinč ay bir yaŋïqa maŋa Turïqa böz kärgäk bolup…"
        ),
        "transliteration": "Yïlan yïl bešinč ay bir yaŋïqa maŋa Turïqa böz kärgäk bolup…",
        "translation": "Ilon yili, beshinchi oy, birinchi (yangi) kunida menga — Turiga — boʻz (mato) kerak boʻlib…",
        "image": IMG + "Old%20Uyghur%20alphabet%20-%20burhan%20%28manuscript%29.jpg?width=800",
        "researchers": ["A. Gryunvedel", "A. fon Le Kok", "A. fon Gabain"],
        "bibliography": [
            "Gabain A. von (1941). Alttürkische Grammatik.",
            "Zieme P. (1985). Buddhistische Stabreimdichtungen der Uiguren.",
        ],
        "tags": ["Uygʻur", "Turfon", "hujjatlar", "qoʻlyozma"],
        "views": 198, "word_count": 8600, "line_count": 620,
        "importance": 4, "featured": False,
    },

    # ── Qoraxoniylar davri ────────────────────────────────────────────────────
    {
        "title": "Qutadgʻu Bilig",
        "title_original": "قۇتادغۇ بىلىگ",
        "year": 1069, "year_end": 1070,
        "location": "Koshgʻar (Xitoy)",
        "script": "arab", "category": "adabiy", "language": "Qoraxoniy turkiy",
        "description": (
            "Yusuf Xos Hojib qalamiga mansub 6600 baytdan ortiq siyosiy-axloqiy "
            "doston. «Baxt keltiruvchi bilim» ma'nosini anglatadi; asar uchun muallifga "
            "«Xos Hojib» unvoni berilgan."
        ),
        "significance": (
            "Turkiy tildagi ilk yirik adabiy doston. Uch qoʻlyozma nusxasi saqlangan: "
            "Vena (uygʻur yozuvida), Fargʻona va Qohira (arab yozuvida)."
        ),
        "full_text": "بايات آتى بيرلە سۆزۈگ باشلاديم\nتۆرۈتگەن ئىگىدگەن كېچۈرگەن ئىدىم",
        "transliteration": "Bayat atï birlä sözüg başladïm,\ntörütgän egidgän kečürgän idim.",
        "translation": "Tangri nomi bilan soʻzni boshladim —\n(U) yaratgan, oʻstirgan va kechirgan egamdir.",
        "image": IMG + "QutadughuBiliq%20wien%20p.10.jpg?width=800",
        "researchers": ["V.V. Radlov", "R.R. Arat", "Q. Karimov"],
        "bibliography": [
            "Arat R.R. (1947). Kutadgu Bilig I: Metin.",
            "Каримов Қ. (1971). Қутадғу билиг (транскрипция ва ҳозирги ўзбек тилига тавсиф).",
            "Dankoff R. (1983). Wisdom of Royal Glory.",
        ],
        "tags": ["Qoraxoniy", "doston", "axloq", "siyosat"],
        "views": 467, "word_count": 67000, "line_count": 4800,
        "importance": 5, "featured": True,
    },
    {
        "title": "Devonu Lugʻatit Turk",
        "title_original": "ديوان لغات الترك",
        "year": 1072, "year_end": 1074,
        "location": "Bogʻdod (Iroq)",
        "script": "arab", "category": "qollanmalar", "language": "Koʻhna turkiy (arabcha izohli)",
        "description": (
            "Mahmud Koshgʻariyning qomusiy lugʻati: 8000 ga yaqin turkiy soʻz arabcha "
            "izohlangan; maqollar, qoʻshiqlar, qabilalar va shevalar haqida bebaho "
            "ma'lumotlar jamlangan."
        ),
        "significance": (
            "Turkiy tilshunoslikning tamal toshi; dunyodagi eng qadimgi turkiy dunyo "
            "xaritasi shu asarga ilova qilingan. Yagona nusxasi Istanbulda saqlanadi."
        ),
        "full_text": "تاغ تاغقا قاۋۇشماس، كىشى كىشىگە قاۋۇشۇر\n(«Devon»dagi maqollardan)",
        "transliteration": "Taγ taγqa qawuşmas, kişi kişigä qawuşur.",
        "translation": "Tog' tog' bilan qovushmas, kishi kishi bilan qovushar.",
        "image": IMG + "Mahmud%20al-Kashgari%20map.jpg?width=800",
        "researchers": ["K. Brokelman", "B. Atalay", "S. Mutallibov", "R. Dankoff"],
        "bibliography": [
            "Atalay B. (1939–1941). Divanü Lûgat-it-Türk Tercümesi I–III.",
            "Муталлибов С. (1960–1963). Девону луғотит турк I–III.",
            "Dankoff R., Kelly J. (1982–1985). Compendium of the Turkic Dialects I–III.",
        ],
        "tags": ["Qoraxoniy", "lugʻat", "tilshunoslik", "xarita"],
        "views": 534, "word_count": 9000, "line_count": 680,
        "importance": 5, "featured": True,
    },
]

# Avvalgi seed'da boʻlib, endi olib tashlangan demo yozuvlar
# (Moʻyinchur bitigi — aslida Shine-Usu bitigining oʻzi edi).
DEMO_REMOVED = ["Moʻyinchur bitigi"]


class Command(BaseCommand):
    help = "Ma'lumotlar bazasini boshlangʻich (demo) ma'lumotlar bilan toʻldiradi"

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help="Mavjud yodgorliklarni oʻchirib, qayta yaratadi",
        )
        parser.add_argument(
            '--refresh-demo',
            action='store_true',
            help="Demo yozuvlarni (nomi boʻyicha) seed holatiga yangilaydi; boshqa yozuvlarga tegmaydi",
        )

    def handle(self, *args, **options):
        if options['reset']:
            Monument.objects.all().delete()
            self.stdout.write(self.style.WARNING("Barcha yodgorliklar oʻchirildi."))

        # Sayt sozlamalari (mavjud boʻlsa tegilmaydi)
        SiteSettings.objects.get_or_create(
            pk=1,
            defaults={
                'site_title': 'Turkiy Yozma Yodgorliklar Korpusi',
                'site_subtitle': "VII–XI asrlardagi turkiy yozma merosning elektron toʻplami",
                'about_text': (
                    "Bu korpus VII–XI asrlarda yaratilgan turkiy yozma yodgorliklarni oʻrganish va "
                    "targʻib qilish maqsadida yaratilgan. Koʻktürk, Soʻg'd, Uygʻur va Arab "
                    "yozuvlarida bitilgan yodgorliklar haqida batafsil ma'lumot olishingiz mumkin."
                ),
            }
        )

        # Seed'dan olib tashlangan (xato) demo yozuvlar — foydalanuvchi yuborganlariga tegilmaydi
        removed, _ = Monument.objects.filter(
            title__in=DEMO_REMOVED, is_user_submission=False).delete()
        if removed:
            self.stdout.write(self.style.WARNING(
                f"{removed} ta eskirgan demo yozuv oʻchirildi."))

        # Koʻrishlar soni jonli statistika — mavjud yozuvda hech qachon qayta yozilmaydi
        live_fields = {'views'}

        created = updated = 0
        for data in MONUMENTS:
            # Faqat demo yozuvlar (is_user_submission=False) — foydalanuvchi yuborgan,
            # nomi demo bilan bir xil yodgorlik ustidan yozilmasin
            demo = Monument.objects.filter(title=data['title'], is_user_submission=False)
            if not demo.exists():
                if not Monument.objects.filter(title=data['title']).exists():
                    Monument.objects.create(**data)
                    created += 1
            elif options['refresh_demo']:
                fields = {k: v for k, v in data.items() if k not in live_fields}
                updated += demo.update(**fields)

        msg = f"{created} ta yangi yodgorlik qoʻshildi."
        if options['refresh_demo']:
            msg += f" {updated} ta demo yozuv yangilandi."
        msg += f" Jami: {Monument.objects.count()} ta yodgorlik."
        self.stdout.write(self.style.SUCCESS(msg))
