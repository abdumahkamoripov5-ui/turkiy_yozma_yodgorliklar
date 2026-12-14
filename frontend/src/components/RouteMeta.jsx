import { useEffect } from 'react'
import { useLocation } from 'react-router-dom'
import { useApp } from '../context/AppContext'

const BASE_TITLE = 'Turkiy Meros'
const SITE_NAME = 'Turkiy Meros'

const ROUTES = {
  '/': ['Turkiy Meros — VII–VIII asrlardagi turkiy yozma yodgorliklar', 'VII–VIII asrlardagi turkiy yozma yodgorliklar: asl bitiklar, tarixiy lugʻat, elektron kitobxona, video darslar va yagona ilmiy qidiruv.'],
  '/search': ['Yagona qidiruv — Turkiy Meros', 'Yodgorlik matnlari, tarixiy lugʻat, kitoblar, video darslar va ilmiy ishlar boʻyicha yagona qidiruv.'],
  '/monuments': ['Yodgorliklar katalogi — Turkiy Meros', 'VII–VIII asrlardagi turkiy yozma yodgorliklar katalogi: yil, joy, yozuv va mavzu boʻyicha filtr.'],
  '/corpus': ['Korpus qidiruvi va konkordans — Turkiy Meros', 'Asl matn, transliteratsiya va tarjima qatlamlari boʻyicha kontekstli qidiruv hamda konkordans.'],
  '/words': ['Tarixiy lugʻat — Turkiy Meros', 'Turkiy yozma yodgorliklardagi tarixiy soʻzlar, maʼnolar, misollar va hozirgi turkiy tillardagi shakllar.'],
  '/library': ['Ochiq kitobxona — Turkiy Meros', 'Turkiy merosga oid elektron kitoblar: bepul oʻqish, qidirish va xatchoʻp saqlash.'],
  '/learn': ['Video darslar — Turkiy Meros', '7–12 va 12–18 yosh uchun video darslar, multfilmlar, anime va interaktiv topshiriqlar.'],
  '/research': ['Ilmiy ishlar — Turkiy Meros', 'Turkiy yozma meros boʻyicha maqola, kitob, dissertatsiya va tadqiqotlar hamda mualliflik ishlarini yuborish.'],
  '/polls': ['Tarixiy soʻz boʻyicha ovoz berish — Turkiy Meros', 'Tarixiy atamalar talqini boʻyicha ochiq ovoz berish va jamoatchilik tanlovi natijalari.'],
  '/sources': ['Ilmiy manbalar — Turkiy Meros', 'Yodgorliklar boʻyicha ilmiy nashrlar, bibliografiya va foydalanish shartlari.'],
  '/map': ['Geografik xarita — Turkiy Meros', 'Turkiy yozma yodgorliklarning topilgan joylari va saqlanadigan muzeylari xaritada.'],
  '/timeline': ['Vaqt chizigʻi — Turkiy Meros', 'VII–VIII asrlar turkiy yozma merosi xronologiyasi va yodgorliklararo bogʻlanish.'],
  '/stats': ['Korpus statistikasi — Turkiy Meros', 'Korpus hajmi, soʻz boyligi, yodgorliklar va qidiruvlar boʻyicha jonli statistika.'],
  '/quality': ['Korpus sifati — Turkiy Meros', 'Manbalar, tekshiruv holati va ilmiy ishonchlilik koʻrsatkichlari.'],
  '/guide': ['Foydalanish qoʻllanmasi — Turkiy Meros', 'Korpus, lugʻat, kitobxona va tadqiqot vositalaridan foydalanish boʻyicha qoʻllanma.'],
  '/about': ['Loyiha haqida — Turkiy Meros', 'Turkiy Meros loyihasining maqsadi, ilmiy asoslari va hamkorlari.'],
  '/login': ['Kirish — Turkiy Meros', 'Hisobingizga kiring yoki roʻyxatdan oʻting: saqlanganlar, qaydlar va oʻqish tarixi.'],
}

const SECTIONS = {
  '/words': 'Tarixiy lugʻat',
  '/library': 'Elektron kitob',
  '/learn': 'Video dars',
  '/monuments': 'Yodgorlik',
}

function upsertMeta(selector, attrs) {
  let node = document.head.querySelector(selector)
  if (!node) {
    node = document.createElement('meta')
    document.head.appendChild(node)
  }
  Object.entries(attrs).forEach(([key, value]) => node.setAttribute(key, value))
  return node
}

function upsertLink(selector, attrs) {
  let node = document.head.querySelector(selector)
  if (!node) {
    node = document.createElement('link')
    document.head.appendChild(node)
  }
  Object.entries(attrs).forEach(([key, value]) => node.setAttribute(key, value))
  return node
}

export default function RouteMeta() {
  const location = useLocation()
  const { lang } = useApp()

  useEffect(() => {
    const base = import.meta.env.BASE_URL.replace(/\/$/, '') || ''
    const path = location.pathname.replace(/\/+$/, '') || '/'
    const entry = ROUTES[path]
    const section = Object.entries(SECTIONS).find(([prefix]) => path.startsWith(prefix))?.[1]
    const title = entry?.[0] || (section ? `${section} — ${BASE_TITLE}` : `${BASE_TITLE} — turkiy yozma meros`)
    const description = entry?.[1] || 'Turkiy yozma meros: asl bitiklar, tarixiy lugʻat, elektron kitobxona, video darslar va ilmiy qidiruv.'
    document.title = title
    upsertMeta('meta[name="description"]', { name: 'description', content: description })

    const canonical = `${window.location.origin}${base}${path === '/' ? '/' : path + '/'}`
    upsertLink('link[rel="canonical"]', { rel: 'canonical', href: canonical })
    if (path === '/saved' || path === '/submit' || path === '/login') {
      upsertMeta('meta[name="robots"]', { name: 'robots', content: 'noindex, nofollow' })
    } else {
      upsertMeta('meta[name="robots"]', { name: 'robots', content: 'index, follow, max-image-preview:large' })
    }

    const image = `${window.location.origin}${base}/meros.svg`
    upsertMeta('meta[property="og:title"]', { property: 'og:title', content: title })
    upsertMeta('meta[property="og:description"]', { property: 'og:description', content: description })
    upsertMeta('meta[property="og:type"]', { property: 'og:type', content: path === '/' ? 'website' : 'article' })
    upsertMeta('meta[property="og:url"]', { property: 'og:url', content: canonical })
    upsertMeta('meta[property="og:site_name"]', { property: 'og:site_name', content: SITE_NAME })
    upsertMeta('meta[property="og:image"]', { property: 'og:image', content: image })
    upsertMeta('meta[property="og:locale"]', { property: 'og:locale', content: lang === 'ru' ? 'ru_RU' : lang === 'en' ? 'en_US' : 'uz_UZ' })
    upsertMeta('meta[name="twitter:card"]', { name: 'twitter:card', content: 'summary_large_image' })
    upsertMeta('meta[name="twitter:title"]', { name: 'twitter:title', content: title })
    upsertMeta('meta[name="twitter:description"]', { name: 'twitter:description', content: description })

    let jsonLd = document.getElementById('route-jsonld')
    if (!jsonLd) {
      jsonLd = document.createElement('script')
      jsonLd.id = 'route-jsonld'
      jsonLd.type = 'application/ld+json'
      document.head.appendChild(jsonLd)
    }
    jsonLd.textContent = JSON.stringify({
      '@context': 'https://schema.org',
      '@type': path === '/' ? 'WebSite' : 'WebPage',
      name: title,
      description,
      url: canonical,
      inLanguage: lang,
      ...(path === '/' ? {
        potentialAction: {
          '@type': 'SearchAction',
          target: `${window.location.origin}${base}/search/?q={search_term_string}`,
          'query-input': 'required name=search_term_string',
        },
      } : {}),
    })
  }, [location.pathname, lang])

  return null
}
