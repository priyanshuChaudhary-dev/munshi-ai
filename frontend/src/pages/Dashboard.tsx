
import { useEffect, useState } from "react";
import {
  CreditCard,
  Clock,
  CheckCircle,
  IndianRupee,
} from "lucide-react";

import StatCard from "../components/StatCard";
import { getPayments, type Payment } from "../services/api";

function Dashboard() {
  const [payments, setPayments] = useState<Payment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getPayments()
      .then((data) => {
        setPayments(data);
      })
      .catch((err) => {
        setError(err.message || "Unable to load payments");
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  const pendingCount = payments.filter(
    (p) => p.status === "pending_approval"
  ).length;

  const completedCount = payments.filter(
    (p) => p.status === "succeeded"
  ).length;

  const successfulValue = payments
    .filter((p) => p.status === "succeeded" && p.currency === "INR")
    .reduce((total, p) => total + Number(p.amount), 0);

  const recentPayments = [...payments]
    .sort(
      (a, b) =>
        new Date(b.created_at).getTime() -
        new Date(a.created_at).getTime()
    )
    .slice(0, 5);

  const formatDate = (date: string) =>
    new Date(date).toLocaleString("en-IN", {
      dateStyle: "medium",
      timeStyle: "short",
    });

  if (loading) {
    return <div className="p-8 text-slate-500">Loading dashboard...</div>;
  }

  if (error) {
    return <div className="p-8 text-red-600">Error: {error}</div>;
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-800">
          Welcome to Munshi
        </h1>
        <p className="text-slate-500 mt-1">
          Here's what's happening with your personal administration.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
        <StatCard
          title="Total Payments"
          value={String(payments.length)}
          description="All recorded payments"
          icon={CreditCard}
          iconColor="bg-blue-100 text-blue-600"
        />

        <StatCard
          title="Pending Approvals"
          value={String(pendingCount)}
          description="Awaiting your decision"
          icon={Clock}
          iconColor="bg-amber-100 text-amber-600"
        />

        <StatCard
          title="Completed Payments"
          value={String(completedCount)}
          description="Successfully processed"
          icon={CheckCircle}
          iconColor="bg-emerald-100 text-emerald-600"
        />

        <StatCard
          title="Successful Payment Value"
          value={new Intl.NumberFormat("en-IN", {
            style: "currency",
            currency: "INR",
            maximumFractionDigits: 0,
          }).format(successfulValue)}
          description="Successful INR payments"
          icon={IndianRupee}
          iconColor="bg-purple-100 text-purple-600"
        />
      </div>

      <div className="mt-10 bg-white rounded-2xl border border-slate-200 shadow-sm">
        <div className="p-6 border-b border-slate-200">
          <h2 className="text-lg font-semibold text-slate-800">
            Recent Payments
          </h2>
          <p className="text-sm text-slate-500 mt-1">
            Your latest payment activity
          </p>
        </div>

        {recentPayments.length === 0 ? (
          <p className="p-6 text-slate-500">No payments found.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead className="bg-slate-50 text-slate-500 text-sm">
                <tr>
                  <th className="px-6 py-4">Bill Reference</th>
                  <th className="px-6 py-4">Amount</th>
                  <th className="px-6 py-4">Provider</th>
                  <th className="px-6 py-4">Status</th>
                  <th className="px-6 py-4">Date</th>
                </tr>
              </thead>

              <tbody>
                {recentPayments.map((payment) => (
                  <tr key={payment.id} className="border-t border-slate-100">
                    <td className="px-6 py-4 font-medium text-slate-700">
                      {payment.bill_reference}
                    </td>
                    <td className="px-6 py-4 text-slate-700">
                      {payment.currency} {payment.amount}
                    </td>
                    <td className="px-6 py-4 text-slate-600">
                      {payment.provider}
                    </td>
                    <td className="px-6 py-4">
                      <span className="text-sm font-medium">
                        {payment.status.replaceAll("_", " ")}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-sm text-slate-500">
                      {formatDate(payment.created_at)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

export default Dashboard;
