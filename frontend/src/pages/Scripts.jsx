import { useState, useEffect } from 'react'
import { monuments as api } from '../api'
import { useApp } from '../context/AppContext'
import MonumentCard from '../components/MonumentCard'
import MonumentModal from '../components/MonumentModal'

const SCRIPT_INFO = {
  "Koʻktürk": {
    desc: "Qadimgi turkiy runik (Oʻrxun-Enasoy) yozuvi. VII–X asrlarda qoʻllanilgan.",
    sample: '𐰴𐰃𐰔 𐱃𐰇𐰼𐰚 𐰉𐰆𐰑𐰣',
  },
  "Soʻgʻd": {
    desc: "Birinchi Koʻktürk xoqonligi davrida diplomatiya va rasmiy hujjatlarda qoʻllanilgan yozuv.",
    sample: '',
  },
  "Uygʻur": {
    desc: "Soʻgʻd yozuvi asosida shakllangan koʻhna uygʻur yozuvi. VIII–XVIII asrlarda qoʻllanilgan.",
    // Eski uygʻur yozuvining Unicode bloki (U+10F70) koʻp shriftlarda yoʻq,
    // moʻgʻul harflari esa boshqa yozuv — namuna koʻrsatilmaydi
    sample: '',
  },
  'Arab': {
    desc: "Arab alifbosi asosida turkiy yozuv. X asrdan hozirgi kungacha.",
    sample: 'ديوان لغات الترك',
  },
}

export default function Scripts() {
  const { t } = useApp()
  const [byScript, setByScript] = useState({})
  const [activeScript, setActiveScript] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [selected, setSelected] = useState(null)

  useEffect(() => {
    setLoading(true)
    setError(null)
    api.all({ ordering: 'year' }).then(r => {
      const items = r.data.results || r.data
      const grouped = {}
      items.forEach(m => {
        const key = m.script_display || m.script || 'Boshqa'
        if (!grouped[key]) grouped[key] = []
        grouped[key].push(m)
      })
      setByScript(grouped)
      setActiveScript(Object.keys(grouped)[0] || null)
    }).catch(() => setError(t('error_load'))).finally(() => setLoading(false))
  }, [t])

  return (
    <div className="page">
      <div className="container">
        <h1 className="page-title">{t('scripts_title')}</h1>
        {loading && <div className="spinner" />}
        {error && <div className="error-msg">{error}</div>}

        {!loading && (
          <div style={{ display:'flex', gap:'1.5rem', flexWrap:'wrap' }}>
            {/* Script list */}
            {/* Roʻyxat ~220px; tor ekranda kontent pastga oʻtadi (flex-wrap) — siqilib qolmaydi */}
            <div style={{ flex:'1 1 220px', display:'flex', flexDirection:'column', gap:'0.5rem' }}>
              {Object.entries(byScript).map(([script, items]) => (
                <button key={script}
                  onClick={() => setActiveScript(script)}
                  aria-pressed={activeScript === script}
                  className={`card ${activeScript === script ? 'badge-accent' : ''}`}
                  style={{
                    textAlign:'left', cursor:'pointer',
                    border: activeScript === script ? '1px solid var(--accent)' : '1px solid var(--border)',
                    background: activeScript === script ? 'var(--bg3)' : 'var(--bg2)',
                    color:'var(--text)',
                  }}>
                  <div style={{ fontWeight:600, fontSize:'0.95rem' }}>{script}</div>
                  <div style={{ fontSize:'0.8rem', color:'var(--text2)' }}>{t('scripts_count', { n: items.length })}</div>
                  {SCRIPT_INFO[script]?.sample && (
                    <div style={{ fontSize:'1.1rem', marginTop:'0.25rem', letterSpacing:'0.05em' }}>
                      {SCRIPT_INFO[script].sample}
                    </div>
                  )}
                </button>
              ))}
            </div>

            {/* Monuments in script */}
            <div style={{ flex:'999 1 300px', minWidth:0 }}>
              {activeScript && (
                <>
                  {SCRIPT_INFO[activeScript] && (
                    <div className="card" style={{ marginBottom:'1rem', background:'var(--bg2)', borderColor:'var(--accent)' }}>
                      <p style={{ color:'var(--text2)' }}>{SCRIPT_INFO[activeScript].desc}</p>
                    </div>
                  )}
                  <div className="grid grid-2">
                    {(byScript[activeScript] || []).map(m => (
                      <MonumentCard key={m.id} monument={m} onClick={setSelected} />
                    ))}
                  </div>
                </>
              )}
            </div>
          </div>
        )}
      </div>
      {selected && <MonumentModal monument={selected} onClose={() => setSelected(null)} />}
    </div>
  )
}
