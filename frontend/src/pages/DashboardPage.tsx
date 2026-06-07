import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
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
  Trash2,
  Heart,
  ImageIcon
} from "lucide-react";
import api from "@/lib/api";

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
  const [activeTab, setActiveTab] = useState<"photos" | "votes">("photos");
  
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [votes, setVotes] = useState<HistoryItem[]>([]);
  
  const [isLoadingHistory, setIsLoadingHistory] = useState(true);
  const [isLoadingVotes, setIsLoadingVotes] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        setIsLoadingHistory(true);
        setError("");
        const res = await api.get("/api/auth/me/history");
        setHistory(res.data);
      } catch (err) {
        console.error(err);
        setError("Impossibile caricare le tue foto.");
      } finally {
        setIsLoadingHistory(false);
      }
    };
    fetchHistory();
  }, []);

  useEffect(() => {
    const fetchVotes = async () => {
      try {
        setIsLoadingVotes(true);
        const res = await api.get("/api/auth/me/votes");
        setVotes(res.data);
      } catch (err) {
        console.error(err);
      } finally {
        setIsLoadingVotes(false);
      }
    };
    fetchVotes();
  }, []);

  const handleDeletePhoto = async (imageId: string) => {
    if (!window.confirm("Sei sicuro di voler eliminare questa immagine? I voti della community ad essa associati verranno cancellati in automatico.")) return;
    
    try {
      await api.delete(`/api/auth/me/history/${imageId}`);
      setHistory((prev) => prev.filter((item) => item.image_id !== imageId));
    } catch (err) {
      console.error(err);
      setError("Errore durante l'eliminazione dell'immagine.");
    }
  };

  const handleDeleteVote = async (estimateId: string) => {
    if (!window.confirm("Sei sicuro di voler eliminare il tuo voto?")) return;
    
    try {
      await api.delete(`/api/auth/me/votes/${estimateId}`);
      setVotes((prev) => prev.filter((item) => item.estimate_id !== estimateId));
    } catch (err) {
      console.error(err);
      setError("Errore durante l'eliminazione del voto.");
    }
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
      <main className="max-w-6xl mx-auto px-6 py-10">
        
        {/* Welcome Section */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-8">
          <div>
            <h1 className="text-3xl font-extrabold text-white tracking-tight flex items-center gap-2">
              La tua Dashboard <Sparkles className="w-6 h-6 text-emerald-400 animate-pulse" />
            </h1>
            <p className="text-neutral-400 mt-1">
              Visualizza le tue foto, le tue stime del body fat e i voti che hai dato nella community.
            </p>
          </div>

          <Link
            to="/quiz"
            className="inline-flex items-center justify-center gap-2 px-5 py-3 rounded-xl bg-gradient-to-r from-emerald-500 to-cyan-500 hover:from-emerald-400 hover:to-cyan-400 text-neutral-950 font-semibold shadow-lg shadow-emerald-500/10 hover:shadow-emerald-500/20 hover:scale-[1.02] active:scale-[0.98] transition-all"
          >
            <Plus className="w-5 h-5 stroke-[2.5]" />
            Nuovo Quiz
          </Link>
        </div>

        {/* Tabs */}
        <div className="flex items-center gap-4 border-b border-neutral-900 mb-8">
          <button
            onClick={() => setActiveTab("photos")}
            className={`flex items-center gap-2 px-4 py-4 text-sm font-bold border-b-2 transition-colors ${
              activeTab === "photos" 
                ? "border-emerald-500 text-emerald-400" 
                : "border-transparent text-neutral-400 hover:text-white"
            }`}
          >
            <ImageIcon className="w-4 h-4" /> Le Mie Foto
          </button>
          <button
            onClick={() => setActiveTab("votes")}
            className={`flex items-center gap-2 px-4 py-4 text-sm font-bold border-b-2 transition-colors ${
              activeTab === "votes" 
                ? "border-emerald-500 text-emerald-400" 
                : "border-transparent text-neutral-400 hover:text-white"
            }`}
          >
            <Heart className="w-4 h-4" /> I Miei Voti
          </button>
        </div>

        {/* Error State */}
        {error && (
          <div className="p-4 mb-8 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 flex items-center gap-3">
            <AlertCircle className="w-5 h-5 flex-shrink-0" />
            <p className="text-sm">{error}</p>
          </div>
        )}

        {/* --- PHOTOS TAB --- */}
        {activeTab === "photos" && (
          <div>
            {isLoadingHistory ? (
              <div className="flex flex-col items-center justify-center py-24 text-neutral-400">
                <Loader2 className="w-10 h-10 animate-spin text-emerald-400 mb-4" />
                <p>Caricamento delle tue foto...</p>
              </div>
            ) : history.length === 0 ? (
              <div className="text-center py-20 bg-neutral-900/30 backdrop-blur-sm border border-neutral-900 rounded-3xl p-8 max-w-xl mx-auto">
                <div className="w-16 h-16 bg-neutral-900 border border-neutral-800 rounded-2xl flex items-center justify-center mx-auto mb-6 text-neutral-400">
                  <Activity className="w-8 h-8" />
                </div>
                <h3 className="text-xl font-bold text-white mb-2">Nessuna foto trovata</h3>
                <p className="text-neutral-400 mb-8 max-w-sm mx-auto">
                  Non hai ancora salvato nessuna stima. Fai il quiz visivo caricando una foto del tuo fisico per iniziare!
                </p>
                <Link
                  to="/quiz"
                  className="inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-neutral-800 hover:bg-neutral-700 text-white font-medium transition-colors"
                >
                  Fai il primo quiz <Plus className="w-5 h-5" />
                </Link>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                {history.map((item) => (
                  <div
                    key={item.estimate_id}
                    onClick={() => navigate(`/gallery/${item.image_id}`)}
                    className="cursor-pointer bg-neutral-900/30 backdrop-blur-xl border border-neutral-900 hover:border-emerald-500/50 rounded-3xl overflow-hidden flex flex-col md:flex-row transition-all shadow-xl group relative hover:-translate-y-1 hover:shadow-emerald-500/10"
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
                          <div className="flex items-center gap-3">
                            <span className="text-xs px-2 py-0.5 rounded-full bg-cyan-500/10 text-cyan-400 border border-cyan-500/20 uppercase font-bold tracking-wider">
                              {item.source}
                            </span>
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                handleDeletePhoto(item.image_id);
                              }}
                              className="p-1.5 bg-red-500/10 hover:bg-red-500/20 text-red-400 hover:text-red-300 rounded-full transition-colors z-10 relative"
                              title="Elimina foto"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </div>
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
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* --- VOTES TAB --- */}
        {activeTab === "votes" && (
          <div>
            {isLoadingVotes ? (
              <div className="flex flex-col items-center justify-center py-24 text-neutral-400">
                <Loader2 className="w-10 h-10 animate-spin text-emerald-400 mb-4" />
                <p>Caricamento dei tuoi voti...</p>
              </div>
            ) : votes.length === 0 ? (
              <div className="text-center py-20 bg-neutral-900/30 backdrop-blur-sm border border-neutral-900 rounded-3xl p-8 max-w-xl mx-auto">
                <div className="w-16 h-16 bg-neutral-900 border border-neutral-800 rounded-2xl flex items-center justify-center mx-auto mb-6 text-neutral-400">
                  <Heart className="w-8 h-8" />
                </div>
                <h3 className="text-xl font-bold text-white mb-2">Nessun voto dato</h3>
                <p className="text-neutral-400 mb-8 max-w-sm mx-auto">
                  Non hai ancora votato nessuna foto della community. Visita la galleria e aiuta gli altri a stimare il loro Body Fat!
                </p>
                <Link
                  to="/gallery"
                  className="inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-neutral-800 hover:bg-neutral-700 text-white font-medium transition-colors"
                >
                  Vai alla Galleria <Activity className="w-5 h-5" />
                </Link>
              </div>
            ) : (
              <div className="overflow-hidden bg-neutral-900/30 border border-neutral-800 rounded-2xl">
                <table className="w-full text-left text-sm">
                  <thead className="bg-neutral-950/50 border-b border-neutral-800 text-neutral-400 uppercase tracking-wider font-semibold text-xs">
                    <tr>
                      <th className="p-4">Data</th>
                      <th className="p-4">Foto</th>
                      <th className="p-4">Fisico</th>
                      <th className="p-4 text-center">Tuo Voto BF%</th>
                      <th className="p-4 text-right">Azioni</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-neutral-800/50">
                    {votes.map(v => (
                      <tr key={v.estimate_id} className="hover:bg-neutral-900/50 transition-colors">
                        <td className="p-4 text-neutral-300">
                          {formatDate(v.created_at)}
                        </td>
                        <td className="p-4">
                          <Link to={`/gallery/${v.image_id}`}>
                            <div className="w-12 h-12 rounded-lg bg-neutral-950 overflow-hidden border border-neutral-800 hover:border-emerald-500 transition-colors">
                              <img src={v.image_url} alt="thumbnail" className="w-full h-full object-cover" />
                            </div>
                          </Link>
                        </td>
                        <td className="p-4 text-neutral-300">
                          <div className="flex flex-col gap-1">
                            <span className="flex items-center gap-1.5"><User className="w-3 h-3 text-neutral-500"/> {getGenderLabel(v.gender)}, {v.age} anni</span>
                            <span className="flex items-center gap-1.5"><Scale className="w-3 h-3 text-neutral-500"/> {v.weight}kg, {v.height}cm</span>
                          </div>
                        </td>
                        <td className="p-4 text-center">
                          <span className="inline-block px-3 py-1 bg-emerald-500/10 text-emerald-400 font-bold border border-emerald-500/20 rounded-lg">
                            {v.bf_value.toFixed(1)}%
                          </span>
                        </td>
                        <td className="p-4 text-right">
                          <button
                            onClick={() => handleDeleteVote(v.estimate_id)}
                            className="p-2 inline-flex items-center justify-center bg-red-500/10 hover:bg-red-500/20 text-red-400 hover:text-red-300 rounded-xl transition-colors"
                            title="Elimina voto"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

      </main>
    </div>
  );
}
