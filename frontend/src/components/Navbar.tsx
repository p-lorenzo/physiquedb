import { Link, useNavigate } from "react-router-dom";
import { LogOut, LogIn, Activity } from "lucide-react";
import { useAuthStore } from "@/lib/authStore";
import { LanguageSelector } from "./LanguageSelector";
import { useTranslation } from "react-i18next";

export default function Navbar() {
  const { user, logout } = useAuthStore();
  const { t } = useTranslation();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <header className="border-b border-neutral-900 bg-neutral-900/20 backdrop-blur-md sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
        <div className="flex items-center gap-8">
          <Link to="/" className="flex items-center gap-2 hover:opacity-80 transition-opacity">
            <span className="w-8 h-8 rounded-lg bg-gradient-to-br from-emerald-400 to-cyan-400 flex items-center justify-center font-bold text-neutral-950 shadow-md">
              P
            </span>
            <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-400">
              PhysiqueDB
            </span>
          </Link>

          <div className="hidden sm:flex items-center gap-6">
            <Link
              to="/quiz"
              className="text-sm font-medium text-neutral-300 hover:text-emerald-400 transition-colors"
            >
              {t("ui.nav.quiz")}
            </Link>
            <Link
              to="/gallery"
              className="text-sm font-medium text-neutral-300 hover:text-emerald-400 transition-colors flex items-center gap-1.5"
            >
              <Activity className="w-4 h-4" />
              {t("ui.nav.gallery")}
            </Link>
          </div>
        </div>

        <div className="flex items-center gap-4">
          {user ? (
            <>
              <Link to="/dashboard" className="hidden sm:flex flex-col text-right hover:opacity-80 transition-opacity group">
                <span className="text-xs font-semibold text-neutral-400 group-hover:text-emerald-400 transition-colors">{t("ui.nav.dashboard")}</span>
                <span className="text-sm font-medium text-neutral-200 group-hover:text-white transition-colors">{user.email}</span>
              </Link>
              <button
                onClick={handleLogout}
                className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-neutral-900 border border-neutral-800 hover:bg-neutral-800 text-neutral-300 hover:text-white text-sm transition-colors"
              >
                <LogOut className="w-4 h-4" />
                <span className="hidden sm:inline">{t("ui.nav.logout")}</span>
              </button>
            </>
          ) : (
            <Link
              to="/login"
              className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-neutral-900 border border-neutral-800 hover:bg-neutral-800 text-neutral-300 hover:text-white text-sm transition-colors"
            >
              <LogIn className="w-4 h-4" />
              <span className="hidden sm:inline">{t("ui.nav.login")}</span>
            </Link>
          )}
          <div className="pl-4 ml-2 border-l border-neutral-800">
            <LanguageSelector />
          </div>
        </div>
      </div>
    </header>
  );
}
