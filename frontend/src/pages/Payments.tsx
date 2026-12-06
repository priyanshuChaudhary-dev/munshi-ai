
import { useEffect, useState } from "react";
import { getPayments, type Payment } from "../services/api";

function Payments() {
  const [payments, setPayments] = useState<Payment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getPayments()
      .then(setPayments)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="p-8">Loading payments...</div>;
  }

  if (error) {
    return <div className="p-8 text-red-600">Error: {error}</div>;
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

      <div className="bg-white rounded-2xl border border-slate-200 overflow-x-auto">
        <table className="w-full text-left">
          <thead className="bg-slate-50 text-slate-500 text-sm">
            <tr>
              <th className="p-4">Bill Reference</th>
              <th className="p-4">Provider</th>
              <th className="p-4">Amount</th>
              <th className="p-4">Status</th>
              <th className="p-4">Created At</th>
            </tr>
          </thead>

          <tbody>
            {payments.map((payment) => (
              <tr key={payment.id} className="border-t border-slate-100">
                <td className="p-4 font-medium">
                  {payment.bill_reference}
                </td>
                <td className="p-4">{payment.provider}</td>
                <td className="p-4">
                  {payment.currency} {payment.amount}
                </td>
                <td className="p-4">
                  <span className="capitalize">
                    {payment.status.replaceAll("_", " ")}
                  </span>
                </td>
                <td className="p-4 text-sm text-slate-500">
                  {new Date(payment.created_at).toLocaleString("en-IN")}
                </td>
              </tr>
            ))}

            {payments.length === 0 && (
              <tr>
                <td colSpan={5} className="p-8 text-center text-slate-500">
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
