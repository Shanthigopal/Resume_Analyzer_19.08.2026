# Production Architecture

## AI Resume Analyzer

**Related product requirements:** [product_discovery.md](product_discovery.md)  
**Status:** Architecture baseline for MVP  
**Primary stack:** Streamlit, Python, OpenAI GPT, SQLite, Pytest

## Architecture First

The architecture is organized around business capabilities rather than UI screens or vendor SDKs. Streamlit is an adapter at the edge. It renders workflows and translates user actions into application-service calls; it must not parse resumes, call OpenAI, construct SQL, or implement recommendation rules directly.

The core application operates on explicit domain models and ports. OpenAI, SQLite, document parsers, and report renderers are replaceable adapters. This gives the MVP a small deployable footprint while preserving a migration path to a worker queue, object storage, and a server database when volume or concurrency requires it.

### Architectural decisions

| Concern | Decision | Reason |
|---|---|---|
| UI | Streamlit thin presentation adapter | Fast delivery while keeping product logic independently testable |
| Application boundary | Use-case services with typed commands/results | Centralizes orchestration and authorization |
| Domain | Pure Python entities, value objects, policies, and ports | Enables deterministic unit tests and provider independence |
| Persistence | SQLite behind repositories and unit-of-work | Appropriate for MVP and local deployment; no SQL leakage into UI |
| AI | OpenAI adapter behind `AIAnalysisPort` | Enables mocks, model versioning, retries, and future providers |
| Long-running work | Job state plus background-capable application service | Streamlit reruns must not own durable processing state |
| File handling | Temporary/quarantined input, extracted text, explicit retention policy | Reduces exposure of sensitive resumes |
| Deployment | Single application process for MVP, with a documented scale-out path | Matches SQLite constraints without hiding operational limits |

## 1. High-Level Architecture

```mermaid
flowchart TB
    User[Candidate / Counselor / Placement Officer]
    UI[Streamlit Presentation Layer\nPages, forms, session state]
    App[Application Layer\nUse cases, authorization, transactions]
    Domain[Domain Layer\nResume analysis, skills, matching, policies]
    Ports[Ports\nRepositories, AI, parser, report, clock]
    Adapters[Infrastructure Adapters]
    DB[(SQLite\nWAL mode, migrations)]
    Files[Private file storage\nTemporary/quarantined artifacts]
    Parser[PDF/DOCX Parser]
    AI[OpenAI GPT Adapter]
    Jobs[Job runner / retry coordinator]
    Report[HTML/PDF Report Adapter]
    Obs[Structured logs + metrics]
    JobsFeed[Optional approved job feed]

    User --> UI
    UI --> App
    App --> Domain
    App --> Ports
    Ports --> Adapters
    Adapters --> DB
    Adapters --> Files
    Adapters --> Parser
    Adapters --> AI
    Adapters --> Report
    App --> Jobs
    Jobs --> Parser
    Jobs --> AI
    Adapters --> JobsFeed
    UI -. telemetry .-> Obs
    App -. audit/telemetry .-> Obs
    Jobs -. telemetry .-> Obs
```

### Runtime boundaries

1. **Presentation:** Streamlit pages, forms, accessibility labels, session state, and navigation only.
2. **Application:** Coordinates use cases, authorization, transactions, idempotency, and error translation.
3. **Domain:** Owns resume profile, evidence, confidence, recommendations, gaps, suggestions, consent, and report rules.
4. **Infrastructure:** Implements external I/O: SQLite, file storage, parsers, OpenAI, job feeds, and report rendering.
5. **Operations:** Configuration, migrations, structured logging, metrics, health checks, and backups.

### Scale-out path

For the MVP, SQLite is used with WAL mode, one configured write path, short transactions, and a single deployment instance. When concurrent users or retained history exceed SQLite's operating envelope:

- Move the repository adapter to PostgreSQL without changing domain or application services.
- Move resume artifacts to encrypted object storage.
- Replace the in-process job runner with a durable queue and worker service.
- Keep Streamlit as the presentation adapter or place an API adapter in front of the same application services.

## 2. Component Diagram

```mermaid
flowchart LR
    subgraph Streamlit[Streamlit UI]
        Upload[Upload Page]
        Analyze[Analysis Page]
        Recs[Recommendations Page]
        Share[Sharing / Counselor Page]
        Export[Report Export]
        Session[Session State]
    end

    subgraph Application[Application Services]
        Submit[SubmitResume]
        AnalyzeUC[AnalyzeResume]
        Correct[CorrectProfile]
        Recommend[GenerateRecommendations]
        ShareUC[ManageConsentAndSharing]
        ExportUC[ExportReport]
        Feedback[RecordFeedback]
    end

    subgraph Domain[Domain]
        Resume[Resume aggregate]
        Profile[Candidate profile]
        Evidence[Evidence and confidence]
        Matching[Role matching policy]
        Privacy[Consent and access policy]
        Quality[Resume quality policy]
    end

    subgraph Infrastructure[Adapters]
        ResumeRepo[Resume repository]
        AnalysisRepo[Analysis repository]
        ConsentRepo[Consent repository]
        SQLite[(SQLite database)]
        FileStore[Secure file store]
        Parser[Document parser]
        GPT[OpenAI GPT client]
        Feed[Job feed client]
        Renderer[Report renderer]
        Logger[Structured logger]
    end

    Upload --> Submit
    Analyze --> AnalyzeUC
    Recs --> Recommend
    Share --> ShareUC
    Export --> ExportUC
    Session --> Application
    Application --> Domain
    Submit --> Parser
    AnalyzeUC --> GPT
    Recommend --> Feed
    ShareUC --> Privacy
    Application --> ResumeRepo
    Application --> AnalysisRepo
    Application --> ConsentRepo
    ResumeRepo --> SQLite
    AnalysisRepo --> SQLite
    ConsentRepo --> SQLite
    Submit --> FileStore
    ExportUC --> Renderer
    Application --> Logger
```

### Component responsibilities

- **`Resume` aggregate:** Owns resume version, lifecycle, source metadata, and user corrections.
- **`Analysis` aggregate:** Owns extracted sections, skills, experience findings, summary, quality findings, recommendations, gaps, and suggestions.
- **`Evidence`:** Binds an insight to source text/section, confidence, explicit/inferred status, and model metadata.
- **`MatchingPolicy`:** Computes explainable role fit from normalized skills, experience, preferences, and role requirements; never uses protected attributes.
- **`ConsentPolicy`:** Controls analysis, counselor sharing, placement access, export fields, revocation, and retention.
- **`AIAnalysisPort`:** Accepts validated text and a versioned analysis request; returns schema-validated structured output.
- **`ResumeRepository` / `AnalysisRepository`:** Persist aggregates and query by authorized owner or share grant.
- **`JobRunner`:** Transitions jobs through `queued`, `processing`, `succeeded`, and `failed`; supports bounded retries and idempotency.

## 3. Data Flow Diagram

```mermaid
flowchart TD
    A[User selects resume] --> B[Streamlit validates extension and size]
    B --> C[Create analysis job and consent record]
    C --> D[Quarantine upload]
    D --> E[Parser extracts text and sections]
    E --> F{Readable and within limits?}
    F -- No --> G[Persist safe failure reason]
    F -- Yes --> H[Normalize text and remove unsupported metadata]
    H --> I[Build versioned AI request]
    I --> J[OpenAI GPT with minimal necessary data]
    J --> K{Schema valid and policy checks pass?}
    K -- No --> L[Retry bounded or mark review-required]
    K -- Yes --> M[Persist analysis, evidence, model version]
    M --> N[Deterministic role matching and gap calculation]
    N --> O[Persist recommendations and suggestions]
    O --> P[Streamlit polls job status]
    P --> Q[User reviews and corrects insights]
    Q --> R[Persist new resume/analysis version]
    R --> S[Export report with consent-selected fields]
    S --> T[Audit export and retention metadata]
```

### Data handling rules

- Treat the original file, extracted text, contact details, and analysis as sensitive data.
- Store only the minimum required fields; do not send internal IDs, access tokens, or unrelated metadata to GPT.
- Use structured JSON output validated by Pydantic models; reject malformed or extra-risk output.
- Persist source evidence for each insight so the UI can explain and the user can correct it.
- Store model name, prompt/schema version, timestamp, and request correlation ID.
- Do not store raw prompts or full resume text in ordinary logs.
- Apply retention and deletion as a workflow across database records, files, exports, and backups.

## 4. Folder Structure

```text
Resume_Analyzer_19.08.2026/
├── app.py                         # Streamlit entry point; composition root
├── pyproject.toml                 # Dependencies, tooling, pytest configuration
├── .env.example                   # Names only; never commit secrets
├── README.md
├── product_discovery.md
├── architecture.md
├── migrations/
│   ├── 001_initial_schema.sql
│   └── 002_add_consent_audit.sql
├── src/
│   └── resume_analyzer/
│       ├── __init__.py
│       ├── config.py               # Typed settings and environment validation
│       ├── composition.py          # Dependency wiring
│       ├── presentation/
│       │   ├── pages/
│       │   │   ├── upload.py
│       │   │   ├── analysis.py
│       │   │   ├── recommendations.py
│       │   │   └── sharing.py
│       │   │   └── components.py
│       │   └── session.py
│       ├── application/
│       │   ├── commands.py
│       │   ├── queries.py
│       │   ├── services/
│       │   │   ├── resume_submission.py
│       │   │   ├── resume_analysis.py
│       │   │   ├── recommendations.py
│       │   │   ├── sharing.py
│       │   │   └── report_export.py
│       │   └── errors.py
│       ├── domain/
│       │   ├── entities.py         # Resume, Analysis, Consent, ShareGrant
│       │   ├── value_objects.py    # Skill, Evidence, Confidence, JobRole
│       │   ├── policies.py         # Matching, retention, quality, access
│       │   └── ports.py            # Protocols for infrastructure dependencies
│       ├── infrastructure/
│       │   ├── db/
│       │   │   ├── connection.py
│       │   │   ├── repositories.py
│       │   │   └── unit_of_work.py
│       │   ├── documents/
│       │   │   ├── pdf_parser.py
│       │   │   └── docx_parser.py
│       │   ├── ai/
│       │   │   ├── openai_client.py
│       │   │   ├── prompts.py
│       │   │   └── schemas.py
│       │   ├── jobs/
│       │   │   └── runner.py
│       │   ├── reports/
│       │   │   └── renderer.py
│       │   └── logging/
│       │       └── setup.py
│       └── observability/
│           ├── metrics.py
│           └── audit.py
├── tests/
│   ├── unit/
│   │   ├── test_matching_policy.py
│   │   ├── test_quality_policy.py
│   │   └── test_consent_policy.py
│   ├── application/
│   │   ├── test_resume_analysis_service.py
│   │   └── test_report_export_service.py
│   ├── infrastructure/
│   │   ├── test_sqlite_repositories.py
│   │   └── test_openai_adapter.py
│   └── contract/
│       └── test_ai_output_schema.py
└── data/                          # Local runtime only; gitignored
    ├── app.sqlite3
    ├── uploads/
    └── reports/
```

The `data/` directory must be excluded from version control. The composition root creates adapters once, injects them into application services, and is the only place that knows concrete implementations.

## 5. Design Patterns

### Ports and adapters (hexagonal architecture)

Domain and application code depend on `Protocol` interfaces. SQLite, OpenAI, parsers, and reports are adapters. This prevents framework and vendor concerns from spreading through the codebase.

### Application service / use case

Each user-visible capability maps to a service such as `AnalyzeResumeService` or `ExportReportService`. Services validate commands, authorize access, coordinate ports, and return DTOs suitable for Streamlit.

### Repository and unit of work

Repositories express aggregate operations. A unit of work groups related writes, commits once, and rolls back on failure. Keep transactions short because SQLite permits one writer at a time.

### Strategy

Use strategies for document formats, job-feed providers, matching versions, and report formats. A parser registry selects PDF or DOCX without branching through the application layer.

### Adapter and anti-corruption layer

The OpenAI adapter translates provider responses into internal Pydantic/domain objects. Provider-specific response shapes, retries, and SDK exceptions do not cross the port boundary.

### State machine

Analysis jobs use explicit state transitions: `queued -> processing -> succeeded|failed|review_required`. Invalid transitions are rejected, making retries and UI polling predictable.

### Outbox-lite audit approach

For the SQLite MVP, write audit records in the same transaction as consent, sharing, export, and administrative changes. A later database-backed outbox can publish events to external analytics without changing domain commands.

### Dependency injection

Construct concrete dependencies in `composition.py`. Services receive ports in constructors. Tests provide fakes, in-memory repositories, deterministic clocks, and a fake AI client.

## 6. Security Considerations

### Threat model priorities

- Malicious or oversized document uploads
- Prompt injection inside resume text
- Exposure of personally identifiable information
- Unauthorized counselor or placement access
- OpenAI key leakage or excessive provider spend
- SQL injection and unsafe dynamic filtering
- Cross-user data leakage through Streamlit session state or cached objects
- Model hallucination and discriminatory recommendations

### Controls

1. Validate MIME type by file signature, extension, size, page count, and extracted-text limits; quarantine uploads and scan them before parsing.
2. Treat resume content as untrusted input. Use a fixed system instruction, delimit user content, require structured output, and never allow resume text to override system policy.
3. Send only necessary resume content to OpenAI over TLS. Configure provider data controls, retention settings, and a documented deletion process.
4. Store `OPENAI_API_KEY` and database secrets in environment/secret management, never in source, logs, or Streamlit session state.
5. Use parameterized SQL, allowlisted sort/filter fields, foreign keys, unique constraints, and migrations.
6. Enforce authorization in application services, not only in Streamlit widgets. Every candidate, share grant, export, and counselor query is checked server-side.
7. Use opaque IDs, avoid exposing raw file paths, and prevent directory traversal when creating temporary or report files.
8. Set secure file permissions, encrypt disks/backups, and delete temporary files in `finally` blocks.
9. Use short-lived consent-based share grants, revocation, audit logs, and aggregation/suppression for cohort reports.
10. Apply request timeouts, bounded retries, exponential backoff, rate limits, token budgets, and usage alerts for GPT calls.
11. Redact PII and resume content from logs. Use correlation IDs instead of names or email addresses.
12. Exclude protected attributes from prompts, features, ranking, analytics, and inferred profile fields; run bias and quality evaluations before release.
13. Provide deletion/export workflows covering database rows, files, generated reports, and backup retention policy.

## 7. Logging Strategy

Use Python's standard `logging` package with JSON formatting in deployed environments and human-readable formatting locally. Configure logging once at startup; modules should request named loggers and never add handlers independently.

### Correlation and fields

Every request and analysis job receives a correlation ID. Log fields should include:

- `timestamp`, `level`, `logger`, `event`, `correlation_id`
- `job_id` and opaque `user_id` where appropriate
- `analysis_version`, `model_name`, `prompt_version`
- `duration_ms`, `retry_count`, `status`, `error_code`
- `file_type`, `file_size_bytes`, and text/page counts, without document contents

### Event categories

- `resume_upload_started`, `resume_upload_rejected`, `resume_parsed`
- `analysis_started`, `ai_call_completed`, `analysis_completed`, `analysis_failed`
- `recommendations_generated`, `profile_corrected`, `report_exported`
- `consent_granted`, `consent_revoked`, `share_accessed`, `data_deleted`
- `security_rejection`, `provider_rate_limited`, `database_failure`

### Levels and retention

- **INFO:** lifecycle events and successful state changes
- **WARNING:** retries, low-confidence extraction, stale feeds, rejected input
- **ERROR:** failed use cases, provider failures, export failures, unexpected exceptions
- **CRITICAL:** data-integrity, security, or availability incidents

Never log raw resumes, extracted text, GPT prompts/responses, contact details, access tokens, or full exception payloads containing user content. Route security events and repeated provider failures to alerts. Retain operational logs according to the organization policy and audit records according to legal requirements.

## 8. Error Handling Strategy

### Error taxonomy

Define stable internal errors and map them to safe user messages:

- `InvalidUploadError`: unsupported, oversized, corrupted, or unsafe file
- `ExtractionError`: parser cannot produce usable text
- `AIProviderError`: timeout, rate limit, authentication, or provider outage
- `AIContractError`: malformed or unsafe structured model output
- `AuthorizationError`: user lacks access
- `ConsentError`: required consent is absent or revoked
- `PersistenceError`: database or migration failure
- `ReportGenerationError`: export rendering failure
- `ConfigurationError`: invalid startup configuration

### Rules

1. Catch errors at the application boundary, log the stable code with correlation ID, and show a safe actionable message in Streamlit.
2. Never expose stack traces, SQL, provider responses, prompts, API keys, or local paths to end users.
3. Retry only transient errors such as timeouts, 429s, and temporary network failures. Use exponential backoff with jitter and a maximum attempt count.
4. Do not retry validation, authorization, consent, malformed AI output beyond the configured bounded repair attempt, or deterministic database constraint errors.
5. Persist job status before returning. A failure must be visible as `failed` with a retryable/non-retryable classification.
6. Make analysis and export operations idempotent using job IDs, input hashes, and versioned output records.
7. Roll back failed transactions and remove temporary artifacts in cleanup handlers.
8. Preserve the last successful analysis when a later correction, recommendation refresh, or export fails.
9. Provide a fallback path: users can download the last successful report, retry processing, or contact support.
10. Treat malformed model output as untrusted. Validate against the schema, apply policy checks, and route repeated failures to `review_required`.

## 9. Testing Strategy

Testing follows the dependency boundaries and risk profile. The goal is confidence in deterministic business behavior first, then controlled integration with parsers, SQLite, OpenAI, and Streamlit.

### Test layers

#### Unit tests

Fast, isolated Pytest tests for:

- Skill normalization, confidence, evidence, and explicit/inferred labels
- Role matching, missing-skill classification, and explainability
- Experience evaluation and quality findings
- Consent, sharing, revocation, retention, and export-field policies
- Job state-machine transitions and retry classification
- PII redaction and input validation

Use fakes and deterministic fixtures. No network, filesystem, or real GPT calls.

#### Application-service tests

Test use cases with fake ports and an in-memory unit of work:

- Valid submission creates a queued job and quarantined artifact
- Successful analysis persists versioned structured results
- Corrections recalculate dependent recommendations
- Authorization and consent prevent unauthorized reads/exports
- Retryable provider errors preserve state and eventually fail safely
- Reports contain required sections and respect contact-detail selection

#### Infrastructure integration tests

Run against a temporary SQLite database and temporary file directory:

- Migrations, foreign keys, indexes, constraints, and rollback behavior
- Repository round trips and transaction boundaries
- WAL configuration and concurrent-read behavior
- Parser fixtures for valid, malformed, scanned, multi-page, and unusual-layout documents
- Report rendering and generated-file cleanup

#### AI contract tests

Mock OpenAI responses and verify:

- Request uses the expected model, schema, temperature/controls, and token budget
- Responses deserialize into the strict internal schema
- Extra fields, missing required fields, invented evidence, and unsafe content are rejected
- Provider timeouts, rate limits, authentication errors, and malformed JSON map correctly
- Golden fixtures remain stable across prompt/schema versions

Use a small, approved evaluation set for offline quality checks. Real provider calls should be opt-in, isolated, rate-limited, and excluded from ordinary CI.

#### Presentation tests

Test Streamlit pages at the application boundary where practical:

- Upload validation and consent gating
- Progress, success, retry, and failure states
- Evidence expansion and correction controls
- Accessible labels and report-download behavior

Keep presentation tests focused on wiring; business assertions belong in application and domain tests.

#### End-to-end smoke tests

Against a disposable configured environment:

1. Submit a fixture resume with consent.
2. Process through a fake or sandbox AI provider.
3. Review and correct a skill.
4. Generate recommendations and export a report.
5. Revoke sharing and verify access denial.
6. Delete the analysis and verify all configured artifacts are removed.

### Quality gates

- `pytest` must pass on every change.
- Coverage thresholds should be enforced for domain and application packages, with branch coverage on consent, retries, and error paths.
- Every production defect gets a regression test.
- Security tests cover upload abuse, prompt injection fixtures, authorization bypass attempts, SQL injection payloads, and PII leakage in logs.
- Performance checks cover parsing and analysis orchestration against representative resume sizes.
- Before release, run a responsible-AI evaluation across career stages, industries, document layouts, and nontraditional experience.

## Trainer Discussion

### Architecture-first approach

Start with use cases and domain invariants from the PRD, then define ports, then choose adapters. For example, `AnalyzeResumeService` should be designed before selecting the exact OpenAI SDK call. This makes the business behavior reviewable and keeps an AI provider outage from becoming an architectural redesign.

### Separation of concerns

A Streamlit button should call one application service. The service should orchestrate ports. The domain should decide what an evidence-backed skill, valid recommendation, consent grant, or acceptable analysis means. Infrastructure should perform I/O and translate external failures. This separation makes each layer independently testable and reduces accidental coupling.

### Production-ready thinking

Production readiness is more than making the happy path work. This design accounts for untrusted files, prompt injection, privacy, model uncertainty, retries, idempotency, auditability, SQLite write contention, observability, deletion, accessibility, and a clear scale-out path. The MVP can remain simple, but its boundaries should not make future reliability and governance impossible.
