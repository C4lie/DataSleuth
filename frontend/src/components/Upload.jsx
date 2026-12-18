import { useState } from 'react'
import { uploadCsv } from '../services/api'
import Icon from './Icon'

export default function Upload({
  onUploaded,
  maxBytes = 20971520,
  disabled = false,
}) {
  const [busy, setBusy] = useState(false)
  const [progress, setProgress] = useState(0)
  const [error, setError] = useState('')
  async function submit(file) {
    if (!file || busy || disabled) return
    if (!file.name.toLowerCase().endsWith('.csv')) {
      setError('Select a .csv file.')
      return
    }
    if (file.size > maxBytes) {
      setError(
        `File exceeds the ${(maxBytes / 1048576).toFixed(0)} MiB upload limit.`,
      )
      return
    }
    setError('')
    setBusy(true)
    setProgress(0)
    try {
      await onUploaded(await uploadCsv(file, setProgress))
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <section aria-labelledby="upload-title">
      <h2 id="upload-title">Start with a CSV</h2>
      <div
        className="dropzone"
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault()
          submit(e.dataTransfer.files[0])
        }}
      >
        <div className="upload-symbol">
          <Icon name="upload" size={28} />
        </div>
        <h3>Drag & drop your CSV here</h3>
        <p className="muted">or browse files on your computer</p>
        <label className="button file-picker">
          Choose CSV file
          <input
            aria-label="Choose CSV file"
            type="file"
            accept=".csv,text/csv"
            disabled={busy || disabled}
            onChange={(e) => {
              submit(e.target.files[0])
              e.target.value = ''
            }}
          />
        </label>
        <p className="file-hint">
          .csv only · UTF-8 · Up to {(maxBytes / 1048576).toFixed(0)} MiB
        </p>
      </div>
      {busy && (
        <div role="status">
          <progress max="100" value={progress} />{' '}
          {progress < 100 ? `Uploading ${progress}%` : 'Validating your CSV…'}
        </div>
      )}
      {error && <p role="alert">{error}</p>}
      <p className="muted">
        Files stay in private storage on this machine. This local single-user
        app has no login. Files remain until manually removed; no automatic
        deletion is claimed.
      </p>
    </section>
  )
}
