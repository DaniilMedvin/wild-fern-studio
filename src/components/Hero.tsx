import { useState } from 'react'
import Seasons from './Seasons.tsx'
import Stage from './Stage.tsx'

export default function Hero() {
  const [at, setAt] = useState(2)
  return (
    <section className="hero">
      <Stage id="home" view="side" at={at} eager />
      <div className="wrap">
        <div>
          <h1>Сады и&nbsp;террасы, красивые весь год</h1>
          <p>Проектируем и&nbsp;сажаем во&nbsp;Львове и&nbsp;области, для домов и&nbsp;небольших отелей.</p>
        </div>
        <Seasons at={at} onChange={setAt} />
      </div>
    </section>
  )
}
