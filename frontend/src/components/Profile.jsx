export default function Profile({ profile }) {
  if (!profile) return <p role="status">Loading profile…</p>
  return <section>
    <div className="metrics">{[['Rows', profile.row_count], ['Columns', profile.column_count], ['Exact duplicate rows', profile.duplicate_row_count], ['Memory', `${(profile.memory_bytes / 1024).toFixed(1)} KiB`]].map(([label, value]) => <article key={label}><span>{label}</span><strong>{value?.toLocaleString()}</strong></article>)}</div>
    <h2>Column profile</h2><p className="muted">Types are inferred for analysis. Your source values remain unchanged.</p>
    <div className="table-scroll"><table><thead><tr><th>Column</th><th>Inferred type</th><th>Missing</th><th>Unique</th><th>Repeated values</th><th>Summary</th></tr></thead><tbody>{profile.columns?.map(c => <tr key={c.name}><th scope="row">{c.name}</th><td>{c.type}</td><td>{c.missing_count} ({c.missing_percentage}%)</td><td>{c.unique_count}</td><td>{c.duplicate_value_count}</td><td>{c.statistics ? `Min ${c.statistics.min} · Median ${c.statistics.median} · Max ${c.statistics.max}` : c.top_values.map(v => `${v.value} (${v.count})`).join(', ') || 'No non-missing values'}</td></tr>)}</tbody></table></div>
    <h2>Dataset preview</h2><p className="muted">First {profile.preview?.length} rows; cells truncated to 120 characters.</p>
    <div className="table-scroll"><table><thead><tr>{profile.columns?.map(c => <th key={c.name}>{c.name}</th>)}</tr></thead><tbody>{profile.preview?.map((row, i) => <tr key={i}>{profile.columns.map(c => <td key={c.name}>{row[c.name] || <span className="muted">empty</span>}</td>)}</tr>)}</tbody></table></div>
    <p className="muted">{profile.parsing_rules}</p>
  </section>
}
