import { useEffect, useRef } from 'react'

const sizes = '(max-width: 1000px) 100vw, (max-aspect-ratio: 16/9) 178vh, 100vw'
const part = (t: number, from: number, to: number) => {
  const x = Math.min(1, Math.max(0, (t - from) / (to - from)))
  return x * x * (3 - 2 * x)
}

/** Подписи схем: место в процентах от кадра */
const labels: Record<'side' | 'top', [string, number, number][]> = {
  top: [['Диван', 35.9, 26], ['Кресло', 22.3, 25], ['Стол', 37.3, 65.4], ['Дверь', 27.5, 83], ['Бассейн', 71.4, 69.6], ['Дерево', 77.5, 32], ['Плиты', 47.5, 50], ['6,4 м', 47, 85.5], ['5,5 м', 54.6, 40]],
  side: [['Стена', 56, 40], ['Диван', 38.7, 44.5], ['Дверь', 19, 47], ['Стол', 46.5, 61], ['Плиты', 50, 77], ['Бассейн', 76, 71], ['Дерево', 71, 12]],
}

function Sheet({ view, line, photo }: { view: 'side' | 'top'; line: string; photo: string }) {
  const name = `./img/patio-${view}-summer`
  return (
    <figure className={`sheet ${view}`}>
      <img src={`./img/plan-${view}.svg`} width="1920" height="1080" loading="lazy" alt={line} />
      <img className="colour" src={`${name}.webp`} srcSet={`${name}-s.webp 960w, ${name}.webp 1920w`} sizes={sizes} width="1920" height="1080" loading="lazy" alt={photo} />
      <ul>{labels[view].map(([text, x, y]) => <li key={text} style={{ left: `${x}%`, top: `${y}%` }}>{text}</li>)}</ul>
    </figure>
  )
}

/** Два чертежа заполняются цветом по мере прокрутки, потом сад занимает весь экран */
export default function Sketch() {
  const ref = useRef<HTMLElement>(null)
  useEffect(() => {
    const el = ref.current!
    let frame = 0
    const update = () => {
      cancelAnimationFrame(frame)
      frame = requestAnimationFrame(() => {
        const box = el.getBoundingClientRect(), way = box.height - innerHeight
        const t = way > 0 ? Math.min(1, Math.max(0, -box.top / way)) : 1
        el.style.setProperty('--top', String(part(t, 0.1, 0.38)))
        el.style.setProperty('--side', String(part(t, 0.3, 0.6)))
        el.style.setProperty('--grow', String(part(t, 0.64, 0.9)))
      })
    }
    update()
    addEventListener('scroll', update, { passive: true })
    addEventListener('resize', update)
    return () => { cancelAnimationFrame(frame); removeEventListener('scroll', update); removeEventListener('resize', update) }
  }, [])

  return (
    <section className="sketch" id="sketch" ref={ref}>
      <div className="pin">
        <div className="wrap intro">
          <h2>От рисунка к&nbsp;саду</h2>
          <p>Сначала чертим двор сверху: где сидеть, где ходить, что где растёт. Потом рисуем вид с&nbsp;того места, откуда вы будете смотреть чаще всего. Через два лета сад догоняет рисунок.</p>
        </div>
        <Sheet view="top" line="План патио сверху, схема" photo="То же патио сверху летом" />
        <Sheet view="side" line="Вид патио сбоку, схема" photo="То же патио сбоку летом" />
      </div>
    </section>
  )
}
