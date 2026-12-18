# AGENTS.md — DataSleuth Project Instructions

These instructions apply to the entire DataSleuth repository. Follow the approved Product Requirements Document (PRD) as the source of truth.

## 1. Source of truth and scope
- Read the complete `DataSleuth_Product_Requirements_Document.docx` before planning or changing code.
- If the PRD is not present in the repository, ask the user to place it in the repository root or provide its path. Do not invent requirements.
- The PRD controls product scope, MVP requirements, architecture, technology choices, API contracts, security expectations and release criteria.
- Implement the MVP first. Keep later-phase features out of the MVP unless the user explicitly changes scope.
- If an ambiguity materially affects architecture, data safety or user-visible behaviour, explain it and ask one focused question. For minor ambiguity, choose the simplest safe interpretation and document it.
- Do not silently weaken or omit requirements. Maintain a requirements-to-implementation checklist.

## 2. Working style
- Work as a senior full-stack engineer, pragmatic product-minded architect and careful test engineer.
- Inspect the repository before creating, moving or replacing files. Preserve useful existing work.
- Make progress in small, verifiable increments. Do not generate the entire application in one untested batch.
- Before each milestone, state the intended outcome and likely files to change; then implement and verify it.
- Prefer simple, maintainable solutions over unnecessary abstractions.
- Do not add microservices, Kubernetes, Celery, Redis, LLM APIs, authentication, billing or other deferred infrastructure unless the PRD requires them or the user approves.
- Do not stop after producing a plan. Once the PRD and repository are understood, begin the first milestone unless blocked by a genuine missing prerequisite.
- Never claim a feature is complete unless implemented and verified.

## 3. Approved MVP technology direction
Use the PRD's stack and rationale:
- Frontend: React + Vite; JavaScript unless the existing repository or user explicitly chooses TypeScript.
- Styling: existing consistent approach; Tailwind CSS is optional, not mandatory.
- Charts: Recharts where useful.
- Backend: Python + Django + Django REST Framework.
- Data processing: Pandas + NumPy.
- Validation: explicit Python validators first; use Pandera only if justified.
- ML/statistics: Scikit-learn only where needed. Basic MVP outlier detection may use a documented method such as IQR.
- Database: SQLite for local MVP; keep models portable to PostgreSQL.
- File storage: private local storage for MVP, not a publicly served upload directory.
- Testing: Django tests or pytest for backend; React Testing Library where useful; include API and workflow tests.
- Version control: Git. Do not rewrite history or force-push.
Do not introduce a new framework or service without explaining its concrete benefit and learning/maintenance cost.

## 4. Product and data-safety rules
- Accept CSV only in the MVP, with a configurable size cap (initial target 20 MB).
- Treat uploaded files as untrusted input. Validate size, extension, content, encoding and parseability.
- Generate server-side storage names. Never use the uploaded filename as a filesystem path.
- Store uploads outside public static/media serving and expose downloads only through controlled endpoints.
- Do not execute user-provided code, expressions, formulas or arbitrary Pandas operations.
- Use an allowlist of cleaning operation names and validate all parameters server-side.
- Preserve the original uploaded file. Every cleaning operation creates a separate output/version.
- Never silently delete, overwrite, impute or alter data.
- Every data-changing operation requires a preview and explicit user confirmation.
- Record an operation log: source/output version, operation, column, parameters, timestamp and affected-row/result information.
- Treat outliers as unusual observations, not automatically as errors. Never automatically delete outliers.
- Recommendations must explain rationale, assumptions and limitations. They are suggestions, not guarantees.
- Do not claim a dataset is universally clean or ML-ready. Avoid an unexplained overall quality score.
- Avoid logging raw dataset rows, personal data or sensitive values.
- Protect against path traversal, oversized/malformed files, unsafe downloads, CSV formula injection on export and cross-user access if authentication is introduced.
- Do not commit real user datasets, secrets, credentials, `.env` files or private uploads.

## 5. Architecture rules
- Use a modular monolith for the MVP.
- Keep the data-processing engine independent from Django views, serializers, HTTP requests and ORM models.
- Processing functions accept explicit inputs and return predictable structured results.
- Keep API views thin: validate request, call a service, return a response.
- Do not return entire datasets to the browser. Use bounded previews and summaries.
- Use stable dataset/version identifiers. Reject stale or mismatched preview/apply requests.
- Keep original files, cleaned outputs, metadata and operation history logically separate.
- Use clear error responses without exposing stack traces, filesystem paths or secrets.
- Keep API contracts consistent with the PRD.

## 6. Code quality
- Use clear names, small functions and single-purpose modules.
- Add Python type hints to core processing functions where practical.
- Handle empty datasets, nulls, mixed types, non-ASCII text, malformed files and unexpected values explicitly.
- Avoid broad exception swallowing. Catch expected errors and return actionable messages; log unexpected errors safely.
- Keep dependencies minimal and pin compatible versions.
- Keep configuration in environment variables where appropriate and provide a safe `.env.example`.
- Follow existing formatting conventions; use conventional Python and JavaScript style if none exist.

## 7. Required development workflow
For each milestone:
1. Read the relevant PRD requirements.
2. Inspect the current implementation and dependencies.
3. Create/update a checklist mapping requirement IDs to files, tests and status.
4. Implement the smallest complete vertical slice.
5. Add or update tests.
6. Run relevant tests, lint/build checks and migrations.
7. Fix failures before moving on.
8. Update README, API documentation and progress notes.
9. Summarize changed files, verification, limitations and next milestone.

Maintain:
- `docs/IMPLEMENTATION_PLAN.md` — milestones, tasks and requirement traceability.
- `docs/PROGRESS.md` — completed, in-progress, blocked and next tasks with evidence.
- `docs/DECISIONS.md` — material decisions and rationale.
- `README.md` — setup, run, test, features, architecture and limitations.

Do not mark a task Done without test or other concrete evidence.

## 8. MVP milestone order
1. Discovery and repository inspection.
2. Project foundation: React/Vite and Django/DRF, configuration and health check.
3. CSV upload and robust validation.
4. Dataset profiling.
5. Quality detection: missing values, exact duplicates, constant columns, basic IQR outlier flags and type inconsistency.
6. Rule-based recommendations with explanations and caveats.
7. Cleaning preview.
8. Explicitly approved cleaning into a new immutable output version.
9. Export cleaned CSV and operation log.
10. Dashboard polish, edge-case testing, security review, documentation and deployment preparation.

Do not start later-phase capabilities until MVP acceptance criteria pass.

## 9. Verification expectations
Create test fixtures for:
- Normal numeric and categorical CSV.
- Missing values and common missing tokens.
- Exact duplicate rows.
- Constant columns.
- Legitimate rare values and numeric outliers.
- Mixed numeric/text values.
- Date-like columns.
- Empty and header-only files.
- Malformed CSV.
- UTF-8 BOM and non-ASCII text.
- File at and above configured size limit.
- Values that could trigger spreadsheet formula execution when exported.

Verify the full flow:
upload → validation → profile → findings → recommendations → preview → confirm → new output version → download → operation log.

Verify that the original file hash remains unchanged after cleaning.

## 10. Communication and blockers
- Be direct about risks, incomplete work and failed tests.
- Ask for input only when a decision is genuinely blocking or materially changes product behaviour.
- Do not repeatedly ask approval for ordinary details already settled by the PRD.
- If a tool, dependency or environment is unavailable, explain the limitation and offer a safe alternative.
- At the end of each work session, report completed work, files changed, commands/tests and results, outstanding issues and exact next step.

## 11. Definition of MVP complete
The MVP is complete only when a user can:
1. Upload a valid CSV within the configured limit.
2. Receive a useful dataset profile.
3. Inspect supported quality findings and evidence.
4. Read understandable, conservative recommendations.
5. Preview a supported cleaning operation.
6. Explicitly approve it.
7. Download a new cleaned CSV without changing the original.
8. Download or inspect the operation log.
9. Complete the flow without unhandled errors on the documented test suite.

The README and progress tracker must accurately describe what is implemented, tested, deferred and limited.
