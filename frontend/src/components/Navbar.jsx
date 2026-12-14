import { useEffect, useRef, useState } from 'react'
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom'
import {
  ArrowUpRight, BookOpen, Globe2, Library, LogOut, Menu, Moon, Search,
  Sun, X, Compass, Languages,
} from 'lucide-react'
import { useApp } from '../context/AppContext'
import { useCopy } from '../mvp/copy'
import { LANGUAGE_NAMES } from '../locale-additions'

const LINKS = [
  ['/monuments', 'Yodgorliklar', 'Памятники', 'Monuments'],
  ['/corpus', 'Korpus qidiruvi', 'Поиск в корпусе', 'Corpus search'],
  ['/words', 'Tarixiy lugʻat', 'Исторический словарь', 'Dictionary'],
  ['/map', 'Xarita', 'Карта', 'Map'],
  ['/tools', 'Tadqiqot', 'Исследования', 'Research'],
]

const MORE_LINKS = [
  ['/timeline', 'Vaqt shkalasi', 'Хронология', 'Timeline'],
  ['/library', 'Kitobxona', 'Библиотека', 'Library'],
  ['/learn', 'Video darslar', 'Видеоуроки', 'Video lessons'],
  ['/research', 'Ilmiy ishlar', 'Научные работы', 'Research works'],
  ['/sources', 'Manbalar', 'Источники', 'Sources'],
  ['/guide', 'Qoʻllanma', 'Руководство', 'Guide'],
]

const SUGGESTIONS = [
  { to: '/search', icon: Search, title: 'Yagona qidiruv', hint: 'Barcha materiallar boʻylab' },
  { to: '/corpus', icon: Compass, title: 'Konkordans', hint: 'Soʻz kontekstda' },
  { to: '/words', icon: Languages, title: 'Tarixiy lugʻat', hint: 'Maʼno va talaffuz' },
  { to: '/library', icon: Library, title: 'Ochiq kitobxona', hint: 'Elektron nashrlar' },
]

export default function Navbar() {
  const { theme, toggleTheme, lang, changeLang, user, logout, t } = useApp()
  const c = useCopy()
  const navigate = useNavigate()
  const location = useLocation()
  const [open, setOpen] = useState(false)
  const [palette, setPalette] = useState(false)
  const [query, setQuery] = useState('')
  const inputRef = useRef(null)

  useEffect(() => { setOpen(false); setPalette(false) }, [location.pathname, location.search])

  useEffect(() => {
    document.body.style.overflow = open || palette ? 'hidden' : ''
    return () => { document.body.style.overflow = '' }
  }, [open, palette])

  useEffect(() => {
    const onKey = event => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault()
        setPalette(value => !value)
      }
      if (event.key === 'Escape') { setPalette(false); setOpen(false) }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  useEffect(() => {
    if (!palette) return undefined
    const timer = setTimeout(() => inputRef.current?.focus(), 40)
    return () => clearTimeout(timer)
  }, [palette])

  const submitSearch = event => {
    event.preventDefault()
    const value = query.trim()
    if (!value) return
    navigate(`/search?q=${encodeURIComponent(value)}`)
    setPalette(false)
    setQuery('')
  }

  const languages = Object.entries(LANGUAGE_NAMES)

  return <>
    <a href="#main-content" className="skip-link">
      {c('Asosiy mazmunga oʻtish', 'Перейти к содержимому', 'Skip to content')}
    </a>

    <div className="site-ribbon">
      <div className="container">
        <span>
          <i className="ribbon-rune" aria-hidden="true">𐰋𐰃𐱅𐰏</i>
          {c('VII–VIII asrlar · raqamli ilmiy korpus', 'VII–VIII века · цифровой научный корпус', '7th–8th centuries · a digital scholarly corpus')}
        </span>
        <Link to="/guide">
          {c('Foydalanish qoʻllanmasi', 'Руководство', 'Corpus guide')}
          <ArrowUpRight size={11} />
        </Link>
      </div>
    </div>

    <header className="site-nav">
      <div className="container site-nav-inner">
        <Link to="/" className="brand" aria-label="Turkiy Meros — bosh sahifa">
          <span className="brand-mark" aria-hidden="true">𐰋</span>
          <span className="brand-text">
            Turkiy Meros
            <small>{c('Turkiy yozma yodgorliklar', 'Тюркские письменные памятники', 'Turkic written monuments')}</small>
          </span>
        </Link>

        <nav className="nav-links" aria-label={c('Asosiy menyu', 'Главное меню', 'Main navigation')}>
          {LINKS.map(([to, uz, ru, en]) => (
            <NavLink key={to} to={to}>{c(uz, ru, en)}</NavLink>
          ))}
        </nav>

        <div className="nav-actions">
          <button
            type="button"
            className="nav-search-trigger"
            onClick={() => setPalette(true)}
            aria-label={c('Qidirish', 'Поиск', 'Search')}
            aria-keyshortcuts="Control+K"
          >
            <Search size={16} />
            <span>{c('Qidirish', 'Поиск', 'Search')}</span>
            <kbd>Ctrl K</kbd>
          </button>

          <label className="nav-lang">
            <Globe2 size={14} />
            <select
              data-language-select
              value={lang}
              onChange={event => changeLang(event.target.value)}
              aria-label={c('Til', 'Язык', 'Language')}
            >
              {languages.map(([code, name]) => (
                <option key={code} value={code}>{code.toUpperCase()} · {name}</option>
              ))}
            </select>
          </label>

          <button
            type="button"
            className="nav-icon"
            onClick={toggleTheme}
            aria-label={c('Rang rejimini almashtirish', 'Сменить тему', 'Toggle colour theme')}
          >
            {theme === 'dark' ? <Sun size={17} /> : <Moon size={17} />}
          </button>

          {user ? (
            <>
              <Link to="/saved" className="nav-account">
                <BookOpen size={15} />
                <span>{c('Daftarim', 'Блокнот', 'Notebook')}</span>
              </Link>
              <button
                type="button"
                className="nav-icon"
                onClick={logout}
                aria-label={c('Hisobdan chiqish', 'Выйти', 'Sign out')}
                title={c('Chiqish', 'Выйти', 'Sign out')}
              >
                <LogOut size={16} />
              </button>
            </>
          ) : (
            <Link to="/login" className="nav-account">
              <span>{c('Kirish', 'Войти', 'Sign in')}</span>
              <ArrowUpRight size={15} />
            </Link>
          )}

          <button
            type="button"
            className="nav-icon nav-burger"
            aria-expanded={open}
            aria-controls="mobile-navigation"
            aria-label={c('Menyu', 'Меню', 'Menu')}
            onClick={() => setOpen(value => !value)}
          >
            {open ? <X size={18} /> : <Menu size={18} />}
          </button>
        </div>
      </div>
    </header>

    {open && (
      <div className="nav-drawer" id="mobile-navigation" role="dialog" aria-modal="true" aria-label={c('Mobil menyu', 'Мобильное меню', 'Mobile navigation')}>
        <div className="nav-drawer-top">
          <Link to="/" className="brand">
            <span className="brand-mark" aria-hidden="true">𐰋</span>
            <span className="brand-text">Turkiy Meros<small>{c('VII–VIII asrlar', 'VII–VIII века', '7th–8th centuries')}</small></span>
          </Link>
          <button type="button" className="nav-icon" onClick={() => setOpen(false)} aria-label={c('Yopish', 'Закрыть', 'Close')}>
            <X size={18} />
          </button>
        </div>
        <nav className="nav-drawer-links">
          {LINKS.map(([to, uz, ru, en]) => (
            <NavLink key={to} to={to}>{c(uz, ru, en)}<ArrowUpRight size={18} /></NavLink>
          ))}
          {MORE_LINKS.map(([to, uz, ru, en]) => (
            <NavLink key={to} to={to}>{c(uz, ru, en)}<ArrowUpRight size={18} /></NavLink>
          ))}
        </nav>
        <div className="nav-drawer-foot">
          <label className="nav-lang">
            <Globe2 size={14} />
            <select data-language-select value={lang} onChange={event => changeLang(event.target.value)} aria-label={c('Til', 'Язык', 'Language')}>
              {languages.map(([code, name]) => <option key={code} value={code}>{code.toUpperCase()} · {name}</option>)}
            </select>
          </label>
          {!user && <Link to="/login" className="nav-account">{t('nav_login')}<ArrowUpRight size={15} /></Link>}
        </div>
      </div>
    )}

    {palette && (
      <div className="nav-scrim" onMouseDown={event => { if (event.target === event.currentTarget) setPalette(false) }}>
        <div className="nav-palette" role="dialog" aria-modal="true" aria-label={c('Korpusdan qidirish', 'Поиск по корпусу', 'Search the corpus')}>
          <form onSubmit={submitSearch}>
            <Search size={20} />
            <input
              ref={inputRef}
              type="search"
              value={query}
              onChange={event => setQuery(event.target.value)}
              maxLength={150}
              placeholder={c('Soʻz, yodgorlik yoki atama…', 'Слово, памятник или термин…', 'A word, monument or term…')}
              aria-label={c('Qidiruv soʻzi', 'Поисковый запрос', 'Search query')}
            />
            <button type="button" className="nav-icon" onClick={() => setPalette(false)} aria-label={c('Yopish', 'Закрыть', 'Close')}>
              <X size={16} />
            </button>
          </form>
          <div className="nav-palette-hint">
            <span>{c('Yagona qidiruv yodgorlik, lugʻat, kitob va darslarni qamraydi.', 'Единый поиск охватывает памятники, словарь, книги и уроки.', 'Unified search covers monuments, dictionary, books and lessons.')}</span>
            <kbd>Esc</kbd>
          </div>
          <div className="nav-suggestions">
            {SUGGESTIONS.map(({ to, icon: Icon, title, hint }) => (
              <Link key={to} to={to} onClick={() => setPalette(false)}>
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: 10 }}>
                  <Icon size={16} /> {title}
                </span>
                <span>{hint}</span>
              </Link>
            ))}
          </div>
        </div>
      </div>
    )}
  </>
}
