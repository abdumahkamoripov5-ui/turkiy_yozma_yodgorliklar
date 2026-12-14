import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  ArrowRight, ArrowUpRight, BookOpen, Check, Compass, Download, Languages,
  Layers3, MapPin, Search, Sparkles,
} from 'lucide-react'
import { useCopy } from '../mvp/copy'
import { items, useRemote } from '../mvp/api'
import AnimatedNumber from '../components/AnimatedNumber'
import Reveal from '../components/Reveal'
import stele from '../assets/stones/kultegin.jpg'
import detail from '../assets/stones/kultegin-detail.jpg'
import bilge from '../assets/stones/bilge-khagan.jpg'

const MARQUEE = [
  ['𐰋𐰃𐱅𐰏', 'bitig — yozuv'],
  ['𐱅𐰇𐰼𐰰', 'türük — turk'],
  ['𐰴𐰍𐰣', 'qaγan — xoqon'],
  ['𐰋𐰓𐰤', 'bodun — xalq'],
  ['𐱅𐰭𐰼𐰃', 'täŋri — tangri'],
  ['𐰖𐰺𐰡', 'yarlıγ — farmon'],
]

export default function CorpusHome() {
  const c = useCopy()
  const navigate = useNavigate()
  const [query, setQuery] = useState('')
  const [field, setField] = useState('all')
  const [tab, setTab] = useState('all')
  const stage = useRef(null)
  const reduced = useRef(false)

  const stats = useRemote('/monuments/stats/?year_min=601&year_max=800')
  const words = useRemote('/words/?page_size=30&ordering=word')
  const books = useRemote('/books/?page_size=3')
  const lessons = useRemote('/lessons/?page_size=2')

  const wordList = items(words.data)
  const dailyWord = wordList.length ? wordList[new Date().getDate() % wordList.length] : null
  const newBooks = items(books.data)
  const newLessons = items(lessons.data)
  const total = stats.data?.total
  const totalLines = stats.data?.totalLines

  useEffect(() => {
    reduced.current = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  }, [])

  const onMove = event => {
    if (reduced.current || !stage.current) return
    const box = stage.current.getBoundingClientRect()
    stage.current.style.setProperty('--px', ((event.clientX - box.left) / box.width - 0.5).toFixed(3))
    stage.current.style.setProperty('--py', ((event.clientY - box.top) / box.height - 0.5).toFixed(3))
  }
  const onLeave = () => {
    if (!stage.current) return
    stage.current.style.setProperty('--px', '0')
    stage.current.style.setProperty('--py', '0')
  }

  const search = event => {
    event.preventDefault()
    if (!query.trim()) return
    navigate(`/search?${new URLSearchParams({ q: query.trim(), ...(field === 'all' ? {} : { type: field }) })}`)
  }

  const collections = [
    {
      title: c('Kultegin bitiktoshi', 'Стела Кюль-тегина', 'Kül Tigin inscription'),
      year: '732',
      place: c('Oʻrxun vodiysi, Moʻgʻuliston', 'Долина Орхона, Монголия', 'Orkhon Valley, Mongolia'),
      image: stele,
      search: 'Kültigin',
      kind: 'orkhon',
      note: c('Tarixning toshga bitilgan ovozi', 'Голос истории, высеченный в камне', 'A voice of history, carved in stone'),
    },
    {
      title: c('Bilga xoqon bitiktoshi', 'Стела Бильге-кагана', 'Bilge Qaghan inscription'),
      year: '735',
      place: c('Oʻrxun vodiysi, Moʻgʻuliston', 'Долина Орхона, Монголия', 'Orkhon Valley, Mongolia'),
      image: bilge,
      search: 'Bilge',
      kind: 'orkhon',
      note: c('Xoqonlik xotirasi va yozma merosi', 'Память и письменное наследие каганата', 'The written memory of a khaganate'),
    },
    {
      title: c('Toʻnyuquq bitiktoshi', 'Стела Тоньюкука', 'Tonyukuk inscription'),
      year: '716–734',
      place: c('Bayn Tsokto, Moʻgʻuliston', 'Байн-Цокто, Монголия', 'Bayn Tsokto, Mongolia'),
      image: null,
      pending: true,
      search: 'nyuquq',
      kind: 'tonyukuk',
      note: c('Davlat arbobining tarixiy hikoyasi', 'Исторический рассказ государственного деятеля', 'A statesman’s historical narrative'),
    },
  ]

  const cards = tab === 'all' ? collections : collections.filter(item => item.kind === tab)

  const tools = [
    {
      icon: Search,
      title: c('Korpus qidiruvi', 'Поиск в корпусе', 'Corpus search'),
      text: c('Soʻz va iboralarni kontekstda toping. Davr, hudud va yozuv boʻyicha saralang.', 'Находите слова и фразы в контексте. Фильтруйте по периоду, региону и письму.', 'Find words and phrases in context. Filter by period, region and script.'),
      to: '/corpus',
      code: '01',
    },
    {
      icon: Languages,
      title: c('Tarixiy lugʻat', 'Исторический словарь', 'Historical dictionary'),
      text: c('Shakl, talaffuz, maʼno va bugungi turkiy tillardagi muqobillarni oʻrganing.', 'Изучайте формы, произношение, значения и современные тюркские соответствия.', 'Explore forms, pronunciation, meanings and modern Turkic equivalents.'),
      to: '/words',
      code: '02',
    },
    {
      icon: Layers3,
      title: c('Parallel oʻqish', 'Параллельное чтение', 'Parallel reading'),
      text: c('Asl yozuv, transliteratsiya va tarjimani satrma-satr yonma-yon oʻqing.', 'Сопоставляйте оригинал, транслитерацию и перевод строка за строкой.', 'Read the original, transliteration and translation together, line by line.'),
      to: '/monuments',
      code: '03',
    },
    {
      icon: Compass,
      title: c('Xarita va vaqt', 'Карта и время', 'Place and time'),
      text: c('Yozma yodgorliklarning geografiyasi va tarixiy ketma-ketligini kashf eting.', 'Откройте географию и хронологию письменных памятников.', 'Discover the geography and historical sequence of written monuments.'),
      to: '/map',
      code: '04',
    },
  ]

  return (
    <div className="xp-home">
      <section className="xp-hero">
        <div className="container xp-hero-grid">
          <div className="xp-hero-copy">
            <span className="xp-kicker">
              {c('VII–VIII asrlar · raqamli ilmiy korpus', 'VII–VIII века · цифровой научный корпус', '7th–8th centuries · a digital scholarly corpus')}
            </span>

            <h1 className="xp-hero-title">
              <span className="xp-line">{c('Toshga bitilgan', 'Высеченная в камне', 'Carved in stone')}</span>
              <span className="xp-line"><em>{c('tarix. Tirik meros.', 'история. Живое наследие.', 'history. A living heritage.')}</em></span>
            </h1>

            <p className="xp-hero-lead">
              {c(
                'VII–VIII asrlardagi turkiy yozma yodgorliklar. Asl bitiklardan soʻz maʼnosigacha — merosimizni oʻqing, qiyoslang va tadqiq eting.',
                'Тюркские письменные памятники VII–VIII веков. От оригинальных надписей до значений слов — читайте, сравнивайте и исследуйте.',
                'Turkic written monuments of the 7th–8th centuries. From original inscriptions to the meaning of a word — read, compare and research our shared heritage.',
              )}
            </p>

            <form className="xp-search" onSubmit={search} role="search">
              <Search size={21} aria-hidden="true" />
              <input
                type="search"
                maxLength={150}
                required
                value={query}
                onChange={event => setQuery(event.target.value)}
                placeholder={c('Soʻz, ibora yoki tarixiy atama…', 'Слово, фраза или исторический термин…', 'A word, phrase or historical term…')}
                aria-label={c('Qidiruv soʻzi', 'Поисковый запрос', 'Search query')}
              />
              <select value={field} onChange={event => setField(event.target.value)} aria-label={c('Material turi', 'Тип материала', 'Material type')}>
                <option value="all">{c('Barchasi', 'Всё', 'Everything')}</option>
                <option value="monument">{c('Yodgorliklar', 'Памятники', 'Monuments')}</option>
                <option value="word">{c('Lugʻat', 'Словарь', 'Dictionary')}</option>
                <option value="book">{c('Kitoblar', 'Книги', 'Books')}</option>
                <option value="lesson">{c('Darslar', 'Уроки', 'Lessons')}</option>
              </select>
              <button className="btn btn-primary" type="submit">
                {c('Qidirish', 'Найти', 'Search')}
                <ArrowRight size={17} />
              </button>
            </form>

            <div className="xp-try">
              <span>{c('Sinab koʻring:', 'Попробуйте:', 'Try:')}</span>
              {['täŋri', 'bodun', 'qaγan', 'bitig'].map(word => (
                <Link key={word} to={`/corpus?q=${encodeURIComponent(word)}&year_min=601&year_max=800`}>
                  {word}
                </Link>
              ))}
            </div>

            <div className="xp-hero-actions">
              <Link to="/monuments?year_min=601&year_max=800" className="btn btn-primary">
                {c('Yodgorliklarni oʻrganish', 'Исследовать памятники', 'Explore the monuments')}
                <ArrowUpRight size={17} />
              </Link>
              <Link to="/guide" className="xp-link">
                <BookOpen size={16} />
                {c('Qayerdan boshlayman?', 'С чего начать?', 'Where do I begin?')}
              </Link>
            </div>

            <div className="xp-hero-meta">
              <div>
                <strong>{total ? <AnimatedNumber value={total} /> : 'VII–VIII'}</strong>
                <span>{c('korpusdagi yodgorlik', 'памятников в корпусе', 'monuments in the corpus')}</span>
              </div>
              <div>
                <strong>{totalLines ? <AnimatedNumber value={totalLines} /> : '3'}</strong>
                <span>{c('transliteratsiyali satr', 'строк с транслитерацией', 'transliterated lines')}</span>
              </div>
              <div>
                <strong>UZ · RU · EN</strong>
                <span>{c('koʻp tilli interfeys', 'многоязычный интерфейс', 'multilingual interface')}</span>
              </div>
            </div>
          </div>

          <div className="xp-hero-stage" ref={stage} onMouseMove={onMove} onMouseLeave={onLeave}>
            <span className="xp-halo" aria-hidden="true" />
            <div className="xp-orbit" aria-hidden="true"><span className="xp-orbit-ring" /></div>

            <figure className="xp-portrait">
              <img
                src={stele}
                width="1200"
                height="1600"
                fetchPriority="high"
                alt={c('Kultegin bitiktoshining muzeydagi fotosurati', 'Фотография стелы Кюль-тегина в музее', 'Museum photograph of the Kül Tigin stele')}
              />
              <figcaption>
                <span>01 / {c('OʻRXUN BITIKLARI', 'ОРХОНСКИЕ НАДПИСИ', 'ORKHON INSCRIPTIONS')}</span>
                <strong>{c('Kultegin bitiktoshi', 'Стела Кюль-тегина', 'Kül Tigin inscription')}</strong>
                <span><MapPin size={12} />{c('Moʻgʻuliston', 'Монголия', 'Mongolia')}<b>732</b></span>
              </figcaption>
            </figure>

            <div className="xp-chip xp-chip--a" aria-hidden="true">
              <small>{c('BITIKLAR', 'НАДПИСИ', 'INSCRIPTIONS')}</small>
              <strong>𐰋𐰃𐱅𐰏 · bitig</strong>
            </div>
            <div className="xp-chip xp-chip--b" aria-hidden="true">
              <small>{c('MANBA', 'ИСТОЧНИК', 'SOURCE')}</small>
              <strong>Thomsen, 1896</strong>
            </div>
          </div>
        </div>
        <span className="xp-scroll-cue" aria-hidden="true">{c('Pastga', 'Вниз', 'Scroll')}</span>
      </section>

      <div className="xp-marquee" aria-hidden="true">
        <div className="xp-marquee-track">
          {[0, 1].map(copy => (
            <span key={copy}>
              {MARQUEE.map(([rune, gloss]) => (
                <span key={`${copy}-${rune}`}><i>{rune}</i>{gloss}</span>
              ))}
            </span>
          ))}
        </div>
      </div>

      <section className="container xp-section" aria-label={c('Korpus raqamlarda', 'Корпус в цифрах', 'The corpus in numbers')}>
        <Reveal className="xp-stats">
          <div className="xp-stat">
            <BookOpen size={20} />
            <strong>{total ? <AnimatedNumber value={total} /> : '—'}</strong>
            <span>{c('yodgorlik va bitik', 'памятников и надписей', 'monuments and inscriptions')}</span>
          </div>
          <div className="xp-stat">
            <Layers3 size={20} />
            <strong>{totalLines ? <AnimatedNumber value={totalLines} /> : '—'}</strong>
            <span>{c('transliteratsiyali satr', 'строк с транслитерацией', 'transliterated lines')}</span>
          </div>
          <div className="xp-stat">
            <Languages size={20} />
            <strong>7</strong>
            <span>{c('tilda interfeys va tarjimalar', 'языков интерфейса и переводов', 'interface languages and translations')}</span>
          </div>
          <div className="xp-stat">
            <Download size={20} />
            <strong>CSV · JSON</strong>
            <span>{c('ochiq tadqiqot eksporti', 'открытый экспорт для исследований', 'open research exports')}</span>
          </div>
        </Reveal>
      </section>

      <section className="xp-breath" aria-label={c('Sokin tanaffus', 'Тихая пауза', 'A quiet pause')}>
        <Reveal>
          <blockquote>
            «{c('Har bir bitik —', 'Каждая надпись —', 'Every inscription is')} <em>{c('ming yillik suhbat.', 'тысячелетний разговор.', 'a thousand-year conversation.')}</em>»
          </blockquote>
          <p>{c('Tosh ham, soʻz ham eskiradi. Maʼno esa davom etadi.', 'Камень и слово стареют. Смысл продолжается.', 'Stone and word grow old. Meaning endures.')}</p>
        </Reveal>
      </section>

      <section className="container xp-section" id="collections">
        <div className="xp-section-head">
          <Reveal>
            <span className="xp-kicker">01 / {c('ASL MANBALARGA QAYTAMIZ', 'ВОЗВРАЩАЯСЬ К ИСТОЧНИКАМ', 'BACK TO THE ORIGINAL SOURCES')}</span>
            <h2 className="xp-display">{c('Asrlar osha soʻzlayotgan bitiklar', 'Надписи, говорящие сквозь века', 'Inscriptions that speak across centuries')}</h2>
          </Reveal>
          <Reveal delay={120}>
            <Link to="/monuments?year_min=601&year_max=800" className="xp-link">
              {c('Barcha yodgorliklar', 'Все памятники', 'All monuments')}
              <ArrowUpRight size={16} />
            </Link>
          </Reveal>
        </div>

        <Reveal className="xp-tabs" role="group" aria-label={c('Toʻplam filtri', 'Фильтр коллекций', 'Collection filter')}>
          {[
            ['all', c('Barcha yodgorliklar', 'Все памятники', 'All monuments')],
            ['orkhon', c('Oʻrxun vodiysi', 'Долина Орхона', 'Orkhon Valley')],
            ['tonyukuk', c('Toʻnyuquq majmuasi', 'Комплекс Тоньюкука', 'Tonyukuk complex')],
          ].map(([key, label]) => (
            <button key={key} type="button" aria-pressed={tab === key} className={tab === key ? 'active' : ''} onClick={() => setTab(key)}>
              {label}
            </button>
          ))}
        </Reveal>

        <div className="xp-stones">
          {cards.map((item, index) => (
            <Reveal key={item.search} delay={index * 110} as="article" className="xp-stone-wrap" y={32}>
              <Link className="xp-stone" to={item.pending ? '/quality' : `/monuments?search=${encodeURIComponent(item.search)}&year_min=601&year_max=800`}>
                <div className="xp-stone-media">
                  {item.image ? (
                    <img src={item.image} alt={item.title} loading="lazy" />
                  ) : (
                    <span className="xp-rune-poster">𐱅𐰇𐰼𐰰<br />𐰋𐰃𐱅𐰏<small>{c('BITIKLAR MAJMUASI', 'КОМПЛЕКС НАДПИСЕЙ', 'INSCRIPTION COMPLEX')}</small></span>
                  )}
                  <span className="xp-stone-year">{item.year}</span>
                  <span className="xp-stone-arrow"><ArrowUpRight size={18} /></span>
                </div>
                <div className="xp-stone-body">
                  <span className="xp-kicker">{c('QADIMGI TURKIY · RUNIK', 'ДРЕВНЕТЮРКСКИЙ · РУНИЧЕСКОЕ', 'OLD TURKIC · RUNIC')}</span>
                  <h3>{item.title}</h3>
                  <p>{item.note}</p>
                  <span className="xp-stone-place"><MapPin size={12} />{item.place}</span>
                </div>
              </Link>
            </Reveal>
          ))}
        </div>
      </section>

      <section className="xp-section">
        <div className="container">
          <div className="xp-section-head">
            <Reveal>
              <span className="xp-kicker">02 / {c('TADQIQOT UCHUN YARATILGAN', 'СОЗДАНО ДЛЯ ИССЛЕДОВАНИЙ', 'BUILT FOR RESEARCH')}</span>
              <h2 className="xp-display">{c('Bir savoldan yangi kashfiyotgacha', 'От вопроса к новому открытию', 'From a question to a new discovery')}</h2>
            </Reveal>
            <Reveal delay={120}>
              <p>{c('Matnni topish, tushunish va dalilga aylantirish uchun kerakli vositalar.', 'Инструменты для поиска, понимания и исследования текста.', 'The tools to find a text, understand it and follow the evidence.')}</p>
            </Reveal>
          </div>

          <div className="xp-tools">
            {tools.map(({ icon: Icon, title, text, to, code }, index) => (
              <Reveal key={code} delay={index * 90} as="div" y={22}>
                <Link to={to} className="xp-tool">
                  <div className="xp-tool-top">
                    <span className="xp-tool-icon"><Icon size={22} /></span>
                    <span>{code}</span>
                  </div>
                  <h3>{title}<ArrowUpRight size={18} /></h3>
                  <p>{text}</p>
                </Link>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      <section className="container xp-section">
        <div className="xp-daily">
          <Reveal className="xp-word-card">
            <span className="xp-kicker">{c('KUN SOʻZI · HAR KUNI YANGI KASHFIYOT', 'СЛОВО ДНЯ · НОВОЕ ОТКРЫТИЕ КАЖДЫЙ ДЕНЬ', 'WORD OF THE DAY · A NEW DISCOVERY DAILY')}</span>
            <h2>{dailyWord ? <Link to={`/words/${dailyWord.id}`}>{dailyWord.word}</Link> : c('Lugʻat', 'Словарь', 'Dictionary')}</h2>
            <p>
              {dailyWord
                ? dailyWord.meaning
                : c('Tarixiy soʻzning maʼnosi, misoli va manbasini lugʻatda oʻrganing.', 'Изучайте значение, примеры и источник исторического слова в словаре.', 'Explore a historical word’s meaning, example and source in the dictionary.')}
            </p>
            <div className="xp-word-actions">
              <Link className="btn btn-primary" to={dailyWord ? `/words/${dailyWord.id}` : '/words'}>
                {c('Soʻz sahifasi', 'Страница слова', 'Open the word')}
                <ArrowUpRight size={16} />
              </Link>
              <Link className="xp-link" to="/words">
                {c('Butun lugʻat', 'Весь словарь', 'Full dictionary')}
                <ArrowRight size={15} />
              </Link>
            </div>
          </Reveal>

          <Reveal className="xp-new" delay={120}>
            <div className="xp-new-group">
              <span className="xp-kicker">{c('YANGI KITOBLAR', 'НОВЫЕ КНИГИ', 'NEW BOOKS')}</span>
              {(newBooks.length ? newBooks : [{ id: '', title: c('Ochiq kitobxona', 'Открытая библиотека', 'Open library'), author: c('Elektron nashrlar', 'Электронные издания', 'Digital editions') }]).map(book => (
                <Link className="xp-new-item" key={`book-${book.id}`} to={book.id ? `/library/${book.id}` : '/library'}>
                  <span><strong>{book.title}</strong><small>{book.author}</small></span>
                  <ArrowUpRight size={16} />
                </Link>
              ))}
            </div>
            <div className="xp-new-group">
              <span className="xp-kicker">{c('VIDEO DARSLAR', 'ВИДЕОУРОКИ', 'VIDEO LESSONS')}</span>
              {(newLessons.length ? newLessons : [{ id: '', title: c('Yosh kashfiyotchilar uchun', 'Для юных исследователей', 'For young explorers'), series: c('Taʼlim boʻlimi', 'Раздел обучения', 'Learning section') }]).map(lesson => (
                <Link className="xp-new-item" key={`lesson-${lesson.id}`} to={lesson.id ? `/learn/${lesson.id}` : '/learn'}>
                  <span><strong>{lesson.title}</strong><small>{lesson.series || c('Video dars', 'Видеоурок', 'Video lesson')}</small></span>
                  <ArrowUpRight size={16} />
                </Link>
              ))}
            </div>
          </Reveal>
        </div>
      </section>

      <section className="container xp-section">
        <div className="xp-reading">
          <Reveal as="figure" className="xp-reading-media" y={30}>
            <img src={detail} alt={c('Kultegin bitiktoshidagi runik yozuv tafsiloti', 'Фрагмент рунической надписи на стеле Кюль-тегина', 'Detail of the runic inscription on the Kül Tigin stele')} loading="lazy" />
            <figcaption>{c('ASL BITIK · KULTEGIN', 'ОРИГИНАЛ · КЮЛЬ-ТЕГИН', 'ORIGINAL · KÜL TIGIN')}</figcaption>
          </Reveal>
          <Reveal className="xp-reading-copy" delay={100}>
            <span className="xp-kicker">03 / {c('MATNNING ICHIGA KIRING', 'ПОГРУЗИТЕСЬ В ТЕКСТ', 'GO DEEPER INTO THE TEXT')}</span>
            <h2 className="xp-display">{c('Bir satr. Uch nigoh.', 'Одна строка. Три взгляда.', 'One line. Three perspectives.')}</h2>
            <p className="xp-copy">
              {c(
                'Asl yozuvni koʻring. Transliteratsiyani oʻqing. Tarjima bilan qiyoslang. Har bir satrning doimiy havolasi orqali ilmiy dalilga qayting.',
                'Изучайте оригинал, читайте транслитерацию, сравнивайте перевод. Возвращайтесь к источнику по постоянной ссылке на строку.',
                'Examine the original. Read the transliteration. Compare the translation. Return to the evidence through a permanent link to each line.',
              )}
            </p>
            <ul>
              {[
                c('Satrma-satr moslashtirilgan matnlar', 'Построчное сопоставление текстов', 'Line-by-line aligned texts'),
                c('Nashr va manbaga bogʻlangan izohlar', 'Примечания с указанием издания', 'Notes linked to editions and sources'),
                c('Iqtibos va eksport vositalari', 'Цитирование и экспорт', 'Citation and export tools'),
              ].map(text => <li key={text}><Check size={16} />{text}</li>)}
            </ul>
            <Link to="/monuments?year_min=601&year_max=800" className="btn btn-outline">
              {c('Matnlarni oʻqishga oʻtish', 'Перейти к чтению', 'Start reading')}
              <ArrowRight size={17} />
            </Link>
          </Reveal>
        </div>
      </section>

      <section className="container xp-section">
        <Reveal className="xp-cta">
          <div className="xp-cta-copy">
            <span className="xp-kicker"><Sparkles size={13} />{c('MEROS — BIRGALIKDAGI MASʼULIYAT', 'НАСЛЕДИЕ — ОБЩАЯ ОТВЕТСТВЕННОСТЬ', 'HERITAGE IS A SHARED RESPONSIBILITY')}</span>
            <h2 className="xp-display">{c('Bilimingiz merosni boyitsin.', 'Ваши знания обогащают наследие.', 'Let your knowledge enrich our heritage.')}</h2>
            <p className="xp-copy">
              {c(
                'Filolog, tarixchi yoki tadqiqotchimisiz? Manbali tuzatish yoki yangi oʻqish taklif qiling. Materiallar tahririy tekshiruvdan keyin eʼlon qilinadi.',
                'Филолог, историк или исследователь? Предложите исправление или прочтение с источником. Материалы публикуются после редакционной проверки.',
                'A philologist, historian or researcher? Contribute a sourced correction or reading. Materials are published after editorial review.',
              )}
            </p>
          </div>
          <Link to="/submit" className="btn btn-primary">
            {c('Hissa qoʻshish', 'Внести вклад', 'Contribute')}
            <ArrowUpRight size={17} />
          </Link>
        </Reveal>
      </section>
    </div>
  )
}
