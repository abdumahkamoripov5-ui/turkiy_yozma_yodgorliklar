import { Link } from 'react-router-dom'
import { ArrowUpRight } from 'lucide-react'
import { useCopy } from '../mvp/copy'

export default function Footer() {
  const c = useCopy()
  return (
    <footer className="site-footer" id="site-footer">
      <div className="container">
        <div className="foot-giant" aria-hidden="true">Turkiy Meros</div>
        <div className="foot-grid">
          <div className="foot-brand">
            <Link to="/" className="brand">
              <span className="brand-mark" aria-hidden="true">𐰋</span>
              <span className="brand-text">
                Turkiy Meros
                <small>VII–VIII · Digital Humanities</small>
              </span>
            </Link>
            <p>
              {c(
                'Asrlarni bogʻlaydigan matnlar. Dalillarga tayangan izlanishlar. Barchamizga tegishli meros.',
                'Тексты, соединяющие века. Исследования, основанные на источниках. Наследие, принадлежащее всем нам.',
                'Texts that connect centuries. Research grounded in evidence. A heritage we all share.',
              )}
            </p>
          </div>

          <div className="foot-col">
            <h3>{c('Korpusni oʻrganing', 'Исследуйте корпус', 'Explore the corpus')}</h3>
            <Link to="/monuments">{c('Yodgorliklar', 'Памятники', 'Monuments')}</Link>
            <Link to="/words">{c('Tarixiy lugʻat', 'Исторический словарь', 'Historical dictionary')}</Link>
            <Link to="/map">{c('Geografik xarita', 'Географическая карта', 'Geographical atlas')}</Link>
            <Link to="/timeline">{c('Vaqt shkalasi', 'Хронология', 'Timeline')}</Link>
            <Link to="/library">{c('Ochiq kitobxona', 'Открытая библиотека', 'Open library')}</Link>
            <Link to="/learn">{c('Video darslar', 'Видеоуроки', 'Video lessons')}</Link>
          </div>

          <div className="foot-col">
            <h3>{c('Tadqiqot uchun', 'Для исследователей', 'For researchers')}</h3>
            <Link to="/corpus">{c('Qidiruv va konkordans', 'Поиск и конкорданс', 'Search and concordance')}</Link>
            <Link to="/sources">{c('Ilmiy manbalar', 'Научные источники', 'Scholarly sources')}</Link>
            <Link to="/research">{c('Ilmiy ishlar', 'Научные работы', 'Research works')}</Link>
            <Link to="/search">{c('Yagona qidiruv', 'Единый поиск', 'Unified search')}</Link>
            <Link to="/quality">{c('Korpus sifati', 'Качество корпуса', 'Corpus quality')}</Link>
            <Link to="/submit">
              {c('Hissa qoʻshish', 'Внести вклад', 'Contribute')} <ArrowUpRight size={13} />
            </Link>
          </div>
        </div>

        <div className="foot-bottom">
          <span>© {new Date().getFullYear()} Turkiy Meros</span>
          <span>
            {c(
              'Har bir matnning manbasi va foydalanish shartlarini tekshiring.',
              'Проверяйте источник и условия использования каждого текста.',
              'Check each text’s source and reuse conditions.',
            )}
          </span>
          <Link to="/guide#citation">{c('Qanday iqtibos olinadi?', 'Как цитировать?', 'How to cite')}</Link>
        </div>
      </div>
    </footer>
  )
}
