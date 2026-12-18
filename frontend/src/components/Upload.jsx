import { useState } from 'react'
import { uploadCsv } from '../services/api'

export default function Upload({ onUploaded }) {
  const [busy, setBusy] = useState(false)
  const [progress, setProgress] = useState(0)
  const [error, setError] = useState('')
  async function submit(file) {
    if (!file || busy) return
    if (!file.name.toLowerCase().endsWith('.csv')) { setError('Select a .csv file.'); return }
    if (file.size > 20971520) { setError('File exceeds the 20 MiB upload limit.'); return }
    setError(''); setBusy(true); setProgress(0)
    try { await onUploaded(await uploadCsv(file, setProgress)) }
    catch (err) { setError(err.message) }
    finally { setBusy(false) }
  }
  return <section aria-labelledby="upload-title">
    <h2 id="upload-title">Start with a CSV</h2>
    <div className="dropzone" onDragOver={e => e.preventDefault()} onDrop={e => { e.preventDefault(); submit(e.dataTransfer.files[0]) }}>
      <p>Drop your dataset here</p><label className="button">Choose CSV<input aria-label="Choose CSV file" type="file" accept=".csv,text/csv" disabled={busy} onChange={e => { submit(e.target.files[0]); e.target.value = '' }} /></label>
      <p>UTF-8 · Comma-separated · Up to 20 MiB</p>
    </div>
    {busy && <div role="status"><progress max="100" value={progress} /> {progress < 100 ? `Uploading ${progress}%` : 'Validating your CSV…'}</div>}
    {error && <p role="alert">{error}</p>}
    <p className="muted">Files stay in private storage on this machine. This local single-user app has no login. Files remain until manually removed; no automatic deletion is claimed.</p>
  </section>
}
