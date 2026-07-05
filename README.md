# FinRelief AI — AI-Powered Debt Relief & Financial Recovery Platform

FinRelief AI is a full-stack fintech application that helps borrowers manage loan
debt, analyze their financial health, predict realistic settlement offers, and
generate AI-powered, lender-specific negotiation letters — with a rule-based
fallback engine so every feature works even without an AI API key.

**Stack:** React + Vite (frontend) · FastAPI + SQLAlchemy + SQLite + JWT (backend) ·
Google Gemini API with rule-based fallback (AI).

---

## Features

- **JWT authentication** — register / login with bcrypt-hashed passwords.
- **Loan management** — add, list and delete loans (per-user ownership enforced).
- **Financial engine** — EMI-to-income ratio, debt-to-income ratio, monthly
  surplus, debt-stress level (Low / Medium / High) and loan-priority analysis.
- **Debt-repayment timeline** — month-by-month payoff simulation with optional
  extra payments.
- **Settlement prediction** — per-loan settlement percentage (clamped 40–75%),
  risk score and risk category, persisted for history/analytics.
- **AI negotiation** — Gemini-generated debt-negotiation strategy and
  lender-specific settlement-request letters, with a professional rule-based
  fallback when no `GOOGLE_API_KEY` is configured.
- **AI history** — every AI interaction is recorded and retrievable.
- **Dashboard aggregate** — one endpoint returns the full borrower overview.

---

## Architecture

Clean, layered backend architecture:

```
Routers (HTTP)  ->  Services (business logic)  ->  Repositories (data access)  ->  Models (ORM)
     |                    |                                                          |
  Schemas (Pydantic)      |- Financial engine (pure functions)                   Database (SQLite, FK ON)
     |                    |- Settlement engine
  Auth (JWT deps)         |- AI: Gemini client + prompts + fallback + orchestration
  Core: config, security (bcrypt/JWT), exceptions, logging
```

The frontend keeps your existing React UI unchanged; a thin `services/` layer
maps the backend's snake_case responses onto the camelCase fields the components
consume, and attaches the JWT via an Axios interceptor.

### Entity model (5 tables, all FKs `ON DELETE CASCADE`)

| Table | Key relationships |
|-------|-------------------|
| `users` | 1:1 `financial_profiles`, 1:M `loans`, `settlement_records`, `ai_history` |
| `financial_profiles` | income, expenses, existing debts, lump sum available, health score |
| `loans` | lender, type, outstanding, interest, EMI, overdue months |
| `settlement_records` | settlement %, recommended amount, risk score/category |
| `ai_history` | strategy / letter / response text, `source` (gemini/fallback) |

---

## Project structure

```
fintech/
├── app/                        # FastAPI backend
│   ├── main.py                 # App factory, CORS, table creation, routers
│   ├── core/                   # config, security, exceptions, logging
│   ├── database/               # Base, session (SQLite FK pragma)
│   ├── models/                 # 5 SQLAlchemy models
│   ├── schemas/                # Pydantic request/response models
│   ├── repositories/           # data-access layer
│   ├── services/               # financial engine, settlement, auth, loan, dashboard
│   ├── ai/                     # gemini_client, prompts, fallback_engine, negotiation_service
│   ├── auth/                   # JWT dependencies
│   └── routers/                # 6 routers = 16 endpoints
├── frontend/                   # React + Vite app
│   └── src/
│       ├── pages/ components/  # UI (unchanged)
│       └── services/           # api.js (Axios+JWT) + finrelief.js (API + mappers)
├── tests/                      # pytest suite (engines + API)
├── requirements.txt            # backend dependencies
├── pytest.ini
├── .env / .env.example
└── README.md
```

---

## Setup & run

### Prerequisites
- Python 3.11+ (tested on 3.14; SRS target 3.12)
- Node.js 18+

### 1. Backend

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env          # then edit as needed

uvicorn app.main:app --reload --port 8000
```

- API: http://localhost:8000
- Interactive docs (Swagger): http://localhost:8000/docs

### 2. Frontend

```bash
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

The frontend talks to the backend at `http://localhost:8000` (see
`frontend/src/services/api.js`); CORS is preconfigured for the Vite dev origins.

---

## Configuration (`.env`)

| Variable | Purpose | Default |
|----------|---------|---------|
| `SECRET_KEY` | JWT signing key | dev placeholder (change in prod) |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime (SRS: 120-min secure session) | `120` |
| `DATABASE_URL` | SQLAlchemy URL | `sqlite:///./finrelief.db` |
| `GOOGLE_API_KEY` | Gemini key (optional) | empty → rule-based fallback |
| `GEMINI_MODEL` | Gemini model | `gemini-2.5-flash` |
| `BACKEND_CORS_ORIGINS` | Allowed origins | `http://localhost:5173,http://localhost:5174` |

> **AI is optional.** With no `GOOGLE_API_KEY`, the platform automatically uses
> the deterministic rule-based engine — all AI features still return
> professional strategy and letter content (`source: "fallback"`). Add a key to
> switch to Gemini (`source: "gemini"`) with no code changes.

---

## API endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/` | – | Service banner |
| GET | `/test-db` | – | Database connectivity check |
| POST | `/register` | – | Register a borrower |
| POST | `/login` | – | Obtain a JWT token |
| GET | `/debug-user` | ✔ | Current authenticated user |
| PUT | `/update-profile` | ✔ | Create/update financial profile |
| POST | `/add-loan` | ✔ | Add a loan |
| GET | `/loans` | ✔ | List loans |
| DELETE | `/delete-loan/{loan_id}` | ✔ | Delete a loan |
| GET | `/financial-health` | ✔ | Financial-health metrics |
| GET | `/debt-timeline` | ✔ | Debt-repayment simulation |
| GET | `/settlement-predictor` | ✔ | Per-loan settlement predictions |
| GET | `/dashboard-data` | ✔ | Aggregated dashboard payload |
| GET | `/ai-negotiation-strategy` | ✔ | AI/fallback negotiation strategy |
| GET | `/generate-negotiation-email/{loan_id}` | ✔ | AI/fallback settlement letter |
| GET | `/ai-history` | ✔ | Past AI interactions |

---

## Testing

```bash
pytest
```

The suite covers the financial and settlement engines (unit) and every endpoint
(integration, against an isolated in-memory database).

---

## Deployment notes

- **Database:** SQLite by default. For production, set `DATABASE_URL` to a
  PostgreSQL URL and uncomment `psycopg2-binary` in `requirements.txt`; the ORM
  layer is database-agnostic.
- **Secrets:** set a strong `SECRET_KEY` and never commit `.env` (git-ignored).
- **Frontend build:** `cd frontend && npm run build` produces `frontend/dist/`
  (static assets) to serve behind any web server / CDN.
- **CORS:** update `BACKEND_CORS_ORIGINS` with your deployed frontend origin.
- **Server:** run behind a production ASGI server, e.g.
  `uvicorn app.main:app --host 0.0.0.0 --port 8000` (optionally with Gunicorn
  workers).

---

## Version control & GitHub

This project is a Git repository (`main` branch) with a clean initial commit.
Secrets (`.env`), virtual environments, `node_modules/`, databases (`*.db`),
build output (`frontend/dist/`) and archives (`*.zip`) are excluded via
[.gitignore](.gitignore); line endings are normalized via
[.gitattributes](.gitattributes).

To publish to GitHub, create an empty repository, then:

```bash
git remote add origin https://github.com/<your-user>/<your-repo>.git
git push -u origin main
```

Or with the GitHub CLI:

```bash
gh repo create <your-repo> --public --source=. --remote=origin --push
```

Everyday workflow:

```bash
git checkout -b feature/<name>   # branch per feature
git add -A && git commit -m "..."
git push -u origin feature/<name>
# open a Pull Request for review, then merge into main
```
