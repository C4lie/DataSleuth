# Public deployment runbook

Status: protected build passed; public production is blocked on the user-requested Supabase organization reconnection and exact transaction-pooler host.

## Free services

Vercel Hobby project `datasleuth` in `chandrils`. An initial Supabase Free DataSleuth project was prepared in the previously approved connected organization, Mumbai region. The user subsequently selected organization `prizxbiknsnidxcxzike`; connector reconnection is required before creating the intended project there. No public application uses the initial project. Existing projects were not changed. No paid add-ons or upgrades. Vercel Services is Beta. Provider limits and pausing can interrupt service; this is a disposable portfolio demo.

React and Django deploy atomically under one HTTPS origin using root `vercel.json`. Vercel runs the backend as WSGI; production never uses Django runserver or Vite dev. Python 3.12 and Node 22 are selected for hosting. SQLite/private filesystem remain the local defaults.

## Environment

Set these as encrypted server environment variables for preview and production, never `VITE_` variables:

- `DJANGO_SECRET_KEY`: random persistent secret, at least 50 characters.
- `DJANGO_DEBUG=0`, `DATASLEUTH_PUBLIC_MODE=1`, `DATASLEUTH_FILE_STORAGE=database`.
- `DATABASE_URL`: restricted runtime role, transaction-pooler URL, `sslmode=verify-full`; custom pooler user is ROLE.PROJECT_REF. Use the exact Host from Supabase Connect, not a guessed region hostname.
- `CRON_SECRET`: random bearer secret used by the daily cleanup job.
- `DATASLEUTH_MAX_UPLOAD_BYTES=4194304`, `DATASLEUTH_MAX_OUTPUT_BYTES=4194304`.
- `DATASLEUTH_MAX_ROWS=30000`, `DATASLEUTH_MAX_COLUMNS=100`, `DATASLEUTH_MAX_CELLS=300000`, `DATASLEUTH_MAX_VERSIONS=5`.
- Optional `DJANGO_ALLOWED_HOSTS`: extra explicit aliases only. Vercel deployment/branch/production URLs are included automatically.

The checked-in public Supabase CA validates TLS. Other providers must set `DATABASE_SSL_ROOT_CERT` to their trusted root certificate or `system`. Certificate verification cannot be disabled through the URL.

## Schema and release

For a new empty project only, inspect tables, apply `deployment/bootstrap.sql` via an administrator, then run Django migrate using the temporary migration role over verified TLS. Apply `runtime_permissions.sql` to enable RLS, deny public access, grant limited dataset DML and disable migration login. Generated passwords are stored in the provider Vault; scripts contain no passwords. Re-running bootstrap is intentionally not supported.

For later migrations, enable migration login temporarily from the provider administrator interface, run the reviewed Django migrations, and disable it. New tables require equivalent RLS/grants before runtime use. Never use the administrator or migration login in the web runtime.

Run Python tests, lint/format and migration checks; frontend tests/lint/format/build; production `check --deploy`; then a protected preview build. Verify two independent cookie jars: upload synthetic CSV, profile/findings/recommendations, preview, explicit confirmation, export/history/report. Verify missing-CSRF failure and foreign IDs returning 404 on every route. Inspect original SHA-256 before and after, TLS/security headers, cookie flags and private cache headers. Promote only a verified commit. Check the production URL anonymously and exercise the browser workflow.

Daily `/api/maintenance/` uses the configured cron bearer token. Upload also removes expired public records; access is denied at expiry even before physical removal. Check cron execution and provider usage periodically. If misuse occurs, enable the provider attack challenge mode or temporarily pause the app; do not remove access checks to keep it online.

## Current evidence

55 backend and 13 frontend tests passed locally. Real PostgreSQL runtime-role upload, signed cleaning, export and foreign-access rejection passed with preserved original bytes and denied runtime DDL. Public HTTP/browser and cron execution evidence remain pending. No deployment success is claimed yet.

Production check currently reports two HSTS policy advisories: includeSubDomains and preload are intentionally not enabled for arbitrary operator domains. HTTPS redirection, secure cookies and one-year HSTS are enabled. A vendor-owned hostname is not submitted to the preload list by this project. Review subdomain ownership before expanding that policy.

Latest release check: commit `a49ee09` passed [GitHub CI](https://github.com/C4lie/DataSleuth/actions/runs/52243978501) and the protected Vercel React/Django build. The actual preview API returns a safe JSON 503 with `Cache-Control: no-store` and production security headers while its database is unavailable. The initial Supabase project is confirmed INACTIVE. The selected organization remains inaccessible to the connected account; reconnect before provisioning there. No production promotion or successful public workflow is claimed. Local temporary deployment credentials were removed; no secrets were committed.
