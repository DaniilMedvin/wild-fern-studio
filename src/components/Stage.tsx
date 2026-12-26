import { opacity, seasons, src, terraceOf, type View } from '../data/garden.ts'
import Weather from './Weather.tsx'

interface Props {
  id: string
  view: View
  at: number
  eager?: boolean
}

/** Четыре кадра одной точки съёмки, сложенные стопкой */
export default function Stage({ id, view, at, eager }: Props) {
  const near = Math.round(at)
  return (
    <div className="stage">
      {seasons.map((name, i) => (
        <img
          key={`${id}-${view}-${i}`}
          src={`${src(id, view, i)}.webp`}
          srcSet={`${src(id, view, i)}-s.webp 960w, ${src(id, view, i)}.webp 1920w`}
          sizes="(max-aspect-ratio: 16/9) 178vh, 100vw"
          width="1920" height="1080"
          style={{ opacity: opacity(i, at) }}
          loading={eager ? 'eager' : 'lazy'}
          fetchPriority={eager && i === near ? 'high' : 'low'}
          alt={i === near ? `${terraceOf(id).name}, ${name.toLowerCase()}, ${view === 'top' ? 'вид сверху' : 'вид сбоку'}` : ''}
        />
      ))}
      <Weather season={near} />
    </div>
  )
}
