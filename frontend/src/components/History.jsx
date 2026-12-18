export default function History({ dataset, history }) {
  const base = `/api/datasets/${dataset.id}/`
  return (
    <section aria-labelledby="history-heading">
      <h2 id="history-heading">Export & operation history</h2>
      <p>
        Download the current version or review an earlier copy. The original
        stays unchanged.
      </p>
      <div className="actions export-actions">
        <a className="button" href={`${base}download/`}>
          Download current CSV
        </a>
        <a className="button secondary" href={`${base}history/?download=1`}>
          Download operation log
        </a>
        <a className="button secondary" href={`${base}report/`}>
          Download summary report
        </a>
      </div>
      <p className="notice">
        Spreadsheet safety: exported cells and headers starting with formula
        characters (=, +, −, @, including full-width variants) or certain
        whitespace are prefixed with an apostrophe. This includes
        negative-number strings. Internal versions remain unchanged. CSV cannot
        preserve spreadsheet formatting or full type metadata. Spreadsheet
        behavior varies; re-saving a CSV may remove these protections.
      </p>
      {!history && <p role="status">Loading history…</p>}
      {history && (
        <>
          <p className="muted">Dataset ID: {dataset.id}</p>
          {!history.operations.length && (
            <p>No cleaning operations applied yet.</p>
          )}
          {history.operations.map((op) => (
            <article className="history-item" key={op.id}>
              <span className="history-dot" />
              <div>
                <h3>{op.operation.replaceAll('_', ' ')}</h3>
                <p>
                  {op.column || 'All columns'} · {op.affected_rows} rows
                  affected ·{' '}
                  <time dateTime={op.timestamp}>
                    {new Date(op.timestamp).toLocaleString()}
                  </time>
                </p>
                <p className="muted">{op.summary}</p>
                <details>
                  <summary>Operation details</summary>
                  <p>Source version: {op.source_version}</p>
                  <p>Output version: {op.output_version}</p>
                  <pre>{JSON.stringify(op.parameters, null, 2)}</pre>
                </details>
              </div>
            </article>
          ))}
          <h3>Preserved versions</h3>
          <div className="version-list">
            {history.versions.map((v) => (
              <a
                className="version-link"
                key={v.id}
                href={`${base}download/?version=${v.id}`}
              >
                {v.number === 0
                  ? 'Original · safe CSV export'
                  : `Version ${v.number}`}{' '}
                <span>{v.row_count} rows</span>
              </a>
            ))}
          </div>
        </>
      )}
    </section>
  )
}
