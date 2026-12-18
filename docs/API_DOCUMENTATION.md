# API documentation

Base path `/api/`. Local single-user API; no authentication. Development server must bind loopback. Vite forwards `/api` to Django, so no permissive CORS policy is needed.

`GET /health/` → `200 {"status":"ok","service":"DataSleuth"}`.

`POST /datasets/upload/`: multipart field `file`; UTF-8/BOM comma CSV, default 20 MiB, 100,000 rows, 200 columns, 65,536 characters per cell. Named unique headers and at least one data row required. Returns 201: `id`, `original_filename`, `file_size`, `source_version`, `created_at`, `status`. Invalid files return 400 with `detail`. No server path is exposed.

`GET /datasets/`: at most 50 newest dataset metadata records.

`GET /datasets/{uuid}/profile/`: row/column/memory and exact-duplicate counts, per-column inferred type, missing/unique/repeated-value counts, top five categories, numeric min/max/mean/median/sample std/quartiles and eight histogram bins, reliable ISO-style date parse rate, first ten rows (cells truncated to 120 chars), parsing rules and source version. Unknown UUID returns 404. Non-finite statistics are JSON null.

`GET /datasets/{uuid}/issues/`: `findings` and `source_version`. Finding fields: stable issue ID within version context, issue type, column/null, count, percentage, severity, explanation, bounded evidence. Exact duplicates count excess raw-string rows; constants ignore missing tokens; mixed-type detection checks finite numeric parseability; IQR needs four finite values; uniqueness heuristic uses ≥95% with ≥20 observations or ID-like names with ≥5 observations. None causes automatic changes.


`GET /datasets/{uuid}/recommendations/`: `recommendations` and `source_version`. Each rule result includes issue_reference, operation, column, parameters, label, explanation, reason, assumptions, risk, expected_impact, requires_preview. Review-only advice cannot be applied. Supported suggestions: numeric median, categorical mode/explicit label, exact duplicates and reviewed numeric conversion. No outlier deletion or automatic column dropping.

`POST /datasets/{uuid}/preview-clean/`: JSON `{operation,column,parameters,source_version}`. Returns signed `preview_token` (15-minute expiry), source version, affected_rows, rows_before/after, null_count_before/after and at most five sample_changes with one-based data-row numbers (header excluded). No file or version is persisted.

`POST /datasets/{uuid}/clean/`: same request plus `preview_token` and literal JSON `confirmed:true`. Returns 201 metadata, output_version and version_number. 400 for missing confirmation, invalid/expired/tampered preview or operation mismatch. 409 for stale source or concurrent modification. Tokens bind dataset, source hash/version, operation, target, parameters and output hash. No-op application is rejected.

Operations: `fill_numeric_median` and `fill_mode` take `{}`; `fill_category` takes `{value: "Missing"}` (non-missing text ≤120 chars); `convert_numeric` takes `{invalid_to_missing:true}` and normalizes numbers/removes invalid values only after approval; `remove_exact_duplicates` takes `column:null, parameters:{}` and keeps first occurrences. Original files and all previous versions remain unchanged. Logs store result counts, not sample rows.

`GET /datasets/{uuid}/download/?version={optional_version_uuid}`: controlled CSV attachment for current or specified dataset-owned version; never accepts paths. Spreadsheet-risk headers/cells (leading `= + - @` after whitespace, or initial tab/CR/LF) are apostrophe-prefixed, including negative-number strings. `X-CSV-Escaped-Cells` reports the count. Internal bytes remain unchanged; output uses UTF-8/LF. Download names are server-generated. Bad version is 400; nonexistent/other-dataset version is 404.

`GET /datasets/{uuid}/history/`: JSON operations and version metadata. `?download=1` downloads JSON. Each operation has source/output IDs, operation, column, parameters, timestamp, affected_rows, result counts and human summary; no cell samples.

`GET /datasets/{uuid}/report/`: downloadable JSON summary with column profiles, findings, history and limitations, excluding dataset preview. HTML report is deferred.
