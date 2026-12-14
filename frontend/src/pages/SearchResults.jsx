import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { Search, ArrowUpRight, BookOpen, ScrollText, Languages, GraduationCap, FileText, SlidersHorizontal, ChevronLeft, ChevronRight } from 'lucide-react'
import { useCopy } from '../mvp/copy'
import { useRemote } from '../mvp/api'

const TYPES = [
  { key: 'all', icon: Search, uz: 'Barchasi', ru: 'Все', en: 'All' },
  { key: 'monument', icon: ScrollText, uz: 'Yodgorliklar', ru: 'Памятники', en: 'Monuments' },
  { key: 'word', icon: Languages, uz: 'Lugʻat', ru: 'Словарь', en: 'Dictionary' },
  { key: 'book', icon: BookOpen, uz: 'Kitoblar', ru: 'Книги', en: 'Books' },
  { key: 'lesson', icon: GraduationCap, uz: 'Darslar', ru: 'Уроки', en: 'Lessons' },
  { key: 'work', icon: FileText, uz: 'Ilmiy ishlar', ru: 'Исследования', en: 'Research' },
]

const SORTS = [
  { key: 'relevance', uz: 'Moslik', ru: 'Соответствие', en: 'Relevance' },
  { key: 'title', uz: 'Nom', ru: 'Название', en: 'Title' },
  { key: 'newest', uz: 'Yangi', ru: 'Новые', en: 'Newest' },
  { key: 'oldest', uz: 'Qadimiy', ru: 'Старые', en: 'Oldest' },
]

export default function SearchResults() {
  const c = useCopy()
  const navigate = useNavigate()
  const [params, setParams] = useSearchParams()
  const query = (params.get('q') || '').trim()
  const type = params.get('type') || 'all'
  const page = Math.max(1, Number(params.get('page')) || 1)

  const apiParams = new URLSearchParams()
  apiParams.set('q', query)
  ;['type', 'language', 'script', 'topic', 'age', 'sort', 'year_min', 'year_max', 'page'].forEach(key => {
    const value = params.get(key)
    if (value) apiParams.set(key, value)
  })
  const remote = useRemote(query ? `/search/?${apiParams.toString()}` : null)
  const results = remote.data?.results || []
  const groups = remote.data?.groups || {}
  const facets = remote.data?.facets || {}
  const total = remote.data?.count ?? results.length
  const pages = remote.data?.pages ?? 0

  const update = (key, value) => {
    const next = new URLSearchParams(params)
    if (value) next.set(key, value)
    else next.delete(key)
    if (key !== 'page') next.delete('page')
    setParams(next, { replace: true })
  }
  const submit = event => {
    event.preventDefault()
    const value = new FormData(event.currentTarget).get('q')?.toString().trim()
    if (value) {
      const next = new URLSearchParams(params)
      next.set('q', value)
      next.delete('page')
      navigate(`/search?${next.toString()}`)
    }
  }
  const label = item => {
    const entry = TYPES.find(option => option.key === item.type)
    return entry ? c(entry.uz, entry.ru, entry.en) : item.type
  }
  const chip = option => <button key={option.key} type="button" className={type === option.key ? 'active' : ''}
    onClick={() => update('type', option.key === 'all' ? '' : option.key)}>
    <option.icon size={15} />{c(option.uz, option.ru, option.en)}
    <span>{option.key === 'all' ? (remote.data?.count ?? 0) : (groups[option.key] || 0)}</span>
  </button>

  return <div className="container meros-page search-page">
    <header className="meros-page-heading">
      <span className="meros-eyebrow">{c('YAGONA QIDIRUV', 'ЕДИНЫЙ ПОИСК', 'UNIFIED SEARCH')}</span>
      <h1>{query ? c('Qidiruv natijalari', 'Результаты поиска', 'Search results') : c('Nimani izlaymiz?', 'Что будем искать?', 'What are we looking for?')}</h1>
      <p>{query
        ? <>{c('Soʻrov', 'Запрос', 'Query')}: <strong>“{query}”</strong> · {remote.data ? <>{total} {c('natija', 'результатов', 'results')}</> : c('izlanmoqda…', 'поиск…', 'searching…')}</>
        : c('Yodgorlik matnlari, lugʻat, kitoblar, video darslar va ilmiy ishlar bir joyda.', 'Тексты памятников, словарь, книги, видеоуроки и исследования — в одном месте.', 'Monument texts, dictionary, books, video lessons and research in one place.')}</p>
      <form className="search-page-form" onSubmit={submit} role="search">
        <Search size={20} aria-hidden="true" />
        <input key={query} name="q" type="search" defaultValue={query} maxLength={150} required
          placeholder={c('Soʻz, ibora yoki muallif…', 'Слово, фраза или автор…', 'A word, phrase or author…')}
          aria-label={c('Qidiruv soʻzi', 'Поисковый запрос', 'Search query')} />
        <button className="btn btn-primary" type="submit">{c('Qidirish', 'Искать', 'Search')}</button>
      </form>
      <div className="corpus-search-examples">
        <span>{c('Sinab koʻring:', 'Попробуйте:', 'Try:')}</span>
        {['bodun', 'Kultegin', 'bitig', 'Toʻnyuquq'].map(word => <Link key={word} to={`/search?q=${encodeURIComponent(word)}`}>{word}</Link>)}
        <Link to="/corpus"><SlidersHorizontal size={13} />{c('Kengaytirilgan korpus qidiruvi', 'Расширенный поиск по корпусу', 'Advanced corpus search')}</Link>
      </div>
    </header>

    {query && <div className="search-type-tabs" role="group" aria-label={c('Natija turi', 'Тип результата', 'Result type')}>
      {TYPES.map(chip)}
    </div>}

    {query && <div className="search-filter-row" aria-label={c('Filtrlar', 'Фильтры', 'Filters')}>
      <label><span>{c('Til', 'Язык', 'Language')}</span>
        <select value={params.get('language') || ''} onChange={event => update('language', event.target.value)}>
          <option value="">{c('Barchasi', 'Все', 'All')}</option>
          {(facets.languages || []).map(value => <option key={value} value={value}>{value}</option>)}
        </select>
      </label>
      <label><span>{c('Yozuv', 'Письменность', 'Script')}</span>
        <select value={params.get('script') || ''} onChange={event => update('script', event.target.value)}>
          <option value="">{c('Barchasi', 'Все', 'All')}</option>
          {(facets.scripts || []).map(item => <option key={item.value} value={item.value}>{item.label}</option>)}
        </select>
      </label>
      <label><span>{c('Mavzu', 'Тема', 'Topic')}</span>
        <select value={params.get('topic') || ''} onChange={event => update('topic', event.target.value)}>
          <option value="">{c('Barchasi', 'Все', 'All')}</option>
          {(facets.topics || []).map(item => <option key={item.value} value={item.value}>{item.label}</option>)}
        </select>
      </label>
      <label><span>{c('Yosh', 'Возраст', 'Age')}</span>
        <select value={params.get('age') || ''} onChange={event => update('age', event.target.value)}>
          <option value="">{c('Barchasi', 'Все', 'All')}</option>
          {(facets.ages || []).map(item => <option key={item.value} value={item.value}>{item.label}</option>)}
        </select>
      </label>
      <label><span>{c('Saralash', 'Сортировка', 'Sort')}</span>
        <select value={params.get('sort') || 'relevance'} onChange={event => update('sort', event.target.value)}>
          {SORTS.map(item => <option key={item.key} value={item.key}>{c(item.uz, item.ru, item.en)}</option>)}
        </select>
      </label>
      {(params.get('language') || params.get('script') || params.get('topic') || params.get('age')) &&
        <button type="button" className="search-filter-reset" onClick={() => {
          const next = new URLSearchParams(params)
          ;['language', 'script', 'topic', 'age', 'page'].forEach(key => next.delete(key))
          setParams(next, { replace: true })
        }}>{c('Tozalash', 'Сбросить', 'Clear')}</button>}
    </div>}

    {remote.loading && <div className="search-skeleton" aria-live="polite">
      {[0, 1, 2].map(index => <div className="skeleton" key={index} style={{ height: 108, borderRadius: 18 }} />)}
    </div>}

    {remote.error && <div className="meros-empty" role="alert">
      <p>{c('Qidiruv vaqtincha ishlamadi. Birozdan soʻng qayta urinib koʻring.', 'Поиск временно недоступен. Попробуйте позже.', 'Search is temporarily unavailable. Try again shortly.')}</p>
    </div>}

    {!remote.loading && !remote.error && query && !results.length && <div className="meros-empty">
      <Search size={30} aria-hidden="true" />
      <h2>{c('Hech narsa topilmadi', 'Ничего не найдено', 'Nothing found')}</h2>
      <p>{c('Imlo variantini, filtrlarni yoki qisqaroq soʻzni sinab koʻring. Apostrof turlari avtomatik tenglashtiriladi.', 'Попробуйте другое написание, фильтры или более короткое слово. Варианты апострофа учитываются автоматически.', 'Try another spelling, fewer filters or a shorter word. Apostrophe variants are matched automatically.')}</p>
      <Link className="btn btn-outline" to="/guide">{c('Qidiruv boʻyicha qoʻllanma', 'Руководство по поиску', 'Search guide')}</Link>
    </div>}

    {!query && <div className="meros-empty">
      <Search size={30} aria-hidden="true" />
      <h2>{c('Qidiruv soʻzini kiriting', 'Введите запрос', 'Enter a search term')}</h2>
      <p>{c('Masalan: “bodun”, “Kultegin”, “bitig” yoki biror muallif nomi.', 'Например: «bodun», «Kultegin», «bitig» или имя автора.', 'For example: “bodun”, “Kultegin”, “bitig” or an author name.')}</p>
    </div>}

    {!!results.length && <ol className="search-results" start={(page - 1) * (remote.data?.page_size || 20) + 1}>
      {results.map(item => <li className="search-result" key={`${item.type}-${item.id}`}>
        <span className={`search-result-type ${item.type}`}>{label(item)}</span>
        <div>
          <h2><Link to={item.url}>{item.title}<ArrowUpRight size={16} /></Link></h2>
          {item.snippet && <p>{item.snippet}</p>}
          {item.meta && <span className="search-result-meta">{item.meta}</span>}
        </div>
      </li>)}
    </ol>}

    {pages > 1 && <nav className="search-pagination" aria-label={c('Sahifalar', 'Страницы', 'Pages')}>
      <button type="button" disabled={page <= 1} onClick={() => update('page', String(page - 1))}>
        <ChevronLeft size={16} />{c('Oldingi', 'Назад', 'Previous')}
      </button>
      <span>{page} / {pages}</span>
      <button type="button" disabled={page >= pages} onClick={() => update('page', String(page + 1))}>
        {c('Keyingi', 'Далее', 'Next')}<ChevronRight size={16} />
      </button>
    </nav>}

    {!!results.length && <p className="search-source-note">
      {c('Har bir natija manbasi va foydalanish sharti bilan bogʻlangan. Asl matn oʻzgartirilmaydi.',
        'Каждый результат связан с источником и условиями использования. Оригинальный текст не изменяется.',
        'Every result is linked to its source and reuse terms. Original texts are not altered.')}
    </p>}
  </div>
}
