import { Fragment, useState } from 'react'

export default function Findings({
  findings = [],
  recommendations = [],
  onPreview,
  busy = false,
}) {
  const [filter, setFilter] = useState('all')
  const [selected, setSelected] = useState(null)
  const severityOrder = { high: 0, medium: 1, low: 2 }
  const visible = findings
    .filter((f) => filter === 'all' || f.issue_type === filter)
    .sort((a, b) => severityOrder[a.severity] - severityOrder[b.severity])
  return (
    <section aria-labelledby="findings-heading">
      <div className="section-heading">
        <h2 id="findings-heading">
          Quality findings <span className="badge">{findings.length}</span>
        </h2>
        <label>
          Filter findings{' '}
          <select value={filter} onChange={(e) => setFilter(e.target.value)}>
            <option value="all">All issue types</option>
            {[...new Set(findings.map((f) => f.issue_type))].map((type) => (
              <option key={type} value={type}>
                {type.replaceAll('_', ' ')}
              </option>
            ))}
          </select>
        </label>
      </div>
      {!findings.length && (
        <p>
          No supported issues found. This does not guarantee fitness for every
          use.
        </p>
      )}
      <div className="finding-list">
        {visible.map((f, index) => (
          <Fragment key={f.id}>
            {(index === 0 || visible[index - 1].severity !== f.severity) && (
              <h3 className="finding-group-heading">
                {f.severity} severity findings
              </h3>
            )}
            <article className="finding">
              <div>
                <span className={`badge ${f.severity}`}>
                  {f.severity} severity
                </span>
                <h4 className="finding-title">
                  {f.issue_type.replaceAll('_', ' ')}
                </h4>
                <p>
                  {f.column || 'All columns'} · {f.count} ({f.percentage}%)
                </p>
                <p>{f.explanation}</p>
              </div>
              <button
                className="secondary"
                onClick={() => setSelected(selected === f.id ? null : f.id)}
                aria-expanded={selected === f.id}
              >
                Inspect finding
              </button>
              {selected === f.id && (
                <div className="finding-detail">
                  <h4>Evidence</h4>
                  <dl className="evidence-list">
                    {Object.entries(f.evidence).map(([key, value]) => (
                      <div key={key}>
                        <dt>{key.replaceAll('_', ' ')}</dt>
                        <dd>
                          {Array.isArray(value)
                            ? value.join(', ')
                            : typeof value === 'boolean'
                              ? value
                                ? 'Yes'
                                : 'No'
                              : (value ?? 'Not finite')}
                        </dd>
                      </div>
                    ))}
                  </dl>
                  {recommendations
                    .filter((r) => r.issue_reference === f.id)
                    .map((r) => (
                      <div key={`${r.issue_reference}-${r.operation}`}>
                        <h4>{r.label}</h4>
                        <p>{r.explanation}</p>
                        <p>
                          <b>Reason:</b> {r.reason}
                        </p>
                        <p>
                          <b>Assumptions:</b> {r.assumptions}
                        </p>
                        <p>
                          <b>Risk:</b> {r.risk}
                        </p>
                        <p>
                          <b>Expected impact:</b> {r.expected_impact}
                        </p>
                        {r.operation !== 'review' && (
                          <button disabled={busy} onClick={() => onPreview(r)}>
                            Preview operation
                          </button>
                        )}
                      </div>
                    ))}
                </div>
              )}
            </article>
          </Fragment>
        ))}
      </div>
    </section>
  )
}
