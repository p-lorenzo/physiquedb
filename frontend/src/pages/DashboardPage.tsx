import { useEffect, useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import {
  LogOut,
  Plus,
  Calendar,
  Scale,
  Ruler,
  Dumbbell,
  User,
  Activity,
  Sparkles,
  Loader2,
  AlertCircle,
  HelpCircle,
} from "lucide-react";
import api from "@/lib/api";
import { useAuthStore } from "@/lib/authStore";

interface HistoryItem {
  estimate_id: string;
  bf_value: number;
  source: string;
  created_at: string;
  image_id: string;
  image_url: string;
  age: number;
  gender: string;
  height: number;
  weight: number;
  muscle_tier: string;
}

export default function DashboardPage() {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        setIsLoading(true);
        setError("");
        const res = await api.get("/api/auth/me/history");
        setHistory(res.data);
      } catch (err: any) {
        console.error(err);
        setError("Impossibile caricare lo storico delle stime.");
      } finally {
        setIsLoading(false);
      }
    };

    fetchHistory();
  }, []);

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const getMuscleTierLabel = (tier: string) => {
    const labels: Record<string, string> = {
      beginner: "Principiante",
      intermediate: "Intermedio",
      advanced: "Avanzato",
      elite: "Elite / Pro",
    };
    return labels[tier] || tier;
  };

  const getGenderLabel = (g: string) => {
    return g === "male" ? "Uomo" : "Donna";
  };

  const formatDate = (dateStr: string) => {
    try {
      const date = new Date(dateStr);
      return date.toLocaleDateString("it-IT", {
        day: "numeric",
        month: "short",
        year: "numeric",
      });
    } catch {
      return dateStr;
    }
  };

  return (
    <div className="flex-1 min-h-screen bg-neutral-950 text-neutral-200">
      {/* Upper Navigation Bar */}
      <header className="border-b border-neutral-900 bg-neutral-900/20 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="w-8 h-8 rounded-lg bg-gradient-to-br from-emerald-400 to-cyan-400 flex items-center justify-center font-bold text-neutral-950 shadow-md">
              P
            </span>
            <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-400">
              PhysiqueDB
            </span>
          </div>

          <div className="flex items-center gap-4">
            <div className="hidden sm:flex flex-col text-right">
              <span className="text-xs text-neutral-400">Acceduto come</span>
              <span className="text-sm font-medium text-neutral-200">{user?.email}</span>
            </div>
            <button
              onClick={handleLogout}
              className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-neutral-900 border border-neutral-800 hover:bg-neutral-800 text-neutral-300 hover:text-white text-sm transition-colors"
            >
              <LogOut className="w-4 h-4" />
              <span className="hidden sm:inline">Logout</span>
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-10">
        {/* Welcome Section */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-12">
          <div>
            <h1 className="text-3xl font-extrabold text-white tracking-tight flex items-center gap-2">
              La tua Dashboard <Sparkles className="w-6 h-6 text-emerald-400 animate-pulse" />
            </h1>
            <p className="text-neutral-400 mt-1">
              Visualizza le tue stime del body fat e segui i tuoi progressi fisici nel tempo.
            </p>
          </div>

          <Link
            to="/"
            className="inline-flex items-center justify-center gap-2 px-5 py-3 rounded-xl bg-gradient-to-r from-emerald-500 to-cyan-500 hover:from-emerald-400 hover:to-cyan-400 text-neutral-950 font-semibold shadow-lg shadow-emerald-500/10 hover:shadow-emerald-500/20 hover:scale-[1.02] active:scale-[0.98] transition-all"
          >
            <Plus className="w-5 h-5 stroke-[2.5]" />
            Nuovo Quiz Stima
          </Link>
        </div>

        {/* Error State */}
        {error && (
          <div className="p-4 mb-8 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 flex items-center gap-3">
            <AlertCircle className="w-5 h-5 flex-shrink-0" />
            <p className="text-sm">{error}</p>
          </div>
        )}

        {/* Loading State */}
        {isLoading ? (
          <div className="flex flex-col items-center justify-center py-24 text-neutral-400">
            <Loader2 className="w-10 h-10 animate-spin text-emerald-400 mb-4" />
            <p>Caricamento dello storico...</p>
          </div>
        ) : history.length === 0 ? (
          /* Empty State */
          <div className="text-center py-20 bg-neutral-900/30 backdrop-blur-sm border border-neutral-900 rounded-3xl p-8 max-w-xl mx-auto">
            <div className="w-16 h-16 bg-neutral-900 border border-neutral-800 rounded-2xl flex items-center justify-center mx-auto mb-6 text-neutral-400">
              <Activity className="w-8 h-8" />
            </div>
            <h3 className="text-xl font-bold text-white mb-2">Nessuna stima trovata</h3>
            <p className="text-neutral-400 mb-8 max-w-sm mx-auto">
              Non hai ancora salvato nessuna stima. Fai il quiz visivo caricando una foto del tuo fisico per iniziare!
            </p>
            <Link
              to="/"
              className="inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-neutral-800 hover:bg-neutral-700 text-white font-medium transition-colors"
            >
              Fai il primo quiz <Plus className="w-5 h-5" />
            </Link>
          </div>
        ) : (
          /* History Grid */
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {history.map((item) => (
              <div
                key={item.estimate_id}
                className="bg-neutral-900/30 backdrop-blur-xl border border-neutral-900 hover:border-neutral-800 rounded-3xl overflow-hidden flex flex-col md:flex-row transition-all shadow-xl group"
              >
                {/* Physical Photo section */}
                <div className="md:w-2/5 relative h-64 md:h-auto bg-neutral-950 overflow-hidden min-h-[220px]">
                  <img
                    src={item.image_url}
                    alt="Foto Fisico"
                    className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500 opacity-90"
                    loading="lazy"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t md:bg-gradient-to-r from-neutral-950/80 via-transparent to-transparent"></div>
                  
                  {/* Badge BF on Image for Mobile */}
                  <div className="absolute top-4 left-4 bg-neutral-950/80 backdrop-blur-md border border-neutral-800 px-3 py-1.5 rounded-xl flex items-center gap-1.5 md:hidden">
                    <span className="text-xs text-neutral-400">BF:</span>
                    <span className="text-sm font-bold text-emerald-400">{item.bf_value.toFixed(1)}%</span>
                  </div>
                </div>

                {/* Info Card Body */}
                <div className="p-6 md:w-3/5 flex flex-col justify-between space-y-6">
                  <div>
                    {/* Header */}
                    <div className="flex items-center justify-between mb-4">
                      <span className="text-xs text-neutral-400 font-medium flex items-center gap-1.5">
                        <Calendar className="w-3.5 h-3.5" />
                        {formatDate(item.created_at)}
                      </span>
                      <span className="text-xs px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 uppercase font-bold tracking-wider">
                        {item.source}
                      </span>
                    </div>

                    {/* BF Display */}
                    <div className="mb-6 hidden md:block">
                      <div className="text-xs text-neutral-400 uppercase tracking-wider font-semibold mb-0.5">
                        Body Fat stimato
                      </div>
                      <div className="text-4xl font-black bg-clip-text text-transparent bg-gradient-to-r from-white to-neutral-400">
                        {item.bf_value.toFixed(1)}%
                      </div>
                    </div>

                    {/* Anthropometrics */}
                    <div className="grid grid-cols-2 gap-x-4 gap-y-3.5 text-sm">
                      <div className="flex items-center gap-2 text-neutral-300">
                        <User className="w-4 h-4 text-neutral-500" />
                        <span>
                          {getGenderLabel(item.gender)}, {item.age} anni
                        </span>
                      </div>
                      
                      <div className="flex items-center gap-2 text-neutral-300">
                        <Scale className="w-4 h-4 text-neutral-500" />
                        <span>{item.weight.toFixed(1)} kg</span>
                      </div>

                      <div className="flex items-center gap-2 text-neutral-300">
                        <Ruler className="w-4 h-4 text-neutral-500" />
                        <span>{item.height} cm</span>
                      </div>

                      <div className="flex items-center gap-2 text-neutral-300 col-span-2">
                        <Dumbbell className="w-4 h-4 text-neutral-500" />
                        <span className="truncate">
                          Muscolatura: {getMuscleTierLabel(item.muscle_tier)}
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Footer metadata */}
                  <div className="pt-4 border-t border-neutral-900/60 flex items-center justify-between text-xs text-neutral-500">
                    <span>ID: {item.image_id.substring(0, 8)}...</span>
                    <span className="flex items-center gap-1 hover:text-neutral-300 cursor-help transition-colors" title="Questa stima è stata calcolata confrontando la tua foto con il nostro database.">
                      <HelpCircle className="w-3.5 h-3.5" /> Info stima
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
