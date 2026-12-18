# DataSleuth decisions

1. PRD v1.0 is implemented as supplied; its proposed status does not block engineering authorization from the user. User research and pilot results remain unverified external tasks.
2. Local single-user loopback deployment, SQLite, synchronous processing, React JavaScript and plain CSS. Same-origin Vite proxy avoids unnecessary development CORS exposure. Public hosting requires a separate access-control review.
3. Use Django 5.2 LTS for installed Python 3.11 compatibility rather than global Django 5.0. Official compatibility: https://docs.djangoproject.com/en/5.2/releases/5.2/. Vite Node prerequisites: https://vite.dev/guide/. Resolve compatible dependencies then commit exact pins and npm lockfile.
4. No Scikit-learn dependency until an implemented operation needs it; IQR uses NumPy/Pandas. No Pandera, LLM, queues, authentication or distributed processing in MVP.
5. Keep raw cells as strings; infer types for diagnostics only. Explicit missing parsing rules and any export escaping must be documented. Untouched values should not undergo implicit Pandas coercion.
6. MVP report means a JSON summary and readable on-screen findings/history. HTML report generation stays in PRD V1.1.
7. Parser accepts UTF-8/BOM only and comma delimiters. Reject empty/header-only files, duplicate/blank headers and ambiguous numeric-only headers. Defaults: 20 MiB, 100,000 rows, 200 columns and 65,536 characters/cell. One-column CSV is supported. The source bytes and strings (including leading zeros) are preserved. Missing tokens for diagnostics: trimmed case-insensitive empty, NA, N/A, null, none, nan; no changes happen at upload.
8. Host and sandbox loopback networks are isolated. Verified live foundation using host Django 8001 and Vite 5174 with `DATASLEUTH_API_TARGET`; default documented ports remain 8000/5173.
