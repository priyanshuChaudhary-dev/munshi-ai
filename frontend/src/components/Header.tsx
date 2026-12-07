
import { LogOut, UserCircle } from "lucide-react";

interface HeaderProps {
  userName: string;
  onLogout: () => void;
}

function Header({ userName, onLogout }: HeaderProps) {
  return (
    <header className="h-20 bg-white border-b border-slate-200 px-8 flex items-center justify-between">
      <div>
        <h2 className="text-xl font-semibold text-slate-800">
          Dashboard
        </h2>
        <p className="text-sm text-slate-500">
          Manage your personal tasks and payments.
        </p>
      </div>

      <div className="flex items-center gap-5">
        <div className="flex items-center gap-2">
          <UserCircle size={30} className="text-slate-600" />
          <span className="text-sm font-medium text-slate-700">
            {userName}
          </span>
        </div>

        <button
          onClick={onLogout}
          className="flex items-center gap-2 text-sm font-medium text-slate-600 hover:text-slate-900"
        >
          <LogOut size={18} />
          Sign out
        </button>
      </div>
    </header>
  );
}

export default Header;
