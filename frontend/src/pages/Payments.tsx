
import { useEffect, useState, type FormEvent } from "react";
import {
  createPaymentRequest,
  executePayment,
  getPayments,
  type Payment,
} from "../services/api";

function Payments() {
  const [payments, setPayments] = useState<Payment[]>([]);
  const [loading, setLoading] = useState(true);
  const [processingId, setProcessingId] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [payee, setPayee] = useState("");
  const [reason, setReason] = useState("");
  const [billReference, setBillReference] = useState("");
  const [amount, setAmount] = useState("");

  async function loadPayments() {
    try {
      setPayments(await getPayments());
      setError("");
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
          setError("");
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

  async function handleCreateRequest(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");

    try {
      await createPaymentRequest({
        provider: "mock",
        payee,
        reason,
        bill_reference: billReference.trim() || null,
        amount,
        currency: "INR",
      });
      setPayee("");
      setReason("");
      setBillReference("");
      setAmount("");
      setMessage("Approval request created. No payment has been made.");
      await loadPayments();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to create payment request"
      );
    }
  }

  async function handleExecute(payment: Payment) {
    const confirmed = window.confirm(
      `Execute this approved mock payment?\n\nPayee: ${payment.payee || "Not recorded"}\nAmount: ${payment.currency} ${payment.amount}\nReason: ${payment.reason || "Not recorded"}\nBill reference: ${payment.bill_reference || "Not provided"}\n\nThis only simulates a payment.`
    );

    if (!confirmed) {
      return;
    }

    setProcessingId(payment.id);
    setError("");
    setMessage("");

    try {
      const result = await executePayment(payment.id);
      setMessage(result.message);
      await loadPayments();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Payment execution failed");
    } finally {
      setProcessingId(null);
    }
  }

  if (loading) {
    return <div className="p-8">Loading payments...</div>;
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-800">
          Payments
        </h1>
        <p className="text-slate-500 mt-2">
          View all your payment transactions.
        </p>
      </div>

      <form
        onSubmit={handleCreateRequest}
        className="mb-6 rounded-2xl border border-slate-200 bg-white p-6"
      >
        <h2 className="text-lg font-semibold text-slate-800">
          Request a mock payment
        </h2>
        <p className="mt-1 text-sm text-slate-500">
          Requests need your approval. Execution is a separate, simulated
          action; no real money moves.
        </p>

        <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2">
          <label className="text-sm font-medium text-slate-700">
            Payee
            <input
              value={payee}
              onChange={(event) => setPayee(event.target.value)}
              minLength={2}
              maxLength={100}
              required
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2"
            />
          </label>

          <label className="text-sm font-medium text-slate-700">
            Reason
            <input
              value={reason}
              onChange={(event) => setReason(event.target.value)}
              maxLength={300}
              required
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2"
            />
          </label>

          <label className="text-sm font-medium text-slate-700">
            Bill reference{" "}
            <span className="font-normal text-slate-400">(optional)</span>
            <input
              value={billReference}
              onChange={(event) => setBillReference(event.target.value)}
              maxLength={255}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2"
            />
          </label>

          <label className="text-sm font-medium text-slate-700">
            Amount (INR)
            <input
              type="number"
              min="0.01"
              max="9999999999.99"
              step="0.01"
              required
              value={amount}
              onChange={(event) => setAmount(event.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2"
            />
          </label>

          <div className="text-sm font-medium text-slate-700">
            Provider
            <div className="mt-1 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-slate-600">
              Mock (simulation only)
            </div>
          </div>
        </div>

        <button
          type="submit"
          className="mt-5 rounded-xl bg-blue-600 px-5 py-2.5 font-medium text-white hover:bg-blue-700"
        >
          Create approval request
        </button>
      </form>

      {message && (
        <div className="mb-5 rounded-xl bg-emerald-50 p-4 text-emerald-700">
          {message}
        </div>
      )}

      {error && (
        <div className="mb-5 rounded-xl bg-red-50 p-4 text-red-700">
          Error: {error}
        </div>
      )}

      <div className="bg-white rounded-2xl border border-slate-200 overflow-x-auto">
        <table className="w-full text-left">
          <thead className="bg-slate-50 text-slate-500 text-sm">
            <tr>
              <th className="p-4">Payee</th>
              <th className="p-4">Reason</th>
              <th className="p-4">Bill Reference</th>
              <th className="p-4">Provider</th>
              <th className="p-4">Amount</th>
              <th className="p-4">Status</th>
              <th className="p-4">Created At</th>
              <th className="p-4">Action</th>
            </tr>
          </thead>

          <tbody>
            {payments.map((payment) => {
              const awaitingExecution =
                payment.status === "pending_approval" &&
                payment.approval_status === "approved";
              const status = awaitingExecution
                ? "approved · awaiting execution"
                : payment.status.replaceAll("_", " ");

              return (
                <tr key={payment.id} className="border-t border-slate-100">
                  <td className="p-4 font-medium">
                    {payment.payee || "Not recorded"}
                  </td>
                  <td className="p-4">{payment.reason || "Not recorded"}</td>
                  <td className="p-4 font-medium">
                    {payment.bill_reference || "—"}
                  </td>
                  <td className="p-4">{payment.provider}</td>
                  <td className="p-4">
                    {payment.currency} {payment.amount}
                  </td>
                  <td className="p-4 capitalize">{status}</td>
                  <td className="p-4 text-sm text-slate-500">
                    {new Date(payment.created_at).toLocaleString("en-IN")}
                  </td>
                  <td className="p-4">
                    {awaitingExecution &&
                      payment.payee &&
                      payment.reason && (
                      <button
                        disabled={processingId !== null}
                        onClick={() => void handleExecute(payment)}
                        className="whitespace-nowrap rounded-lg bg-emerald-600 px-3 py-2 text-sm font-medium text-white hover:bg-emerald-700 disabled:opacity-50"
                      >
                        {processingId === payment.id
                          ? "Processing..."
                          : "Execute mock payment"}
                      </button>
                    )}
                    {awaitingExecution &&
                      (!payment.payee || !payment.reason) && (
                        <span className="text-sm text-amber-700">
                          Missing payment details; cannot execute
                        </span>
                      )}
                  </td>
                </tr>
              );
            })}

            {payments.length === 0 && (
              <tr>
                <td colSpan={8} className="p-8 text-center text-slate-500">
                  No payments found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Payments;
