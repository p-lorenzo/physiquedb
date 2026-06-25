import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { Lock, Mail, ChevronRight, Loader2, ArrowLeft } from "lucide-react";
import { useAuthStore } from "@/lib/authStore";
import { useTranslation } from "react-i18next";
import { requestPasswordReset } from "@/lib/api";

export default function LoginPage() {
  const navigate = useNavigate();
  const login = useAuthStore((state) => state.login);
  const { t } = useTranslation();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [isRecoveryMode, setIsRecoveryMode] = useState(false);
  const [recoveryEmail, setRecoveryEmail] = useState("");
  const [recoverySuccess, setRecoverySuccess] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError("");

    try {
      await login(email, password);
      navigate("/dashboard");
    } catch (err) {
      console.error(err);
      const axiosError = err as { response?: { data?: { detail?: string } } };
      setError(
        axiosError.response?.data?.detail || t("errors.ERR_INVALID_CREDENTIALS")
      );
    } finally {
      setIsLoading(false);
    }
  };

  const openRecovery = () => {
    setError("");
    setRecoverySuccess("");
    setRecoveryEmail(email);
    setIsRecoveryMode(true);
  };

  const closeRecovery = () => {
    setError("");
    setRecoverySuccess("");
    setIsRecoveryMode(false);
  };

  const handleRecoverySubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError("");
    setRecoverySuccess("");

    try {
      await requestPasswordReset(recoveryEmail);
      setRecoverySuccess(t("ui.login.forgotSuccess"));
    } catch (err) {
      console.error(err);
      const axiosError = err as { response?: { data?: { detail?: string } } };
      setError(
        axiosError.response?.data?.detail || t("errors.UNKNOWN_ERROR")
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col items-center justify-center p-6 bg-gradient-to-br from-neutral-950 via-neutral-900 to-neutral-950">
      <div className="max-w-md w-full bg-neutral-900/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-8 shadow-2xl">
        
        <Link to="/" className="inline-flex items-center gap-2 text-sm text-neutral-400 hover:text-white transition-colors mb-6">
          <ArrowLeft className="w-4 h-4" /> {t("ui.login.backHome")}
        </Link>

        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-400">
            {isRecoveryMode ? t("ui.login.forgotTitle") : t("ui.login.title")}
          </h1>
          <p className="text-neutral-400 mt-2">
            {isRecoveryMode ? t("ui.login.forgotSubtitle") : t("ui.login.subtitle")}
          </p>
        </div>

        {error && (
          <div className="mb-6 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm text-center">
            {error}
          </div>
        )}

        {recoverySuccess && (
          <div className="mb-6 p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-sm text-center">
            {recoverySuccess}
          </div>
        )}

        {isRecoveryMode ? (
          <form onSubmit={handleRecoverySubmit} className="space-y-6">
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                <Mail className="w-3.5 h-3.5" /> {t("ui.login.email")}
              </label>
              <input
                required
                type="email"
                value={recoveryEmail}
                onChange={(e) => setRecoveryEmail(e.target.value)}
                className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500/50 text-white"
                placeholder={t("ui.login.emailPlaceholder")}
              />
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="w-full relative group overflow-hidden rounded-xl p-[1px]"
            >
              <span className="absolute inset-0 bg-gradient-to-r from-emerald-500 to-cyan-500 opacity-70 group-hover:opacity-100 transition-opacity"></span>
              <div className="relative flex items-center justify-center gap-2 bg-neutral-950/80 backdrop-blur-sm px-6 py-4 rounded-xl text-white font-medium transition-colors group-hover:bg-transparent">
                {isLoading ? (
                  <Loader2 className="w-5 h-5 animate-spin" />
                ) : (
                  t("ui.login.forgotSubmit")
                )}
                {!isLoading && (
                  <ChevronRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
                )}
              </div>
            </button>

            <button
              type="button"
              onClick={closeRecovery}
              className="w-full text-sm text-neutral-400 hover:text-white transition-colors"
            >
              {t("ui.login.backToLogin")}
            </button>
          </form>
        ) : (
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-4">
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                <Mail className="w-3.5 h-3.5" /> {t("ui.login.email")}
              </label>
              <input
                required
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500/50 text-white"
                placeholder={t("ui.login.emailPlaceholder")}
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                <Lock className="w-3.5 h-3.5" /> {t("ui.login.password")}
              </label>
              <input
                required
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500/50 text-white"
                placeholder={t("ui.login.passwordPlaceholder")}
              />
              <button
                type="button"
                onClick={openRecovery}
                className="text-xs text-emerald-400 hover:text-emerald-300 transition-colors"
              >
                {t("ui.login.forgotPassword")}
              </button>
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full relative group overflow-hidden rounded-xl p-[1px]"
          >
            <span className="absolute inset-0 bg-gradient-to-r from-emerald-500 to-cyan-500 opacity-70 group-hover:opacity-100 transition-opacity"></span>
            <div className="relative flex items-center justify-center gap-2 bg-neutral-950/80 backdrop-blur-sm px-6 py-4 rounded-xl text-white font-medium transition-colors group-hover:bg-transparent">
              {isLoading ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                t("ui.login.submit")
              )}
              {!isLoading && (
                <ChevronRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
              )}
            </div>
          </button>
        </form>
        )}
      </div>
    </div>
  );
}
