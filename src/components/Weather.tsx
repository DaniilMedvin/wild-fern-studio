import { useEffect, useRef } from 'react'

interface Bit { x: number; y: number; z: number; a: number; s: number }

const looks = [
  { count: 26, fall: 0.03, drift: 0.02, colors: ['#fbf8ef', '#f1dfe6'] },
  { count: 34, fall: -0.006, drift: 0.008, colors: ['#fff3c4'] },
  { count: 30, fall: 0.06, drift: 0.035, colors: ['#c9801f', '#e6b93a', '#a4582a'] },
  { count: 150, fall: 0.07, drift: 0.018, colors: ['#ffffff'] },
]

/** Живой слой поверх кадра: лепестки, пыльца, листья или снег */
export default function Weather({ season }: { season: number }) {
  const ref = useRef<HTMLCanvasElement>(null)
  const now = useRef(season)
  useEffect(() => { now.current = season }, [season])

  useEffect(() => {
    const canvas = ref.current!
    const g = canvas.getContext('2d')
    if (!g || matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const less = matchMedia('(max-width: 760px)').matches ? 0.4 : 1
    const bits: Bit[] = Array.from({ length: 150 }, () => ({ x: Math.random(), y: Math.random(), z: Math.random(), a: Math.random() * 6.28, s: Math.random() - 0.5 }))
    let frame = 0, last = 0

    function draw(time: number) {
      frame = requestAnimationFrame(draw)
      const dt = Math.min(0.05, (time - last) / 1000)
      last = time
      const { width: w, height: h } = canvas
      const kind = now.current, look = looks[kind]
      g!.clearRect(0, 0, w, h)
      for (const b of bits.slice(0, look.count * less)) {
        const near = 0.45 + b.z
        b.y += look.fall * near * dt
        b.x += (look.drift * near + Math.sin(time / 1600 + b.a) * 0.012) * dt
        b.a += b.s * dt * 1.6
        if (b.y > 1.04) b.y = -0.04
        if (b.y < -0.04) b.y = 1.04
        if (b.x > 1.04) b.x = -0.04
        const size = (h / 900) * near
        g!.fillStyle = look.colors[Math.floor(b.z * look.colors.length)]
        g!.beginPath()
        if (kind === 0 || kind === 2) {
          const long = (kind === 2 ? 11 : 6) * size
          g!.globalAlpha = 0.9
          g!.ellipse(b.x * w, b.y * h, long, long * (0.12 + 0.4 * Math.abs(Math.cos(b.a * 1.7))), b.a, 0, 6.29)
        } else {
          g!.globalAlpha = kind === 1 ? 0.25 + 0.3 * Math.abs(Math.sin(b.a)) : 0.45 + b.z * 0.45
          g!.arc(b.x * w, b.y * h, (kind === 1 ? 1.3 : 2.4) * size, 0, 6.29)
        }
        g!.fill()
      }
    }
    const size = new ResizeObserver(() => {
      const k = Math.min(devicePixelRatio, 1.5)
      canvas.width = canvas.clientWidth * k
      canvas.height = canvas.clientHeight * k
    })
    const seen = new IntersectionObserver(([e]) => {
      cancelAnimationFrame(frame)
      if (e.isIntersecting) frame = requestAnimationFrame((t) => { last = t; draw(t) })
    })
    size.observe(canvas)
    seen.observe(canvas)
    return () => { cancelAnimationFrame(frame); size.disconnect(); seen.disconnect() }
  }, [])

  return <canvas ref={ref} aria-hidden="true" />
}
