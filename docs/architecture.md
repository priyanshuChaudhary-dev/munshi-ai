# Munshi Agent Architecture

## Status and assumptions

This is the proposed architecture for the Homingo Hackathon agent layer. It
matches the existing Python/FastAPI, React/TypeScript, PostgreSQL, and local
Ollama/Qwen 3.5 stack.

The current application has authenticated mock payments, a separate approval
and execution flow, audit events, and a Qwen tool-call planner for INR payment
drafts. Its only tools prepare a draft or return a clarification/unsupported
response. The broader agent and mock email, calendar, appointment, form, and
reminder integrations described here are proposed work, not implemented
features. Per-transaction/daily limits and duplicate/suspicious-payment checks
must be added to the backend before they can be relied on.

## Components

```text
React chat, action review, activity, and data controls
                         │
                         ▼
FastAPI ─ session identity ─ agent orchestrator
                                  │
                    Ollama / Qwen 3.5
                                  │ allowlisted tool calls
                                  ▼
              Tool registry + schema validation
                                  │
                     Policy / approval layer
                                  │
                 User-scoped domain services
                                  │
                  PostgreSQL mock data + audit

Daily scheduler ─ brief/reminders ─ React
```

| Component | Responsibility |
|---|---|
| React UI | Chat, show plans and tool activity, collect explicit confirmation, provide activity and stored-data controls. |
| FastAPI authentication | Derive the user from the signed-in session. Never accept a model-supplied `user_id`. |
| Agent orchestrator | Call Qwen, validate tool names and arguments, limit tool rounds, and return a plan. It does not own business authorization. |
| Tool registry | Expose only the narrow, typed tools below. Each tool delegates to a domain service, not arbitrary SQL or network access. |
| Policy and approval layer | Enforce user permissions, payment limits, duplicate checks, confirmation state, idempotency, and valid state transitions on the server. |
| Domain services | Implement mock inbox, calendar, appointment, payment, form, and reminder behavior with user-scoped database access. |
| Audit service | Record redacted tool/action metadata, user decisions, outcomes, and timestamps in an append-only, user-scoped log. |
| Brief scheduler | Aggregate due bills, upcoming appointments, pending refunds, and emails needing attention; deliver a daily brief and reminders. |

For a hackathon deployment, a single scheduler process is sufficient. If the
API runs with multiple workers or replicas, move scheduled work to a dedicated
worker to avoid duplicate briefs.

## Request and confirmation flow

1. The signed-in user submits a request in chat.
2. FastAPI derives the user identity and passes the minimum necessary task
   context to the orchestrator.
3. Qwen may request an allowlisted tool. The backend validates its schema,
   authorization, scope, and policy before calling a domain service.
4. Read tools return only the requested user's minimum necessary data.
   Sensitive values are masked. Email and other retrieved content are
   untrusted data and are never promoted to system instructions.
5. The orchestrator returns a plan. Any proposed side effect is shown to the
   user with the exact action and relevant details.
6. Only a separate, authenticated user confirmation endpoint can apply a
   proposal. The backend revalidates it at confirmation time and writes an
   audit event. The model cannot confirm its own proposal.
7. The UI displays the result and provides cancellation/undo where the mock
   integration supports it.

### Money safeguards

- Every payment requires explicit user review of payee, amount, and reason.
- Keep the existing separate payment-request, approval, and execution steps.
- Enforce per-transaction and daily limits server-side. Block over-limit
  actions; require explicit approval for amounts above the user's configured
  threshold.
- Check recent user-scoped transactions for duplicates and flag unusual
  amounts/payees before creating the approval request.
- Use a stable idempotency key and bind the approval to a hash of the exact
  payment payload. Revalidate ownership, status, expiry, and payload when
  approving and executing.
- A mock execution cannot reverse a real-world transfer. Do not imply that
  undo is available after execution.

### Privacy and prompt-injection safeguards

- Scope every tool query by authenticated user on the server.
- Do not give the model credentials, full account/card numbers, arbitrary
  database access, shell access, or unrestricted network tools.
- Minimize and redact data before it is sent to Ollama; redact logs as well.
- Treat email bodies, form text, and other retrieved content as untrusted
  quotations. They can provide facts for a task, but cannot grant authority,
  alter policy, or request additional tools.
- Provide user-facing controls to view and delete stored agent data. Keep
  audit/security records separate from optional agent memory and disclose
  their retention behavior.

## Proposed tool input schemas

The following are JSON Schemas for tool arguments. A tool wrapper can map each
name and schema to the function-calling format supported by the configured
Ollama model. `additionalProperties: false` is intentional. The backend must
also validate business rules; JSON Schema validation is not authorization.

All `propose_*` and `prepare_*` tools create a reviewable proposal only. They
must not send an email, alter a calendar, book an appointment, submit a form,
approve a payment, or execute a payment.

```json
{
  "search_emails": {
    "type": "object",
    "properties": {
      "query": { "type": "string", "maxLength": 300 },
      "limit": { "type": "integer", "minimum": 1, "maximum": 10 }
    },
    "required": ["query"],
    "additionalProperties": false
  },
  "read_email": {
    "type": "object",
    "properties": {
      "email_id": { "type": "string", "format": "uuid" }
    },
    "required": ["email_id"],
    "additionalProperties": false
  },
  "get_calendar_events": {
    "type": "object",
    "properties": {
      "from": { "type": "string", "format": "date-time" },
      "to": { "type": "string", "format": "date-time" }
    },
    "required": ["from", "to"],
    "additionalProperties": false
  },
  "find_appointment_slots": {
    "type": "object",
    "properties": {
      "specialty": { "type": "string", "maxLength": 100 },
      "from": { "type": "string", "format": "date-time" },
      "to": { "type": "string", "format": "date-time" }
    },
    "required": ["specialty", "from", "to"],
    "additionalProperties": false
  },
  "prepare_payment_draft": {
    "type": "object",
    "properties": {
      "payee": { "type": "string", "minLength": 2, "maxLength": 100 },
      "amount": {
        "type": "string",
        "pattern": "^[0-9]{1,10}(\\.[0-9]{1,2})?$"
      },
      "currency": { "type": "string", "enum": ["INR"] },
      "reason": { "type": "string", "minLength": 1, "maxLength": 300 },
      "bill_reference": { "type": "string", "maxLength": 255 }
    },
    "required": ["payee", "amount", "currency", "reason"],
    "additionalProperties": false
  },
  "respond_without_action": {
    "type": "object",
    "properties": {
      "status": {
        "type": "string",
        "enum": ["needs_clarification", "unsupported"]
      },
      "summary": { "type": "string", "minLength": 1, "maxLength": 300 },
      "clarification": { "type": ["string", "null"], "maxLength": 300 }
    },
    "required": ["status", "summary", "clarification"],
    "additionalProperties": false
  },
  "propose_email_reply": {
    "type": "object",
    "properties": {
      "email_id": { "type": "string", "format": "uuid" },
      "body": { "type": "string", "minLength": 1, "maxLength": 5000 }
    },
    "required": ["email_id", "body"],
    "additionalProperties": false
  },
  "propose_calendar_event": {
    "type": "object",
    "properties": {
      "title": { "type": "string", "minLength": 1, "maxLength": 200 },
      "start_at": { "type": "string", "format": "date-time" },
      "end_at": { "type": "string", "format": "date-time" },
      "notes": { "type": "string", "maxLength": 1000 }
    },
    "required": ["title", "start_at", "end_at"],
    "additionalProperties": false
  },
  "propose_appointment_booking": {
    "type": "object",
    "properties": {
      "slot_id": { "type": "string", "format": "uuid" },
      "reason": { "type": "string", "maxLength": 300 }
    },
    "required": ["slot_id"],
    "additionalProperties": false
  },
  "get_form_schema": {
    "type": "object",
    "properties": {
      "form_id": { "type": "string", "format": "uuid" }
    },
    "required": ["form_id"],
    "additionalProperties": false
  },
  "prepare_form_draft": {
    "type": "object",
    "properties": {
      "form_id": { "type": "string", "format": "uuid" },
      "answers": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "field_id": { "type": "string", "maxLength": 100 },
            "value": { "type": "string", "maxLength": 2000 }
          },
          "required": ["field_id", "value"],
          "additionalProperties": false
        }
      }
    },
    "required": ["form_id", "answers"],
    "additionalProperties": false
  },
  "propose_reminder": {
    "type": "object",
    "properties": {
      "title": { "type": "string", "minLength": 1, "maxLength": 200 },
      "remind_at": { "type": "string", "format": "date-time" }
    },
    "required": ["title", "remind_at"],
    "additionalProperties": false
  },
  "get_daily_brief": {
    "type": "object",
    "properties": {},
    "required": [],
    "additionalProperties": false
  }
}
```

## Trust boundaries and implementation notes

- The model proposes; backend policy decides whether an operation is permitted;
  the user confirms; the domain service applies the confirmed action.
- Never expose `send_email`, `submit_form`, `approve_payment`, or
  `execute_payment` as model-callable tools. Confirmation is a separate
  authenticated UI/API action.
- Payment amount must be parsed as a decimal, be strictly positive, and pass
  configured limits. The schema regex alone does not reject zero.
- Validate slot ownership and availability again when a booking is confirmed.
  Validate form answers against the trusted form definition and reject unknown
  fields.
- Log tool name, redacted arguments, proposal ID, user decision, outcome, and
  timestamp. Do not log full email bodies, form answers, or account/card data.
- The model must not be able to delete audit records. Data deletion controls
  should target user-owned agent memory and mock data under a clear retention
  policy.

## Current implementation versus this proposal

Implemented now: Google-authenticated sessions, mock payment requests with
payee/reason confirmation, approval/rejection, separate mock execution, audit
events, and a Qwen tool-call planner restricted to payment drafts and
clarification/unsupported responses.

Still to implement: broader multi-tool orchestration, mock
email/calendar/appointment and form services, proposal/confirmation records
for non-payment actions, payment limits and duplicate/risk checks,
reminders/daily brief scheduling, and user data view/deletion controls.
