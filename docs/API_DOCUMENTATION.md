# API documentation

Base path `/api/`. Local mode remains single-user and must bind loopback. Public mode requires a signed browser session for all dataset endpoints; every lookup is scoped to its owner and 24-hour lifetime. Vite forwards `/api` to Django, so no permissive CORS policy is needed.

`GET /health/` → 200 with `status:"ok"`, `service:"DataSleuth"` and `limits` (`max_upload_bytes`, `max_rows`, `max_columns`, `max_cells`). The frontend uses the server's upload cap.

`GET /session/`: initializes the browser session and returns `public_mode`, `csrf_token` and `retention_seconds`. Public clients must first call it with same-origin cookies, retain those cookies and send `X-CSRFToken` on every POST. Missing/forged sessions or CSRF return 403. Foreign, expired and unowned dataset IDs return 404, including on exports and write endpoints. Dataset lists contain only the current visitor’s records. Clearing cookies loses access.

`POST /datasets/upload/`: multipart `file` plus `consent=1` in public mode; UTF-8/BOM comma CSV, default 20 MiB, 100,000 rows, 200 columns, 1,000,000 data cells, 65,536 characters per cell. Headers must be named, unique, ≤120 characters and not entirely numeric. At least one data row is required. Returns 201: `id`, `original_filename`, `file_size`, `source_version`, `created_at`, `status`. Invalid files return 400 with `detail`; early request or streamed file-size rejection is 413. No server path is exposed. File limits are also checked by the independent parser.

`GET /datasets/`: at most 50 newest dataset metadata records.

Profile responses include `generated_at` (UTC ISO timestamp of the immutable version's profile generation).

`GET /datasets/{uuid}/profile/`: row/column/memory and exact-duplicate counts, per-column inferred type, missing/unique/repeated-value counts, top five categories, numeric min/max/mean/median/sample std/quartiles and up to eight histogram bins (one for constant values), reliable ISO-style date parse rate, first ten rows (cells truncated to 120 chars), parsing rules and source version. Unknown UUID returns 404. Non-finite/unrepresentable statistics are JSON null.

`GET /datasets/{uuid}/issues/`: `findings` and `source_version`. Finding fields: stable issue ID within version context, issue type, column/null, count, percentage, severity, explanation, bounded evidence. Exact duplicates count excess raw-string rows; constants ignore missing tokens; mixed-type detection checks finite numeric parseability; IQR needs four finite values; uniqueness heuristic uses ≥95% with ≥20 observations or ID-like names with ≥5 observations. None causes automatic changes.


`GET /datasets/{uuid}/recommendations/`: `recommendations` and `source_version`. Each rule result includes issue_reference, operation, column, parameters, label, explanation, reason, assumptions, risk, expected_impact, requires_preview. Review-only advice cannot be applied. Supported suggestions: numeric median, categorical mode/explicit label, exact duplicates and reviewed numeric conversion. No outlier deletion or automatic column dropping.

`POST /datasets/{uuid}/preview-clean/`: JSON `{operation,column,parameters,source_version}`. Returns signed `preview_token` (15-minute expiry), source version, affected_rows, rows_before/after, null_count_before/after and at most five sample_changes with one-based data-row numbers (header excluded). No file or version is persisted.

`POST /datasets/{uuid}/clean/`: same request plus `preview_token` and literal JSON `confirmed:true`. Returns 201 metadata, output_version and version_number. 400 for missing confirmation, invalid/expired/tampered preview or operation mismatch. 409 for stale source or concurrent modification. Tokens bind dataset, source hash/version, operation, target, parameters and output hash. No-op application is rejected.

Operations: `fill_numeric_median` and `fill_mode` take `{}`; `fill_category` takes `{value: "Missing"}` (non-missing text ≤120 chars); `convert_numeric` takes `{invalid_to_missing:true}` and normalizes numbers/removes invalid values only after approval; `remove_exact_duplicates` takes `column:null, parameters:{}` and keeps first occurrences. Original files and all previous versions remain unchanged. Logs store result counts, not sample rows.

`GET /datasets/{uuid}/download/?version={optional_version_uuid}`: controlled CSV attachment for current or specified dataset-owned version; never accepts paths. Spreadsheet-risk headers/cells (leading `= + - @` and full-width variants after whitespace/BOM/zero-width-space, or initial tab/CR/LF) are apostrophe-prefixed, including negative-number strings. All CSV fields are quoted; quote characters are escaped. `X-CSV-Escaped-Cells` reports the prefix count. Internal bytes remain unchanged; output uses UTF-8/LF. Download names are server-generated. Bad version is 400; nonexistent/other-dataset version is 404. Spreadsheet saving/reopening may remove escaping; protection is not universal.

`GET /datasets/{uuid}/history/`: JSON operations, version metadata and `source_version`. History is limited to that immutable source version, so a concurrent apply cannot mix later operations into an earlier response. `?download=1` downloads JSON. Each operation has source/output IDs, operation, column, parameters, timestamp, affected_rows, result counts and human summary; no cell samples.

`GET /datasets/{uuid}/report/`: downloadable JSON summary with column profiles, findings, history and limitations, excluding dataset preview. HTML report is deferred.

Applying a cleaning operation returns 503 if the database is busy or unavailable. Stale versions continue to return 409. A failed apply removes any new output file and leaves the source version unchanged.

## Example approval request

```json
{
  "operation": "fill_numeric_median",
  "column": "age",
  "parameters": {},
  "source_version": "<UUID returned by the current profile>",
  "preview_token": "<token returned by preview-clean>",
  "confirmed": true
}
```

Placeholders above describe fields, not literal values. Preview uses the same body without the last two fields. Request unknown fields/operations/columns and unsafe parameters are rejected. Source/output bytes are integrity-checked; cleaned output is capped at 60 MiB by default, and each dataset at 100 cleaned versions. New requests after an apply must use the new source_version. Development restart/key changes invalidate existing tokens.

Writes reject foreign Origin or cross-site Fetch Metadata with 403. Same-origin Vite proxy preserves Host. Non-browser tools may omit Origin; this is not authentication. API responses use `Cache-Control:no-store`; normal routed responses include a generated `X-Request-ID`. Unsupported media types return 415, unsupported methods 405, unexpected errors a redacted 500. Serializer errors may be per-field arrays rather than a single detail string.

Public-demo limits: 4 MiB upload/output/download, 30,000 rows, 100 columns, 300,000 cells, five cleaning operations, three datasets per visitor, twenty datasets globally and 100 MiB stored file bytes. Requests are bounded globally (600/minute), per IP (120/minute), processing globally (30/minute) and per IP (10/minute), downloads globally (20/minute) and per IP (5/minute). Counters use PostgreSQL, not process memory. A 429 includes Retry-After. Quota and consent errors return 400. Limits can reject legitimate requests on shared networks.

`GET /maintenance/`: cron-only bearer authorization from CRON_SECRET; invalid credentials return 404. Removes expired public records, versions and stored bytes. Configured daily on production; uploads also trigger cleanup. Access expires at 24 hours, physical cleanup can happen later. Local unowned datasets are not purged.
