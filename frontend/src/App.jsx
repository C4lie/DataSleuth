import { useEffect, useState } from 'react'
import Upload from './components/Upload'
import Profile from './components/Profile'
import Findings from './components/Findings'
import CleaningPreview from './components/CleaningPreview'
import History from './components/History'
import { api } from './services/api'

export default function App() {
  const [status, setStatus] = useState('Connecting…')
  const [dataset, setDataset] = useState(null)
  const [profile, setProfile] = useState(null)
  const [error, setError] = useState('')
  const [findings, setFindings] = useState([])
  const [recommendations, setRecommendations] = useState([])
  const [preview, setPreview] = useState(null)
  const [operation, setOperation] = useState(null)
  const [busy, setBusy] = useState(false)
  const [history, setHistory] = useState(null)
  async function previewOperation(recommendation) {
    setBusy(true); setError('')
    const request = { operation: recommendation.operation, column: recommendation.column,
      parameters: recommendation.parameters, source_version: profile.source_version }
    try {
      const result = await api(`datasets/${dataset.id}/preview-clean/`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(request) })
      setOperation(request); setPreview(result)
    } catch (err) { setError(err.message) }
    finally { setBusy(false) }
  }
  async function confirmOperation() {
    setBusy(true); setError('')
    try {
      const updated = await api(`datasets/${dataset.id}/clean/`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ...operation, preview_token: preview.preview_token, confirmed: true }) })
      setPreview(null); await uploaded(updated)
    } catch (err) { setError(err.message) }
    finally { setBusy(false) }
  }
  async function uploaded(data) {
    setDataset(data); setProfile(null); setError('')
    try {
      const [profileData, issueData, recommendationData, historyData] = await Promise.all([api(`datasets/${data.id}/profile/`), api(`datasets/${data.id}/issues/`), api(`datasets/${data.id}/recommendations/`), api(`datasets/${data.id}/history/`)])
      setProfile(profileData); setFindings(issueData.findings); setRecommendations(recommendationData.recommendations); setHistory(historyData)
    }
    catch (err) { setError(err.message) }
  }
  useEffect(() => {
    fetch('/api/health/').then(r => { if (!r.ok) throw new Error(); return r.json() })
      .then(() => setStatus('API connected')).catch(() => setStatus('API unavailable — start the backend.'))
  }, [])
  return <main><h1>DataSleuth</h1><p>Understand your data. Change it with confidence.</p><p role="status">{status}</p><Upload onUploaded={uploaded} />{error && <p role="alert">{error}</p>}{dataset && <><h2>{dataset.original_filename}</h2><Profile profile={profile} /><Findings findings={findings} recommendations={recommendations} onPreview={previewOperation} busy={busy} /><History dataset={dataset} history={history} /></>}{preview && <CleaningPreview preview={preview} onCancel={() => setPreview(null)} onConfirm={confirmOperation} busy={busy} />}</main>
}
