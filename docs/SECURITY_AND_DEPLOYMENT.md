# Security review and deployment preparation

## Supported deployment boundary

Local mode is single-user, bound to loopback, without access control. Do not expose local development servers to a LAN or the Internet. Public mode adds signed anonymous browser sessions and owner-scoped access on every dataset endpoint. There is no account recovery: clearing cookies loses access. This is a disposable portfolio demo, unsuitable for sensitive or regulated data. Public deployment verification is pending.

Hosted settings fail closed on Vercel unless public mode, debug-off, an explicit PostgreSQL connection and database file storage are configured. Strong persistent signing keys are required. Vercel terminates HTTPS; only that platform's forwarded protocol is trusted. Hostnames are restricted to deployment/project URLs and explicit configured hosts. Cookies are Secure, HttpOnly and SameSite Strict. CSRF is enforced on anonymous writes, alongside exact Origin/Host checks. Dataset UUIDs do not authorize access. No private dataset response is cached.

## Implemented controls and evidence

| Threat | Control | Evidence |
| --- | --- | --- |
| Oversized/malformed input | Early Content-Length check; streamed file-byte handler; independent parser byte cap; row/column/cell/field/header limits | `test_upload.py`, `test_security.py`, `test_edge_cases.py` |
| Unexpected type/encoding | CSV suffix plus UTF-8/BOM decoding, control/binary and markup rejection, comma/rectangular-row validation | Parser tests and invalid fixtures |
| Path traversal/public files | Generated UUID names; strict private path allowlist and resolved-root containment; no media/static upload route | `test_security.py`; private-upload test |
| Silent data loss | String-preserving parse; preview; literal boolean confirmation; independent immutable outputs; audit | Cleaner/workflow tests and original SHA-256 comparison |
| Request mismatch/replay | Signed expiring preview binds dataset/version/source hash/operation/parameters/output hash; latest-version check; transactional compare-and-swap | Workflow, expiry, cross-dataset, stale and tamper tests |
| Forged previews | Random per-process secret in development; persistent strong environment secret required with debug disabled | Settings inspection; signing/tamper tests |
| Cross-origin writes | Exact browser Origin/Host comparison and cross-site Fetch Metadata rejection; no permissive CORS | Origin tests; live Vite regression verification |
| File/DB failure | Integrity hashes checked before processing; transaction and cleanup of newly generated output on failure | Integrity and injected DB-failure regression tests |
| Formula injection | Quoted CSV fields; apostrophe-prefix risk headers/cells, including full-width characters and whitespace/BOM prefixes | Export tests; source/internal bytes are unaffected |
| Sensitive logging/error details | Generic unexpected-error responses; category-only error logging; optional stage/duration/dataset/job metadata; no row samples in audit log | Failure response/log assertions; export log tests |
| Excessive browser payload | Ten preview rows, five changed-row samples, five category values, 120-character samples, ≤200 columns; ≤50 listed datasets and ≤100 cleaned versions | Profile tests and implementation bounds |

CSV protection is conservative and changes exported values, including negative-number strings. It is not a universal guarantee across spreadsheet applications, especially after saving and reopening. Users see this limitation before download. See [OWASP CSV Injection guidance](https://community.owasp.org/attacks/CSV_Injection). Never enable formulas/macros on untrusted data.

Local API tools can omit Origin; public writes still require the signed visitor session and CSRF token. Client-side validation is advisory; server controls remain authoritative.

## Public privacy, limits and storage

Supabase Free PostgreSQL stores originals, outputs, profiles and audit records in a non-public `datasleuth` schema. File bytes live in a separate table with generated names and integrity hashes. No public Storage bucket, media URL, Supabase browser client or service-role key is used. RLS and schema/table grants deny anon/authenticated access. The runtime login has only required dataset DML privileges; the migration login is disabled between releases. TLS checks the provider CA and database hostname (`verify-full`). Credentials are kept in provider secret stores and ignored local configuration.

The hosting providers process/store uploaded data under their own policies; this is not end-to-end encryption. Anyone with this browser session or access to the hosting/database account can access its data. Protect provider accounts with MFA and rotate credentials after any suspected compromise. There is no independent penetration-test certification or guarantee against compromise or denial of service.

Hosted limits: 4 MiB CSV uploads/outputs/downloads, 30,000 rows, 100 columns, 300,000 cells, five cleaned versions, three datasets per visitor, twenty datasets globally, 100 MiB total stored file bytes. Database-backed counters enforce shared and per-IP request, processing and download rates across serverless instances. IP subjects are stored only as keyed hashes in short-lived buckets. Limits can affect legitimate shared-network traffic and do not remove provider quotas or attack risks. Default Vercel firewall protections apply; custom/paid firewall protections are not claimed.

Dataset access expires 24 hours after upload. Daily bearer-authorized cleanup and upload-triggered cleanup remove expired public records/files. Physical cleanup can lag expiry; database/provider recovery retention is separate. No personal data should be uploaded. Local unowned datasets remain until manually removed. Original versions stay unchanged for the dataset lifetime; expiration deletes the whole dataset with its history.

Local storage and SQLite must be backed up/restored together while the app is stopped. Hosted data is deliberately disposable; paid backups, guaranteed recovery and an uptime SLA are not configured. PostgreSQL file bytes and version metadata commit atomically. Storage capacity is checked under a database row lock. Unexpected failures return safe errors and log error categories, not raw cells or credentials.

## Deployment preparation and verification

Vercel Hobby runs the Vite frontend and Django WSGI backend in one Services project (Beta), preserving the public origin. Supabase Free supplies PostgreSQL. Free accounts may pause or hit quotas; no upgrade, paid add-on or custom domain has been purchased. Local defaults remain 20 MiB and SQLite/filesystem storage.

See [deployment runbook](DEPLOYMENT.md), [API contracts](API_DOCUMENTATION.md) and [test report](TEST_REPORT.md). Source SQL under `docs/deployment` bootstraps the private schema and runtime grants without embedding passwords. Django migrations own the application schema. Re-enable the migration login only for a reviewed migration, then disable it again; never place migration credentials in runtime environment variables.

Before public promotion: pass backend/frontend tests and build, `check --deploy`, real hosted HTTP and browser flow, two-visitor isolation, missing-CSRF rejection, original hash preservation and download/security-header checks. Do not claim public deployment until its URL has been verified. Roll back code through Vercel to a known-good release; never automatically roll back database migrations containing user data.
