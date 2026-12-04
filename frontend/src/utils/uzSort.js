// O'zbek lotin alifbosi (2021) bo'yicha tartiblash.
// Harflar tartibi: a b d e f g gʻ h i j k l m n o oʻ p q r s sh t u v x y z ch
// Ko'p belgili harflar (gʻ, oʻ, sh, ch) bitta harf sifatida hisoblanadi.
const ORDER = [
  'a', 'b', 'd', 'e', 'f', 'g', 'gʻ', 'h', 'i', 'j', 'k', 'l', 'm', 'n',
  'o', 'oʻ', 'p', 'q', 'r', 's', 'sh', 't', 'u', 'v', 'x', 'y', 'z', 'ch',
]
const RANK = new Map(ORDER.map((letter, index) => [letter, index]))
const MULTI = ORDER.filter(letter => letter.length > 1).sort((a, b) => b.length - a.length)

// Turli apostrof belgilarini bitta ko'rinishga keltirish (' ʻ ʼ ‘ ’ `)
const normalize = text => text.toLowerCase().replace(/['‘’ʻʼ`]/g, 'ʻ')

function letters(word) {
  const text = normalize(word)
  const out = []
  let i = 0
  while (i < text.length) {
    const hit = MULTI.find(token => text.startsWith(token, i))
    if (hit) { out.push(hit); i += hit.length; continue }
    out.push(text[i]); i += 1
  }
  return out
}

export function compareUz(a, b) {
  const left = letters(a)
  const right = letters(b)
  const n = Math.min(left.length, right.length)
  for (let i = 0; i < n; i += 1) {
    if (left[i] === right[i]) continue
    const ra = RANK.has(left[i]) ? RANK.get(left[i]) : 1000 + left[i].codePointAt(0)
    const rb = RANK.has(right[i]) ? RANK.get(right[i]) : 1000 + right[i].codePointAt(0)
    return ra - rb
  }
  return left.length - right.length
}

// Tilga qarab tartiblash: o'zbekcha bo'lsa o'zbek alifbosi, aks holda mahalliy qoida.
export function compareByLang(lang) {
  if (lang === 'uz') return compareUz
  const collator = new Intl.Collator(lang === 'ru' ? 'ru' : lang === 'en' ? 'en' : lang)
  return (a, b) => collator.compare(a, b)
}
