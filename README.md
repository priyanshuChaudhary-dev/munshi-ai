# Munshi – Your Personal Admin Agent 🤖

> **Your personal staff. It asks before it acts.**

Munshi is an AI-powered personal administration agent designed to simplify everyday administrative tasks. It helps users manage payments, approvals, and activity through a centralized dashboard while ensuring that sensitive actions require explicit user approval.

Built for **Homingo Hackathon – Edition 01 (Agents Track)**.

---

## 🚀 Project Overview

Managing everyday administrative tasks can be time-consuming. Munshi aims to make these tasks easier by providing an intelligent assistant that can organize information, prepare actions, and execute approved operations.

The most important principle of Munshi is:

**No sensitive action is executed without user approval.**

Munshi follows an approval-first architecture, where sensitive operations are validated by the backend before execution.

## ✨ Current Features

- **Dashboard:** View payment statistics and recent transactions.
- **Payment Requests:** Create mock payment requests and view payment history.
- **Approval Management:** Review pending payment requests.
- **Approve / Reject:** Submit approval decisions through the backend API.
- **Explicit Execution:** Separately confirm execution of an approved mock payment.
- **Google Sign-In:** Authenticate each user before payment data is available.
- **Audit Timeline:** Review paginated payment request, approval, and execution events.
- **Qwen Tool Calling:** Prepare mock INR payment drafts with a restricted local tool set.
- **Backend Integration:** React frontend connected to FastAPI APIs.
- **Database Integration:** PostgreSQL database integration.
- **Mock Payment Provider:** Safely test payment workflows without real transactions.

## 🛠️ Tech Stack

### Frontend
- React
- TypeScript
- Vite
- Tailwind CSS
- React Router DOM
- Lucide React

### Backend
- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- Pydantic
- Ollama (Qwen 3.5)

### Development Tools
- VS Code
- Git & GitHub
- Swagger UI

## 🏗️ Project Architecture

```text
React UI
   │
FastAPI auth + agent orchestrator ── Ollama / Qwen 3.5
   │                   │
   │          allowlisted tools + policy checks
   │                   │
   └────────── domain services ── PostgreSQL + audit log
                         ▲
                daily brief scheduler
```

The payment-only Qwen tool-call flow is implemented. The broader agent tools
and mock email, calendar, appointment, form, and reminder integrations are
proposed work, not current features.
See the [detailed agent architecture and tool schemas](docs/architecture.md).
The [full multi-tool agent system prompt](docs/agent-system-prompt.md) is
documented but not active; the payment planner uses a narrower prompt.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Munshi
```

### 2. Backend Setup

Open a terminal:

```bash
cd backend
```

Create and activate a virtual environment:

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure these variables in the project-root `.env` file:

```env
DATABASE_URL=your_postgresql_database_url
APP_ENV=development
GOOGLE_CLIENT_ID=your_google_oauth_client_id
GOOGLE_CLIENT_SECRET=your_google_oauth_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/api/auth/callback
FRONTEND_URL=http://localhost:5173
SESSION_SECRET=replace_with_a_random_secret_at_least_32_characters
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen3.5:4b
OLLAMA_TIMEOUT_SECONDS=90
```

Install Ollama and make sure the selected model is available:

```powershell
ollama pull qwen3.5:4b
ollama list
```

The backend sends task text to the configured Ollama server. The default is
local; use a trusted local endpoint when handling private information.

Register `http://localhost:8000/api/auth/callback` as an authorized redirect URI
in Google Cloud Console. Generate a session secret with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

In production, set `APP_ENV=production`, use HTTPS for both public URLs, and
provide secrets through your deployment secret manager. The backend refuses to
start in production when required OAuth or session settings are missing.
The frontend and API should be deployed on the same site so the `SameSite=Lax`
session cookie is available to authenticated requests.

Run database migrations:

```bash
alembic upgrade head
```

Start the FastAPI server using your application's entry point:

```bash
uvicorn app.main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

Swagger API Documentation:

```text
http://localhost:8000/docs
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create a `.env` file inside the frontend directory:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Start the development server:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend root |
| GET | `/health/db` | Database health check |
| GET | `/api/auth/login` | Start Google OAuth sign-in |
| GET | `/api/auth/callback` | Complete Google OAuth sign-in |
| GET | `/api/auth/me` | Get the current signed-in user |
| POST | `/api/auth/logout` | Clear the current session |
| GET | `/api/activity/?limit=20&offset=0` | Read the signed-in user's audit events |
| POST | `/api/assistant/plan` | Prepare a draft with Ollama; does not execute actions |
| GET | `/api/payments/` | Get payment history |
| POST | `/api/payments/` | Create payment request |
| POST | `/api/payments/{payment_id}/execute` | Execute payment |
| POST | `/api/approvals/{approval_id}/decision` | Approve or reject payment |

### Approval Request Example

```json
{
  "decision": "approved"
}
```

Possible decisions:

- `approved`
- `rejected`

## 🔐 Security Principle

Munshi uses an approval-first workflow for sensitive actions.

1. The user signs in with Google; the backend verifies the identity and
   associates requests with that account.
2. A payment request and its approval request are created together.
3. The user reviews the payment details and approves or rejects the request.
4. After approval, the user separately confirms payment execution.
5. The backend validates ownership and approval state before the mock provider
   runs.

The assistant can extract a payment draft, but it cannot create, approve, or
execute one by itself. A user must explicitly create the approval request,
review and approve it, then separately confirm execution. Unsupported tasks or
missing payment details require clarification. Assistant prompts are not stored
in Munshi's database.

The current provider is a simulation only; it does not move real money.

The frontend does not independently authorize sensitive actions.

## 🧪 Testing

The project currently uses a mock payment provider for testing.

Example payment request:

```json
{
  "provider": "mock",
  "payee": "City Power",
  "reason": "Electricity bill",
  "bill_reference": "MUNSHI-TEST-001",
  "amount": 1500,
  "currency": "INR"
}
```

Test scenarios:

- Create a payment.
- Approve a payment.
- Reject a payment.
- Attempt to execute an unapproved payment.
- Attempt to execute a rejected payment.
- Attempt to reuse an already-decided approval.
- Ask the assistant to prepare an INR mock payment; verify details before creating it.
- Omit the amount or currency and verify the assistant asks for clarification.
- Ask for a non-payment task and verify no actionable draft is produced.

## 🗺️ Roadmap

- [x] FastAPI backend setup
- [x] PostgreSQL integration
- [x] Payment creation API
- [x] Approval workflow
- [x] Payment execution with mock provider
- [x] React frontend setup
- [x] Dashboard integration
- [x] Payments page integration
- [x] Approvals page integration
- [x] Activity page integration
- [x] Frontend routing
- [x] Google OAuth sign-in implementation (requires provider credentials)
- [x] Dedicated, user-scoped payment audit timeline
- [x] Local Ollama Qwen 3.5 payment-request drafting
- [x] Natural-language payment-request extraction
- [x] Restricted Qwen tool calls for payment drafts and clarification
- [ ] AI agent integration for additional administrative workflows
- [ ] Natural-language task management beyond payment requests
- [ ] Gmail integration
- [ ] Google Calendar integration
- [ ] Additional payment providers
- [ ] Production deployment

The audit log records new payment and approval transitions after the migration.
Existing payments receive a request-created event during migration; historical
approval and execution events cannot be reconstructed.

## 🎯 Vision

Munshi aims to become a reliable personal administration agent that can understand user requests, organize tasks, prepare actions, and execute sensitive operations only after receiving explicit authorization.

**Your personal staff. It asks before it acts.**

---

## 👨‍💻 Author

Built with ❤️ for Homingo Hackathon – Edition 01, Agents Track.

**Project:** Munshi