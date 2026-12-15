import { translateMvp as tr } from '../mvp/locale'
import { useMerosLocale } from '../mvp/useLocale'
import { useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api, errorMessage, stored, useRemote } from '../mvp/api'
import { PageHeading, RemoteState, SaveButton } from '../mvp/components'

export default function Lesson() {
  useMerosLocale()
  const { id } = useParams()
  const remote = useRemote(`/lessons/${id}/`)
  return <div className="container meros-page"><RemoteState remote={remote}>{remote.data && <LessonContent key={id} lesson={remote.data} />}</RemoteState></div>
}

function LessonContent({ lesson }) {
  useMerosLocale()
  const [selection, setSelection] = useState(null)
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const video = useRef(null)
  const lastSaved = useRef(0)
  const [word, setWord] = useState(null)
  const answer = async () => {
    setBusy(true); setError('')
    try { const { data } = await api.post(`/lessons/${lesson.id}/answer/`, { answer: selection }); setResult(data) }
    catch (err) { setError(errorMessage(err)) }
    finally { setBusy(false) }
  }
  return <>
    <Link to="/learn" className="meros-back">{tr("← Oʻrganish boʻlimi")}</Link>
    <PageHeading eyebrow={`${({ children: tr("7–12 YOSH"), teens: tr("12–18 YOSH"), adult: tr("KATTALAR") })[lesson.audience] || tr("YOSH GURUHI")} / ${lesson.series} / ${lesson.episode}${tr('-QISM')}`} title={lesson.title}>{lesson.description}</PageHeading>
    <div className="meros-lesson-layout"><div>
      {lesson.video ? <video ref={video} className="meros-video" controls playsInline preload="metadata" src={lesson.video}
        onLoadedMetadata={() => { const position = Number(stored(`meros-video-${lesson.id}`, 0)); if (position > 0 && position < video.current.duration - 2) video.current.currentTime = position }}
        onTimeUpdate={() => { if (Date.now() - lastSaved.current > 4000) { localStorage.setItem(`meros-video-${lesson.id}`, JSON.stringify(video.current.currentTime)); lastSaved.current = Date.now() } }}
        onError={() => setError(tr("Video faylini ochib boʻlmadi. Keyinroq qayta urinib koʻring."))}>{tr("Brauzeringiz video pleyerni qoʻllab-quvvatlamaydi.")}</video>
        : <div className={`meros-video-placeholder ${lesson.audience}`}><span aria-hidden="true">𐰚</span><h2>{tr("Hikoyani oʻqishdan boshlaymiz")}</h2><p>{tr("Video hali yuklanmagan. Hozircha dars matni va topshiriqdan foydalanishingiz mumkin.")}</p></div>}
      {error && <p className="error-msg" role="alert">{error}</p>}
      {lesson.is_sample && <p className="meros-notice">{tr("Oʻquv namunasi. Tayyor videolar loyiha jamoasi tomonidan keyinchalik yuklanadi.")}</p>}
      <section className="meros-transcript"><span className="meros-eyebrow">{tr("HIKOYA MATNI")}</span><h2>{tr("Diqqat bilan oʻqing")}</h2><p>{lesson.transcript || tr("Matn hali kiritilmagan.")}</p></section>
      {lesson.quiz?.question && <QuizBlock quiz={lesson.quiz} selection={selection} setSelection={setSelection}
        result={result} busy={busy} onAnswer={answer} onReset={() => { setSelection(null); setResult(null) }} />}
    </div><aside className="meros-word-sidebar"><SaveButton item={{ key: `lesson-${lesson.id}`, title: lesson.title, to: `/learn/${lesson.id}`, type: 'Dars' }} /><h2>{tr("Darsdagi soʻzlar")}</h2><p>{tr("Soʻzni tanlab, uning izohini koʻring.")}</p>{lesson.words.map(entry => <button className={`meros-word-chip ${word?.id === entry.id ? 'active' : ''}`} key={entry.id} onClick={() => setWord(entry)}>{entry.word} ↗</button>)}
      {word && <div className="meros-word-detail"><h3>{word.word}</h3><p>{word.meaning}</p><blockquote>{word.example}</blockquote><small>{word.source}</small></div>}
      <Link to="/words" className="meros-text-link">{tr("Lugʻatni ochish →")}</Link>
    </aside></div>
  </>
}


function QuizBlock({ quiz, selection, setSelection, result, busy, onAnswer, onReset }) {
  const type = quiz.type || 'choice'
  const labels = {
    choice: tr("OʻZINGIZNI SINAB KOʻRING"),
    fill: tr("DIALOGNI TOʻLDIRING"),
    context: tr("KONTEKSTDAN MAʼNONI TANLANG"),
    listen: tr("ESHITIB TOPING"),
    match: tr("SOʻZNI MOSLANG"),
  }
  const isMatch = type === 'match'
  const ready = isMatch
    ? Array.isArray(selection) && selection.length === quiz.lefts.length && selection.every(value => value !== null)
    : selection !== null
  const pick = (index, value) => {
    const next = Array.isArray(selection) ? [...selection] : quiz.lefts.map(() => null)
    next[index] = value
    setSelection(next)
  }
  return <section className="meros-quiz">
    <span className="meros-eyebrow">{labels[type] || labels.choice}</span>
    <h2>{quiz.question}</h2>
    {type === 'listen' && quiz.audio && <audio controls preload="none" src={quiz.audio}>{tr("Brauzeringiz audioni qoʻllab-quvvatlamaydi.")}</audio>}
    <fieldset disabled={busy || !!result}><legend className="sr-only">{tr("Javobni tanlang")}</legend>
      {isMatch
        ? quiz.lefts.map((left, index) => <label key={index}>{left}
            <select value={Array.isArray(selection) && selection[index] !== null ? selection[index] : ''}
              onChange={event => pick(index, event.target.value === '' ? null : Number(event.target.value))}>
              <option value="">{tr("Tanlang")}</option>
              {quiz.options.map((option, optionIndex) => <option key={optionIndex} value={optionIndex}>{option}</option>)}
            </select></label>)
        : quiz.options.map((option, index) => <label key={index} className={selection === index ? 'selected' : ''}>
            <input type="radio" name="quiz" checked={selection === index} onChange={() => setSelection(index)} />{option}</label>)}
    </fieldset>
    {!result
      ? <button className="btn btn-primary" disabled={!ready || busy} onClick={onAnswer}>{busy ? tr("Tekshirilmoqda…") : tr("Javobni tekshirish →")}</button>
      : <div className="meros-quiz-result" role="status"><h3>{result.correct ? tr("Toʻgʻri topdingiz!") : tr("Yana bir bor oʻrganamiz")}</h3><p>{result.explanation}</p><button className="btn btn-outline" onClick={onReset}>{tr("Qayta bajarish")}</button></div>}
  </section>
}
