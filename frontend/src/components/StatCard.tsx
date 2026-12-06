
import type { LucideIcon } from "lucide-react";
import { TrendingUp } from "lucide-react";

interface StatCardProps {
  title: string;
  value: string;
  description: string;
  icon: LucideIcon;
  iconColor: string;
}

function StatCard({
  title,
  value,
  description,
  icon: Icon,
  iconColor,
}: StatCardProps) {
  return (
    <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
      <div className="flex items-center justify-between">
        <p className="text-sm font-medium text-slate-500">
          {title}
        </p>

        <div className={`p-3 rounded-xl ${iconColor}`}>
          <Icon size={22} />
        </div>
      </div>

      <h3 className="text-3xl font-bold text-slate-800 mt-4">
        {value}
      </h3>

      <div className="flex items-center gap-2 mt-3">
        <TrendingUp size={15} className="text-emerald-500" />
        <p className="text-xs text-slate-500">
          {description}
        </p>
      </div>
    </div>
  );
}

export default StatCard;
