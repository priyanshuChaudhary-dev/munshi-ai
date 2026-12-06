
import { Bell, Search, UserCircle } from "lucide-react";

function Header() {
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
        <div className="hidden md:flex items-center gap-2 bg-slate-100 px-4 py-2 rounded-lg">
          <Search size={18} className="text-slate-400" />
          <input
            type="text"
            placeholder="Search..."
            className="bg-transparent outline-none text-sm w-32"
          />
        </div>

        <button className="relative text-slate-500 hover:text-blue-600">
          <Bell size={21} />
          <span className="absolute -top-1 -right-1 w-2 h-2 bg-red-500 rounded-full" />
        </button>

        <div className="flex items-center gap-2">
          <UserCircle size={30} className="text-slate-600" />
          <span className="text-sm font-medium text-slate-700">
            Admin
          </span>
        </div>
      </div>
    </header>
  );
}

export default Header;
