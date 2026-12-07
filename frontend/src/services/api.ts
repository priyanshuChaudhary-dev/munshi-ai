
export interface Payment {
  id: string;
  approval_id: string;
  provider: string;
  payee: string | null;
  reason: string | null;
  bill_reference: string | null;
  amount: string;
  currency: string;
  status: string;
  approval_status: string;
  provider_reference: string | null;
  created_at: string;
}

export interface PaymentRequest {
  id: string;
  approval_id: string;
  provider: string;
  payee: string;
  reason: string;
  amount: string;
  currency: string;
  status: string;
}

export interface PaymentExecution {
  payment_id: string;
  status: string;
  provider_reference: string | null;
  message: string;
}

export interface AuthUser {
  id: string;
  name: string;
  email: string;
}

export interface ActivityEvent {
  id: string;
  event_type: string;
  payment_id: string | null;
  bill_reference: string | null;
  provider: string | null;
  amount: string | null;
  currency: string | null;
  created_at: string;
}

export interface ActivityPage {
  items: ActivityEvent[];
  total: number;
  limit: number;
  offset: number;
}

export interface AssistantPaymentDraft {
  payee: string;
  amount: string;
  currency: "INR";
  reason: string;
  bill_reference: string | null;
}

export interface AssistantPlan {
  status: "ready" | "needs_clarification" | "unsupported";
  summary: string;
  clarification: string | null;
  payment: AssistantPaymentDraft | null;
}

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export function startGoogleSignIn() {
  window.location.assign(`${API_BASE_URL}/api/auth/login`);
}

export async function getCurrentUser(): Promise<AuthUser | null> {
  const response = await fetch(`${API_BASE_URL}/api/auth/me`, {
    credentials: "include",
  });

  if (response.status === 401) {
    return null;
  }

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || "Could not verify your session");
  }

  return data;
}

export async function logout() {
  const response = await fetch(`${API_BASE_URL}/api/auth/logout`, {
    method: "POST",
    credentials: "include",
  });

  if (!response.ok) {
    throw new Error("Could not sign out");
  }
}

export async function getActivity(
  limit: number,
  offset: number
): Promise<ActivityPage> {
  const params = new URLSearchParams({
    limit: String(limit),
    offset: String(offset),
  });
  const response = await fetch(
    `${API_BASE_URL}/api/activity/?${params.toString()}`,
    { credentials: "include" }
  );
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to fetch activity");
  }

  return data;
}

export async function planAssistantTask(task: string): Promise<AssistantPlan> {
  const response = await fetch(`${API_BASE_URL}/api/assistant/plan`, {
    method: "POST",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ task }),
  });
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to prepare a task draft");
  }

  return data;
}

export async function getPayments(): Promise<Payment[]> {
  const response = await fetch(`${API_BASE_URL}/api/payments/`, {
    credentials: "include",
  });

  if (!response.ok) {
    throw new Error(`Failed to fetch payments: ${response.status}`);
  }

  return response.json();
}

export async function createPaymentRequest(payment: {
  provider: "mock";
  payee: string;
  reason: string;
  bill_reference: string | null;
  amount: string;
  currency: "INR";
}): Promise<PaymentRequest> {
  const response = await fetch(`${API_BASE_URL}/api/payments/`, {
    method: "POST",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payment),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to create payment request");
  }

  return data;
}

export async function executePayment(
  paymentId: string
): Promise<PaymentExecution> {
  const response = await fetch(
    `${API_BASE_URL}/api/payments/${paymentId}/execute`,
    { method: "POST", credentials: "include" }
  );
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to execute payment");
  }

  return data;
}

export async function submitApprovalDecision(
  approvalId: string,
  decision: "approved" | "rejected"
) {
  const response = await fetch(
    `${API_BASE_URL}/api/approvals/${approvalId}/decision`,
    {
      method: "POST",
      credentials: "include",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ decision }),
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to submit approval decision");
  }

  return data;
}

