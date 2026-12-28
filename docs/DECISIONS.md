# DataSleuth decisions

## Public hosting decisions — 28 December 2026

The user approved a public app with private visitor uploads and free hosting, then explicitly selected the connected Free Supabase organization. This expands the original local-only boundary; account registration remains deferred. Anonymous signed, Secure/HttpOnly/SameSite cookies identify visitors. They authorize every dataset lookup; UUIDs alone never grant access. CSRF is enforced even for anonymous sessions, and private responses are never cached.

Vercel Hobby runs React and Django together using Services (currently Beta on all plans), keeping one origin and the existing stack. Supabase Free PostgreSQL persists metadata and private file bytes. A dedicated non-public schema, backend-only database role, RLS, no public schema grants and verified TLS protect database access. The runtime role cannot create tables; the migration role is disabled between releases. Credentials stay in provider secret stores and ignored local configuration.

For this bounded demo, a separate private byte table avoids adding an object-storage API and another backend credential. Original/output names and metadata remain separate; byte writes participate in the same transaction as immutable versions. It is deliberately capped at 100 MiB and twenty datasets, not intended as large-file storage. Local SQLite/filesystem behavior is preserved. An object-storage backend is the next appropriate step if actual demand exceeds these limits.

The free function request limit requires a 4 MiB hosted CSV cap; local defaults stay 20 MiB. Hosted processing also caps rows, columns, cells, output size and versions. Three datasets per visitor, database-backed rate counters and global storage/dataset limits constrain abuse across serverless instances. These controls cannot guarantee availability against attacks or eliminate hosting quotas.

Public dataset access expires 24 hours after upload. Daily authorized cleanup and upload-triggered cleanup remove expired public records and bytes; physical deletion is periodic, not an exact-time promise. Provider recovery systems and logs follow provider retention. The upload screen discloses hosted processing and requires acknowledgement; sensitive data is unsuitable for this portfolio demo. Clearing cookies loses access. No external AI receives data.

## Publication review

The MVP scope and stack are unchanged. Dataset responses are now loaded together by `useDataset`, with history carrying the same source-version marker as diagnostics. History queries stop at that version to remain consistent during a concurrent apply. Database availability errors return 503; stale versions retain 409. Regression tests cover both behaviors. Ruff also checks import order through the root tooling configuration.

## Implementation decisions

1. PRD v1.0 is implemented as supplied; its proposed status does not block engineering authorization from the user. User research and pilot results remain unverified external tasks.
2. Local single-user loopback deployment, SQLite, synchronous processing, React JavaScript and plain CSS. Same-origin Vite proxy avoids unnecessary development CORS exposure. Public hosting requires a separate access-control review.
3. Use Django 5.2 LTS for installed Python 3.11 compatibility rather than global Django 5.0. Official compatibility: https://docs.djangoproject.com/en/5.2/releases/5.2/. Vite Node prerequisites: https://vite.dev/guide/. Resolve compatible dependencies then commit exact pins and npm lockfile.
4. No Scikit-learn dependency until an implemented operation needs it; IQR uses NumPy/Pandas. No Pandera, LLM, queues, authentication or distributed processing in MVP.
5. Keep raw cells as strings; infer types for diagnostics only. Explicit missing parsing rules and any export escaping must be documented. Untouched values should not undergo implicit Pandas coercion.
6. MVP report means a JSON summary and readable on-screen findings/history. HTML report generation stays in PRD V1.1.
7. Parser accepts UTF-8/BOM only and comma delimiters. Reject empty/header-only files, duplicate/blank headers and ambiguous numeric-only headers. Defaults: 20 MiB, 100,000 rows, 200 columns and 65,536 characters/cell. One-column CSV is supported. The source bytes and strings (including leading zeros) are preserved. Missing tokens for diagnostics: trimmed case-insensitive empty, NA, N/A, null, none, nan; no changes happen at upload.
8. Host and sandbox loopback networks are isolated. Verified live foundation using host Django 8001 and Vite 5174 with `DATASLEUTH_API_TARGET`; default documented ports remain 8000/5173.
9. Additional bounds: one million data cells, 120-character headers, 60 MiB cleaned output (three times upload cap) and 100 cleaned versions per dataset. Combined with streamed byte checks, these limit synchronous resource consumption. Limits are configurable and documented; increase only after measurement.
10. Preview is stateless: a signed 15-minute token binds dataset, version, source/output hashes and exact operation parameters. Apply re-runs deterministic cleaning and compares the signature payload. Transactions, unique version numbers and a compare-and-swap protect the latest pointer. Source versions are never updated. Cell samples are excluded from audit records.
11. Development gets a random process-specific signing secret, avoiding forgeable previews from a public hardcoded fallback. A strong persistent environment key is mandatory when debug is disabled. Restart invalidates local previews; users preview again. No secret is committed.
12. Preserve decimal strings during approved numeric normalization to avoid binary-float corruption of large integers. Inferred statistics still use approximate finite floating-point summaries; unrepresentable results are null. Duplicate-removal outputs reset row positions to match the new CSV.
13. Exports quote all fields and apostrophe-prefix formula-risk headers/cells, including full-width forms and whitespace/BOM prefixes. This changes exported values (including negatives) but not stored versions. The UI/API docs disclose it; [OWASP](https://community.owasp.org/attacks/CSV_Injection) notes spreadsheet-dependent limitations and re-save risks.
14. Vite proxy must explicitly set `changeOrigin:false`. Live testing reproduced rejection when a string proxy target rewrote Host; preserving Host restored exact same-origin validation. Foreign-origin requests remain rejected. Recharts is explicitly prebundled to avoid a first-use development optimizer reload.
15. Plain CSS, local system-font fallbacks and lazily loaded Recharts keep the UI independent of external services. Black/Ruff and Prettier/ESLint are development tools for readable, reproducible code; their versions are pinned.
16. Publication was verified separately from local engineering checks: source is on GitHub and backend/frontend hosted CI passed. Application hosting, interviews and human usability remain separate release work. Empty proposed scaffold directories were omitted until they contain a responsibility; components, API services, engine and report boundaries are implemented.
