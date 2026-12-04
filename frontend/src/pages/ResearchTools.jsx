import { translateMvp as tr } from '../mvp/locale'
import { useMerosLocale } from '../mvp/useLocale'
import { Link } from 'react-router-dom'
import { PageHeading } from '../mvp/components'
import ExportControls from '../components/ExportControls'

const tools = [
  ['/corpus', '⌕', 'Kengaytirilgan korpus qidiruvi', 'Davr, hudud, manba, yozuv va lemma boʻyicha izlang; natijalarni manbasi bilan yuklab oling.'],
  ['/morphology', '≡', 'Lemma va morfologiya', 'Ekspert tekshirgan bosh shakl, oʻzak va grammatik tahlillar.'],
  ['/saved', '▤', 'Tadqiqot daftari', 'Qaydlar, satrlar, saqlangan qidiruvlar va oʻqish joyingizni qurilmalararo saqlang.'],
  ['/concordance', '⌕', 'Kontekstli qidiruv', 'Soʻzlarni asl matn, transliteratsiya va tarjimadan konteksti bilan toping.'],
  ['/compare', '⇄', 'Matnlarni taqqoslash', 'Ikki yodgorlik matnini yonma-yon solishtiring.'],
  ['/map', '◎', 'Meros xaritasi', 'Yodgorliklarning geografiyasi bilan tanishing.'],
  ['/timeline', '↔', 'Vaqt chizigʻi', 'Yozma merosni davrlar ketma-ketligida koʻring.'],
  ['/scripts', '𐰚', 'Yozuv tizimlari', 'Yodgorliklardagi yozuv turlari bilan tanishing.'],
  ['/bibliography', '▤', 'Bibliografiya', 'Nashrlar, mualliflar va ilmiy manbalarni izlang.'],
  ['/stats', '◴', 'Korpus statistikasi', 'Bazadagi materiallar taqsimotini koʻring.'],
  ['/frequent-words', '≋', 'Soʻzlar chastotasi', 'Korpusda koʻp qoʻllangan soʻzlarni oʻrganing.'],
  ['/submit', '＋', 'Yodgorlik taklif qilish', 'Yangi materialni admin tekshiruviga yuboring.'],
]
export default function ResearchTools() {
  useMerosLocale()
  return <div className="container meros-page"><PageHeading eyebrow={tr("ILMIY IZLANISH UCHUN")} title={tr("Tadqiqot vositalari")}>{tr("Korpus vositalari bir joyda.")}</PageHeading><div className="meros-paths">{tools.map(([to, icon, title, text]) => <Link className="meros-path" to={to} key={to}><span className="path-symbol" aria-hidden="true">{icon}</span><h2>{tr(title)}</h2><p>{tr(text)}</p></Link>)}</div><ExportControls /></div>
}
