import { useState } from 'react'
import Header from './components/Header.tsx'
import Hero from './components/Hero.tsx'
import Logo from './components/Logo.tsx'
import Sketch from './components/Sketch.tsx'
import Talk from './components/Talk.tsx'
import Terraces from './components/Terraces.tsx'
import Work from './components/Work.tsx'

export default function App() {
  const [terrace, setTerrace] = useState('home')
  const [at, setAt] = useState(1)
  return (
    <>
      <a className="skip" href="#main">К содержанию</a>
      <Header />
      <main id="main">
        <Hero />
        <Terraces id={terrace} at={at} onTerrace={setTerrace} onSeason={setAt} />
        <Sketch />
        <Work />
        <Talk id={terrace} season={Math.round(at)} onTerrace={setTerrace} />
      </main>
      <footer className="foot">
        <div className="wrap">
          <Logo />
          <p>Демо-проект. Сады на&nbsp;сайте нарисованы в&nbsp;3D, часть моделей и&nbsp;текстур: <a href="https://polyhaven.com">Poly&nbsp;Haven</a>, CC0.</p>
        </div>
      </footer>
    </>
  )
}
