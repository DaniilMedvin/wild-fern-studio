import Logo from './Logo.tsx'

const links = [['#terraces', 'Террасы'], ['#sketch', 'От рисунка к саду'], ['#work', 'Как работаем']]

export default function Header() {
  const close = () => document.getElementById('menu')?.hidePopover()
  return (
    <header className="head wrap">
      <a className="home" href="#main" aria-label="Wild Fern Studio, в начало"><Logo /></a>
      <nav aria-label="Разделы">{links.map(([to, name]) => <a key={to} href={to}>{name}</a>)}</nav>
      <a className="btn sign" href="#talk">Обсудить участок</a>
      <button className="burger" type="button" popoverTarget="menu">Меню</button>
      <nav id="menu" popover="auto" aria-label="Меню">
        {[...links, ['#talk', 'Обсудить участок']].map(([to, name]) => <a key={to} href={to} onClick={close}>{name}</a>)}
      </nav>
    </header>
  )
}
