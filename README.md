# Turkiy Yozma Yodgorliklar Korpusi

VII–XI asrlardagi turkiy yozma yodgorliklarning elektron korpusi. Orxun, Yenisey, uyg'ur va dastlabki islom davri matnlari — asl yozuv, transliteratsiya va tarjima bilan.

**Jonli demo:** [turkiy-meros.vercel.app](https://turkiy-meros.vercel.app)

- Django REST API + React (Vite) frontend
- Qidiruv, konkordans (KWIC), statistika, lug'at, eksport (JSON · CSV · TEI-XML)
- Tillar: o'zbek · rus · ingliz

## Holat (MVP)

Ochiq va sodda bosh sahifa → ixtiyoriy 3D sayohat va uchta yodgorlik/uchta so‘z
bilan tanishish → bepul hisob orqali to‘liq korpus, tadqiqot vositalari, saqlash
va sodda ovoz berish. Ochiq tanlov chegarasi API darajasida ham tekshiriladi.
Video, darslar, elektron kitobxona va maqola taqrizi ikkinchi bosqichga
ko‘chirildi; ularning mavjud ma’lumotlari saqlandi.

Joriy qamrov, faoliyat qaydlari, postlar rejasi va ishga tushirish:
[MVP yangilanishi](documents/MVP_YANGILANISHI.md).

Frontend va backendni bitta Vercel loyihasiga joylash: [Vercel yo‘riqnomasi](documents/VERCEL_DEPLOY.md).

## Turkiy Meros MVP — Windowsda ochish

`MVPni_ochish.cmd` faylini ikki marta bosing. Sayt: `http://127.0.0.1:8000/app/`.
Joriy MVPda tarixiy korpus, kengaytirilgan lug‘at, tadqiqot vositalari va sodda ovoz berish mavjud.
Ishlatish, administrator kirishi va MVP chegaralari: [MVP qo‘llanmasi](documents/MVP_QOLLANMA.md).

MVP qamrovi va domen/serverning oylik-yillik smetasi (23.10.2026): [hujjat](documents/MVP_va_xarajatlar_2026-10-23.md), [Word nusxasi](documents/MVP_va_xarajatlar_2026-10-23.docx).

## Texnologiyalar

- **Backend:** Python · Django 5.2 LTS · Django REST Framework · SimpleJWT
- **Frontend:** React 18 + Vite (Vercel'da yoki Django ostida `/app/`)
- **Baza:** SQLite (standart) yoki PostgreSQL
- **Tillar:** o'zbek · rus · ingliz

## Imkoniyatlar

- 15+ yodgorlik: qidiruv, filtrlash (yozuv, asr, kategoriya), saralash
- Konkordans (KWIC qidiruv), statistika, taqqoslash, lug'at, bibliografiya, vaqt chizig'i
- Eksport: JSON · CSV · TEI-XML
- Foydalanuvchi taklif yuborishi (rasm/hujjat bilan) va admin moderatsiyasi
- Admin panel (`/django-admin/`) — yodgorliklar, takliflar, kirish tarixi
- Tashqi lug'at/korpus manbalari: TDK, TÜRKSOY, Türk Akademisi, OTS, Wikidata, Vikilug'at, TNC
- Diakritikaga sezgir bo'lmagan qidiruv: `gok` → `gök`, `kagan` → `қаған`, `tangri` → `täŋri`

## Tashqi korpus manbalari

Manbalar `CorpusSource` jadvalida saqlanadi va `/api/v2/corpus-sources/` orqali
ommaviy ko'rsatiladi (`/app/sources` sahifasi). Har bir yozuv manba, litsenziya va
`provenance` bilan saqlanadi; import qilingan yozuvlar `status='external'` bo'ladi.

```bash
cd backend
python manage.py seed_corpus_sources          # 7 manbani ro'yxatga oladi
python manage.py sync_tdk_lexicon kağan ordu --publish --delay 1
python manage.py import_corpus_lexicon --source turk-akademisi --path eksport.json
python manage.py rebuild_search_fold          # normalizatsiya qoidalari o'zgarganda
```

- TDK rasmiy ochiq API e'lon qilmagan; `sozluk.gov.tr/gts` ommaviy JSON qaytaradi,
  shuning uchun sinxronlash so'rovlar orasida pauza saqlaydi.
- TÜRKSOY, Türk Akademisi, OTS va TNC uchun ommaviy API yo'q — yozma ruxsat
  asosida olingan JSON/CSV eksportlari import qilinadi (skreyping qilinmaydi).
- Manba va litsenziyani tekshirmasdan matnlarni qayta nashr qilmang.

## Ishga tushirish (Ubuntu / Linux)

```bash
git clone <repo-url>
cd turkiy_yozma_yodgorliklar
./backend/run.sh
```

`run.sh` avtomatik: virtual muhit yaratadi, kutubxonalarni o'rnatadi, migratsiya qiladi,
boshlang'ich ma'lumotlarni yuklaydi, admin yaratadi va serverni ishga tushiradi.

Qo'lda:

```bash
cd backend
python3 -m venv ~/venvs/turkiy_korpus
~/venvs/turkiy_korpus/bin/pip install -r requirements.txt
export DJANGO_DEBUG=True     # lokal dev (standart holatda DEBUG o'chiq)
~/venvs/turkiy_korpus/bin/python manage.py migrate
~/venvs/turkiy_korpus/bin/python manage.py seed_data
~/venvs/turkiy_korpus/bin/python manage.py runserver
```

React'ni Django ostida (`/app/`) ochish uchun build:

```bash
cd frontend
npm install
VITE_BASE=/app/ npm run build
```

React (Vite) dev server alohida:

```bash
cd frontend
npm install
npm run dev   # http://localhost:5173 — /api so'rovlari 127.0.0.1:8000 ga proxy qilinadi
```

### Manzillar

| Sahifa | URL |
|---|---|
| Sayt (React dev) | http://localhost:5173/ |
| Sayt (Django ostida) | http://127.0.0.1:8000/app/ |
| Admin panel | http://127.0.0.1:8000/django-admin/ |
| API | http://127.0.0.1:8000/api/v2/monuments/ |
| Statistika | http://127.0.0.1:8000/api/v2/monuments/stats/ |
| Taklif yuborish | `POST` http://127.0.0.1:8000/api/v2/submit/ |
| Eksport | http://127.0.0.1:8000/api/v2/export/?format=json\|csv |

`run.sh` birinchi ishga tushirishda `admin` akkauntini yaratadi. Parol `DJANGO_SUPERUSER_PASSWORD` env'dan olinadi, berilmasa tasodifiy yaratiladi va terminalda bir marta ko'rsatiladi.
Render'da (`build.sh`) parol `DJANGO_SUPERUSER_PASSWORD` dan olinadi, eski demo parolli akkauntlar esa bloklanadi.

**Deploy:** `render.yaml` bo'yicha frontend ham Render'da (`/app/`) beriladi — asosiy manzil shu. Vercel ixtiyoriy: u uchun `frontend/vercel.json` da CSP sarlavhalari bor.

## Konfiguratsiya

Muhit o'zgaruvchilari `.env.example` da. Production uchun nusxa oling:

```bash
cp .env.example .env   # qiymatlarni to'ldiring
```

Muhim: `DJANGO_DEBUG=False`, kuchli `DJANGO_SECRET_KEY`, real `DJANGO_ALLOWED_HOSTS`.

### Yuklangan fayllar (production)

Render bepul tarifida disk vaqtinchalik — `media/` ga yozilgan rasm va hujjatlar
har deploy'da o'chadi. Buning oldini olish uchun S3-mos xotira ulang
(masalan, Cloudflare R2 — 10 GB bepul):

| O'zgaruvchi | Misol |
|---|---|
| `AWS_STORAGE_BUCKET_NAME` | `turkiy-korpus` |
| `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` | R2 API token kalitlari |
| `AWS_S3_ENDPOINT_URL` | `https://<account-id>.r2.cloudflarestorage.com` |
| `AWS_S3_REGION_NAME` | `auto` |
| `AWS_S3_CUSTOM_DOMAIN` | `pub-xxxx.r2.dev` (bucket'ning ochiq domeni) |

`AWS_S3_CUSTOM_DOMAIN` berilmasa, fayl havolalari 1 soatdan keyin eskiradi —
tasdiqlangan takliflarning rasmlari saytda ko'rinishi uchun ochiq domen kerak.
Fayl nomlari tasodifiy (UUID) qilib saqlanadi.

### Mijoz IP manzili

Kirish tarixi va so'rov cheklovlari IP'ni `CLIENT_IP_HEADER` sarlavhasidan oladi
(`X-Forwarded-For`ga ishonilmaydi — uni mijoz soxtalashtira oladi).
Render'da avtomatik `True-Client-IP` ishlatiladi; proksisiz serverda bo'sh qoldiring,
Nginx ortida — `HTTP_X_REAL_IP`.

## Tuzilma

```
backend/                — Django (API + klassik sayt)
  korpus/               — asosiy ilova (modellar, API, admin, throttling)
  turkiy_korpus/        — loyiha sozlamalari
  templates/admin/      — admin panel shablonlari
  media/                — yuklangan fayllar (lokal)
  manage.py             — Django boshqaruvi
  run.sh                — Ubuntu ishga tushirish skripti
  build.sh              — Render build skripti
frontend/               — React (Vite) ilovasi
render.yaml             — Render Blueprint (rootDir: backend)
```

## Litsenziya

Ko'rsatilmagan — egasi bilan kelishilgan holda foydalaning.
