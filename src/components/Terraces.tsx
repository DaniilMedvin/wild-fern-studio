import { useState } from 'react'
import { seasons, terraceOf, terraces, type View } from '../data/garden.ts'
import Seasons from './Seasons.tsx'
import Stage from './Stage.tsx'

interface Props {
  id: string
  at: number
  onTerrace: (id: string) => void
  onSeason: (at: number) => void
}

export default function Terraces({ id, at, onTerrace, onSeason }: Props) {
  const [view, setView] = useState<View>('side')
  const t = terraceOf(id), now = Math.round(at), { sees, care } = t.year[now]
  return (
    <section className="terraces" id="terraces">
      <div className="wrap top">
        <h2>Три террасы и&nbsp;четыре сезона</h2>
        <div className="tabs" role="group" aria-label="Терраса">
          {terraces.map((x) => <button key={x.id} type="button" aria-pressed={x.id === id} onClick={() => onTerrace(x.id)}>{x.name}</button>)}
        </div>
      </div>
      <div className="wrap">
        <div className="frame">
          <Stage id={id} view={view} at={at} />
          <div className="tabs views" role="group" aria-label="Откуда смотреть">
            <button type="button" aria-pressed={view === 'side'} onClick={() => setView('side')}>Сбоку</button>
            <button type="button" aria-pressed={view === 'top'} onClick={() => setView('top')}>Сверху</button>
          </div>
        </div>
        <Seasons at={at} onChange={onSeason} />
        <div className="notes">
          <div>
            <h3>{t.name}</h3>
            <p>{t.about}</p>
          </div>
          <div aria-live="polite">
            <h3>{seasons[now]}</h3>
            <p>{sees} {care}</p>
          </div>
          <dl>
            <div><dt>Площадь</dt><dd>{t.area}</dd></div>
            <div><dt>Растения</dt><dd>{t.plants}</dd></div>
            <div><dt>Уход садовника</dt><dd>{t.visits}</dd></div>
          </dl>
        </div>
        <a className="btn" href="#talk">Хочу похожую</a>
      </div>
    </section>
  )
}
