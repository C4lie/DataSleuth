import Upload from '../components/Upload'
import Icon from '../components/Icon'

export default function UploadPage({
  onUploaded,
  maxBytes,
  disabled,
  onSample,
  publicMode,
}) {
  return (
    <>
      <div className="page-intro">
        <span className="eyebrow">A LITTLE CLARITY GOES A LONG WAY</span>
        <h1>Get to know your data.</h1>
        <p>
          Find the gaps, understand the unusual, and make thoughtful changes.
          <br className="desktop-break" /> A clearer dataset starts with a
          closer look.
        </p>
      </div>
      <div className="workflow-strip">
        {[
          'Upload a CSV',
          'Explore findings',
          'Preview & approve',
          'Export a new copy',
        ].map((step, i) => (
          <div key={step}>
            <span>{i + 1}</span>
            {step}
            {i < 3 && <Icon name="arrow" size={16} />}
          </div>
        ))}
      </div>
      <div className="upload-grid">
        <article className="card upload-card">
          <Upload
            onUploaded={onUploaded}
            maxBytes={maxBytes}
            disabled={disabled}
            publicMode={publicMode}
          />
          <div className="sample-row">
            <span>Just exploring?</span>
            <button
              className="text-button"
              onClick={onSample}
              disabled={disabled}
            >
              Try a synthetic sample <Icon name="arrow" size={16} />
            </button>
          </div>
        </article>
        <div className="principles">
          <div className="principle">
            <Icon name="chart" />
            <h3>See the whole picture</h3>
            <p>
              Column profiles, missing values, duplicates, and patterns worth
              investigating.
            </p>
          </div>
          <div className="principle">
            <Icon name="search" />
            <h3>Understand the “why”</h3>
            <p>
              Clear evidence and practical suggestions, with assumptions and
              risks explained.
            </p>
          </div>
          <div className="principle">
            <Icon name="shield" />
            <h3>Stay in control</h3>
            <p>
              Review every change before it happens. Your original always stays
              intact.
            </p>
          </div>
        </div>
      </div>
      <p className="footer-note">
        Designed for small-to-medium CSVs. No quality score, no automatic
        cleaning, no external AI services.
      </p>
    </>
  )
}
