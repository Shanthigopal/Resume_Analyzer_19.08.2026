# Project Structure Guide

## 1. Folder Structure

```text
app.py                         Streamlit entry point and composition root
src/resume_analyzer/
  presentation/                Streamlit pages and session-facing adapters
  application/                 Use cases, commands, queries, and safe errors
  domain/                      Framework-free business rules and ports
  infrastructure/              SQLite, document, OpenAI, job, report, and logging adapters
  observability/               Metrics and audit event interfaces
migrations/                    Ordered SQLite schema changes
tests/                         Unit, application, infrastructure, and contract tests
data/                          Local runtime artifacts; always gitignored
```

## 2. File Names and Purpose

| File or package | Purpose | Primary responsibility |
|---|---|---|
| `app.py` | Application entry point | Configure Streamlit and invoke the composition root |
| `config.py` | Runtime settings | Validate environment configuration and paths |
| `composition.py` | Dependency wiring | Construct concrete adapters and inject them into use cases |
| `domain/entities.py` | Domain aggregates | Model resume lifecycle and user-owned analysis state |
| `domain/value_objects.py` | Domain values | Represent evidence, confidence, and normalized skills |
| `domain/policies.py` | Deterministic rules | Calculate gaps, quality findings, access, and retention decisions |
| `domain/ports.py` | Dependency contracts | Define parser, AI, repository, and role-provider protocols |
| `application/services/` | Use cases | Orchestrate validation, authorization, domain rules, and persistence |
| `application/errors.py` | Stable errors | Translate expected failures into safe UI messages |
| `presentation/pages/` | UI pages | Render controls and call application services; no SQL or AI calls |
| `infrastructure/db/` | Persistence adapter | Manage SQLite connections, repositories, migrations, and transactions |
| `infrastructure/documents/` | Parsing adapters | Safely extract text from PDF and DOCX inputs |
| `infrastructure/ai/` | OpenAI adapter | Build versioned prompts, call GPT, validate structured output, retry transient failures |
| `infrastructure/jobs/` | Job execution | Persist state transitions, idempotency, retry, and polling behavior |
| `infrastructure/reports/` | Export adapter | Render accessible HTML/PDF reports with consent-selected fields |
| `infrastructure/logging/` | Logging setup | Configure structured logs and redaction once at startup |
| `observability/` | Operational interfaces | Record metrics and privacy-safe audit events |
| `migrations/` | Schema history | Apply repeatable, ordered database changes |
| `tests/unit/` | Pure rule tests | Test domain behavior without I/O |
| `tests/application/` | Use-case tests | Test orchestration with fakes and in-memory ports |
| `tests/infrastructure/` | Adapter tests | Test SQLite, parsers, reports, and mocked provider failures |
| `tests/contract/` | Boundary tests | Verify AI responses satisfy strict internal schemas |

## 3. Responsibilities by Layer

### Presentation

Owns layout, user input, accessibility, session state, loading states, and safe error display. It may depend on application services and DTOs. It must not import SQLite, OpenAI, document parsers, or domain persistence implementations.

### Application

Owns workflow orchestration, authorization checks, consent enforcement, transactions, idempotency, and mapping domain outcomes to view DTOs. It depends on domain types and ports, never concrete infrastructure classes.

### Domain

Owns business invariants and deterministic decisions: evidence-backed skills, recommendation explanations, missing-skill semantics, job states, consent, sharing, retention, and quality policies. It has no Streamlit, OpenAI, SQLite, or filesystem imports.

### Infrastructure

Owns I/O and vendor translation. Adapters implement domain ports and translate external failures into stable application errors. Infrastructure may depend inward on domain ports, but the domain never imports infrastructure.

## 4. Dependency Relationships

```text
app.py / presentation
        |
        v
application services
        |
        +--> domain entities, values, policies
        +--> domain ports (Protocols)
        |
        v
infrastructure adapters ----> SQLite / OpenAI / parsers / filesystem
```

Allowed direction is inward: presentation -> application -> domain. Infrastructure implements ports defined by the domain and is assembled only by `composition.py`.

Forbidden relationships:

- Streamlit page -> SQLite connection
- Streamlit page -> OpenAI SDK
- Domain -> Streamlit, Pydantic settings, SQLite, or OpenAI
- Application service -> concrete OpenAI or parser class
- Tests -> real production secrets or live provider calls in normal CI

## 5. Modularity, Testability, Maintainability, and Scalability

- **Modularity:** Each external concern is an adapter behind a small protocol; features are use cases rather than giant page functions.
- **Testability:** Domain policies are pure; services accept injected fakes; provider calls are contract-tested and excluded from ordinary CI.
- **Maintainability:** Typed boundaries, stable error codes, migrations, versioned AI schemas, and one composition root reduce hidden coupling.
- **Scalability:** Job state is durable, writes are transactional, artifacts are isolated, and repository/file/job adapters can move to PostgreSQL, object storage, and workers later.
