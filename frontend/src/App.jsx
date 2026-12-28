import { lazy, Suspense, useEffect, useState } from 'react'
import Profile from './components/Profile'
import Findings from './components/Findings'
import CleaningPreview from './components/CleaningPreview'
import History from './components/History'
import Icon from './components/Icon'
import { api, session, uploadCsv } from './services/api'
import useDataset from './hooks/useDataset'
import UploadPage from './pages/UploadPage'

const Charts = lazy(() => import('./components/Charts'))
const navigation = [
  ['upload', 'Upload dataset', 'upload'],
  ['overview', 'Overview', 'chart'],
  ['profile', 'Column profile', 'file'],
  ['findings', 'Quality findings', 'shield'],
  ['history', 'Export & history', 'history'],
]

export default function App() {
  const [status, setStatus] = useState('Connecting…')
  const {
    dataset,
    profile,
    findings,
    recommendations,
    history,
    loading,
    loadDataset,
  } = useDataset()
  const [error, setError] = useState('')
  const [preview, setPreview] = useState(null)
  const [operation, setOperation] = useState(null)
  const [busy, setBusy] = useState(false)
  const [recent, setRecent] = useState([])
  const [tab, setTab] = useState('upload')
  const [notice, setNotice] = useState('')
  const [maxBytes, setMaxBytes] = useState(20971520)
  const [publicMode, setPublicMode] = useState(false)
  const [sessionReady, setSessionReady] = useState(false)

  async function uploaded(data, nextTab = 'overview') {
    setError('')
    setNotice('')
    setTab(nextTab)
    try {
      const currentDataset = await loadDataset(data)
      if (!currentDataset) return false
      setRecent((items) =>
        [currentDataset, ...items.filter((item) => item.id !== data.id)].slice(
          0,
          8,
        ),
      )
      return true
    } catch (err) {
      setError(err.message)
      return false
    }
  }
  async function previewOperation(recommendation) {
    setBusy(true)
    setError('')
    setNotice('')
    const request = {
      operation: recommendation.operation,
      column: recommendation.column,
      parameters: recommendation.parameters,
      source_version: profile.source_version,
    }
    try {
      const result = await api(`datasets/${dataset.id}/preview-clean/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(request),
      })
      setOperation(request)
      setPreview(result)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }
  async function confirmOperation() {
    setBusy(true)
    setError('')
    try {
      const updated = await api(`datasets/${dataset.id}/clean/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...operation,
          preview_token: preview.preview_token,
          confirmed: true,
        }),
      })
      setPreview(null)
      await uploaded(updated, 'findings')
      setNotice(
        `Version ${updated.version_number} created. Your original file is unchanged.`,
      )
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }
  async function loadSample() {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const response = await fetch('/sample.csv')
      if (!response.ok) throw new Error('Sample could not be loaded.')
      const file = new File([await response.blob()], 'synthetic-sample.csv', {
        type: 'text/csv',
      })
      if (await uploaded(await uploadCsv(file, () => {}))) {
        setNotice(
          'Synthetic demonstration dataset loaded. These records are invented for testing.',
        )
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }
  useEffect(() => {
    let active = true
    session()
      .then((data) => {
        if (active) {
          setPublicMode(data.public_mode)
          setSessionReady(true)
        }
      })
      .catch(() => {
        if (active)
          setError(
            'Your browser session could not be started. Reload to retry.',
          )
      })
    api('health/')
      .then((data) => {
        if (active) {
          setStatus('API connected')
          if (data.limits) setMaxBytes(data.limits.max_upload_bytes)
        }
      })
      .catch(() => {
        if (active) setStatus('API unavailable — start the backend.')
      })
    api('datasets/')
      .then((data) => {
        if (active) setRecent((data.datasets || []).slice(0, 8))
      })
      .catch((err) => {
        if (active)
          setError(`Recent datasets could not be loaded. ${err.message}`)
      })
    return () => {
      active = false
    }
  }, [])
  const disabled = busy || loading || !sessionReady
  return (
    <div className="app-shell">
      <a href="#main-content" className="skip-link">
        Skip to content
      </a>
      <aside className="sidebar">
        <a
          className="brand"
          href="#"
          onClick={(e) => {
            e.preventDefault()
            if (!disabled) setTab('upload')
          }}
        >
          <span className="brand-mark">
            <Icon name="search" size={23} />
          </span>
          DataSleuth<span className="brand-dot">.</span>
        </a>
        <span className="nav-caption">WORKSPACE</span>
        <nav aria-label="Workspace">
          {navigation.map(([id, label, icon]) => (
            <button
              key={id}
              aria-current={tab === id ? 'page' : undefined}
              className={`nav-item ${tab === id ? 'active' : ''}`}
              disabled={disabled || (id !== 'upload' && !dataset)}
              onClick={() => setTab(id)}
            >
              <Icon name={icon} />
              {label}
              {id === 'findings' && !!findings.length && (
                <span className="nav-count">{findings.length}</span>
              )}
            </button>
          ))}
        </nav>
        <div className="recent">
          <span className="nav-caption">YOUR RECENT DATASETS</span>
          {recent.length ? (
            recent.map((d) => (
              <button
                className="recent-item"
                key={d.id}
                disabled={disabled}
                onClick={() => {
                  setNotice('')
                  uploaded(d)
                }}
              >
                <Icon name="file" size={16} />
                <span title={d.original_filename}>{d.original_filename}</span>
              </button>
            ))
          ) : (
            <p className="sidebar-note">
              Your uploaded datasets will appear here.
            </p>
          )}
        </div>
        <div className="sidebar-bottom">
          <Icon name="shield" />
          <strong>Your data. Your decisions.</strong>
          <p>
            Every change is previewed.
            <br />
            Every original is preserved.
          </p>
          <span className="local-label">
            {publicMode ? 'PRIVATE BROWSER SESSION' : 'LOCAL · SINGLE USER'}
          </span>
        </div>
      </aside>
      <div className="workspace">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace</span>
            <span className="breadcrumb-separator">/</span>
            <b>{navigation.find((n) => n[0] === tab)[1]}</b>
          </div>
          <span
            className={`connection ${status === 'API connected' ? 'connected' : ''}`}
            role="status"
          >
            <span />
            {status}
          </span>
        </header>
        <main id="main-content">
          {error && (
            <div className="error-banner" role="alert">
              <b>Something needs attention</b>
              <p>{error}</p>
              {dataset && !loading && (
                <button
                  className="secondary"
                  disabled={busy}
                  onClick={() => uploaded(dataset, tab)}
                >
                  Reload dataset
                </button>
              )}
            </div>
          )}
          {notice && (
            <div className="success-banner" role="status">
              {notice}
            </div>
          )}
          {tab === 'upload' ? (
            <UploadPage
              onUploaded={uploaded}
              maxBytes={maxBytes}
              disabled={disabled}
              onSample={loadSample}
              publicMode={publicMode}
            />
          ) : (
            <>
              <div className="dataset-heading">
                <div>
                  <span className="eyebrow">YOUR DATASET WORKSPACE</span>
                  <h1>{dataset?.original_filename}</h1>
                  <p>
                    {profile
                      ? `${profile.row_count.toLocaleString()} rows · ${profile.column_count} columns · ${(dataset.file_size / 1024).toFixed(1)} KiB source`
                      : 'Loading dataset…'}
                  </p>
                </div>
                <span className="version-badge">
                  <Icon name="shield" size={16} /> Original preserved
                </span>
              </div>
              {loading && (
                <div className="loading-panel" role="status">
                  <span className="loading-dot" />
                  Preparing your dataset profile…
                </div>
              )}
              {!loading && profile && (
                <>
                  {tab === 'overview' && (
                    <>
                      <Profile profile={profile} mode="overview" />
                      <Suspense fallback={<p role="status">Loading charts…</p>}>
                        <Charts profile={profile} />
                      </Suspense>
                      <div className="next-step card">
                        <div>
                          <span className="eyebrow">THE NEXT STEP</span>
                          <h2>
                            {findings.length
                              ? `${findings.length} findings to explore`
                              : 'Take a closer look'}
                          </h2>
                          <p>
                            Findings are prompts for investigation. Your
                            intended use determines what matters.
                          </p>
                        </div>
                        <button onClick={() => setTab('findings')}>
                          Review findings <Icon name="arrow" size={16} />
                        </button>
                      </div>
                    </>
                  )}
                  {tab === 'profile' && <Profile profile={profile} />}
                  {tab === 'findings' && (
                    <Findings
                      key={profile.source_version}
                      findings={findings}
                      recommendations={recommendations}
                      onPreview={previewOperation}
                      busy={busy}
                    />
                  )}
                  {tab === 'history' && (
                    <History dataset={dataset} history={history} />
                  )}
                </>
              )}
            </>
          )}
        </main>
        <footer className="workspace-footer">
          <span>DataSleuth · Explain. Preview. Decide.</span>
          <span>CSV-only MVP</span>
        </footer>
      </div>
      {preview && (
        <CleaningPreview
          preview={preview}
          onCancel={() => setPreview(null)}
          onConfirm={confirmOperation}
          busy={busy}
          error={error}
        />
      )}
    </div>
  )
}
