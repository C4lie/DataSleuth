import { useEffect, useState } from 'react'

export default function App() {
  const [status, setStatus] = useState('Connecting…')
  useEffect(() => {
    fetch('/api/health/').then(r => { if (!r.ok) throw new Error(); return r.json() })
      .then(() => setStatus('API connected')).catch(() => setStatus('API unavailable — start the backend.'))
  }, [])
  return <main><h1>DataSleuth</h1><p>Understand your data. Change it with confidence.</p><p role="status">{status}</p></main>
}
