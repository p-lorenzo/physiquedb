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
import { useTranslation } from "react-i18next";
import { AIBadge } from "@/components/AIBadge";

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
  is_ai_generated: boolean;
}

export default function DashboardPage() {
  const navigate = useNavigate();
  const { t } = useTranslation();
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
        setError(t("ui.dashboard.loadPhotosErr"));
      } finally {
        setIsLoadingHistory(false);
      }
    };
    fetchHistory();
  }, [t]);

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
    if (!window.confirm(t("ui.dashboard.deletePhotoConfirm"))) return;
    
    try {
      await api.delete(`/api/auth/me/history/${imageId}`);
      setHistory((prev) => prev.filter((item) => item.image_id !== imageId));
    } catch (err) {
      console.error(err);
      setError(t("ui.dashboard.deletePhotoErr"));
    }
  };

  const handleDeleteVote = async (estimateId: string) => {
    if (!window.confirm(t("ui.dashboard.deleteVoteConfirm"))) return;
    
    try {
      await api.delete(`/api/auth/me/votes/${estimateId}`);
      setVotes((prev) => prev.filter((item) => item.estimate_id !== estimateId));
    } catch (err) {
      console.error(err);
      setError(t("ui.dashboard.deleteVoteErr"));
    }
  };

  const getMuscleTierLabel = (tier: string) => {
    const labels: Record<string, string> = {
      beginner: t("ui.common.beginner"),
      intermediate: t("ui.common.intermediate"),
      advanced: t("ui.common.advanced"),
      elite: t("ui.common.elite"),
    };
    return labels[tier] || tier;
  };

  const getGenderLabel = (g: string) => {
    return g === "male" ? t("ui.common.male") : t("ui.common.female");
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
              {t("ui.dashboard.title")} <Sparkles className="w-6 h-6 text-emerald-400 animate-pulse" />
            </h1>
            <p className="text-neutral-400 mt-1">
              {t("ui.dashboard.subtitle")}
            </p>
          </div>

          <Link
            to="/quiz"
            className="inline-flex items-center justify-center gap-2 px-5 py-3 rounded-xl bg-gradient-to-r from-emerald-500 to-cyan-500 hover:from-emerald-400 hover:to-cyan-400 text-neutral-950 font-semibold shadow-lg shadow-emerald-500/10 hover:shadow-emerald-500/20 hover:scale-[1.02] active:scale-[0.98] transition-all"
          >
            <Plus className="w-5 h-5 stroke-[2.5]" />
            {t("ui.dashboard.newQuiz")}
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
            <ImageIcon className="w-4 h-4" /> {t("ui.dashboard.myPhotos")}
          </button>
          <button
            onClick={() => setActiveTab("votes")}
            className={`flex items-center gap-2 px-4 py-4 text-sm font-bold border-b-2 transition-colors ${
              activeTab === "votes" 
                ? "border-emerald-500 text-emerald-400" 
                : "border-transparent text-neutral-400 hover:text-white"
            }`}
          >
            <Heart className="w-4 h-4" /> {t("ui.dashboard.myVotes")}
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
                <p>{t("ui.dashboard.loadingPhotos")}</p>
              </div>
            ) : history.length === 0 ? (
              <div className="text-center py-20 bg-neutral-900/30 backdrop-blur-sm border border-neutral-900 rounded-3xl p-8 max-w-xl mx-auto">
                <div className="w-16 h-16 bg-neutral-900 border border-neutral-800 rounded-2xl flex items-center justify-center mx-auto mb-6 text-neutral-400">
                  <Activity className="w-8 h-8" />
                </div>
                <h3 className="text-xl font-bold text-white mb-2">{t("ui.dashboard.noPhotos")}</h3>
                <p className="text-neutral-400 mb-8 max-w-sm mx-auto">
                  {t("ui.dashboard.noPhotosDesc")}
                </p>
                <Link
                  to="/quiz"
                  className="inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-neutral-800 hover:bg-neutral-700 text-white font-medium transition-colors"
                >
                  {t("ui.dashboard.firstQuiz")} <Plus className="w-5 h-5" />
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
                      
                      {item.is_ai_generated && (
                        <div className="absolute top-4 right-4 z-20">
                          <AIBadge />
                        </div>
                      )}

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
                              title={t("ui.dashboard.deletePhotoTitle")}
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </div>
                        </div>

                        {/* BF Display */}
                        <div className="mb-6 hidden md:block">
                          <div className="text-xs text-neutral-400 uppercase tracking-wider font-semibold mb-0.5">
                            {t("ui.dashboard.estimatedBf")}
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
                              {getGenderLabel(item.gender)}, {item.age} {t("ui.common.years")}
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
                              {t("ui.gallery.muscle")}: {getMuscleTierLabel(item.muscle_tier)}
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
                <p>{t("ui.dashboard.loadingVotes")}</p>
              </div>
            ) : votes.length === 0 ? (
              <div className="text-center py-20 bg-neutral-900/30 backdrop-blur-sm border border-neutral-900 rounded-3xl p-8 max-w-xl mx-auto">
                <div className="w-16 h-16 bg-neutral-900 border border-neutral-800 rounded-2xl flex items-center justify-center mx-auto mb-6 text-neutral-400">
                  <Heart className="w-8 h-8" />
                </div>
                <h3 className="text-xl font-bold text-white mb-2">{t("ui.dashboard.noVotes")}</h3>
                <p className="text-neutral-400 mb-8 max-w-sm mx-auto">
                  {t("ui.dashboard.noVotesDesc")}
                </p>
                <Link
                  to="/gallery"
                  className="inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-neutral-800 hover:bg-neutral-700 text-white font-medium transition-colors"
                >
                  {t("ui.dashboard.goToGallery")} <Activity className="w-5 h-5" />
                </Link>
              </div>
            ) : (
              <div className="overflow-hidden bg-neutral-900/30 border border-neutral-800 rounded-2xl">
                <table className="w-full text-left text-sm">
                  <thead className="bg-neutral-950/50 border-b border-neutral-800 text-neutral-400 uppercase tracking-wider font-semibold text-xs">
                    <tr>
                      <th className="p-4">{t("ui.dashboard.tableDate")}</th>
                      <th className="p-4">{t("ui.dashboard.tablePhoto")}</th>
                      <th className="p-4">{t("ui.dashboard.tablePhysique")}</th>
                      <th className="p-4 text-center">{t("ui.dashboard.tableYourVote")}</th>
                      <th className="p-4 text-right">{t("ui.dashboard.tableActions")}</th>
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
                            <div className="relative w-12 h-12 rounded-lg bg-neutral-950 overflow-hidden border border-neutral-800 hover:border-emerald-500 transition-colors">
                              <img src={v.image_url} alt="thumbnail" className="w-full h-full object-cover" />
                              {v.is_ai_generated && (
                                <div className="absolute top-0.5 right-0.5 bg-neutral-950/80 backdrop-blur rounded p-0.5 border border-fuchsia-500/30" title={t("ui.common.aiGenerated")}>
                                  <Sparkles className="w-2.5 h-2.5 text-fuchsia-400" />
                                </div>
                              )}
                            </div>
                          </Link>
                        </td>
                        <td className="p-4 text-neutral-300">
                          <div className="flex flex-col gap-1">
                            <span className="flex items-center gap-1.5"><User className="w-3 h-3 text-neutral-500"/> {getGenderLabel(v.gender)}, {v.age} {t("ui.common.years")}</span>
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
                            title={t("ui.dashboard.deleteVoteTitle")}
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
