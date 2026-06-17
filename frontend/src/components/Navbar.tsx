import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { LogOut, LogIn, Activity, Menu, X, Shield } from "lucide-react";
import { useAuthStore } from "@/lib/authStore";
import { LanguageSelector } from "./LanguageSelector";
import { useTranslation } from "react-i18next";

export default function Navbar() {
  const { user, logout } = useAuthStore();
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const closeMenu = () => setMobileMenuOpen(false);

  return (
    <header className="border-b border-neutral-900 bg-neutral-900/80 backdrop-blur-md sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
        <div className="flex items-center gap-4 sm:gap-8">
          <Link
            to="/"
            onClick={closeMenu}
            className="flex items-center gap-2 hover:opacity-80 transition-opacity"
          >
            <span className="w-7 h-7 sm:w-8 sm:h-8 rounded-lg bg-gradient-to-br from-emerald-400 to-cyan-400 flex items-center justify-center font-bold text-neutral-950 shadow-md">
              P
            </span>
            <span className="text-lg sm:text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-400">
              PhysiqueDB
            </span>
          </Link>

          <div className="hidden md:flex items-center gap-6">
            <Link
              to="/quiz"
              className="text-sm font-medium text-neutral-300 hover:text-emerald-400 transition-colors"
            >
              {t("ui.nav.quiz")}
            </Link>
            <Link
              to="/upload"
              className="text-sm font-medium text-neutral-300 hover:text-blue-400 transition-colors"
            >
              {t("ui.nav.upload")}
            </Link>
            <Link
              to="/gallery"
              className="text-sm font-medium text-neutral-300 hover:text-emerald-400 transition-colors flex items-center gap-1.5"
            >
              <Activity className="w-4 h-4" />
              {t("ui.nav.gallery")}
            </Link>
            {user?.is_admin && (
              <Link
                to="/admin"
                className="text-sm font-medium text-amber-400 hover:text-amber-300 transition-colors flex items-center gap-1.5"
              >
                <Shield className="w-4 h-4" />
                Admin
              </Link>
            )}
          </div>
        </div>

        <div className="flex items-center gap-2 sm:gap-4">
          {user ? (
            <>
              <Link
                to="/dashboard"
                className="hidden md:flex flex-col text-right hover:opacity-80 transition-opacity group"
              >
                <span className="text-xs font-semibold text-neutral-400 group-hover:text-emerald-400 transition-colors">
                  {t("ui.nav.dashboard")}
                </span>
                <span className="text-sm font-medium text-neutral-200 group-hover:text-white transition-colors">
                  {user.email}
                </span>
              </Link>
              <button
                onClick={handleLogout}
                className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-lg bg-neutral-900 border border-neutral-800 hover:bg-neutral-800 text-neutral-300 hover:text-white text-sm transition-colors"
              >
                <LogOut className="w-4 h-4" />
                <span>{t("ui.nav.logout")}</span>
              </button>
            </>
          ) : (
            <Link
              to="/login"
              className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-lg bg-neutral-900 border border-neutral-800 hover:bg-neutral-800 text-neutral-300 hover:text-white text-sm transition-colors"
            >
              <LogIn className="w-4 h-4" />
              <span>{t("ui.nav.login")}</span>
            </Link>
          )}
          <div className="pl-2 ml-1 sm:pl-4 sm:ml-2 border-l border-neutral-800 flex items-center gap-2">
            <LanguageSelector />
            <button
              className="md:hidden p-1.5 text-neutral-400 hover:text-white bg-neutral-900 border border-neutral-800 rounded-md transition-colors"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            >
              {mobileMenuOpen ? (
                <X className="w-5 h-5" />
              ) : (
                <Menu className="w-5 h-5" />
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu Dropdown */}
      {mobileMenuOpen && (
        <div className="md:hidden border-t border-neutral-800 bg-neutral-900/95 backdrop-blur-xl absolute top-16 left-0 right-0 py-4 px-4 shadow-xl">
          <div className="flex flex-col gap-4">
            <Link
              to="/quiz"
              onClick={closeMenu}
              className="text-base font-medium text-neutral-200 hover:text-emerald-400 transition-colors"
            >
              {t("ui.nav.quiz")}
            </Link>
            <Link
              to="/upload"
              onClick={closeMenu}
              className="text-base font-medium text-neutral-200 hover:text-blue-400 transition-colors"
            >
              {t("ui.nav.upload")}
            </Link>
            <Link
              to="/gallery"
              onClick={closeMenu}
              className="text-base font-medium text-neutral-200 hover:text-emerald-400 transition-colors flex items-center gap-2"
            >
              <Activity className="w-5 h-5" />
              {t("ui.nav.gallery")}
            </Link>
            
            {user?.is_admin && (
              <Link
                to="/admin"
                onClick={closeMenu}
                className="text-base font-medium text-amber-400 hover:text-amber-300 transition-colors flex items-center gap-2"
              >
                <Shield className="w-5 h-5" />
                Admin Dashboard
              </Link>
            )}

            <div className="h-px w-full bg-neutral-800 my-1" />

            {user ? (
              <>
                <Link
                  to="/dashboard"
                  onClick={closeMenu}
                  className="flex flex-col group"
                >
                  <span className="text-xs font-semibold text-neutral-400 group-hover:text-emerald-400 transition-colors">
                    {t("ui.nav.dashboard")}
                  </span>
                  <span className="text-sm font-medium text-neutral-200 group-hover:text-white transition-colors">
                    {user.email}
                  </span>
                </Link>
                <button
                  onClick={() => {
                    handleLogout();
                    closeMenu();
                  }}
                  className="flex items-center justify-center gap-2 px-3 py-2 mt-2 rounded-lg bg-neutral-800 border border-neutral-700 hover:bg-neutral-700 text-neutral-200 hover:text-white text-sm transition-colors w-full"
                >
                  <LogOut className="w-4 h-4" />
                  <span>{t("ui.nav.logout")}</span>
                </button>
              </>
            ) : (
              <Link
                to="/login"
                onClick={closeMenu}
                className="flex items-center justify-center gap-2 px-3 py-2 mt-2 rounded-lg bg-neutral-800 border border-neutral-700 hover:bg-neutral-700 text-neutral-200 hover:text-white text-sm transition-colors w-full"
              >
                <LogIn className="w-4 h-4" />
                <span>{t("ui.nav.login")}</span>
              </Link>
            )}
          </div>
        </div>
      )}
    </header>
  );
}
