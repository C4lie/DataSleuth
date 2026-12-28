# Future development backlog

These features remain outside the CSV-only MVP. Start only after MVP acceptance and user feedback, or an explicit scope change. Estimates are intentionally deferred until discovery.

| Phase | Feature | Dependency and review |
| --- | --- | --- |
| V1.1 | Excel and JSON | Format-specific validation, formula semantics and memory limits |
| V1.1 | Custom validation rules | Safe declarative schema; no executable expressions |
| V1.1 | Improved date/type inference | Ambiguity and locale review, conservative previews |
| V1.1 | Downloadable HTML report | Escaping, report privacy and output tests |
| V1.2 | ML-readiness assessment | Explicit target and task selection; no guarantees |
| V1.2 | Class imbalance detection | Target confirmed as classification; explain base rates |
| V1.2 | Potential target leakage warnings | Context and prediction-time availability; never claim proof |
| V1.3 | Dataset version comparison | Stable schema mapping and immutable history |
| V1.3 | Schema drift | Comparable source schemas and documented definitions |
| V1.3 | Distribution drift | Sample size/statistical assumptions and baseline selection |
| Later | Advanced anomaly detection | Measured IQR limitations; Scikit-learn/Isolation Forest only if justified |
| V2 | Background processing | Demonstrated synchronous timeout/memory bottleneck first |
| V2 | User authentication | Account recovery and authenticated multi-device access; anonymous owner isolation is implemented |
| Hosting scope | PostgreSQL migration (implemented for public mode) | Concurrency need, migration and transactional tests |
| V2 | Cloud object storage | Private objects, authorization, retention and backup policy |
| Later | API integrations/connectors | Explicit source permissions, secret management, bounded ingestion |

External release work still needed: 3–5 user interviews, five-person usability test, licensed representative public dataset evaluation, screen-recorded demo and verified hosting. These are not implemented product features or achieved success measures.
