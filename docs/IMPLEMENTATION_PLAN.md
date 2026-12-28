# DataSleuth implementation plan

## Public deployment milestone

User-approved scope: a free public application where each visitor's uploads remain private. Preserve the local MVP. P1 adds anonymous visitor sessions, endpoint ownership, CSRF, production headers and regression tests (`config`, `datasets`, frontend API client). P2 adds persistent private hosted storage, quotas/rate limits and expiry controls with tests. P3 configures the free hosting project, verifies production settings and the real two-visitor workflow, then publishes deployment evidence. No public release before isolation and persistence checks pass. Free-provider limits and any blocking account setup must be documented.

## Source and product overview

Source of truth: complete PRD v1.0 (18 December 2026), sections 1–22, and root AGENTS.md. Build a local single-user CSV diagnostics and safe cleaning application for learners and junior analysts. The differentiator is explanation → recommendation → preview → explicit approval → immutable output → audit trail. No overall quality score or claim of universal cleanliness.

## Architecture

React/Vite JavaScript client → same-origin `/api` (Vite development proxy) → Django REST Framework → dataset services → independent Pandas/NumPy engine. SQLite stores metadata, version relationships, profiles, findings and operation history. Generated private filesystem paths hold original and output bytes; files are never served as static/media. Engine modules have no Django imports.

One dataset root has immutable versions and a current version pointer. Preview binds an operation, parameters, dataset, source version and content hash; apply requires explicit confirmation and rejects mismatches/staleness. Downloads are controlled endpoints. Local deployment binds loopback. The user-approved public-hosting milestone above adds anonymous owner isolation and PostgreSQL-backed private file storage; full user accounts remain deferred.

## Feature breakdown and traceability

| PRD requirement | Implementation target | Required evidence | Status |
| --- | --- | --- | --- |
| MVP-01; §6.1 | backend/engine/validators.py; datasets upload handlers/service; frontend Upload.jsx | test_upload.py, test_edge_cases.py, Upload.test.jsx; actual 20 MiB parser boundary | Done locally |
| MVP-02; §6.2 | backend/engine/profiler.py; profile API; Profile.jsx/Charts.jsx | test_profiler.py; actual sample dashboard and screenshots | Done locally |
| MVP-03 | backend/engine/detectors.py missing rules | test_detectors.py, test_profiler.py; token/count/percentage assertions | Done locally |
| MVP-04 | backend/engine/detectors.py duplicates | test_detectors.py; browser 16→15 duplicate removal | Done locally |
| MVP-05 | backend/engine/detectors.py constants and IQR | test_detectors.py; bounds, rare observations and caveats | Done locally |
| MVP-06; §6.3 | Findings API and Findings.jsx | test_detectors.py, Findings.test.jsx; filter/evidence browser check | Done locally |
| MVP-07; §6.4 | backend/engine/recommender.py | test_recommender.py; deterministic assumptions, risks and impact | Done locally |
| MVP-08; §6.5 | engine/cleaner.py; cleaning_service.py; CleaningPreview.jsx | test_cleaner.py, test_workflow.py, CleaningPreview.test.jsx; real changed-row dialog | Done locally |
| MVP-09; §6.5 | Version service and confirmation API | test_workflow.py, test_security.py, test_edge_cases.py; original SHA-256 unchanged | Done locally |
| MVP-10; §6.6 | backend/reports; download/history/report API; History.jsx | test_export.py, History.test.jsx; real browser CSV download | Done locally |
| MVP-11; §8 | React components/CSS/chart dashboard | 11 component/workflow tests; desktop/390×844 browser check; keyboard-accessible native controls/dialog | Done locally; five-user usability unverified |
| MVP-12; §15 | backend/tests; frontend tests | 41 backend + 11 frontend tests; full API and UI regression flow | Done for documented suite |
| §13–14 | Settings, middleware, private storage, bounds, safe errors, benchmark | test_security.py/edge/export tests; measured 3.173 s on 10,000×6 fixture | Reviewed within local boundary; hosted/load testing pending |
| §18–19 | README, CI, test/security/API docs, screenshots | Pinned installs, tests/lint/format/build/migrations and local startup pass | Public repository and hosted CI verified; application demo/hosting and human validation pending |

Evidence and limitations: [test report](TEST_REPORT.md), [security/deployment review](SECURITY_AND_DEPLOYMENT.md) and [current progress](PROGRESS.md). Status is scoped to the documented local environment; human success measures and public deployment are not inferred from automated tests.

## Milestones and dependencies

1. M0 discovery: read documents, inspect tools, create this plan, decisions and progress. Preserve source documents.
2. M1 foundation: backend/config, datasets, engine, reports, tests; frontend React/Vite; environment examples; health endpoint; same-origin proxy; migrations. Verify health test, startup and frontend build.
3. M2 upload: strict CSV validation, 20 MiB configurable cap, UTF-8/BOM, rectangular rows, bounded row/column/cell limits, private generated filenames; upload UI. Depends on M1.
4. M3 profiling: types, completeness, uniqueness/duplicates, numeric statistics/distributions, categorical top values, reliable date hints, bounded preview. Depends on M2.
5. M4 detection: missing, exact duplicate, constant, IQR outlier, mixed numeric/text, identifier/high-cardinality heuristics. Depends on M3.
6. M5 recommendations: explainable deterministic suggestions with caveats. Depends on M4.
7. M6 safe cleaning: allowlisted median/mode/category filling, duplicate removal and reviewed numeric conversion; preview and confirmation, immutable versions and audit. Depends on M5. No automatic outlier removal or column dropping.
8. M7 export/report: cleaned CSV, log, summary, history and formula-safe exports. Depends on M6. JSON summary report in MVP; downloadable HTML report remains PRD V1.1.
9. M8 dashboard/release: responsive charts, finding filters/details, edge/security tests, CI, README/API docs/screenshots, deployment preparation. Depends on all previous gates. Deployment and external usability validation are separately reported.

Before each milestone: inspect current code, update traceability, implement smallest vertical slice, test, fix, document evidence. Do not mark Done on generated code alone.

## Testing strategy

Django tests for API and engine; React Testing Library for upload/errors/findings/preview confirmation; production build and lint. Synthetic fixtures only: numeric/categorical, empty/missing/common tokens, exact duplicates, constants, rare/outliers, mixed types, dates/ambiguity, empty/header-only/malformed, BOM/non-ASCII, size boundary/over-limit and formula-like strings. Full workflow must verify preview equals apply, immutable source SHA-256, export round trip and audit fields. Reject unknown operations, invalid parameters, wrong/stale preview and unsafe paths. Measure fixed-file profiling against the PRD's 30-second target; do not extrapolate to all hardware. Human usability targets require real participants.

## Timeline

PRD baseline: 40–60 focused hours, roughly 2–3 weeks; estimates are planning assumptions, not promises. Week 1 foundation/upload/profile; week 2 detection/recommendations/dashboard; week 3 safe cleaning/export/release checks. Continue sequentially during autonomous sessions until a verified milestone or genuine blocker. User research (3–5 interviews), public dataset licensing review, application demo/hosting and pilot usability remain external release activities; synthetic fixtures allow engineering to proceed.

## Definition of done

A user can upload a supported CSV, inspect a profile/findings/recommendations, preview a supported change, confirm it, and download a separate cleaned CSV and log. Relevant tests, migrations and frontend build pass; original hash remains unchanged; safe bounded errors and UI states exist; setup/API/privacy/limitations are documented. Public deployment is only complete after deployment and verification; usability goals are only achieved with recorded human evidence. Later features stay in a separate backlog.
