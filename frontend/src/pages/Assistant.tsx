import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { Bot, CircleAlert, LoaderCircle, ShieldCheck } from "lucide-react";

import {
  createPaymentRequest,
  planAssistantTask,
  type AssistantPlan,
} from "../services/api";

function Assistant() {
  const [task, setTask] = useState("");
  const [plan, setPlan] = useState<AssistantPlan | null>(null);
  const [loading, setLoading] = useState(false);
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function handlePlan(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setPlan(null);
    setError("");
    setMessage("");

    try {
      setPlan(await planAssistantTask(task));
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not prepare the task draft"
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleCreateRequest() {
    if (
      plan?.status !== "ready" ||
      !plan.payment ||
      typeof plan.payment.amount !== "string" ||
      plan.payment.currency !== "INR"
    ) {
      return;
    }

    setCreating(true);
    setError("");
    setMessage("");

    try {
      await createPaymentRequest({
        provider: "mock",
        payee: plan.payment.payee,
        reason: plan.payment.reason,
        amount: plan.payment.amount,
        currency: "INR",
        bill_reference: plan.payment.bill_reference,
      });
      setPlan(null);
      setTask("");
      setMessage(
        "Approval request created. Review and approve it before separately executing the mock payment."
      );
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Could not create the payment approval request"
      );
    } finally {
      setCreating(false);
    }
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-800">Assistant</h1>
        <p className="mt-2 text-slate-500">
          Turn a payment request into a reviewable draft with Qwen 3.5.
        </p>
      </div>

      <div className="mb-6 flex items-start gap-3 rounded-xl border border-blue-200 bg-blue-50 p-4 text-sm text-blue-900">
        <ShieldCheck className="mt-0.5 shrink-0" size={20} />
        <p>
          Drafts only. Your text is sent to your configured Ollama server; it
          isn&apos;t stored by Munshi. The assistant cannot approve or execute
          payments. You review the draft before creating an approval request.
        </p>
      </div>

      <form
        onSubmit={handlePlan}
        className="rounded-2xl border border-slate-200 bg-white p-6"
      >
        <label
          htmlFor="assistant-task"
          className="block text-sm font-medium text-slate-700"
        >
          What payment request should I prepare?
        </label>
        <textarea
          id="assistant-task"
          value={task}
          onChange={(event) => setTask(event.target.value)}
          required
          minLength={1}
          maxLength={2000}
          rows={4}
          placeholder="For example: Prepare an INR 850.50 payment to City Power for the electricity bill. Reference ELEC-104."
          className="mt-2 w-full resize-y rounded-xl border border-slate-300 px-4 py-3 text-slate-800 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
        />
        <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
          <p className="text-xs text-slate-500">
            Only INR mock payment requests are supported. Include the exact
            payee, amount, currency, and reason.
          </p>
          <button
            type="submit"
            disabled={loading || creating}
            className="flex items-center gap-2 rounded-xl bg-blue-600 px-5 py-2.5 font-medium text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? (
              <>
                <LoaderCircle className="animate-spin" size={18} />
                Preparing draft...
              </>
            ) : (
              <>
                <Bot size={18} />
                Prepare draft
              </>
            )}
          </button>
        </div>
      </form>

      {error && (
        <div
          role="alert"
          className="mt-5 flex items-start gap-2 rounded-xl bg-red-50 p-4 text-red-700"
        >
          <CircleAlert className="mt-0.5 shrink-0" size={18} />
          <p>{error}</p>
        </div>
      )}

      {message && (
        <div
          role="status"
          className="mt-5 rounded-xl bg-emerald-50 p-4 text-emerald-700"
        >
          <p>{message}</p>
          <Link
            to="/approvals"
            className="mt-2 inline-block font-medium underline"
          >
            Go to approvals
          </Link>
        </div>
      )}

      {plan && (
        <section
          aria-live="polite"
          className="mt-6 rounded-2xl border border-slate-200 bg-white p-6"
        >
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            {plan.status === "ready" ? "Review this draft" : "Assistant response"}
          </p>
          <h2 className="mt-2 text-lg font-semibold text-slate-800">
            {plan.summary}
          </h2>

          {plan.status === "ready" && plan.payment ? (
            <>
              <dl className="mt-5 grid gap-4 sm:grid-cols-2">
                <div>
                  <dt className="text-sm text-slate-500">Payee</dt>
                  <dd className="mt-1 font-semibold text-slate-800">
                    {plan.payment.payee}
                  </dd>
                </div>
                <div>
                  <dt className="text-sm text-slate-500">Amount</dt>
                  <dd className="mt-1 font-semibold text-slate-800">
                    {plan.payment.currency} {plan.payment.amount}
                  </dd>
                </div>
                <div>
                  <dt className="text-sm text-slate-500">Reason</dt>
                  <dd className="mt-1 font-semibold text-slate-800">
                    {plan.payment.reason}
                  </dd>
                </div>
                <div>
                  <dt className="text-sm text-slate-500">Bill reference</dt>
                  <dd className="mt-1 font-semibold text-slate-800">
                    {plan.payment.bill_reference || "Not provided"}
                  </dd>
                </div>
                <div>
                  <dt className="text-sm text-slate-500">Payment mode</dt>
                  <dd className="mt-1 font-semibold text-slate-800">
                    Mock simulation only
                  </dd>
                </div>
              </dl>
              <button
                onClick={() => void handleCreateRequest()}
                disabled={creating || loading}
                className="mt-6 rounded-xl bg-slate-900 px-5 py-2.5 font-medium text-white hover:bg-slate-700 disabled:opacity-50"
              >
                {creating
                  ? "Creating request..."
                  : "Create approval request"}
              </button>
            </>
          ) : (
            <p className="mt-3 text-sm text-slate-600">
              {plan.clarification ||
                "This request is not supported by the current assistant."}
            </p>
          )}
        </section>
      )}
    </div>
  );
}

export default Assistant;
