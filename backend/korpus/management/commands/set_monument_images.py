"""Yodgorliklar uchun rasm muallifi va litsenziyasini yozadi (ma'lumotni o'chirmaydi).

Ishlatish:  python manage.py set_monument_images
Faqat rasm URL bo'sh bo'lgan yodgorliklarga rasm qo'yiladi; muallif yozuvi har doim yangilanadi.
Talas bitiklari rasmi uchun litsenziya Commons'da aniq emas — muallif yozilmadi, tekshirish kerak.
"""
from django.core.management.base import BaseCommand

from korpus.models import Monument

IMG = "https://commons.wikimedia.org/wiki/Special:FilePath/"

# title -> (rasm fayli (bo'sh bo'lsa o'zgartirilmaydi), muallif va litsenziya)
PHOTOS = {
    "Tonyuquq bitigi": (None, "Surat: Vezirtonyukuk · CC BY-SA 4.0"),
    "Kültigin bitigi": (None, "Surat: Vezirtonyukuk · CC BY-SA 4.0"),
    "Bilge Xoqon bitigi": (None, "Surat: Betta27 · Public domain"),
    "Ongin bitigi": ("Ongi2.jpg", "Surat: noma'lum haykaltarosh (Turk Bitig) · CC BY-SA 4.0"),
    "Kul-chur bitigi (Ixe-Xushotu)": ("Kuli%20Chur%20inscription.jpg", "Surat: 'Ebiztir' nomli noma'lum haykaltarosh · CC BY-SA 4.0"),
    "Bugut bitigi": (None, "Surat: Yastanovog · CC BY-SA 3.0"),
    "Shine-Usu bitigi": ("Tamgha%20on%20the%20monument%20of%20Shine%20Usus%20-%20southern%20side%20below.png", "Surat: Anglo-Araneophilus · CC BY-SA 4.0"),
    "Yenisey bitiklari": ("Minusinsk%20stele.png", "Surat: Aarne Michael Tallgren (1885–1945) · Public domain"),
    "Irq Bitig": (None, "Surat: International Dunhuang Project · Public domain"),
    "Xuastuanift": (None, "Surat: muallif noma'lum · CC0"),
    "Altun Yoruq": (None, "Surat: Woudloper · CC BY-SA 4.0"),
    "Turfon qo'lyozmalari": (None, "Surat: noma'lum uyg'ur kotibi · Public domain"),
    "Qutadg'u Bilig": (None, "Surat: muallif ko'rsatilmagan · Public domain"),
    "Devonu Lug'atit Turk": (None, "Surat: Maytham Mahdipoor · CC BY-SA 3.0"),
}


class Command(BaseCommand):
    help = "Yodgorlik rasmlari muallifi va litsenziyasini yozadi"

    def handle(self, *args, **options):
        updated = 0
        for title, (filename, credit) in PHOTOS.items():
            monument = Monument.objects.filter(title=title).first()
            if monument is None:
                self.stdout.write(f"Topilmadi: {title}")
                continue
            changed = []
            if filename and not monument.image:
                monument.image = IMG + filename + "?width=800"
                changed.append("image")
            if monument.image_credit != credit:
                monument.image_credit = credit
                changed.append("image_credit")
            if changed:
                monument.save(update_fields=changed)
                updated += 1
        self.stdout.write(self.style.SUCCESS(f"Yangilandi: {updated} ta yodgorlik"))
