import { Link } from 'react-router-dom'
import { useCopy } from '../mvp/copy'
import { useApp } from '../context/AppContext'
import InscriptionReveal from '../components/InscriptionReveal'
import kultegin from '../assets/stones/kultegin.jpg'
import bilge from '../assets/stones/bilge-khagan.jpg'
import detail from '../assets/stones/kultegin-detail.jpg'
import './stone-preview.css'
import './kultegin.css'

const sources = [
  ['Kultegin', 'Betta27', 'https://commons.wikimedia.org/wiki/File:Kultegin_monument_Mongolia.JPG'],
  ['Kultegin · detal', 'Betta27 / Hunnjazal', 'https://commons.wikimedia.org/wiki/File:Kultegin_monument_Mongolia_section.jpg'],
  ['Bilga xoqon', 'Betta27', 'https://commons.wikimedia.org/wiki/File:Bilge_Khagan_monument_Mongolia.JPG'],
]

export default function StonePreview() {
  const c = useCopy()
  const { user } = useApp()

  const chapters = [
    {
      id: 'kultegin-1',
      image: kultegin,
      caption: c('Kultegin bitiktoshi', 'Стела Кюль-тегина', 'Kül Tigin stele'),
      credit: 'Surat: Betta27 · Public domain',
      title: c('Tosh va uning tarixi', 'Камень и его история', 'The stone and its history'),
      text: c(
        'Kultegin bitiktoshi 732-yilda Moʻgʻulistonda oʻrnatilgan. Undagi koʻk-turk runik yozuvi shahzoda Kultegin xotirasiga bagʻishlangan.',
        'Стела Кюль-тегина установлена в 732 году в Монголии. Надпись на древнетюркском руническом письме посвящена памяти царевича Кюль-тегина.',
        'The Kül Tigin stele was erected in 732 in Mongolia. Its Old Turkic runic inscription commemorates Prince Kül Tigin.'
      ),
    },
    {
      id: 'kultegin-2',
      image: detail,
      caption: c('Bitik yuzasi', 'Поверхность надписи', 'Inscription surface'),
      credit: 'Surat: Betta27 / Hunnjazal · Public domain',
      title: c('Yozuv va uning oʻqilishi', 'Надпись и её чтение', 'The script and its reading'),
      text: c(
        'Asl yozuv, transliteratsiya va tarjima alohida qatlamlarda beriladi. Har bir satr manba va nashr ma’lumoti bilan bogʻlangan.',
        'Подлинный текст, транслитерация и перевод приводятся отдельными слоями. Каждая строка связана с источником и изданием.',
        'The original text, transliteration and translation are presented as separate layers. Every line is linked to its source and edition.'
      ),
    },
    {
      id: 'kultegin-3',
      image: bilge,
      caption: c('Bilga xoqon yodgorligi', 'Памятник Бильге-кагану', 'Bilge Qaghan monument'),
      credit: 'Surat: Betta27 · Public domain',
      title: c('Yodgorliklar majmuasi', 'Комплекс памятников', 'A complex of monuments'),
      text: c(
        'Kultegin va Bilga xoqon bitiklari bir-birini toʻldiradi. Ularni birgalikda oʻrganish davr tarixini yaxlit koʻrsatadi.',
        'Надписи Кюль-тегина и Бильге-кагана дополняют друг друга. Их совместное изучение показывает целостную картину эпохи.',
        'The Kül Tigin and Bilge Qaghan inscriptions complement each other. Studied together, they show a coherent picture of the period.'
      ),
    },
  ]

  return (
    <div className="kultegin-page">
      <section className="kultegin-hero container">
        <div className="kultegin-hero-copy">
          <span className="meros-eyebrow">{c('Turkiy Meros', 'Тюркское наследие', 'Turkiy Meros')}</span>
          <h1>{c('Kül Tigin bitiktoshi', 'Стела Кюль-тегина', 'The Kül Tigin stele')}</h1>
          <p>{c(
            'VII–VIII asrlardagi turkiy yozma yodgorlikning eng mashhur namunasi. Asl matn, transliteratsiya va tarjima korpusda oʻrganiladi.',
            'Один из самых известных памятников тюркской письменности VII–VIII веков. Подлинный текст, транслитерация и перевод изучаются в корпусе.',
            'One of the best-known Turkic written monuments of the 7th–8th centuries. The original text, transliteration and translation are studied in the corpus.'
          )}</p>
          <div className="kultegin-actions">
            <Link className="btn btn-primary" to={user ? '/monuments' : '/login?mode=register'}>
              {user ? c('Korpusni ochish', 'Открыть корпус', 'Open the corpus') : c('Roʻyxatdan oʻtish', 'Регистрация', 'Register')}
            </Link>
            <Link className="btn btn-outline" to="/guide">{c('Qoʻllanma', 'Руководство', 'Guide')}</Link>
          </div>
        </div>
        <figure className="kultegin-hero-figure">
          <img src={kultegin} alt={c('Kül Tigin bitiktoshi', 'Стела Кюль-тегина', 'The Kül Tigin stele')} width="640" height="1120" />
          <figcaption>
            <span>{c('Moʻgʻuliston · 732', 'Монголия · 732', 'Mongolia · 732')}</span>
            <span className="kultegin-credit">Surat: Betta27 · Public domain</span>
          </figcaption>
        </figure>
      </section>

      {chapters.map((chapter, index) => (
        <section key={chapter.id} id={`stone-scene-${index}`} className={`kultegin-chapter container${index % 2 ? ' is-reversed' : ''}`}>
          <figure className="kultegin-chapter-figure">
            <img src={chapter.image} alt={chapter.caption} loading="lazy" />
            <figcaption>
              <span>{chapter.caption}</span>
              <span className="kultegin-credit">{chapter.credit}</span>
            </figcaption>
          </figure>
          <div className="kultegin-chapter-copy">
            <span className="kultegin-chapter-number">{String(index + 1).padStart(2, '0')}</span>
            <h2>{chapter.title}</h2>
            <p>{chapter.text}</p>
          </div>
        </section>
      ))}

      <InscriptionReveal />

      <section className="kultegin-afterword container">
        <span className="meros-eyebrow">{c('Matndan boshlang', 'Начните с текста', 'Begin with the text')}</span>
        <h2>{c('Endi tarixni oʻzingiz oʻqing.', 'Теперь прочитайте историю сами.', 'Now read the history yourself.')}</h2>
        <p>{c(
          'Ushbu sahifadagi gʻor sahnasi AI yordamida yaratilgan badiiy tasvir boʻlib, Teshik-Tosh va asl muzey suratlari asosida ishlangan. Haqiqiy bitiklarning matni va tarjimalari korpusda.',
          'Пещера на этой странице — художественное AI-изображение по мотивам Тешик-Таш и подлинных музейных фотографий. Подлинные тексты и переводы — в корпусе.',
          'The cave on this page is an AI-created artistic image inspired by Teshik-Tash and original museum photographs. Authentic inscriptions and translations are in the corpus.'
        )}</p>
        <Link className="btn btn-primary" to={user ? '/monuments' : '/login?mode=register'}>
          {user ? c('Korpusni ochish', 'Открыть корпус', 'Open the corpus') : c('Bepul hisob ochish', 'Создать бесплатный аккаунт', 'Create a free account')}
        </Link>
        <details className="stone-photo-sources">
          <summary>{c('Fotosuratlar va manbalar', 'Фотографии и источники', 'Photographs and sources')}</summary>
          {sources.map(([name, author, url]) => (
            <p key={url}><a href={url} target="_blank" rel="noreferrer">{name} ↗</a> · {author} · Public domain / Wikimedia Commons</p>
          ))}
        </details>
      </section>
    </div>
  )
}
