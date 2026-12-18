# DataSleuth

A CSV diagnostics and safe cleaning assistant for learners and analysts. Implementation follows the supplied PRD; see [implementation plan](docs/IMPLEMENTATION_PLAN.md) and [actual progress](docs/PROGRESS.md).

CSV upload is implemented with strict validation, generated private filenames and immutable source bytes. React/Vite communicates with a Django/DRF modular monolith through a same-origin development proxy. SQLite stores dataset/version metadata. Profiling and cleaning follow in subsequent milestones. No login or public deployment yet.

## Development

Python 3.11 and Node 24/npm are the inspected environment. Install backend dependencies in `.venv`, then run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py runserver 127.0.0.1:8000
```

In another terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open the URL printed by Vite. `/api/health/` returns service health. Environment variables are documented in `.env.example`; set them in the shell (the file is a template, not automatically loaded).

## Verification

```powershell
.\.venv\Scripts\python.exe backend/manage.py test tests
cd frontend
npm run build
```

Do not upload sensitive data to a shared or publicly exposed development server. File retention, deletion, export behavior and complete functionality will be documented as implemented.
