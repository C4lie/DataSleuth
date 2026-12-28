# DataSleuth

[![CI](https://github.com/C4lie/DataSleuth/actions/workflows/ci.yml/badge.svg)](https://github.com/C4lie/DataSleuth/actions/workflows/ci.yml)

DataSleuth profiles CSV files, flags common data-quality issues, and previews changes before saving a separate cleaned version. Each approved operation is recorded in a downloadable log. Original files stay unchanged.

The local CSV-only MVP is implemented. A public deployment is in preparation with private browser sessions, CSRF protection, quotas and PostgreSQL storage. No live public deployment is claimed yet; human usability targets remain unverified. Scope follows the supplied [PRD](DataSleuth_Product_Requirements_Document.docx) and [AGENTS.md](AGENTS.md). See [progress](docs/PROGRESS.md), [test evidence](docs/TEST_REPORT.md) and [requirements traceability](docs/IMPLEMENTATION_PLAN.md).

## Features

- Select or drag/drop a UTF-8/BOM CSV; upload progress, validation and recoverable errors. A clearly labeled synthetic sample is included.
- Explore rows/columns/memory, inferred types, missing/unique/repeated values, exact duplicates, numeric statistics/distributions, top categories and conservative ISO date hints.
- Inspect six quality checks: missing values, exact duplicate rows, constant columns, IQR outliers, mixed numeric/text values and high-cardinality/identifier heuristics.
- Read deterministic suggestions with reasons, assumptions, risks and expected impact. Outliers are investigation prompts and are never automatically removed.
- Preview one operation at a time: median fill, mode fill, explicit missing category, exact duplicate removal or reviewed numeric conversion.
- Confirm a bounded before/after preview to create an immutable output version. Signed previews expire after 15 minutes and reject stale/mismatched requests.
- Download the current or an earlier CSV version, JSON operation log and JSON summary report. Review history in the responsive dashboard.

Original bytes and untouched internal cell strings are preserved. Downloads apply documented spreadsheet-safety escaping; exported values can therefore differ from internal values.

## Architecture and stack

React 19 + Vite + JavaScript + plain CSS + Recharts; Django 5.2 LTS + Django REST Framework; Pandas + NumPy; SQLite and private local storage. Dependencies are pinned in Python requirements and the npm lockfile. No LLM, model training, paid API, queue or distributed service is required. IQR is a statistical heuristic; Scikit-learn is deferred until an implemented feature needs it.

```mermaid
flowchart LR
  UI[React dashboard] -->|same-origin REST| API[Django / DRF]
  API --> S[Dataset and cleaning services]
  S --> E[Independent Pandas / NumPy engine]
  S --> DB[(SQLite metadata / versions / audit)]
  S --> F[(Private original and output files)]
  API --> R[Controlled CSV / JSON downloads]
```

Engine functions have no Django, ORM or HTTP imports. Views validate and orchestrate services. Dataset UUIDs identify roots; immutable version UUIDs identify sources/outputs. Apply checks the current version, source hash and signed preview, then saves metadata and audit records transactionally. Model fields and constraints avoid SQLite-specific SQL to ease a later PostgreSQL migration.

```text
frontend/
  public/sample.csv           Synthetic demonstration data
  src/components/             Upload, profile, charts, findings, preview, history
  src/services/api.js         HTTP and upload progress
  src/hooks/useDataset.js     Version-consistent dataset loading
  src/pages/UploadPage.jsx     Upload page
  src/App.jsx                 Workspace navigation and cleaning workflow
backend/
  config/                     Settings, URLs, WSGI
  datasets/                   API, services, private storage, models, migrations
  engine/                     Validators, profiler, detectors, recommender, cleaner
  reports/                    Safe export and summary/audit generation
  tests/fixtures/             Synthetic valid and invalid CSVs
  benchmark.py                Deterministic profiling measurement
storage/                      Ignored private files; never served as media
docs/                         Plan, progress, decisions, API, tests, security, screenshots
.github/workflows/ci.yml       Backend/frontend verification in GitHub Actions
```

## Install and run

Tested locally with Python **3.11.9**, Node **24.0.2**, npm **11.12.1** on Windows. Use patched supported runtimes before hosting. Commands below run from the repository root unless noted. No global Python packages are needed.

### Backend

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py runserver 127.0.0.1:8000
```

For runtime-only installation use `backend/requirements.txt`. Migrations create `backend/db.sqlite3`; no database server or seed data is required. On Linux/macOS use `.venv/bin/python` in place of the Windows interpreter path.

### Frontend

In a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open the URL printed by Vite (normally [http://127.0.0.1:5173](http://127.0.0.1:5173)). The frontend proxies `/api` to Django at `127.0.0.1:8000`, preserving Host for same-origin write protection. No permissive CORS configuration is used.

If port 8000 is unavailable, start Django on another loopback port and set the target **before** starting Vite:

```powershell
$env:DATASLEUTH_API_TARGET='http://127.0.0.1:8001'
npm run dev
```

On Windows, stop Vite before running `npm ci` to release its native dependency files.

### Configuration

[.env.example](.env.example) documents safe defaults. The application reads **process environment variables**; it does not automatically load `.env`. Set values in the launching shell, for example `$env:DATASLEUTH_MAX_ROWS='50000'`.

| Variable | Default / behavior |
| --- | --- |
| `DJANGO_DEBUG` | `1` for local development |
| `DJANGO_SECRET_KEY` | Blank/unset generates a random per-process development key; set a strong persistent ≥50-character key with debug disabled |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,testserver`; use explicit hosts before hosting |
| `DATASLEUTH_STORAGE` | Absolute repository `storage/` path |
| `DATASLEUTH_MAX_UPLOAD_BYTES` | `20971520` (20 MiB) |
| `DATASLEUTH_MAX_ROWS` | `100000` |
| `DATASLEUTH_MAX_COLUMNS` | `200` |
| `DATASLEUTH_MAX_CELLS` | `1000000` data cells |
| `DATASLEUTH_MAX_OUTPUT_BYTES` | Three times upload cap (60 MiB by default) |
| `DATASLEUTH_MAX_VERSIONS` | `100` cleaned versions per dataset |
| `DATASLEUTH_LOG_LEVEL` | `WARNING`; `INFO` adds job/dataset IDs, stage, status and duration without row data |
| `DATASLEUTH_API_TARGET` | Vite-only API target; defaults to `http://127.0.0.1:8000` |

Parser limits also include 65,536 characters per cell and 120 characters per header. Headers must be named, unique and not entirely numeric. One-column CSV works; ambiguous unsupported delimiters, empty/header-only files and ragged rows are rejected. Configured size alone does not override row/column/cell limits. Changing a development process or secret invalidates pending previews; preview again.

## How to use

1. Upload a supported CSV or click **Try a synthetic sample**.
2. Open **Overview** and **Column profile**; inspect summary tables and distributions.
3. Open **Quality findings**, filter a type and click **Inspect finding**.
4. Read the recommendation's assumptions and risks, then click **Preview operation**.
5. Check affected rows and changed samples. Cancel or click **Confirm and create cleaned copy**.
6. Use **Export & history** for current/prior CSVs, the operation log and summary report. Multiple approved operations form a version chain.

The first ten rows and at most five changed rows are shown; sample cells are truncated to 120 characters. Small samples may omit important context. Statistics are approximate finite floating-point summaries; unrepresentable/non-finite results are JSON null. Numeric conversion preserves decimal integer precision while deliberately normalizing formatting. Date inference only labels sufficiently reliable ISO-style dates; it never converts source values.

Missing tokens are trimmed, case-insensitive empty/whitespace, `NA`, `N/A`, `null`, `none` and `nan`. These rules affect diagnostics and explicitly chosen cleaning operations; upload does not silently replace tokens. Exact duplicates use raw-string equality. Constants ignore missing tokens. IQR flags values outside Q1−1.5×IQR and Q3+1.5×IQR with at least four finite observations.

## API

[Full request/response contracts](docs/API_DOCUMENTATION.md) cover:

```text
GET  /api/health/
POST /api/datasets/upload/
GET  /api/datasets/
GET  /api/datasets/{id}/profile/
GET  /api/datasets/{id}/issues/
GET  /api/datasets/{id}/recommendations/
POST /api/datasets/{id}/preview-clean/
POST /api/datasets/{id}/clean/
GET  /api/datasets/{id}/download/
GET  /api/datasets/{id}/history/
GET  /api/datasets/{id}/report/
```

There is **no authentication** in the local MVP. Bind loopback. Opaque identifiers and browser origin checks do not provide multi-user authorization.

## Tests and quality checks

From the repository root:

```powershell
.\.venv\Scripts\python.exe backend/manage.py test tests
.\.venv\Scripts\python.exe backend/manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe -m ruff check backend
.\.venv\Scripts\python.exe -m black --check backend
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe backend/benchmark.py --rows 10000
```

From `frontend/`:

```powershell
npm run lint
npm run format:check
npm test
npm run build
```

Django tests cover original-file integrity, signed confirmation, output/log round trips, actual 20 MiB boundaries and security failures. React Testing Library tests cover user states, version consistency and approval. See the [test report](docs/TEST_REPORT.md) for results and browser checks. [GitHub Actions](https://github.com/C4lie/DataSleuth/actions/workflows/ci.yml) runs backend and frontend checks on pushes and pull requests.

## Screenshots

Actual local captures using only invented demonstration records:

![Upload workspace](docs/screenshots/upload.jpg)

[Dataset overview and charts](docs/screenshots/overview.jpg) · [Mobile upload layout](docs/screenshots/mobile-upload.jpg)

## Privacy, export and limitations

Originals and output versions stay in private local storage. SQLite persists metadata, bounded diagnostic examples and history. No external AI or font service receives data. There is no automatic retention/deletion. To erase all datasets, stop servers, save wanted exports, remove `storage/originals`, `storage/outputs` and `backend/db.sqlite3`, then run migrations. This removes all local profiles/history as well. No selective delete UI is implemented.

CSV downloads quote fields and apostrophe-prefix formula-risk cells/headers (including full-width variants, leading whitespace and negative-number strings). Internal versions remain unchanged. Spreadsheet behavior varies and saving/reopening may remove escaping; do not enable untrusted formulas. CSV does not preserve workbook formatting or complete type metadata. See [security and deployment notes](docs/SECURITY_AND_DEPLOYMENT.md).

Processing is synchronous and bounded for local small-to-medium files. A measured synthetic 10,000×6 CSV took **3.173 s** for parse/profile/detect/recommend with memory tracing, excluding HTTP/database. This is a single fixture/hardware result, not a maximum-size performance guarantee.

No public deployment, login, HTML report, Excel/JSON ingestion, custom rules or ML-readiness assessment is claimed. Human comprehension targets, independent security/load testing, licensed public dataset comparisons and clean-machine setup on another host remain unverified. Deployment preparation is documented; development servers are not production servers.

## Roadmap

The [separate future backlog](docs/FUTURE_BACKLOG.md) covers format support, custom rules, ML-readiness/imbalance/leakage warnings, version/schema/distribution comparison, advanced anomalies, background processing, account authentication, private object storage and integrations. PostgreSQL and anonymous visitor isolation were advanced under the user-approved public deployment scope; the other backlog features remain deferred. Immediate release follow-up is public hosting verification and pilot usability validation.

## Public hosting

Public mode adds private anonymous browser sessions, CSRF protection, owner checks, database-backed quotas/rate limiting and temporary PostgreSQL storage. It preserves the local workflow. Hosting is being prepared on Vercel Hobby and Supabase Free; no live demo URL is claimed until verified. See the [deployment runbook](docs/DEPLOYMENT.md) and [security boundary](docs/SECURITY_AND_DEPLOYMENT.md).

The hosted demo uses a 4 MiB cap to fit the provider request limit; local defaults remain 20 MiB. Public records expire after 24 hours and cleanup is periodic. Clearing cookies loses access. Upload only non-sensitive, disposable data; free services can pause or exhaust their quotas. No service can be guaranteed unhackable.
