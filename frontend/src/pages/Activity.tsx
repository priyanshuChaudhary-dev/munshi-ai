
import { useEffect, useState } from "react";
import {
  Activity as ActivityIcon,
  CheckCircle,
  Clock,
  XCircle,
  CreditCard,
} from "lucide-react";

import { getPayments, type Payment } from "../services/api";

function Activity() {
  const [payments, setPayments] = useState<Payment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getPayments()
      .then(setPayments)
      .catch((err) => {
        setError(err.message || "Unable to load activity");
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  const activities = [...payments].sort(
    (a, b) =>
      new Date(b.created_at).getTime() -
      new Date(a.created_at).getTime()
  );

  function getStatusDetails(status: string) {
    switch (status) {
      case "succeeded":
        return {
          label: "Payment completed",
          icon: CheckCircle,
          color: "text-emerald-600 bg-emerald-100",
        };

      case "pending_approval":
        return {
          label: "Waiting for approval",
          icon: Clock,
          color: "text-amber-600 bg-amber-100",
        };

      case "cancelled":
        return {
          label: "Payment cancelled",
          icon: XCircle,
          color: "text-red-600 bg-red-100",
        };

      default:
        return {
          label: status.replaceAll("_", " "),
          icon: CreditCard,
          color: "text-slate-600 bg-slate-100",
        };
    }
  }

  if (loading) {
    return <div className="p-8">Loading activity...</div>;
  }

  if (error) {
    return <div className="p-8 text-red-600">Error: {error}</div>;
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-800">
          Activity
        </h1>
        <p className="mt-2 text-slate-500">
          Track your recent payment activity in Munshi.
        </p>
      </div>

      <div className="mb-6 grid grid-cols-1 gap-5 sm:grid-cols-3">
        <div className="rounded-2xl border bg-white p-5">
          <p className="text-sm text-slate-500">Total Activities</p>
          <h2 className="mt-2 text-3xl font-bold text-slate-800">
            {payments.length}
          </h2>
        </div>

        <div className="rounded-2xl border bg-white p-5">
          <p className="text-sm text-slate-500">Completed</p>
          <h2 className="mt-2 text-3xl font-bold text-emerald-600">
            {payments.filter((p) => p.status === "succeeded").length}
          </h2>
        </div>

        <div className="rounded-2xl border bg-white p-5">
          <p className="text-sm text-slate-500">Pending</p>
          <h2 className="mt-2 text-3xl font-bold text-amber-600">
            {payments.filter((p) => p.status === "pending_approval").length}
          </h2>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white">
        <div className="border-b border-slate-200 p-6">
          <div className="flex items-center gap-3">
            <ActivityIcon className="text-blue-600" size={22} />
            <h2 className="text-lg font-semibold text-slate-800">
              Recent Activity
            </h2>
          </div>
        </div>

        {activities.length === 0 ? (
          <div className="p-8 text-center text-slate-500">
            No activity found.
          </div>
        ) : (
          <div className="divide-y divide-slate-100">
            {activities.map((payment) => {
              const details = getStatusDetails(payment.status);
              const StatusIcon = details.icon;

              return (
                <div
                  key={payment.id}
                  className="flex items-start gap-4 p-6 hover:bg-slate-50"
                >
                  <div className={`rounded-xl p-3 ${details.color}`}>
                    <StatusIcon size={20} />
                  </div>

                  <div className="min-w-0 flex-1">
                    <h3 className="font-semibold text-slate-800">
                      {details.label}
                    </h3>

                    <p className="mt-1 text-sm text-slate-500">
                      {payment.bill_reference} · {payment.provider}
                    </p>

                    <p className="mt-2 text-xs text-slate-400">
                      {new Date(payment.created_at).toLocaleString("en-IN")}
                    </p>
                  </div>

                  <p className="whitespace-nowrap font-semibold text-slate-800">
                    {payment.currency} {payment.amount}
                  </p>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}

export default Activity;
