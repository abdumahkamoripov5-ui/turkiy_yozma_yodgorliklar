import { useEffect, useRef, useState } from 'react'

/**
 * Sokin kirish animatsiyasi: element ko'rinish maydoniga kirganda yumshoq
 * ko'tarilib paydo bo'ladi. `prefers-reduced-motion` hurmat qilinadi.
 */
export default function Reveal({
  as: Tag = 'div',
  delay = 0,
  y = 26,
  className = '',
  style,
  children,
  ...rest
}) {
  const node = useRef(null)
  const [shown, setShown] = useState(false)

  useEffect(() => {
    const element = node.current
    if (!element) return undefined
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    if (reduced || !('IntersectionObserver' in window)) {
      setShown(true)
      return undefined
    }
    const observer = new IntersectionObserver(entries => {
      if (!entries[0].isIntersecting) return
      setShown(true)
      observer.disconnect()
    }, { threshold: 0.12, rootMargin: '0px 0px -8% 0px' })
    observer.observe(element)
    return () => observer.disconnect()
  }, [])

  return (
    <Tag
      ref={node}
      className={`xp-reveal ${shown ? 'is-in' : ''} ${className}`.trim()}
      style={{ '--xp-y': `${y}px`, transitionDelay: `${delay}ms`, ...style }}
      {...rest}
    >
      {children}
    </Tag>
  )
}
