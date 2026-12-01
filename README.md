# Synveil

**See beyond syntax.**

Autonomous multi-agent code intelligence and repository auditing system.

Synveil transforms public GitHub repositories into searchable codebases, coordinates specialized AI agents to investigate potential defects, verifies findings against source evidence, and provides a conversational interface for exploring repository internals.

![Synveil landing page](docs/images/landing.png)

## Features

- **Repository intelligence:** GitHub ingestion, Python AST-aware chunking, semantic embeddings and source metadata.
- **Multi-agent auditing:** LangGraph supervisor coordinates architecture, security and code quality specialists using dynamic routing and bounded tool execution.
- **Static analysis:** Bandit and Ruff provide deterministic signals alongside LLM-based investigation.
- **Evidence verification:** Source-location validation, semantic review and bounded evidence-retrieval recovery help distinguish genuine defects from false positives.
- **Conversational RAG:** Ask repository-specific questions with source references and conversation context.
- **Resilient inference:** Groq model fallback, rate-limit cooldowns, bounded waiting and token accounting.
- **Live execution:** Server-Sent Events power an interactive agent graph and audit timeline.
- **Reproducible local deployment:** Docker Compose with persistent repository and vector-index storage.

## Application preview

### Multi-agent orchestration

![Agent orchestration](docs/images/orchestration.png)

### Evidence-backed audit results

![Audit results](docs/images/audit-results.png)

### Conversational repository assistant

![Repository chat](docs/images/repository-chat.png)

## System architecture

```mermaid
flowchart TD
    UI[Next.js workspace] -->|REST requests| API[FastAPI]
    API -->|SSE progress| UI
    API --> ING[Repository ingestion]
    GH[Public GitHub repository] --> ING
    ING --> AST[AST-aware chunking]
    AST --> EMB[FastEmbed embeddings]
    EMB --> DB[(ChromaDB)]
    AST --> BM[BM25 keyword index]
    DB --> RET[Configurable retrieval]
    BM --> RET
    API --> AUD[LangGraph audit workflow]
    API --> CHAT[Conversational RAG]
    RET --> CHAT
    RET --> AUD
    TOOLS[Source inspection tools] --> AUD
    STATIC[Bandit and Ruff] --> AUD
    AUD --> ROUTER[Model router]
    CHAT --> ROUTER
    ROUTER --> GROQ[Groq hosted LLMs]
    AUD --> OUT[Verified findings]
    OUT --> API
```

Repository content is treated as untrusted data. The application inspects source files and runs static analysis rather than intentionally executing repository application code.

## Agent orchestration

```mermaid
flowchart TD
    START([Start audit]) --> SUP[Supervisor]
    SUP -->|Architecture| A[Architecture agent]
    SUP -->|Security| S[Security agent]
    SUP -->|Code quality| Q[Code quality agent]
    A --> SUP
    S --> SUP
    Q --> SUP
    SUP -->|Finish| V[Verification agent]
    V --> D{Valid source location?}
    D -->|No| U[Uncertain]
    D -->|Yes| SEM[Semantic verification]
    SEM -->|Confirmed| C[Confirmed finding]
    SEM -->|Rejected| R[Rejected finding]
    SEM -->|Uncertain| REC[Retrieve additional evidence]
    REC --> FINAL[Final verification attempt]
    FINAL --> C
    FINAL --> R
    FINAL --> U
    C --> END([Finalize audit])
    R --> END
    U --> END
```

Comprehensive audits schedule all three specialists; focused audits target one specialist, while custom objectives support dynamic routing. Agents use repository inspection, retrieval and static-analysis tools within bounded execution budgets. Verification can refine a confirmed finding while preserving its source location and category.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Frontend | Next.js, React, TypeScript, Tailwind CSS, shadcn/ui, React Flow, GSAP |
| Backend | Python 3.12, FastAPI, Pydantic, Uvicorn, SSE |
| Agent orchestration | LangGraph, LangChain, structured outputs, tool calling |
| Inference | Groq, GPT-OSS 20B and 120B, configurable fallback models |
| Retrieval | FastEmbed, BGE Small, ChromaDB, BM25, reciprocal rank fusion |
| Repository analysis | GitPython, Python AST, Bandit, Ruff |
| Infrastructure | Docker, Docker Compose |
| Evaluation | Custom labelled datasets, Python evaluation scripts, Pytest |

## Evaluation

These are initial controlled benchmarks, not guarantees of accuracy on arbitrary repositories. The conversational and audit runs below used semantic retrieval; hybrid retrieval is supported but these results should not be attributed to it.

### Conversational repository intelligence

Evaluated on the Bottle Python repository with 12 cases covering code questions, follow-ups, topic changes, unsupported requests and instruction resistance.

| Metric | Result |
| --- | ---: |
| Completed cases | 12/12 |
| Retrieval Hit@5 (answerable cases) | 8/8 (100%) |
| Average response latency | 2.59 s |
| P95 response latency | 5.45 s |
| Recognized citation ID validity | 100% |
| Recognized citation presence | 7/12 (58.3%) |

Citation presence reflects the original automated report; alternative bracket formatting caused some citations to be missed by the parser. Citation ID validity measures valid reference indices, not whether every claim is supported by its citation.

### Multi-agent audit

Evaluated on a [synthetic Python fixture](https://github.com/arthurnate/synveil-audit-fixture) containing five seeded defects, one architectural design concern and four negative controls.

| Metric | Result |
| --- | ---: |
| Specialist execution | 3/3 |
| Raw findings | 6 |
| Confirmed findings | 5 |
| Rejected findings | 1 |
| Seeded defect recall (raw and verified) | 4/5 (80%) |
| Confirmed precision (manual review) | 5/5 (100%) |
| False-positive rejection | 1/1 (100%) |
| Audit execution latency (excluding ingestion) | 28.08 s |
| Verification latency | 8.26 s |
| Successful LLM calls | 20 |
| Tracked tokens | 19,223 |

The audit identified SQL injection, insecure MD5 password hashing, mutable default arguments and bare exception handling. Verification rejected a misleading SHA-1 security finding because the hash was used for non-security cache identification. A missing trailing newline was independently checked and counted as an additional genuine formatting issue. The empty-input division-by-zero defect and architectural design concern were missed.

Three rate-limit incidents occurred during the run; fallback inference allowed the audit to complete. GPT-OSS 20B handled 12 successful calls and GPT-OSS 120B handled eight.

Evaluation datasets and reports are located in `backend/evaluation/`. Results are model-, configuration-, repository- and run-dependent. The fixture is intentionally small, and the precision estimate includes an independently checked formatting issue.

## Getting started

### Prerequisites

- Git
- Docker Desktop or Docker Engine with Docker Compose
- A Groq API key ([Groq Console](https://console.groq.com/keys))
- Internet access for repository cloning, model downloads and inference

### Run with Docker (recommended)

```bash
git clone https://github.com/arthurnate/Synveil.git
cd Synveil
```

Create `backend/.env` from the provided template:

```bash
cp backend/.env.example backend/.env
```

On Windows PowerShell, use `Copy-Item backend/.env.example backend/.env` instead.

Set `GROQ_API_KEY` in `backend/.env`. Never commit this file or expose the key to the frontend.

```bash
docker compose up --build
```

| Service | URL |
| --- | --- |
| Application | http://localhost:3000 |
| Backend | http://localhost:8000 |
| API documentation | http://localhost:8000/docs |

The initial build and embedding-model download may take several minutes. Ensure ports 3000 and 8000 are free before starting.

To stop the application:

```bash
docker compose down
```

Named volumes retain repository storage and vector indexes. Audit sessions and the in-memory repository registry reset when the backend restarts. Re-ingest a repository to access it in a new session. Embedding cache persistence depends on the model library's cache configuration.

### Local development

Requires Python 3.12 and Node.js 22 or a compatible newer version. Create `backend/.env` as described above.

**Backend**

```bash
cd backend
python -m venv .venv
```

Activate the environment using `source .venv/bin/activate` on Linux/macOS or `.\.venv\Scripts\Activate.ps1` on Windows PowerShell.

```bash
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --port 8000 --workers 1
```

**Frontend** (in a separate terminal, from the repository root)

```bash
cd frontend
npm ci
```

Create `frontend/.env.local` with:

```dotenv
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

```bash
npm run dev
```

Open http://localhost:3000.

## Usage

1. Enter a public GitHub repository URL, preferably a small or medium Python codebase.
2. Wait for ingestion, parsing and indexing to complete.
3. Select a comprehensive, focused or custom audit objective.
4. Follow the supervisor and specialist agents in the live execution graph.
5. Inspect confirmed findings, verification rationale and source evidence.
6. Switch to repository chat to ask questions and explore retrieved source references.

## Project structure

```text
Synveil/
├── backend/
│   ├── app/                 # API, agents, retrieval and workflows
│   ├── evaluation/          # Evaluation scripts, datasets and results
│   ├── tests/               # Regression and integration tests
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── src/                 # Next.js application and workspace components
│   ├── public/
│   ├── package.json
│   └── Dockerfile
├── docs/images/             # Application screenshots
├── compose.yaml
└── README.md
```

## Limitations and future work

- Python-focused analysis; other languages do not receive equivalent AST and static-analysis coverage.
- Bounded agent iterations and finding counts can miss defects or prioritize less important issues.
- LLM verification is fallible; source excerpts and valid citations do not guarantee semantic correctness.
- Current evaluation uses small datasets and single-run measurements; broader held-out benchmarks are needed.
- Provider rate limits, model availability and network latency affect execution.
- Audit state and event history are in memory; the backend uses a single worker and supports one active audit at a time. Token accounting is global and can be affected by concurrent chat requests.
- Intended for local portfolio use, not hardened public deployment. Authentication, resource isolation, repository ingestion limits, durable job state and operational security need further work before exposing the service publicly.

Synveil assists code review; it does not replace human review, security testing or production assurance.
