import { useState } from 'react'
import { useApp } from '../context/AppContext'
import { compareByLang } from '../utils/uzSort'

// Oʻzbek tili qoida va me'yorlari asosida shakllantirilgan hamda rasmiy
// muomalaga kiritiladigan yangi soʻz va atamalar roʻyxati (Davlat tomonidan tavsiya etilgan).
const RECOMMENDED_WORDS = [
  { foreign: 'Аккомпанемент', recommended: "Joʻrnavoz", meaning: "Fransuz tilidan oʻzlashgan soʻz boʻlib, \"joʻr boʻlmoq\", \"ashula yoki musiqaga joʻr boʻlish\" degan ma'nolarni bildiradi." },
  { foreign: 'Антракт', recommended: 'Tanaffus', meaning: "Fransuz tilidan oʻzlashgan soʻz boʻlib, spektakl pardalari yoki konsert boʻlimlari orasidagi tanaffus nomi hisoblanadi." },
  { foreign: 'Арьерсцена', recommended: 'Sahnaorti', meaning: "Fransuz va yunon tillaridan oʻzlashgan soʻz boʻlib, \"sahnaorti\" degan ma'noni bildiradi." },
  { foreign: 'АСКУЭ', foreignFull: 'Автоматизированная система контроля и учета электроэнергии', recommended: 'EHNAT', recommendedFull: 'Energiya hisobi va nazoratining avtomatlashtirilgan tizimi', meaning: "Rus tili orqali oʻzlashgan soʻz birikmasi boʻlib, \"Energiya hisobi va nazoratining avtomatlashtirilgan tizimi\" ma'nosini bildiradi." },
  { foreign: 'Банкет', recommended: 'Ziyofat', meaning: "Fransuz tilidan oʻzlashgan soʻz boʻlib, \"tantanali ziyofat\", \"maxsus uyushtiriladigan ziyofat\" degan ma'noni bildiradi." },
  { foreign: 'Башмак', recommended: 'Boshmoq', meaning: "Rus tiliga turkiy tildan oʻzlashgan soʻz boʻlib, \"boshmoq\", ya'ni oyoq kiyimi ma'nosini bildiradi." },
  { foreign: 'БГС', foreignFull: 'Барабанные грануляторы – сушилки', recommended: 'DQU', recommendedFull: 'Donalab quritish uskunasi', meaning: "Rus tili orqali oʻzlashgan soʻz birikmasi boʻlib, kimyo sanoatida xomashyoni quritish uchun moʻljallangan uskuna." },
  { foreign: 'БПЛА', foreignFull: 'Беспилотный летательный аппарат', recommended: 'UHA', recommendedFull: 'Uchuvchisiz havo apparati', meaning: "Rus tili orqali oʻzlashgan soʻz birikmasi boʻlib, \"uchuvchisiz uchish qurilmasi\" ma'nosini bildiradi." },
  { foreign: 'Брекеты', recommended: 'Tishsim', meaning: "Ingliz tilidan oʻzlashgan soʻz boʻlib, \"qavs\" degan ma'noni bildiradi." },
  { foreign: 'Бренд', recommended: 'Xosnom', meaning: "Eski skandinavcha soʻzdan olingan boʻlib, tovar yoki xizmatlarning xosnomini boshqalardan ajratib turuvchi atama sifatida ishlatilib kelinmoqda." },
  { foreign: 'Вебинар', recommended: "Vebyigʻin", meaning: "Ingliz tilida \"tarmoqda oʻtkaziladigan seminar, yigʻin\" ma'nosini bildiradi." },
  { foreign: 'Датчик', recommended: 'Sezgich', meaning: "Rus tili orqali oʻzlashgan soʻz boʻlib, tashqi ta'sirlarni oʻlchov natijasini qabul qilish va uzatishga moʻljallangan qurilma ma'nosini bildiradi." },
  { foreign: 'Дедлайн', recommended: "Soʻngmuddat", meaning: "Ingliz tilidan oʻzlashgan soʻz boʻlib, \"oxirgi muddat\", \"soʻnggi muddat\" ma'nolarida ishlatilib kelinmoqda." },
  { foreign: 'Декорация', recommended: 'Sahnabezak', meaning: "Fransuz tilidan oʻzlashgan soʻz boʻlib, \"maydon va sahnani bezatish\", \"badiiy jihozlash\" ma'nolarida qoʻllanmoqda." },
  { foreign: 'ДПО', foreignFull: 'Дробильно-помольное отделение', recommended: 'MYB', recommendedFull: "Maydalash-yanchish boʻlinmasi", meaning: "Rus tili orqali oʻzlashgan soʻz birikmasi boʻlib, sanoat tarmoqlari, qurilishda materiallarni maydalash va yanchishda qoʻllanadi." },
  { foreign: 'ЕЭС', foreignFull: 'Единая электрическая система', recommended: 'YET', recommendedFull: 'Yagona elektr tizimi', meaning: "Rus tili orqali oʻzlashgan soʻz birikmasi boʻlib, \"Yagona elektr tizimi\" ma'nosini bildiradi." },
  { foreign: 'Инвентаризация', recommended: 'Xatlov', meaning: "Lotincha \"inventarium\" soʻzidan olingan boʻlib, \"mol-mulk roʻyxati, xatlovi\" ma'nosini bildirgan." },
  { foreign: 'Интерактив', recommended: 'Interfaol', meaning: "Ingliz tilidan oʻzlashgan soʻz boʻlib, \"oʻzaro, birgalikda harakat qilish\" ma'nosini bildiradi." },
  { foreign: 'КВФ', foreignFull: 'Карусельный вакуумный фильтр', recommended: 'AVF', recommendedFull: 'Aylanma vakuum filtri', meaning: "Rus tili orqali oʻzlashgan soʻz birikmasi boʻlib, texnologik yarimtayyor mahsulotni filtrlab beruvchi aylanma vakuum uskunasi." },
  { foreign: 'Комментарий', recommended: 'Izoh', meaning: "Lotincha \"commentarius\" soʻzidan olingan boʻlib, \"tushuntirish\", \"eslatma\", \"sharh\", \"izoh\" ma'nosini bildirgan." },
  { foreign: 'Миксер', recommended: "Qorgʻich", meaning: "Ingliz tilidan oʻzlashgan soʻz boʻlib, narsani aralashtirib beruvchi qurilma nomini bildiradi." },
  { foreign: 'ЛВФ', foreignFull: 'Ленточный вакуумный фильтр', recommended: 'TVF', recommendedFull: 'Tasmali vakuum filtri', meaning: "Rus tili orqali oʻzlashgan soʻz birikmasi boʻlib, texnologik yarimtayyor mahsulotni filtrlovchi tasmali vakuum uskunasi." },
  { foreign: 'Палатка', recommended: 'Chodir', meaning: "Rus tili orqali oʻzlashgan soʻz boʻlib, \"matodan tayyorlangan vaqtinchalik boshpana\" ma'nosini bildiradi." },
  { foreign: 'Негатив', recommended: 'Salbiy', meaning: "Lotincha \"negativus\" soʻzidan olingan boʻlib, \"manfiy\", \"salbiy\" ma'nosini bildirgan." },
  { foreign: 'Пенопласт', recommended: "Poʻkak", meaning: "Rus tili orqali oʻzlashgan soʻz boʻlib, \"qotgan koʻpik yoki poʻkak (pena) asosli polimer modda\" ma'nosini bildiradi." },
  { foreign: 'Пеноблок', recommended: "Poʻkak gʻisht", meaning: "Rus tili orqali oʻzlashgan soʻz boʻlib, \"qotgan koʻpik yoki poʻkak asosli qirrali boʻlak\" ma'nosini bildiradi." },
  { foreign: 'Полигон ТБО', foreignFull: 'Твердые бытовые отходы', recommended: 'QMCh maydoni', recommendedFull: 'Qattiq maishiy chiqindilar', meaning: "Rus tili orqali oʻzlashgan soʻz birikmasi boʻlib, \"QMCh (qattiq maishiy chiqindilar) maydoni\" ma'nosini bildiradi." },
  { foreign: 'Пробел', recommended: "Boʻshliq", meaning: "Rus tili orqali oʻzlashgan soʻz boʻlib, \"oq boʻshliq\", \"oq oraliq\" ma'nosini bildiradi." },
  { foreign: 'Раковина', recommended: 'Chanoq', meaning: "Rus tili orqali oʻzlashgan soʻz boʻlib, \"qobiq\", \"qalqon\" ma'nosini bildiradi." },
  { foreign: 'Распродажа', recommended: 'Arzonsotuv', meaning: "Rus tili orqali oʻzlashgan soʻz boʻlib, \"arzon sotib tugatish\" ma'nosini bildiradi." },
  { foreign: 'Рубильник', recommended: 'Uzgich', meaning: "Rus tili orqali oʻzlashgan soʻz boʻlib, \"uzish\", \"kesish\", \"ajratish\" ma'nosini bildiradi." },
  { foreign: 'Симптом', recommended: 'Belgi, alomat', meaning: "Yunoncha \"symptoma\" soʻzidan olingan boʻlib, \"alomat\", \"belgi\" ma'nosini bildirgan." },
  { foreign: 'СБ', foreignFull: 'Сушилка барабанная', recommended: 'BQ', recommendedFull: 'Barabanli quritkich', meaning: "Rus tili orqali oʻzlashgan soʻz birikmasi boʻlib, metallurgiya, kimyo sanoatida material va minerallarning namligini yoʻqotish hamda quritishda qoʻllanadi." },
  { foreign: 'Суфлёр', recommended: 'Shivirchi', meaning: "Fransuz tilidan oʻzlashgan soʻz boʻlib, \"shivirlab aytib turish\", \"puflash\" ma'nosini bildiradi." },
  { foreign: 'Тренинг', recommended: "Mashgʻulot", meaning: "Ingliz tilidan oʻzlashgan soʻz boʻlib, \"oʻqitish\", \"tarbiyalash\" ma'nosini bildiradi." },
  { foreign: 'Фитосанитария', recommended: 'Fitohimoya', meaning: "Yunoncha va lotincha soʻzlardan tashkil topgan boʻlib, \"oʻsimliklar himoyasi\" ma'nosini bildiradi." },
  { foreign: 'Фрилансер', recommended: 'Erkin ishchi', meaning: "Ingliz tilidan oʻzlashgan soʻz boʻlib, \"oʻzini oʻzi ish bilan ta'minlovchi, ish beruvchiga bogʻlanib qolmagan, xizmatini masofadan taklif etib ishlovchi\" ma'nosini bildiradi." },
  { foreign: 'Эможи', recommended: 'Hisbelgi', meaning: "Yapon tili orqali oʻzlashgan soʻz boʻlib, elektron qisqa xabarlarda harakat yoki gʻoyalarni ifodalash uchun ishlatiladigan rasmli imo-ishoralar jamlanmasi." },
  { foreign: 'Хештег', recommended: "Kalitsoʻz", meaning: "Ingliz tilidan oʻzlashgan soʻz boʻlib, ijtimoiy tarmoqlarda xabarlarni guruhlash uchun ishlatiladigan belgi sifatida qoʻllanmoqda." },
  { foreign: 'Шпалер', recommended: 'Tokustun', meaning: "Italyan va nemis tillari orqali oʻzlashgan soʻz boʻlib, tokzorlarda uzum koʻchatlarini koʻtarish uchun oʻrnatiladigan ustun ma'nosida qoʻllanmoqda." },
  { foreign: 'Хостел', recommended: "Qoʻnoquy", meaning: "Ingliz tilidan oʻzlashgan soʻz boʻlib, \"umumiy yashash uyi\", \"boshpana\", \"yotoqxona\" ma'nosini bildiradi." },
]

export default function RecommendedWords() {
  const { t, lang } = useApp()
  const [search, setSearch] = useState('')

  const filtered = RECOMMENDED_WORDS.filter(w => {
    const q = search.toLowerCase()
    return !q ||
      w.foreign.toLowerCase().includes(q) ||
      w.recommended.toLowerCase().includes(q) ||
      w.meaning.toLowerCase().includes(q)
  }).sort((a, b) => compareByLang(lang)(a.recommended, b.recommended))

  return (
    <div className="page">
      <div className="container">
        <h1 className="page-title">{t('recommended_title')}</h1>
        <p style={{ color: 'var(--text2)', maxWidth: '720px', margin: '0 0 1.5rem', lineHeight: 1.6 }}>
          {t('recommended_desc')}
        </p>
        <input type="search" placeholder={t('recommended_search')} value={search}
          onChange={e => setSearch(e.target.value)}
          style={{ marginBottom: '1.5rem', maxWidth: '400px', display: 'block' }} />

        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          {filtered.map(w => (
            <div key={w.foreign} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
              <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.6rem', flexWrap: 'wrap' }}>
                <span style={{ color: 'var(--text2)', textDecoration: 'line-through', fontSize: '0.95rem' }}>
                  {w.foreign}
                </span>
                <span style={{ color: 'var(--text2)' }}>→</span>
                <span style={{
                  fontWeight: 700, color: 'var(--accent)', fontSize: '1rem',
                  background: 'var(--bg3)', padding: '0.1rem 0.6rem', borderRadius: '4px',
                }}>
                  {w.recommended}
                </span>
              </div>
              {(w.foreignFull || w.recommendedFull) && (
                <div style={{ fontSize: '0.8rem', color: 'var(--text2)' }}>
                  {w.foreignFull && <span>{w.foreignFull}</span>}
                  {w.foreignFull && w.recommendedFull && <span> — </span>}
                  {w.recommendedFull && <span>{w.recommendedFull}</span>}
                </div>
              )}
              <div style={{ fontSize: '0.9rem', color: 'var(--text)', lineHeight: 1.6 }}>{w.meaning}</div>
            </div>
          ))}
          {filtered.length === 0 && (
            <div style={{ textAlign: 'center', color: 'var(--text2)', padding: '2rem' }}>{t('no_results')}</div>
          )}
        </div>
      </div>
    </div>
  )
}
