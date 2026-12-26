import { useRef, useState, type SubmitEvent } from 'react'
import { seasons, src, terraceOf, terraces } from '../data/garden.ts'
import { validateRequest } from '../utils/validateRequest.ts'

interface Props {
  id: string
  season: number
  onTerrace: (id: string) => void
}

export default function Talk({ id, season, onTerrace }: Props) {
  const [name, setName] = useState('')
  const [phone, setPhone] = useState('')
  const [checked, setChecked] = useState(false)
  const [accepted, setAccepted] = useState(false)
  const form = useRef<HTMLFormElement>(null)
  const errors = checked ? validateRequest(name, phone) : {}
  const t = terraceOf(id)

  function handleSubmit(event: SubmitEvent) {
    event.preventDefault()
    const found = validateRequest(name, phone)
    const bad = found.name ? 'name' : found.phone ? 'phone' : null
    setChecked(true)
    setAccepted(!bad)
    if (bad) form.current?.querySelector<HTMLElement>(`[name=${bad}]`)?.focus()
  }

  return (
    <section className="talk" id="talk">
      <div className="wrap">
        <div>
          <h2>Обсудить участок</h2>
          <p>Расскажите, что у&nbsp;вас за&nbsp;окном. Перезвоним за&nbsp;два рабочих дня и&nbsp;договоримся о&nbsp;встрече на&nbsp;месте.</p>
          <dl>
            <div><dt>Мастерская</dt><dd>Львов, Лычаков</dd></div>
            <div><dt>Почта</dt><dd><a href="mailto:hello@wildfern.example">hello@wildfern.example</a></dd></div>
          </dl>
        </div>
        <form ref={form} noValidate onSubmit={handleSubmit} onChange={() => setAccepted(false)}>
          <fieldset>
            <legend>Что ближе всего?</legend>
            <div className="kinds">
              {terraces.map((x) => (
                <label key={x.id}>
                  <input type="radio" name="kind" checked={x.id === id} onChange={() => onTerrace(x.id)} />
                  <img src={`${src(x.id, 'side', season)}-s.webp`} width="960" height="540" loading="lazy" alt="" />
                  <span>{x.short}</span>
                </label>
              ))}
            </div>
          </fieldset>
          <label>
            Имя
            <input name="name" autoComplete="given-name" maxLength={100} value={name} onChange={(e) => setName(e.target.value)} aria-invalid={!!errors.name} aria-describedby="name-error" />
            <span className="err" id="name-error">{errors.name}</span>
          </label>
          <label>
            Телефон
            <input name="phone" type="tel" autoComplete="tel" maxLength={30} value={phone} onChange={(e) => setPhone(e.target.value)} aria-invalid={!!errors.phone} aria-describedby="phone-error" />
            <span className="err" id="phone-error">{errors.phone}</span>
          </label>
          <p className="pick">Запомнили: {t.name.toLowerCase()}, {seasons[season].toLowerCase()}. С&nbsp;этого и&nbsp;начнём разговор.</p>
          <button className="btn">Обсудить участок</button>
          <p className="ok" role="status">{accepted && 'Всё заполнено верно. Это демо-сайт, поэтому заявка никуда не отправлена.'}</p>
        </form>
      </div>
    </section>
  )
}
