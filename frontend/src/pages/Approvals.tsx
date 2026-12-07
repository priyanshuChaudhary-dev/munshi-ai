
import { useEffect, useState } from "react";
import {
  getPayments,
  submitApprovalDecision,
  type Payment,
} from "../services/api";

function Approvals() {
  const [payments, setPayments] = useState<Payment[]>([]);
  const [loading, setLoading] = useState(true);
  const [processingId, setProcessingId] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function loadPayments() {
    try {
      const data = await getPayments();
      setPayments(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load payments");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    let active = true;

    getPayments()
      .then((data) => {
        if (active) {
          setPayments(data);
        }
      })
      .catch((err) => {
        if (active) {
          setError(
            err instanceof Error ? err.message : "Failed to load payments"
          );
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  const pendingPayments = payments.filter(
    (payment) =>
      payment.status === "pending_approval" &&
      payment.approval_status === "pending"
  );

  async function handleDecision(
    payment: Payment,
    decision: "approved" | "rejected"
  ) {
    if (decision === "approved" && (!payment.payee || !payment.reason)) {
      setError(
        "This older request has no payee or reason. Create a new request with complete details."
      );
      return;
    }

    const confirmed = window.confirm(
      `${decision === "approved" ? "Approve" : "Reject"} this mock payment request?\n\nPayee: ${payment.payee || "Not recorded"}\nAmount: ${payment.currency} ${payment.amount}\nReason: ${payment.reason || "Not recorded"}\nBill reference: ${payment.bill_reference || "Not provided"}`
    );
    if (!confirmed) {
      return;
    }

    setProcessingId(payment.approval_id);
    setError("");
    setMessage("");

    try {
      const result = await submitApprovalDecision(
        payment.approval_id,
        decision
      );

      setMessage(result.message || `Request ${decision} successfully`);

      await loadPayments();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Action failed");
    } finally {
      setProcessingId(null);
    }
  }

  if (loading) {
    return <div className="p-8">Loading approvals...</div>;
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-800">Approvals</h1>
        <p className="text-slate-500 mt-2">
          Review payment requests before execution.
        </p>
      </div>

      {message && (
        <div className="mb-5 rounded-xl bg-emerald-50 p-4 text-emerald-700">
          {message}
        </div>
      )}

      {error && (
        <div className="mb-5 rounded-xl bg-red-50 p-4 text-red-700">
          {error}
        </div>
      )}

      <div className="mb-6 rounded-2xl border bg-white p-5">
        <p className="text-sm text-slate-500">Pending Requests</p>
        <h2 className="mt-2 text-3xl font-bold text-amber-600">
          {pendingPayments.length}
        </h2>
      </div>

      <div className="space-y-4">
        {pendingPayments.length === 0 ? (
          <div className="rounded-2xl border bg-white p-8 text-center">
            <h3 className="font-semibold text-slate-800">
              No pending approvals
            </h3>
            <p className="mt-2 text-sm text-slate-500">
              You're all caught up!
            </p>
          </div>
        ) : (
          pendingPayments.map((payment) => (
            <div
              key={payment.id}
              className="rounded-2xl border border-slate-200 bg-white p-6"
            >
              <div className="flex items-start justify-between gap-4">
                <div>
                  <h3 className="font-semibold text-slate-800">
                    {payment.payee || "Payee not recorded"}
                  </h3>
                  <p className="mt-1 text-sm text-slate-500">
                    {payment.reason || "Reason not recorded"}
                  </p>
                  <p className="mt-1 text-sm text-slate-500">
                    Bill reference: {payment.bill_reference || "Not provided"}
                  </p>
                </div>

                <span className="rounded-full bg-amber-100 px-3 py-1 text-sm text-amber-700">
                  Pending
                </span>
              </div>

              <p className="mt-5 text-2xl font-bold text-slate-800">
                {payment.currency} {payment.amount}
              </p>

              <p className="mt-2 text-xs text-slate-400">
                Created: {new Date(payment.created_at).toLocaleString("en-IN")}
              </p>

              <p className="mt-2 break-all text-xs text-slate-400">
                Approval ID: {payment.approval_id}
              </p>

              {(!payment.payee || !payment.reason) && (
                <p className="mt-4 text-sm text-amber-700">
                  This older request lacks payee or reason details. It cannot
                  be approved; reject it and create a complete request.
                </p>
              )}

              <div className="mt-6 flex gap-3">
                <button
                  onClick={() => handleDecision(payment, "approved")}
                  disabled={
                    processingId !== null ||
                    !payment.payee ||
                    !payment.reason
                  }
                  className="rounded-xl bg-emerald-600 px-5 py-2.5 font-medium text-white hover:bg-emerald-700 disabled:opacity-50"
                >
                  {processingId === payment.approval_id
                    ? "Processing..."
                    : "Approve"}
                </button>

                <button
                  disabled={processingId !== null}
                  onClick={() => handleDecision(payment, "rejected")}
                  className="rounded-xl bg-red-600 px-5 py-2.5 font-medium text-white hover:bg-red-700 disabled:opacity-50"
                >
                  Reject
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default Approvals;
