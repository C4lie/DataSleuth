# API documentation

Base path `/api/`. Local single-user API; no authentication. Development server must bind loopback. Vite forwards `/api` to Django, so no permissive CORS policy is needed.

`GET /health/` → `200 {"status":"ok","service":"DataSleuth"}`.

Dataset endpoints from PRD §12 are planned; not implemented yet.
