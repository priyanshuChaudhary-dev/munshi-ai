
export interface Payment {
  id: string;
  approval_id: string;
  provider: string;
  bill_reference: string;
  amount: string;
  currency: string;
  status: string;
  provider_reference: string | null;
  created_at: string;
}

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export async function getPayments(): Promise<Payment[]> {
  const response = await fetch(`${API_BASE_URL}/api/payments/`);

  if (!response.ok) {
    throw new Error(`Failed to fetch payments: ${response.status}`);
  }

  return response.json();
}


export async function submitApprovalDecision(
  approvalId: string,
  decision: "approved" | "rejected"
) {
  const response = await fetch(
    `${API_BASE_URL}/api/approvals/${approvalId}/decision`,
    {
      method: "POST",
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

