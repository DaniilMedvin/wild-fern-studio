import { useEffect, useRef } from 'react'
import { seasons } from '../data/garden.ts'

interface Props {
  at: number
  onChange: (at: number) => void
}

/** Ползунок года: можно вести плавно или нажать на сезон */
export default function Seasons({ at, onChange }: Props) {
  const frame = useRef(0)
  useEffect(() => () => cancelAnimationFrame(frame.current), [])

  function glide(to: number) {
    cancelAnimationFrame(frame.current)
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return onChange(to)
    const from = at, start = performance.now(), time = 500 + 350 * Math.abs(to - from)
    const step = (now: number) => {
      const t = Math.min(1, Math.max(0, (now - start) / time))
      onChange(from + (to - from) * t * t * (3 - 2 * t))
      if (t < 1) frame.current = requestAnimationFrame(step)
    }
    frame.current = requestAnimationFrame(step)
  }

  return (
    <div className="seasons">
      <input
        type="range" min="0" max="3" step="0.01" value={at} aria-label="Время года" aria-valuetext={seasons[Math.round(at)]}
        style={{ '--at': at / 3 } as React.CSSProperties}
        onChange={(e) => { cancelAnimationFrame(frame.current); onChange(Number(e.target.value)) }}
        onPointerUp={() => glide(Math.round(at))}
        onKeyDown={(e) => {
          const move = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]
          if (!move) return
          e.preventDefault()
          glide(Math.min(3, Math.max(0, Math.round(at) + move)))
        }}
      />
      <div>
        {seasons.map((name, i) => <button key={name} type="button" aria-pressed={Math.round(at) === i} onClick={() => glide(i)}>{name}</button>)}
      </div>
    </div>
  )
}
