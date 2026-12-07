import { useEffect, useState } from "react";
import {
  Activity as ActivityIcon,
  CheckCircle,
  Clock,
  CreditCard,
  XCircle,
} from "lucide-react";

import { getActivity, type ActivityEvent, type ActivityPage } from "../services/api";

const PAGE_SIZE = 20;

function getEventDetails(eventType: string) {
  switch (eventType) {
    case "payment.requested":
      return {
        label: "Payment request created",
        icon: Clock,
        color: "text-amber-600 bg-amber-100",
      };
    case "approval.approved":
      return {
        label: "Payment approved",
        icon: CheckCircle,
        color: "text-emerald-600 bg-emerald-100",
      };
    case "approval.rejected":
      return {
        label: "Payment rejected",
        icon: XCircle,
        color: "text-red-600 bg-red-100",
      };
    case "approval.expired":
      return {
        label: "Approval expired",
        icon: Clock,
        color: "text-amber-600 bg-amber-100",
      };
    case "payment.succeeded":
      return {
        label: "Payment completed",
        icon: CheckCircle,
        color: "text-emerald-600 bg-emerald-100",
      };
    case "payment.failed":
      return {
        label: "Payment failed",
        icon: XCircle,
        color: "text-red-600 bg-red-100",
      };
    default:
      return {
        label: eventType.replaceAll(".", " ").replaceAll("_", " "),
        icon: CreditCard,
        color: "text-slate-600 bg-slate-100",
      };
  }
}

function Activity() {
  const [page, setPage] = useState<ActivityPage | null>(null);
  const [pageIndex, setPageIndex] = useState(0);
  const [retry, setRetry] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    getActivity(PAGE_SIZE, pageIndex * PAGE_SIZE)
      .then((data) => {
        if (active) {
          setPage(data);
          setError("");
        }
      })
      .catch((err) => {
        if (active) {
          setError(err instanceof Error ? err.message : "Unable to load activity");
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
  }, [pageIndex, retry]);

  function changePage(nextPage: number) {
    setLoading(true);
    setError("");
    setPageIndex(nextPage);
  }

  function retryLoading() {
    setLoading(true);
    setError("");
    setRetry((current) => current + 1);
  }

  if (loading) {
    return <div className="p-8 text-slate-500">Loading activity...</div>;
  }

  if (error || !page) {
    return (
      <div className="p-8">
        <p className="text-red-600">{error || "Activity is unavailable."}</p>
        <button
          onClick={retryLoading}
          className="mt-4 rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white"
        >
          Retry
        </button>
      </div>
    );
  }

  const firstItem = page.total === 0 ? 0 : page.offset + 1;
  const lastItem = Math.min(page.offset + page.items.length, page.total);

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-800">Activity</h1>
        <p className="mt-2 text-slate-500">
          A record of payment requests, approvals, and execution outcomes.
        </p>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white">
        <div className="flex items-center justify-between border-b border-slate-200 p-6">
          <div className="flex items-center gap-3">
            <ActivityIcon className="text-blue-600" size={22} />
            <div>
              <h2 className="text-lg font-semibold text-slate-800">
                Audit timeline
              </h2>
              <p className="mt-1 text-sm text-slate-500">
                {page.total} recorded {page.total === 1 ? "event" : "events"}
              </p>
            </div>
          </div>
        </div>

        {page.items.length === 0 ? (
          <div className="p-8 text-center text-slate-500">
            No audit events have been recorded yet.
          </div>
        ) : (
          <div className="divide-y divide-slate-100">
            {page.items.map((event: ActivityEvent) => {
              const details = getEventDetails(event.event_type);
              const StatusIcon = details.icon;

              return (
                <div
                  key={event.id}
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
                      {event.bill_reference || "Payment request"}
                      {event.provider ? ` · ${event.provider}` : ""}
                    </p>
                    <p className="mt-2 text-xs text-slate-400">
                      {new Date(event.created_at).toLocaleString("en-IN")}
                    </p>
                  </div>

                  {event.amount !== null && event.currency !== null && (
                    <p className="whitespace-nowrap font-semibold text-slate-800">
                      {event.currency} {event.amount}
                    </p>
                  )}
                </div>
              );
            })}
          </div>
        )}

        <div className="flex items-center justify-between border-t border-slate-200 p-4">
          <p className="text-sm text-slate-500">
            Showing {firstItem}–{lastItem} of {page.total}
          </p>
          <div className="flex gap-2">
            <button
              disabled={pageIndex === 0 || loading}
              onClick={() => changePage(pageIndex - 1)}
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm disabled:opacity-50"
            >
              Previous
            </button>
            <button
              disabled={lastItem >= page.total || loading}
              onClick={() => changePage(pageIndex + 1)}
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm disabled:opacity-50"
            >
              Next
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Activity;
