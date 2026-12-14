import { useState } from 'react'
import {
  ArrowUpRight, Database, FileDown, Globe2, KeyRound, Layers3, RefreshCw,
} from 'lucide-react'
import { useCopy } from '../mvp/copy'
import { items, useRemote } from '../mvp/api'
import { PageHeading, Pagination, RemoteState } from '../mvp/components'
import Reveal from '../components/Reveal'

const ACCESS_ICONS = {
  open_api: Globe2,
  unofficial_endpoint: RefreshCw,
  file_import: FileDown,
  permission_required: KeyRound,
}

const FILTERS = [
  ['all', 'Barchasi', 'Все', 'All'],
  ['open_api', 'Ochiq API', 'Открытый API', 'Open API'],
  ['unofficial_endpoint', 'Veb-endpoint', 'Веб-эндпоинт', 'Web endpoint'],
  ['file_import', 'Fayl importi', 'Импорт файла', 'File import'],
  ['permission_required', 'Ruxsat bilan', 'По разрешению', 'By permission'],
]

export default function Sources() {
  const c = useCopy()
  const [page, setPage] = useState(1)
  const [filter, setFilter] = useState('all')
  const remote = useRemote(`/sources/?page=${page}`)
  const sources = items(remote.data)

  const corpusRemote = useRemote('/corpus-sources/?page_size=50&ordering=name')
  const corpusSources = items(corpusRemote.data)
  const visible = filter === 'all'
    ? corpusSources
    : corpusSources.filter(source => source.access === filter)

  return (
    <div className="container meros-page">
      <PageHeading
        eyebrow={c('OCHIQ ILMIY MANBALAR', 'ОТКРЫТЫЕ НАУЧНЫЕ ИСТОЧНИКИ', 'OPEN SCHOLARLY SOURCES')}
        title={c('Manbalar va tashqi korpuslar', 'Источники и внешние корпуса', 'Sources and external corpora')}
      >
        {c(
          'Turkiy yozma merosga aloqador kutubxonalar, lugʻatlar va rasmiy tashkilotlar. Har bir manba uchun ulanish turi, litsenziya va sinxronlash holati koʻrsatilgan.',
          'Библиотеки, словари и официальные организации, связанные с тюркским письменным наследием. Для каждого источника указаны тип подключения, лицензия и состояние синхронизации.',
          'Libraries, dictionaries and official organisations connected to the Turkic written heritage. Each source lists its access type, licence and sync status.',
        )}
      </PageHeading>

      <section className="xp-section" aria-labelledby="external-corpora">
        <div className="xp-section-head">
          <Reveal>
            <span className="xp-kicker">01 / {c('TASHQI KORPUSLAR', 'ВНЕШНИЕ КОРПУСА', 'EXTERNAL CORPORA')}</span>
            <h2 className="xp-display" id="external-corpora">
              {c('TDK va xalqaro turkiy tashkilotlar', 'TDK и международные тюркские организации', 'TDK and international Turkic organisations')}
            </h2>
          </Reveal>
          <Reveal delay={120}>
            <p>
              {c(
                'Ochiq API mavjud boʻlsa — avtomatik sinxronlash; boʻlmasa — yozma ruxsat asosida rasmiy fayl eksporti.',
                'Если открытый API доступен — автоматическая синхронизация; если нет — официальный экспорт файла по письменному разрешению.',
                'Where an open API exists we sync automatically; otherwise we import an official file export under written permission.',
              )}
            </p>
          </Reveal>
        </div>

        <Reveal className="xp-filters" role="group" aria-label={c('Ulanish turi', 'Тип подключения', 'Access type')} y={16}>
          {FILTERS.map(([key, uz, ru, en]) => (
            <button
              key={key}
              type="button"
              className={filter === key ? 'active' : ''}
              aria-pressed={filter === key}
              onClick={() => setFilter(key)}
            >
              {c(uz, ru, en)}
            </button>
          ))}
        </Reveal>

        <RemoteState remote={corpusRemote} empty={!visible.length}>
          <div className="xp-sources">
            {visible.map((source, index) => {
              const Icon = ACCESS_ICONS[source.access] || Database
              return (
                <Reveal as="article" className="xp-source-card" key={source.slug} delay={Math.min(index, 6) * 70} y={22}>
                  <div className="xp-source-head">
                    <span className="xp-source-icon"><Icon size={20} /></span>
                    <div>
                      <span className="xp-kicker">{source.kind_label}</span>
                      <h3>{source.name}</h3>
                      <p className="xp-source-org">{source.organization}</p>
                    </div>
                  </div>

                  <div className="xp-source-tags">
                    <span className={`xp-badge xp-badge--status-${source.status}`}>{source.status_label}</span>
                    <span className="xp-badge">{source.access_label}</span>
                    {source.language && <span className="xp-badge xp-badge--muted">{source.language}</span>}
                  </div>

                  {source.notes && <p className="xp-source-note">{source.notes}</p>}

                  <dl className="xp-source-meta">
                    <div>
                      <dt>{c('Yozuvlar', 'Записи', 'Entries')}</dt>
                      <dd>{source.entry_count?.toLocaleString?.() ?? source.entry_count}</dd>
                    </div>
                    <div>
                      <dt>{c('Litsenziya', 'Лицензия', 'Licence')}</dt>
                      <dd>{source.license || c('Kelishilmoqda', 'Согласовывается', 'Being agreed')}</dd>
                    </div>
                  </dl>

                  <div className="xp-source-links">
                    {source.url && (
                      <a href={source.url} target="_blank" rel="noopener noreferrer">
                        {c('Rasmiy sayt', 'Официальный сайт', 'Official site')}
                        <ArrowUpRight size={14} />
                      </a>
                    )}
                    {source.api_url && (
                      <a href={source.api_url} target="_blank" rel="noopener noreferrer">
                        API
                        <ArrowUpRight size={14} />
                      </a>
                    )}
                  </div>
                </Reveal>
              )
            })}
          </div>
        </RemoteState>

        <p className="meros-notice xp-source-disclaimer">
          {c(
            'Manba nomi va havolasi avtomatik import ulanganini anglatmaydi. TDK endpointi ommaviy boʻlsa-da, rasmiy API emas; matnlarni qayta nashr qilishdan oldin foydalanish shartlarini tekshiring.',
            'Название и ссылка источника не означают, что импорт подключён автоматически. Эндпоинт TDK публичный, но не официальный API; перед перепубликацией проверяйте условия использования.',
            'A source name and link do not mean import is connected. The TDK endpoint is public but not an official API; check the terms of use before republishing texts.',
          )}
        </p>
      </section>

      <section className="xp-section" aria-labelledby="linked-sources">
        <div className="xp-section-head">
          <Reveal>
            <span className="xp-kicker">02 / {c('BOGʻLANGAN MANBALAR', 'СВЯЗАННЫЕ ИСТОЧНИКИ', 'LINKED SOURCES')}</span>
            <h2 className="xp-display" id="linked-sources">
              {c('Kutubxonalar va ilmiy havolalar', 'Библиотеки и научные ссылки', 'Libraries and scholarly links')}
            </h2>
          </Reveal>
          <Reveal delay={120}>
            <p>
              {c(
                'Tahririyat tanlagan tashqi kutubxonalar, lugʻatlar va tadqiqot loyihalari.',
                'Внешние библиотеки, словари и исследовательские проекты, отобранные редакцией.',
                'External libraries, dictionaries and research projects selected by the editors.',
              )}
            </p>
          </Reveal>
        </div>

        <RemoteState remote={remote} empty={!sources.length}>
          <div className="meros-research-grid">
            {sources.map(source => (
              <article className="meros-work" key={source.id}>
                <h2>{source.title}</h2>
                <p>{source.description}</p>
                <a className="meros-text-link" href={source.url} target="_blank" rel="noopener noreferrer">
                  {c('Manbani ochish', 'Открыть источник', 'Open source')} <ArrowUpRight size={13} />
                </a>
              </article>
            ))}
          </div>
          <Pagination data={remote.data} page={page} setPage={setPage} />
        </RemoteState>
      </section>

      <section className="xp-section">
        <Reveal className="xp-source-how">
          <span className="xp-source-icon"><Layers3 size={20} /></span>
          <div>
            <h2>{c('Yangi manbani qanday ulaymiz?', 'Как подключить новый источник?', 'How do we connect a new source?')}</h2>
            <p>
              {c(
                '1) Manbani roʻyxatga oling: manage.py seed_corpus_sources. 2) TDK uchun sync_tdk_lexicon, tashkilot eksporti uchun import_corpus_lexicon buyrugʻini ishlating. 3) Yozuvlar manba va litsenziya bilan birga saqlanadi, nashrdan oldin tahririyat tekshiradi.',
                '1) Зарегистрируйте источник: manage.py seed_corpus_sources. 2) Для TDK используйте sync_tdk_lexicon, для экспорта организации — import_corpus_lexicon. 3) Записи сохраняются с источником и лицензией, перед публикацией их проверяет редакция.',
                '1) Register the source: manage.py seed_corpus_sources. 2) Use sync_tdk_lexicon for TDK, import_corpus_lexicon for an organisation export. 3) Records keep their source and licence, and editors review them before publication.',
              )}
            </p>
          </div>
        </Reveal>
      </section>
    </div>
  )
}
