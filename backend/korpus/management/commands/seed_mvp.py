from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from korpus.models import Book, MediaLesson, WordEntry, WordPoll, PollOption


class Command(BaseCommand):
    help = 'MVP uchun aniq belgilangan oʻquv namunalarini yaratadi; mavjud tahrirlarni almashtirmaydi.'

    def handle(self, *args, **options):
        books = [
            ('Bitiklardan boshlangan sayohat', 'forest', 'Qadimgi turkiy yozma merosga kirish', [
                ('Yozuv — xotira', 'Yozuv insonning soʻzini uzoq vaqt saqlash imkonini beradi. Toshga oʻyilgan belgi, qoʻlyozmadagi satr va bugungi elektron matn — xotirani yetkazishning turli shakllari.\n\nBu kichik qoʻllanma saytning oʻqish imkoniyatlarini koʻrsatish uchun loyiha doirasida tayyorlangan namuna. U tarixiy yodgorlikning asl nashri yoki ilmiy tarjimasi emas.'),
                ('Uch xil oʻqish', 'Asl yozuv — manbadagi belgilar. Transliteratsiya — bir yozuv belgilarini boshqa yozuv belgilari bilan ifodalash. Tarjima esa matn mazmunini boshqa tilda berishdir.\n\nUlar bir-birini toʻldiradi. Bir satrning ma’nosini oʻrganayotganda uning asl shakli va nashr manbasini ham tekshiring.'),
                ('Manbaga qaytish', 'Bir soʻzning ma’nosini tushunish uchun uning qaysi gapda, qaysi davrda va qaysi nashrda berilganini bilish kerak. Alohida soʻzdan koʻra matnning konteksti koʻproq ma’lumot beradi.\n\nKorpusdagi manba havolasi sizni aynan shu dalilga olib borishi kerak.'),
                ('Sayohat davom etadi', 'Yodgorliklar katalogini oching. Sizni qiziqtirgan yozuv turini tanlang. Asl matn, transliteratsiya va tarjimani solishtiring. Savolingiz tugʻilsa, manbani belgilang va oʻzingizga qayd qoldiring.\n\nHar bir tekshirilgan satr merosni tushunishga yana bir qadamdir.'),
            ]),
            ('Soʻz, ma’no va zamon', 'clay', 'Soʻzlarni manba va kontekst bilan oʻrganish', [
                ('Soʻzning hayoti', 'Bir soʻz turli davrlarda turlicha ma’no yoki qoʻllanishga ega boʻlishi mumkin. Soʻz tarixini oʻrganishda faqat tashqi oʻxshashlikka tayanish yetarli emas.\n\nUshbu matn oʻqish oynasini namoyish qiladigan original oʻquv namunasidir.'),
                ('Misol bilan oʻrganish', 'Lugʻat yozuviga qaraganda manbani, misol gapni va qaysi tilga mansubligini koʻring. Ikki tildagi oʻxshash soʻzlar albatta bir xil ma’noni bildirmasligi mumkin.\n\nIlmiy izoh bilan jamoatchilik taklifini farqlash ishonchli oʻrganishning bir qismidir.'),
                ('Yangi muqobil', 'Zamonaviy tushuncha uchun soʻz taklif qilishda uning ma’nosi tushunarli, qoʻllanishi qulay va dalili ochiq boʻlishi muhim.\n\nSaytdagi ovoz berish jamoatchilik fikrini koʻrsatadi. U oʻz-oʻzidan tarixiy dalil yoki rasmiy til me’yori boʻlib qolmaydi.'),
            ]),
            ('Tadqiqotchining kichik daftari', 'ink', 'Manba, iqtibos va ilmiy savol', [
                ('Savoldan boshlang', 'Yaxshi tadqiqot aniq savoldan boshlanadi: bu satr qayerda berilgan, kim oʻqigan, qaysi tarjimalari bor?\n\nBu qoʻllanma platforma uchun tayyorlangan namuna boʻlib, alohida ilmiy nashrni almashtirmaydi.'),
                ('Iqtibosni saqlang', 'Muallif, asar nomi, nashr yili va sahifa yoki satrni qayd qiling. Qaysi tarjimadan foydalanganingizni koʻrsating.\n\nSaytdagi iqtibos nusxalash va bibliografiya vositalari bu ma’lumotlarni yoʻqotmaslikka yordam beradi.'),
                ('Hissangizni qoʻshing', 'Xato yoki yangi manba topsangiz, tekshiriladigan dalil bilan yuboring. Ilmiy ishlar admin koʻrigidan keyin e’lon qilinadi.\n\nTekshirish va savol berish umumiy bilimni boyitadi.'),
            ]),
        ]
        for title, style, description, pages in books:
            Book.objects.get_or_create(title=title, defaults={
                'author': 'Loyiha tahririyati', 'description': description, 'cover_style': style,
                'pages': [{'title': heading, 'text': text} for heading, text in pages],
                'source': 'Platforma uchun yozilgan oʻquv namunasi; tarixiy asl matn emas.',
                'is_sample': True, 'published': True,
            })
        word_specs = [
            ('bitik', 'Yozuv yoki yozilgan matn ma’nosini tushuntirish uchun oʻquv namunasi.', 'Bitikni manbasi bilan oʻrganamiz.'),
            ('bilim', 'Bilish va oʻrganish bilan bogʻliq tushuncha uchun oʻquv namunasi.', 'Har bir yangi soʻz bilimimizni boyitadi.'),
            ('el', 'Xalq yoki yurt tushunchasiga kirish uchun oʻquv namunasi.', 'Soʻzning aniq ma’nosi matn kontekstida tekshiriladi.'),
        ]
        words = []
        for word, meaning, example in word_specs:
            entry, _ = WordEntry.objects.get_or_create(word=word, defaults={
                'meaning': meaning, 'example': example, 'source': 'Oʻquv namunasi. Ilmiy nashrga bogʻlash uchun ekspert tekshiruvi zarur.',
                'published': True,
            })
            words.append(entry)
        for title, audience, series, transcript, question, choices, answer in [
            ('Belgilar ortidagi hikoya', 'children', 'Bitik izidan',
             'Tasavvur qiling: siz qadimiy yozuv topdingiz. Uni oʻqish uchun avval belgilarni, keyin soʻzlarni oʻrganasiz. Matnni tarjima bilan solishtirasiz. Bugungi topshiriq: yozuv va tarjima orasidagi farqni toping.',
             'Tarjima nimani beradi?', ['Matn ma’nosini boshqa tilda', 'Faqat toshning rasmini', 'Faqat yozilgan yilni'], 0),
            ('Bir soʻzning ikki davri', 'teens', 'Soʻzlar sayohati',
             'Qadimgi matndagi soʻzni bugungi ma’nosi bilan darhol tenglashtirish mumkinmi? Avval davr, til, qoʻllanish va manbani tekshirish kerak. Bir xil yozilgan shakl ham turli kontekstda boshqa ma’noni berishi mumkin.',
             'Tarixiy soʻzni izohlashda nimaga tayanamiz?', ['Faqat ovoz berishga', 'Manba va matn kontekstiga', 'Faqat zamonaviy talaffuzga'], 1),
        ]:
            lesson, created = MediaLesson.objects.get_or_create(title=title, defaults={
                'audience': audience, 'series': series, 'description': 'Soʻzlarni hikoya va kichik topshiriq orqali oʻrganing.',
                'transcript': transcript, 'quiz': {'question': question, 'options': choices, 'answer': answer,
                                                 'explanation': 'Matnning ma’nosi va manbasi muhim. Asl yozuv, transliteratsiya va tarjima turli vazifani bajaradi.'},
                'published': True, 'is_sample': True,
            })
            if created:
                lesson.words.set(words[:2])
        poll, created = WordPoll.objects.get_or_create(title='“Onlayn uchrashuv” uchun muqobil tanlaymiz', defaults={
            'context': 'Ovoz berish jarayonini sinash uchun namuna kampaniya. Quyidagi variantlar loyiha namunalari; tarixiy attestatsiya yoki rasmiy tavsiya emas.',
            'starts_at': timezone.now() - timedelta(days=1), 'ends_at': timezone.now() + timedelta(days=30),
            'published': True, 'is_sample': True,
        })
        if created:
            for word, explanation in [('Tarmoq uchrashuvi', 'Internet orqali oʻtkaziladigan uchrashuv uchun taklif.'),
                                      ('Masofaviy yigʻin', 'Bir joyda boʻlmagan ishtirokchilar yigʻini uchun taklif.'),
                                      ('Onlayn uchrashuv', 'Amalda ishlatiladigan shaklni saqlash taklifi.')]:
                PollOption.objects.create(poll=poll, word=word, explanation=explanation,
                                          source='Loyiha namuna varianti; ilmiy tekshiruvdan oʻtmagan.')
        self.stdout.write(self.style.SUCCESS('MVP namunalari tayyor. Video fayllari berilmagan; admin orqali yuklanadi.'))
