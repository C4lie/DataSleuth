const paths = {
  search: (
    <>
      <circle cx="10.5" cy="10.5" r="6.5" />
      <path d="m16 16 5 5" />
    </>
  ),
  upload: (
    <>
      <path d="M12 16V3m-5 5 5-5 5 5M4 15v5h16v-5" />
    </>
  ),
  chart: (
    <>
      <path d="M4 3v17h17M8 16v-5m5 5V6m5 10V9" />
    </>
  ),
  file: (
    <>
      <path d="M14 2H5v20h14V7ZM14 2v6h5M8 12h8m-8 4h8" />
    </>
  ),
  shield: (
    <>
      <path d="M12 2 3 6v6c0 5 9 10 9 10s9-5 9-10V6ZM8 12l3 3 5-6" />
    </>
  ),
  history: (
    <>
      <path d="M3 10a9 9 0 1 1 1 8M3 4v6h6m3-3v6l4 2" />
    </>
  ),
  arrow: <path d="M4 12h16m-6-6 6 6-6 6" />,
}
export default function Icon({ name, size = 20 }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {paths[name] || paths.file}
    </svg>
  )
}
