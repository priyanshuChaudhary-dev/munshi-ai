
import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  CreditCard,
  ShieldCheck,
  Activity,
  Bot,
  MessageSquareText,
} from "lucide-react";

const menuItems = [
  {
    name: "Overview",
    path: "/",
    icon: LayoutDashboard,
  },
  {
    name: "Payments",
    path: "/payments",
    icon: CreditCard,
  },
  {
    name: "Approvals",
    path: "/approvals",
    icon: ShieldCheck,
  },
  {
    name: "Activity",
    path: "/activity",
    icon: Activity,
  },
  {
    name: "Assistant",
    path: "/assistant",
    icon: MessageSquareText,
  },
];

function Sidebar() {
  return (
    <aside className="w-64 min-h-screen bg-slate-900 text-white p-5">
      <div className="flex items-center gap-3 mb-10">
        <div className="bg-blue-600 p-2 rounded-xl">
          <Bot size={24} />
        </div>
        <h1 className="text-2xl font-bold">Munshi</h1>
      </div>

      <p className="text-xs uppercase tracking-wider text-slate-400 mb-4">
        Workspace
      </p>

      <nav className="space-y-2">
        {menuItems.map((item) => {
          const Icon = item.icon;

          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === "/"}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-xl transition ${
                  isActive
                    ? "bg-blue-600 text-white"
                    : "text-slate-300 hover:bg-slate-800 hover:text-white"
                }`
              }
            >
              <Icon size={20} />
              <span className="font-medium">{item.name}</span>
            </NavLink>
          );
        })}
      </nav>

      <div className="mt-10 border-t border-slate-700 pt-5">
        <p className="text-xs text-slate-400">
          Your personal staff.
        </p>
        <p className="text-xs text-slate-400 mt-1">
          It asks before it acts.
        </p>
      </div>
    </aside>
  );
}

export default Sidebar;
