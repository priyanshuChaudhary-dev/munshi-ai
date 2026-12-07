import { Bot } from "lucide-react";
import { startGoogleSignIn } from "../services/api";

const authErrors: Record<string, string> = {
  not_configured:
    "Google sign-in is not configured yet. Ask the administrator to configure OAuth.",
  google_sign_in_failed:
    "Google sign-in could not be completed. Please try again.",
  verified_email_required:
    "Munshi requires a verified Google email address.",
  account_conflict:
    "This email is already linked to a different Google account. Contact support.",
  account_inactive:
    "This Munshi account is inactive. Contact support.",
};

function Login() {
  const errorCode = new URLSearchParams(window.location.search).get(
    "auth_error"
  );
  const error = errorCode
    ? authErrors[errorCode] || "Sign-in could not be completed."
    : "";

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-50 p-6">
      <section className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-blue-600 p-2 text-white">
            <Bot size={24} />
          </div>
          <h1 className="text-2xl font-bold text-slate-900">Munshi</h1>
        </div>

        <h2 className="mt-8 text-xl font-semibold text-slate-800">
          Sign in to your workspace
        </h2>
        <p className="mt-2 text-sm text-slate-500">
          Your personal staff. It asks before it acts.
        </p>

        {error && (
          <p
            role="alert"
            className="mt-5 rounded-lg bg-red-50 p-3 text-sm text-red-700"
          >
            {error}
          </p>
        )}

        <button
          onClick={startGoogleSignIn}
          className="mt-6 w-full rounded-xl bg-slate-900 px-5 py-3 font-medium text-white hover:bg-slate-700"
        >
          Continue with Google
        </button>

        <p className="mt-5 text-xs leading-5 text-slate-400">
          Sign-in uses Google OAuth. Munshi stores your account identity, not
          your Google password.
        </p>
      </section>
    </main>
  );
}

export default Login;
