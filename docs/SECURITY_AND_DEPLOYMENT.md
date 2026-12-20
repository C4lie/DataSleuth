# Security review and deployment preparation

## Supported deployment boundary

This release is a **local single-user MVP**, bound to loopback. There is no login, ownership model, public demo deployment or multi-user access control. Anyone who can reach its API can read and change its datasets. Do not expose Django/Vite development servers to a LAN or the Internet. A shared machine's operating-system permissions determine who can read private local files.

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

The guard permits clients without an Origin header for local API tools. It is not authentication or authorization. Client-side validation is advisory; server controls remain authoritative.

## Privacy, retention and recovery

Files are stored in `storage/originals` and `storage/outputs`, outside public serving. SQLite holds filenames, diagnostic metadata, bounded examples and operation parameters. Data is not sent to external AI services. The app uses system fonts and requires no external font service.

Files and history remain until manually removed. No automated retention/deletion is implemented or claimed. To erase **all** local datasets: stop servers, save any wanted exports, remove those two private directories and `backend/db.sqlite3`, then run migrations. This also removes all profiles/history. Selective deletion is deferred with accounts/retention work. Do not remove only the source file of an existing record: integrity checks will reject missing or changed files.

Back up private storage and SQLite together while the app is stopped. Restore them together, run migrations and verify hashes/downloads. Crash/power-loss orphan reconciliation, disk quotas and scheduled cleanup remain future operational work; normal caught failures clean up their new file. No independent penetration test or concurrency load test has been performed.

## Before any hosted deployment

1. Decide whether it is a trusted, access-restricted single-user demo or a multi-user service. Add and test authentication/ownership before public multi-user use. Do not treat opaque UUIDs as authorization.
2. Install patched supported Python/Node runtimes and re-run pinned dependencies, tests/build and dependency audits on the host. Local verification used Windows/Python 3.11.9/Node 24.0.2; [hosted Linux CI](https://github.com/C4lie/DataSleuth/actions/runs/50591444461) also passed installation, lint, format, migration, test and build checks.
3. Set `DJANGO_DEBUG=0`, a cryptographically random persistent `DJANGO_SECRET_KEY` of at least 50 characters, explicit `DJANGO_ALLOWED_HOSTS`, and an absolute private persistent `DATASLEUTH_STORAGE` directory. Never commit the key. Changing it invalidates outstanding previews.
4. Serve the built frontend and `/api` under one HTTPS origin. Preserve the public Host header; configure proxy HTTPS trust only for a controlled proxy. Use a production WSGI server. `runserver` and Vite are development tools.
5. Enforce a reverse-proxy request cap (for example 21 MiB to allow multipart overhead for a 20 MiB file), request timeouts, rate limits and private storage quotas. Django additionally enforces actual file bytes. Do not mount uploads as static/media.
6. Persist both database and private storage; configure retention, backup/restore and monitoring before accepting non-disposable data. Consider PostgreSQL/object storage only under an approved later scope.
7. Run `python backend/manage.py check --deploy`, resolve host-specific HTTPS/HSTS/proxy settings, then smoke-test upload → profile → findings → recommendations → preview → confirm → output → export/log. Verify original hashes and safe error responses on the actual host.

No deployment is claimed. Docker, queues and distributed services were deliberately omitted until a real hosting or performance need exists.
