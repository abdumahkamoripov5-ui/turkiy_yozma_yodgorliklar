"""Turkiy tillar uchun matn normalizatsiyasi.

Qidiruvda diakritik belgilar va turli alifbolardagi harflar tenglashtiriladi:
"gök" ~ "gok", "қаған" ~ "kagan", "täŋri" ~ "tangri".
"""
import unicodedata

# Turkic Latin + Cyrillic + turkologik transliteratsiya belgilari.
FOLD_TABLE = str.maketrans({
    # Turkic Latin
    'ç': 'c', 'Ç': 'c', 'ğ': 'g', 'Ğ': 'g',
    'ı': 'i', 'I': 'i', 'İ': 'i',
    'ö': 'o', 'Ö': 'o', 'ş': 's', 'Ş': 's',
    'ü': 'u', 'Ü': 'u', 'ä': 'a', 'Ä': 'a',
    'ñ': 'n', 'Ñ': 'n', 'ŋ': 'ng', 'Ŋ': 'ng',
    'ə': 'e', 'Ə': 'e', 'ә': 'a', 'Ә': 'a',
    # Cyrillic Turkic (қазақ, қырғыз, татар, башқұрт ва бошқалар)
    'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo',
    'ж': 'j', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
    'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
    'ф': 'f', 'х': 'h', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'shch',
    'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
    'ә': 'a', 'ғ': 'g', 'қ': 'k', 'ң': 'n', 'ө': 'o', 'ұ': 'u', 'ү': 'u',
    'һ': 'h', 'җ': 'j', 'і': 'i', 'ѐ': 'e', 'ў': 'u',
    # Turkologik transliteratsiya
    'γ': 'g', 'β': 'b', 'δ': 'd', 'θ': 't', 'ζ': 'z',
    'š': 's', 'č': 'c', 'ǰ': 'j', 'ï': 'i',
    # Apostrophe variants
    'ʻ': "'", 'ʼ': "'", '‘': "'", '’': "'", '`': "'",
})


def fold_text(value):
    """Qidiruv kaliti: NFC, diakritikani tashlash, kichik harflar."""
    if not value:
        return ''
    text = unicodedata.normalize('NFC', str(value))
    # Ayirish belgilarini (combining marks) asosiy harfga qo'shib yuboramiz.
    decomposed = unicodedata.normalize('NFKD', text)
    stripped = ''.join(char for char in decomposed if not unicodedata.combining(char))
    return ' '.join(stripped.casefold().translate(FOLD_TABLE).split())


def search_variants(value, limit=150):
    """Asl shakl + apostrof variantlari + diakritikasi tashlangan shakl."""
    value = ' '.join((value or '').split())[:limit]
    if not value:
        return []
    apostrophes = ("ʻ", "ʼ", "‘", "’", "'", "`")
    forms = {value, fold_text(value)}
    for char in apostrophes:
        if char in value:
            for alternate in apostrophes:
                forms.add(value.replace(char, alternate))
                forms.add(fold_text(value.replace(char, alternate)))
    return list(dict.fromkeys(form for form in forms if form))
