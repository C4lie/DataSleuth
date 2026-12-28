# Verification report

Session: 18–19 December 2026 (host local date crossed midnight). Local Windows environment: Python 3.11.9, Node 24.0.2, npm 11.12.1, Git 2.53.0. Runtime dependency pins and npm lockfile are in the repository.

## Automated checks

Publication review on 20 December 2026 added four regression tests: immutable history snapshots, database-failure responses/cleanup, mixed-version dashboard responses, and late requests overwriting a newer selection. The full suite was rerun after the refactor and comment/import/style cleanup. Initial browser screenshots and the benchmark below remain evidence from the original local acceptance session.

Final results: **41 Django tests and 11 frontend tests pass**. Python/JavaScript lint and formatting, migration consistency, installed Python dependency compatibility, clean npm lockfile installation and production build pass. See the exact commands/results in [progress](PROGRESS.md). The clean npm install reported zero audit vulnerabilities at execution time; this is not an independent security audit.

The final command results are recorded in `PROGRESS.md`. Coverage includes:

- Strict UTF-8/BOM CSV parsing; normal numeric/categorical strings and leading zeros; missing tokens; malformed/empty/header-only files; date ambiguity; rectangular headers; binary/encoding and path errors.
- Numeric summary/distributions, finite JSON, extreme numeric values and unrepresentable standard deviation; bounded preview and category samples.
- All six detectors with counts/percentages/evidence; deterministic recommendations with assumptions/risks; no automatic outlier deletion.
- Each cleaning operation, mode tie handling, decimal conversion precision, row-index reset, immutable source, no-op rejection and parameter allowlist.
- Full API workflow through export/log/report; signed preview, explicit confirmation, source-version/hash binding, expiry, tamper, cross-dataset and stale rejection.
- Actual 20 MiB parser boundary and above-limit rejection; streamed API byte boundary; request/row/column/cell caps; private storage; origin guard; file integrity; injected database failure cleanup and redacted errors/logs.
- Formula-risk ASCII/full-width/whitespace prefixes, quoted separators, untouched source values and controlled version-specific downloads.
- Frontend health connection, invalid uploads/backend errors, finding evidence/empty state, separate preview confirmation/cancel, disabled no-op apply, controlled downloads and a mocked full UI upload→confirm→history workflow.

Fixtures: `backend/tests/fixtures/README.md`. All are synthetic. Twenty-MiB test files are generated in memory, not committed. Frontend component tests use mocks; real HTTP/browser verification is separately recorded below. This is a documented regression suite, not a claim of exhaustive coverage.

## Live browser and HTTP acceptance evidence

- Django started with no system-check errors. Direct health and Vite-proxied health returned JSON 200. Frontend page returned HTTP 200.
- Browser loaded the synthetic sample via the actual upload API: 16 rows, five columns, six findings.
- Opened duplicate finding and reviewed explanation/assumptions/risks, then previewed deletion of one repeated row (16→15) with changed-row sample and missing counts.
- Clicked explicit confirmation: version 1 created; current profile showed 15 rows and no exact duplicates. Operation history displayed one operation and preserved original/version-1 links.
- Clicked Download current CSV: browser produced `datasleuth-81508b85-0824-4073-851b-e06ccfdfff48-v1.csv`. API integration tests independently assert CSV contents, log/result fields and original SHA-256 preservation.
- Final smoke after restarting with the latest settings/upload handler: actual multipart upload through Vite with matching Origin, profile/findings/recommendations, signed median preview, literal confirmation, version 1, CSV expected fill/formula prefix, original source SHA-256/integrity and log/report all passed on a separate four-row invented CSV.
- Checked desktop and 390×844 mobile layouts. Viewport reset after the check. Screenshots in `docs/screenshots` are real captures of synthetic data.
- Found and fixed live proxy-origin bug: Vite string target rewrote Host; explicit `changeOrigin:false` preserves frontend Host, permitting legitimate same-origin uploads while rejecting foreign origins. Regression test added.

Host/sandbox loopback networks are isolated. Live verification used host Django `127.0.0.1:8001`, Vite `127.0.0.1:5174` and `DATASLEUTH_API_TARGET`. This is a tool-environment limitation, not a changed product API.

## Performance measurement

Command: `.venv/Scripts/python.exe backend/benchmark.py --rows 10000`.

| Fixture | Size | Work measured | Elapsed | Peak traced Python memory |
| --- | --- | --- | --- | --- |
| Deterministic synthetic 10,000×6 CSV | 347,330 bytes | Parse + profile + detectors + recommendations | 3.173 s | 6.35 MiB |

Platform string: `Windows-10-10.0.26300-SP0`; Python 3.11.9. Memory tracing was enabled, which affects timing. This excludes HTTP/database work and does not measure total process RSS. It satisfies the PRD's <30-second small-sample target for this fixture on this machine; no claim is made for all 20 MiB files, maximum cells, other machines or hosted throughput.

## GitHub Actions verification

[Run 1](https://github.com/C4lie/DataSleuth/actions/runs/50591444461) verified commit `3faf060` on the GitHub-hosted Linux runners. Both jobs completed successfully:

| Job | Checks |
| --- | --- |
| Backend | Pinned dependency install, Ruff (including imports), Black, migration consistency, 41 Django tests |
| Frontend | Clean npm install, ESLint, Prettier, 11 tests across seven files, production build |

The published README, progress tracker and test report were read back from GitHub. The remote main ref matches the reviewed local commit; private storage, the local SQLite database and `.env` remain untracked.

## Still unverified

Five-user finding/recommendation comprehension targets, beginner usability observation, 3–5 discovery interviews, competitive user testing, three licensed public dataset evaluations, manual fresh-machine startup, public application deployment, independent penetration testing and concurrent load behavior. No user counts, accuracy, time savings or deployment success are invented.

## Public deployment preparation — 28 December 2026

55 backend tests pass, including private two-visitor endpoint isolation, anonymous CSRF enforcement, cookie tampering, expiry, database-file rollback, quota/capacity, rate limiting, cron authorization and production headers/TLS configuration. 13 frontend tests pass, including shared session bootstrap and CSRF headers. Frontend workflow test now waits for its session to be ready before choosing a file, matching the disabled UI state.

A real PostgreSQL synthetic check passed upload, preview, explicit approval, immutable output, safe download and rejection of a second visitor. Original stored bytes were unchanged; runtime schema creation was denied. TLS validated the Supabase CA and hostname. The migration role was disabled after migrations. No public HTTP deployment or external penetration test has passed yet.

Hosted GitHub Actions passed for `a3bb73a`: https://github.com/C4lie/DataSleuth/actions/runs/52243284136. Vercel Services protected build completed in 12 seconds. Its API database connection is not working without the pooler host; no public promotion occurred. The user selected another Supabase organization and account reconnection is pending. Added two further local regression tests for unavailable-database safe errors and safe-export capacity before persistence (55 backend total).

Latest release check: commit `a49ee09` passed [GitHub CI](https://github.com/C4lie/DataSleuth/actions/runs/52243978501) and the protected Vercel React/Django build. The actual preview API returns a safe JSON 503 with `Cache-Control: no-store` and production security headers while its database is unavailable. The initial Supabase project is confirmed INACTIVE. The selected organization remains inaccessible to the connected account; reconnect before provisioning there. No production promotion or successful public workflow is claimed. Local temporary deployment credentials were removed; no secrets were committed.
