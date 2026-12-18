# DataSleuth implementation plan

## Source and product overview

Source of truth: complete PRD v1.0 (18 December 2026), sections 1–22, and root AGENTS.md. Build a local single-user CSV diagnostics and safe cleaning application for learners and junior analysts. The differentiator is explanation → recommendation → preview → explicit approval → immutable output → audit trail. No overall quality score or claim of universal cleanliness.

## Architecture

React/Vite JavaScript client → same-origin `/api` (Vite development proxy) → Django REST Framework → dataset services → independent Pandas/NumPy engine. SQLite stores metadata, version relationships, profiles, findings and operation history. Generated private filesystem paths hold original and output bytes; files are never served as static/media. Engine modules have no Django imports.

One dataset root has immutable versions and a current version pointer. Preview binds an operation, parameters, dataset, source version and content hash; apply requires explicit confirmation and rejects mismatches/staleness. Downloads are controlled endpoints. Local deployment binds loopback; authentication and public multi-user hosting are deferred.

## Feature breakdown and traceability

| PRD requirement | Implementation target | Required evidence | Status |
| --- | --- | --- | --- |
| MVP-01; §6.1 | engine/validators.py; datasets upload service; React upload | Valid, malformed, encoding, size-boundary and path tests | Planned |
| MVP-02; §6.2 | engine/profiler.py; profile API; overview | Statistics, dates, mixed types, bounded previews | Planned |
| MVP-03 | engine/detectors.py missing rules | Counts, percentages, explicit missing tokens | Planned |
| MVP-04 | engine/detectors.py duplicates | Exact duplicates and excess-row count | Planned |
| MVP-05 | engine/detectors.py constants and IQR | Bounds, rare values, nulls | Planned |
| MVP-06; §6.3 | Findings API and detail UI | All six detectors, evidence, severity, caveats | Planned |
| MVP-07; §6.4 | engine/recommender.py | Deterministic rules, assumptions, risks, impact | Planned |
| MVP-08; §6.5 | engine/cleaner.py; preview endpoint and dialog | Changed samples, affected rows, before/after nulls | Planned |
| MVP-09; §6.5 | Version service and confirmation endpoint | Stale/mismatch rejection, original hash unchanged | Planned |
| MVP-10; §6.6 | reports; download/history endpoints | CSV round trip, JSON log, human summary, formula defense | Planned |
| MVP-11; §8 | React components/pages/CSS and charts | Loading/error/empty, keyboard, responsive, confirmation tests | Planned |
| MVP-12; §15 | backend/tests; frontend tests | Unit/API/component/full-workflow regression suite | Planned |
| §13–14 | Settings, private storage, bounds, safe errors, timing | Security tests and measured processing time | Planned |
| §18–19 | README, CI, release notes, screenshots | Setup verification, build/tests, honest release limitations | Planned |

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

PRD baseline: 40–60 focused hours, roughly 2–3 weeks; estimates are planning assumptions, not promises. Week 1 foundation/upload/profile; week 2 detection/recommendations/dashboard; week 3 safe cleaning/export/release checks. Continue sequentially during autonomous sessions until a verified milestone or genuine blocker. User research (3–5 interviews), public dataset licensing review, public repository/demo and pilot usability remain external release activities; synthetic fixtures allow engineering to proceed.

## Definition of done

A user can upload a supported CSV, inspect a profile/findings/recommendations, preview a supported change, confirm it, and download a separate cleaned CSV and log. Relevant tests, migrations and frontend build pass; original hash remains unchanged; safe bounded errors and UI states exist; setup/API/privacy/limitations are documented. Public deployment is only complete after deployment and verification; usability goals are only achieved with recorded human evidence. Later features stay in a separate backlog.
