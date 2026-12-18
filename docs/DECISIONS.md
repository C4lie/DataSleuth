# DataSleuth decisions

1. PRD v1.0 is implemented as supplied; its proposed status does not block engineering authorization from the user. User research and pilot results remain unverified external tasks.
2. Local single-user loopback deployment, SQLite, synchronous processing, React JavaScript and plain CSS. Same-origin Vite proxy avoids unnecessary development CORS exposure. Public hosting requires a separate access-control review.
3. Use Django 5.2 LTS for installed Python 3.11 compatibility rather than global Django 5.0. Official compatibility: https://docs.djangoproject.com/en/5.2/releases/5.2/. Vite Node prerequisites: https://vite.dev/guide/. Resolve compatible dependencies then commit exact pins and npm lockfile.
4. No Scikit-learn dependency until an implemented operation needs it; IQR uses NumPy/Pandas. No Pandera, LLM, queues, authentication or distributed processing in MVP.
5. Keep raw cells as strings; infer types for diagnostics only. Explicit missing parsing rules and any export escaping must be documented. Untouched values should not undergo implicit Pandas coercion.
6. MVP report means a JSON summary and readable on-screen findings/history. HTML report generation stays in PRD V1.1.
