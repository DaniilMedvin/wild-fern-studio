/** W, F и S; верх буквы F раскручивается, как молодой лист папоротника */
export default function Logo() {
  return (
    <svg className="logo" viewBox="0 0 150 64" role="img" aria-label="Wild Fern Studio">
      <path d="M4 18l11 36 11-30 11 30 11-36" />
      <path className="frond" pathLength="1" d="M66 54V27C66 15 74 9 83 9c9 0 14 6 14 12s-5 9-9 9-7-3-7-7 3-5 5-4" />
      <path d="M66 38h16" />
      <path className="leaf" d="M66 47q-7 0-9-6M66 37q-7 0-8-6M67 26q-6-1-6-7" />
      <path d="M140 23c-3-4-8-6-13-6-7 0-12 4-12 9 0 12 27 7 27 19 0 6-6 10-14 10-6 0-12-3-15-7" />
    </svg>
  )
}
