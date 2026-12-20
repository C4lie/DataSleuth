import { useState } from 'react'
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts'

export default function Charts({ profile }) {
  const [selected, setSelected] = useState('')
  const columns = profile.columns.filter((c) => c.type !== 'empty')
  const column = columns.find((c) => c.name === selected) || columns[0]
  const data = column?.distribution
    ? column.distribution.map((b) => ({
        label: `${Number(b.lower?.toPrecision(3))}…${Number(b.upper?.toPrecision(3))}`,
        count: b.count,
      }))
    : (column?.top_values || []).map((v) => ({
        label: v.value,
        count: v.count,
      }))
  return (
    <div className="chart-grid">
      <article className="card">
        <div className="section-heading">
          <div>
            <span className="eyebrow">COMPLETENESS</span>
            <h3>Missing values by column</h3>
          </div>
          <span className="muted">Top 12 · %</span>
        </div>
        <div
          className="chart-container"
          role="img"
          aria-label="Missing-value percentages by column; exact values are in the column profile table"
        >
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={[...profile.columns]
                .sort((a, b) => b.missing_percentage - a.missing_percentage)
                .slice(0, 12)}
              margin={{ top: 12, right: 12, left: -20, bottom: 0 }}
            >
              <CartesianGrid vertical={false} stroke="#e8ede8" />
              <XAxis
                dataKey="name"
                tick={{ fontSize: 11 }}
                tickFormatter={(v) =>
                  v.length > 12 ? `${v.slice(0, 12)}…` : v
                }
              />
              <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar
                dataKey="missing_percentage"
                name="Missing %"
                fill="#488c74"
                radius={[4, 4, 0, 0]}
                isAnimationActive={false}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <p className="muted">
          Missingness depends on context. Counts alone do not determine whether
          a column should be removed.
        </p>
      </article>
      <article className="card">
        <div className="section-heading">
          <div>
            <span className="eyebrow">DISTRIBUTION</span>
            <h3>A closer look</h3>
          </div>
          <label className="compact-label">
            Column
            <select
              aria-label="Chart column"
              value={column?.name || ''}
              onChange={(e) => setSelected(e.target.value)}
            >
              {columns.map((c) => (
                <option key={c.name}>{c.name}</option>
              ))}
            </select>
          </label>
        </div>
        {data.length ? (
          <div
            className="chart-container"
            role="img"
            aria-label={`Value distribution for ${column.name}`}
          >
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={data}
                margin={{ top: 12, right: 12, left: -20, bottom: 0 }}
              >
                <CartesianGrid vertical={false} stroke="#e8ede8" />
                <XAxis
                  dataKey="label"
                  tick={{ fontSize: 10 }}
                  tickFormatter={(v) =>
                    v.length > 12 ? `${v.slice(0, 12)}…` : v
                  }
                />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar
                  dataKey="count"
                  name="Rows"
                  fill="#c79c57"
                  radius={[4, 4, 0, 0]}
                  isAnimationActive={false}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p>No observed values to chart.</p>
        )}
        <p className="muted">
          {column?.type === 'numeric'
            ? 'Finite, non-missing values grouped into up to eight bins.'
            : 'Five most frequent non-missing values. Labels may be truncated.'}
        </p>
      </article>
    </div>
  )
}
