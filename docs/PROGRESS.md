# DataSleuth progress

## Public deployment preparation — 28 December 2026

- P1 implemented: signed private browser sessions, ownership on every dataset endpoint, CSRF for anonymous writes, security headers, frontend bootstrap and upload acknowledgement.
- P2 implemented: transactional private PostgreSQL file storage, global/per-visitor quotas, shared rate counters, 24-hour access expiry and authorized periodic cleanup. Local mode is preserved.
- Verified 55 backend and 13 frontend tests; frontend lint passes. Real Supabase PostgreSQL runtime-role upload → preview → confirm → new version → export and foreign-access denial passed; original bytes stayed unchanged. Runtime CREATE TABLE was denied. Disposable synthetic records from that check were removed.
- Created separate DataSleuth projects on the connected Supabase Free organization and Vercel Hobby team. Existing projects were not changed. No paid upgrade was authorized or performed.
- P3 blocked on account reconnection: protected Vercel Services build passed for `a3bb73a` (12-second build; Python 3.12 and Node 22), and [GitHub CI](https://github.com/C4lie/DataSleuth/actions/runs/52243284136) passed. The preview API cannot connect through the direct IPv6 endpoint from Vercel; the exact transaction-pooler host is required. The user then selected a different Supabase organization (`prizxbiknsnidxcxzike`), which the current connector cannot access, and will reconnect Supabase. The unused initial project was paused after the organization change; existing unrelated projects remain untouched. Do not promote the preview or claim a working public deployment.
- Added safe 503/no-store handling for database outages and export-size validation before accepting public uploads/cleaning previews. Regression tests pass. Supabase security/performance/health checks reported no warning-or-higher findings in the initial project; this does not certify the application or the newly selected organization.

## Publication review — 20 December 2026

Reviewed the processing engine, Django API/services/models/migrations, React components, styles, tests, fixtures, configuration, dependencies, CI and documentation before publication to [C4lie/DataSleuth](https://github.com/C4lie/DataSleuth).

- Moved dataset loading into `useDataset` and the upload screen into `UploadPage`. The dashboard now updates its profile, findings, recommendations and history as one version-checked result.
- Bound operation history to its source version. Added regression tests for mixed-version responses and late requests replacing a newer selection.
- Separated a busy/unavailable database (503) from a stale cleaning preview (409); verified output cleanup on database failure.
- Standardized Python imports, simplified nested rendering/conditionals, removed redundant CSS overrides and unused font declarations, and shortened existing comments. Django migration headers were retained.
- Updated README, API docs, requirement mapping and test report. Local checks pass: 41 backend tests, 11 frontend tests, Python/JavaScript lint and formatting, migration consistency, dependency checks and production build.

Published `main` at commit `3faf060`. Both GitHub-hosted backend and frontend jobs passed in [CI run 1](https://github.com/C4lie/DataSleuth/actions/runs/50591444461). README, progress, test report and the existing local release tag were verified remotely. No private uploads, local database or `.env` files are part of the publication.

## Current milestone and scope

**M8 local engineering/release preparation complete.** The CSV-only local single-user MVP supports the full upload → validate → profile → findings → recommendations → preview → explicit approval → immutable output → CSV/log/report download workflow. The documented automated suite and browser checks pass. The source repository and CI are published. Public application hosting and human usability/research criteria remain pending.

Complete source PRD v1.0 sections 1–22 and AGENTS.md were read before planning or code changes. The initial workspace contained only those documents. They were preserved. [Implementation plan and requirement mapping](IMPLEMENTATION_PLAN.md), [decisions](DECISIONS.md), [API](API_DOCUMENTATION.md), [test report](TEST_REPORT.md), [security/deployment review](SECURITY_AND_DEPLOYMENT.md) and [future backlog](FUTURE_BACKLOG.md) are maintained.

## Task tracker

| Task | Status | Concrete evidence |
| --- | --- | --- |
| DS-001 foundation | Done | React/Vite + Django/DRF; migrations, health tests and direct/proxied HTTP 200; local Git initialized |
| DS-002 upload | Done | Strict parser, streamed/configured limits, private UUID filenames, immutable originals; upload/edge/security tests; actual 20 MiB boundary |
| DS-003 profiler | Done | Numeric/category/mixed/ISO-date/empty/extreme cases; string-preserving diagnostics; bounded payload tests and real dashboard |
| DS-004 detectors | Done | Six deterministic checks tested; evidence, severity and conservative caveats in UI |
| DS-005 recommendations | Done | Rule tests cover median/mode/category/duplicates/conversion and review-only advice; assumptions/risks/impact rendered |
| DS-006 preview | Done | Five cleaning operations tested; signed 15-minute previews, changed samples/null counts; explicit confirm/cancel/no-op UI tests |
| DS-007 apply/export/history | Done | Immutable chain, source hash unchanged, stale/tamper/expiry/mismatch rejection; CSV round trip/formula escaping; JSON log/report and browser download |
| DS-008 dashboard | Done locally | Responsive upload, recent datasets, overview, columns, charts, filtered findings/details, modal, history/exports; real desktop/mobile screenshots |
| DS-009 security/integration QA | Done for documented scope | 41 backend tests + 11 frontend tests, lint/format/build/migration/dependency checks; browser and live HTTP flow; security limitations documented |
| DS-010 deployment/portfolio | Partially complete | Public GitHub repository, README, screenshots, technical docs and passing hosted CI; application hosting/demo recording/human validation pending |

## Final verification commands and results

Executed from repository root unless noted, on Windows with Python 3.11.9, Node 24.0.2, npm 11.12.1 and Git 2.53.0:

| Command/check | Actual result |
| --- | --- |
| `.venv/Scripts/python.exe backend/manage.py test tests` | **41 passed**, 2.317 s in the publication-review run; no system-check issues |
| `.venv/Scripts/python.exe backend/manage.py migrate` | All migrations applied; final run no migrations to apply |
| `.venv/Scripts/python.exe backend/manage.py makemigrations --check --dry-run` | No changes detected |
| `.venv/Scripts/python.exe -m ruff check backend` | Pass |
| `.venv/Scripts/python.exe -m black --check backend` | Pass; 40 files unchanged |
| `.venv/Scripts/python.exe -m pip check` | No broken requirements |
| `npm ci` in frontend | Clean lockfile install succeeded; 253 packages added, audit reported zero vulnerabilities |
| `npm run lint` in frontend | Pass |
| `npm run format:check` in frontend | All matched files use Prettier style |
| `npm test` in frontend | **11 tests passed** across 7 files in the publication-review run |
| `npm run build` in frontend | Pass; main JS ~242 kB and lazy chart chunk ~417 kB before gzip |
| `backend/benchmark.py --rows 10000` | 347,330-byte 10,000×6 synthetic fixture; 3.173 s parse/profile/detect/recommend, 6.35 MiB traced Python peak; excludes HTTP/database and total RSS |
| Real browser workflow | Synthetic sample 16×5; previewed and confirmed one duplicate removal; version 1 had 15 rows; history and CSV download succeeded |
| Responsive visual check | Desktop and 390×844 mobile; screenshots saved; viewport override reset |
| Final live HTTP smoke | Passed through the restarted Vite/Django pair: upload, diagnostics, median preview/confirmation, output CSV, formula escaping, original integrity, log and report |

The frontend workflow test uses mocked HTTP responses. Real backend HTTP/browser checks are separate evidence; no end-user comprehension or public-hosting success is inferred.

## Files created or modified

- `backend/config`, `manage.py`, runtime/development requirements: Django configuration, health/API routing and environment bounds.
- `backend/datasets`: models/migrations, request serializers, thin views, private storage and upload/cleaning services, streaming upload guard and origin/request middleware.
- `backend/engine`: strict CSV parsing, profiling, detectors, recommendations and copy-based allowlisted cleaning; independent of Django.
- `backend/reports`: formula-conscious CSV exports, human/JSON audit and summary reports.
- `backend/tests`, synthetic fixtures and `benchmark.py`: unit/API/security/edge/full-workflow tests and reproducible measurements.
- `frontend/src`, configs, package pins/lockfile and public sample: dashboard, charts, uploads, findings, preview approval, history/exports, component/workflow tests, styling and formatting/lint setup.
- Root README, `.env.example`, `.gitignore`, `.gitattributes`, `.github/workflows/ci.yml`, docs and real screenshots.
- Original `AGENTS.md` and PRD retained unchanged; private uploads/database/secrets excluded from Git.

## Resolved issues and environment limitations

- Sandbox denied initial Git creation and package-network access. Authorized host execution initialized Git and installed isolated dependencies; no global packages were changed.
- Global Python had an incomplete old Django distribution. The project uses its own `.venv` with pinned compatible packages.
- Host and sandbox loopback networks are isolated. Live app verification uses host Django `127.0.0.1:8001` and Vite `127.0.0.1:5174`; default setup remains 8000/5173.
- Live browser upload initially failed origin checks because a Vite string proxy target rewrote Host. Explicit `changeOrigin:false` fixed it; regression coverage added.
- Recharts first-use development optimization could reload the page. Explicit prebundling avoids this development interruption.
- Large-integer numeric conversion originally risked float rounding; decimal string normalization and a regression test preserve precision. Duplicate output row positions are reset to match new CSV indices.
- Extreme numeric summaries now return null for unrepresentable results without runtime overflow warnings. Constant histograms use a single finite bucket.
- A broad executable-prefix heuristic incorrectly rejected valid `MZ_code` headers; tightened text validation and regression test fixed it.
- Clean `npm ci` initially hit a Windows native-module file lock from Vite. Stopping identified project processes released the file; clean installation and all frontend checks then passed.

## Remaining limitations and exact next step

No known blocker remains for the documented local workflow. The app is UTF-8/BOM comma-CSV only, synchronous, bounded and single-user with no authentication or automated retention/deletion. Browser examples are bounded/truncated; statistics and warnings depend on context. Export prefixes can change negative-number strings, and spreadsheet re-saving may remove protection. Hosted Linux CI installs dependencies and passes the documented checks. Manual installation/startup on another host, penetration/load testing and application hosting remain unverified.

**Next exact task:** run the PRD's five-person beginner usability acceptance session using the synthetic sample, record finding/recommendation comprehension and time-to-insight, and prioritize any observed fixes. Then decide on an access-restricted demo hosting target and apply `SECURITY_AND_DEPLOYMENT.md` before any public exposure. Do not begin the separate future-feature backlog before acceptance/review.

## Session changelog

18–19 December 2026: sequentially established and verified foundation, upload, profile, detectors, recommendations, preview/confirmation, immutable versions/audit, exports/report, dashboard and release checks. Git commits `2bad117` (foundation), `5bc9e7c` (diagnostics/cleaning) and `2b99210` (dashboard/QA/release preparation) preserve the milestones. `feat/mvp-release` was fast-forwarded into `main` after checks passed. The local release is tagged `v0.1.0-local`; no history was rewritten or force-pushed. This initial milestone was local; the later GitHub publication is recorded above.

Latest release check: commit `a49ee09` passed [GitHub CI](https://github.com/C4lie/DataSleuth/actions/runs/52243978501) and the protected Vercel React/Django build. The actual preview API returns a safe JSON 503 with `Cache-Control: no-store` and production security headers while its database is unavailable. The initial Supabase project is confirmed INACTIVE. The selected organization remains inaccessible to the connected account; reconnect before provisioning there. No production promotion or successful public workflow is claimed. Local temporary deployment credentials were removed; no secrets were committed.
