import { useEffect, useRef } from 'react'

export default function CleaningPreview({
  preview,
  onConfirm,
  onCancel,
  busy,
  error,
}) {
  const dialog = useRef(null)
  useEffect(() => {
    const element = dialog.current
    if (element && !element.open) element.showModal()
    return () => {
      element?.close()
    }
  }, [])
  const describe = (row) =>
    row
      ? Object.entries(row)
          .map(
            ([key, value]) =>
              `${key}: ${value === '' || value == null ? '(empty)' : value}`,
          )
          .join(' · ')
      : 'Row removed'
  return (
    <dialog
      ref={dialog}
      aria-labelledby="preview-title"
      onCancel={(e) => {
        e.preventDefault()
        if (!busy) onCancel()
      }}
    >
      <div className="modal-body">
        <span className="eyebrow">REVIEW BEFORE CHANGING</span>
        <h2 id="preview-title">Preview cleaning operation</h2>
        {error && (
          <p role="alert" className="error-banner">
            {error}
          </p>
        )}
        <p>
          {preview.operation.replaceAll('_', ' ')}
          {preview.column ? ` · ${preview.column}` : ''}
        </p>
        <div className="metrics">
          <article>
            <span>Affected rows</span>
            <strong>{preview.affected_rows}</strong>
          </article>
          <article>
            <span>Rows before → after</span>
            <strong>
              {preview.rows_before} → {preview.rows_after}
            </strong>
          </article>
          <article>
            <span>Missing cells before → after</span>
            <strong>
              {preview.null_count_before} → {preview.null_count_after}
            </strong>
          </article>
        </div>
        <h3>Sample of changed rows</h3>
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Data row</th>
                <th>Before</th>
                <th>After</th>
              </tr>
            </thead>
            <tbody>
              {preview.sample_changes.map((row) => (
                <tr key={row.data_row_number}>
                  <th>{row.data_row_number}</th>
                  <td>{describe(row.before)}</td>
                  <td>{describe(row.after)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="muted">{preview.note}</p>
        <p>
          The original file will stay unchanged. Confirming creates a new
          version and records this operation. Preview expires in 15 minutes.
        </p>
        <div className="actions">
          <button className="secondary" disabled={busy} onClick={onCancel}>
            Cancel
          </button>
          <button
            disabled={busy || preview.affected_rows === 0}
            onClick={onConfirm}
          >
            {busy ? 'Applying…' : 'Confirm and create cleaned copy'}
          </button>
        </div>
      </div>
    </dialog>
  )
}
