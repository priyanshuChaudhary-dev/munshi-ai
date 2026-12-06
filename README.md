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
- **Payment Management:** View payment history retrieved from the backend.
- **Approval Management:** Review pending payment requests.
- **Approve / Reject:** Submit approval decisions through the backend API.
- **Activity Dashboard:** Track payment activity and transaction statuses.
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

### Development Tools
- VS Code
- Git & GitHub
- Swagger UI

## 🏗️ Project Architecture

```text
Munshi/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── alembic/
│   ├── requirements.txt
│   └── ...
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Sidebar.tsx
│   │   │   ├── Header.tsx
│   │   │   └── StatCard.tsx
│   │   │
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Payments.tsx
│   │   │   ├── Approvals.tsx
│   │   │   └── Activity.tsx
│   │   │
│   │   ├── services/
│   │   │   └── api.ts
│   │   │
│   │   ├── App.tsx
│   │   └── main.tsx
│   │
│   ├── .env
│   ├── package.json
│   └── vite.config.ts
│
└── README.md
```

*Note: The architecture above represents the current frontend structure and the intended backend organization. Adjust backend paths if your actual folder names differ.*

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

Configure your environment variables in the backend `.env` file:

```env
DATABASE_URL=your_postgresql_database_url
```

Run database migrations using your configured Alembic setup:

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

1. A payment request is created.
2. An approval request is generated.
3. The user reviews the request.
4. The user approves or rejects it.
5. The backend validates the approval state.
6. Payment execution is permitted only when the backend's approval checks pass.

The frontend does not independently authorize sensitive actions.

## 🧪 Testing

The project currently uses a mock payment provider for testing.

Example payment request:

```json
{
  "provider": "mock",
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
- [ ] Dedicated audit/activity log
- [ ] AI agent integration
- [ ] Natural-language task management
- [ ] Gmail integration
- [ ] Google Calendar integration
- [ ] Additional payment providers
- [ ] Production deployment

## 🎯 Vision

Munshi aims to become a reliable personal administration agent that can understand user requests, organize tasks, prepare actions, and execute sensitive operations only after receiving explicit authorization.

**Your personal staff. It asks before it acts.**

---

## 👨‍💻 Author

Built with ❤️ for Homingo Hackathon – Edition 01, Agents Track.

**Project:** Munshi