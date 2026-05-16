# BigCity OS

AI-led Campaign & Loyalty Operating System — MVP scaffold with **FastAPI**, **LangGraph**, **React**, and an **in-memory database**.

## Stack

| Layer | Tech |
|--------|------|
| API | FastAPI + Pydantic |
| Agents | LangGraph (Knowledge → Input Structuring → Program Design → Validation) |
| Storage | In-memory Python store (campaigns, KB, approvals, agent runs) |
| UI | React + Vite + TypeScript |

## Quick start

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API docs: http://127.0.0.1:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

UI: http://localhost:5173 (proxies `/api` → backend)

## Agent pipeline (LangGraph)

```
knowledge_retrieval → input_structuring → [if OB complete] → program_design → validation_risk
```

- **Incomplete Order Brief** stops after structuring (RED FLAG).
- **Complete OB** generates program design + risk validation and creates pending approvals.

Optional: set `OPENAI_API_KEY` in `backend/.env` for future LLM-enhanced agents (current logic is rules + KB search).

## API overview

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check |
| GET/POST | `/api/campaigns` | List / create campaigns |
| GET/PATCH | `/api/campaigns/{id}` | Get / update |
| POST | `/api/agents/run` | Run LangGraph pipeline |
| GET/POST | `/api/approvals` | Approvals queue |
| POST | `/api/approvals/{id}/decide` | Approve / reject |
| GET/POST | `/api/knowledge` | Knowledge base |

## Project structure

```
backend/app/
  agents/graph.py      # LangGraph workflow
  api/routes.py        # REST endpoints
  db/memory.py         # In-memory store + KB seeds
  models/schemas.py    # Pydantic models
  services/            # OB validation, program design, risk

frontend/src/
  pages/               # Dashboard, OB form, campaign detail, KB
  api/client.ts        # API client
```

## Sample flow

1. **New Order Brief** — fill mandatory fields (Assured Cashback sample).
2. **Save & run agents** — LangGraph structures brief, designs program, validates.
3. **Campaign detail** — review program, validation score, approve budget/design.

Knowledge base ships with FMCG seeds: Assured Cashback templates, playbook, finance guardrails, code/bill POP rules.
