import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import {
  ArrowLeft,
  User,
  Scale,
  Ruler,
  Dumbbell,
  Heart,
  Loader2,
  AlertCircle,
  TrendingUp,
  Activity,
  Calendar,
  Trash2
} from "lucide-react";
import api from "@/lib/api";
import axios from "axios";
import { useTranslation } from "react-i18next";
import { AIBadge } from "@/components/AIBadge";

interface Estimate {
  id: string;
  bf_value: number;
  source: string;
  created_at: string;
  is_mine: boolean;
}

interface ImageDetail {
  image_id: string;
  storage_key: string;
  age: number;
  gender: string;
  height: number;
  weight: number;
  muscle_tier: string;
  vote_count: number;
  has_voted: boolean;
  average_bf: number | null;
  uploaded_at: string;
  is_ai_generated: boolean;
  estimates: Estimate[] | null;
}

export default function ImageDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { t } = useTranslation();
  
  const [data, setData] = useState<ImageDetail | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  const [voteValue, setVoteValue] = useState<number>(15);
  const [isVoting, setIsVoting] = useState(false);
  const [voteError, setVoteError] = useState("");

  useEffect(() => {
    const fetchImageDetail = async () => {
      try {
        setIsLoading(true);
        setError("");
        const res = await api.get(`/api/gallery/${id}`);
        setData(res.data);
      } catch (err) {
        console.error(err);
        setError(t("ui.detail.notFound"));
      } finally {
        setIsLoading(false);
      }
    };
    fetchImageDetail();
  }, [id, t]);

  const handleVote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!data) return;
    
    setIsVoting(true);
    setVoteError("");

    try {
      await api.post(`/api/gallery/${id}/vote`, { bf_value: voteValue });
      // Reload details to get estimates
      const res = await api.get(`/api/gallery/${id}`);
      setData(res.data);
    } catch (err: unknown) {
      console.error(err);
      if (axios.isAxiosError(err)) {
        setVoteError(err.response?.data?.detail || t("ui.detail.cantVote"));
      } else {
        setVoteError(t("ui.detail.unknownErr"));
      }
    } finally {
      setIsVoting(false);
    }
  };

  const handleDeleteVote = async (estimateId: string) => {
    if (!window.confirm(t("ui.detail.deleteVoteConfirm"))) return;
    try {
      await api.delete(`/api/auth/me/votes/${estimateId}`);
      // Reload details to get updated estimates
      const res = await api.get(`/api/gallery/${id}`);
      setData(res.data);
    } catch (err: unknown) {
      console.error(err);
      alert(t("ui.detail.deleteVoteErr"));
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

  if (isLoading) {
    return (
      <div className="flex-1 min-h-screen bg-neutral-950 flex flex-col items-center justify-center text-neutral-400">
        <Loader2 className="w-12 h-12 animate-spin text-emerald-400 mb-4" />
        <p className="text-lg">{t("ui.detail.loadingDetails")}</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="flex-1 min-h-screen bg-neutral-950 p-6 flex flex-col items-center justify-center">
        <AlertCircle className="w-16 h-16 text-red-500 mb-4" />
        <h2 className="text-2xl font-bold text-white mb-2">{t("ui.common.error")}</h2>
        <p className="text-neutral-400 mb-8">{error}</p>
        <button onClick={() => navigate("/gallery")} className="px-6 py-3 bg-neutral-800 hover:bg-neutral-700 text-white rounded-xl transition-colors">
          {t("ui.detail.backToGallery")}
        </button>
      </div>
    );
  }

  return (
    <div className="flex-1 min-h-screen bg-neutral-950 text-neutral-200">
      <main className="max-w-6xl mx-auto px-6 py-10">
        
        {/* Back Button */}
        <button 
          onClick={() => navigate(-1)} 
          className="group flex items-center gap-2 text-neutral-400 hover:text-white mb-8 transition-colors"
        >
          <ArrowLeft className="w-5 h-5 group-hover:-translate-x-1 transition-transform" />
          {t("ui.common.back")}
        </button>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
          
          {/* Image Section */}
          <div className="space-y-6">
            <div className="relative rounded-3xl overflow-hidden bg-neutral-900 border border-neutral-800 shadow-2xl">
              <img 
                src={data.storage_key} 
                alt="Fisico" 
                className="w-full h-auto object-cover" 
              />
              {data.is_ai_generated && (
                <div className="absolute top-4 right-4 z-20">
                  <AIBadge />
                </div>
              )}
            </div>
            
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              <div className="bg-neutral-900/50 backdrop-blur border border-neutral-800 rounded-2xl p-4 text-center">
                <User className="w-5 h-5 text-neutral-500 mx-auto mb-2" />
                <div className="text-xs text-neutral-400 uppercase tracking-wider mb-1">{t("ui.detail.genderAndAge")}</div>
                <div className="font-bold text-white">{data.gender === "male" ? t("ui.common.male") : t("ui.common.female")}, {data.age}</div>
              </div>
              <div className="bg-neutral-900/50 backdrop-blur border border-neutral-800 rounded-2xl p-4 text-center">
                <Scale className="w-5 h-5 text-neutral-500 mx-auto mb-2" />
                <div className="text-xs text-neutral-400 uppercase tracking-wider mb-1">{t("ui.detail.weight")}</div>
                <div className="font-bold text-white">{data.weight} kg</div>
              </div>
              <div className="bg-neutral-900/50 backdrop-blur border border-neutral-800 rounded-2xl p-4 text-center">
                <Ruler className="w-5 h-5 text-neutral-500 mx-auto mb-2" />
                <div className="text-xs text-neutral-400 uppercase tracking-wider mb-1">{t("ui.detail.height")}</div>
                <div className="font-bold text-white">{data.height} cm</div>
              </div>
              <div className="bg-neutral-900/50 backdrop-blur border border-neutral-800 rounded-2xl p-4 text-center">
                <Dumbbell className="w-5 h-5 text-neutral-500 mx-auto mb-2" />
                <div className="text-xs text-neutral-400 uppercase tracking-wider mb-1">{t("ui.detail.muscle")}</div>
                <div className="font-bold text-white text-sm truncate" title={getMuscleTierLabel(data.muscle_tier)}>
                  {getMuscleTierLabel(data.muscle_tier)}
                </div>
              </div>
            </div>
          </div>

          {/* Details & Voting Section */}
          <div className="space-y-8">
            
            {/* BF Summary Card */}
            <div className="bg-gradient-to-br from-neutral-900 to-neutral-900/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-8 shadow-xl">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                  <Activity className="w-6 h-6 text-emerald-400" /> {t("ui.detail.bodyFat")}
                </h2>
                <div className="flex items-center gap-2 bg-neutral-950 border border-neutral-800 px-4 py-2 rounded-xl text-sm font-medium text-neutral-300">
                  <Heart className={`w-4 h-4 ${data.has_voted ? "fill-emerald-500 text-emerald-500" : "text-neutral-500"}`} />
                  {data.vote_count} {t("ui.detail.totalVotes")}
                </div>
              </div>

              {data.average_bf !== null ? (
                <div className="text-center py-6">
                  <div className="text-sm text-neutral-400 uppercase tracking-widest font-semibold mb-2">{t("ui.detail.currentEstimate")}</div>
                  <div className="text-7xl font-black text-transparent bg-clip-text bg-gradient-to-r from-emerald-400 to-cyan-400">
                    {data.average_bf.toFixed(1)}%
                  </div>
                </div>
              ) : (
                <div className="text-center py-8 px-4 bg-neutral-950/50 rounded-2xl border border-neutral-800/50 border-dashed">
                  <TrendingUp className="w-12 h-12 text-neutral-600 mx-auto mb-4" />
                  <h3 className="text-xl font-bold text-white mb-2">{t("ui.detail.hiddenEstimate")}</h3>
                  <p className="text-neutral-400 max-w-sm mx-auto text-sm">
                    {t("ui.detail.hiddenEstimateDesc")}
                  </p>
                </div>
              )}
            </div>

            {/* Voting Form */}
            {!data.has_voted && data.average_bf === null && (
              <div className="bg-neutral-900/30 border border-neutral-800 rounded-3xl p-8 animate-in fade-in slide-in-from-bottom-4">
                <h3 className="text-lg font-bold text-white mb-6">{t("ui.detail.castVote")}</h3>
                
                {voteError && (
                  <div className="mb-4 p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
                    {voteError}
                  </div>
                )}

                <form onSubmit={handleVote}>
                  <div className="mb-8">
                    <div className="flex items-center justify-between mb-4">
                      <label className="text-sm font-medium text-neutral-400">{t("ui.detail.bodyFatPercent")}</label>
                      <span className="text-2xl font-black text-emerald-400">{voteValue.toFixed(1)}%</span>
                    </div>
                    <input
                      type="range"
                      min="2"
                      max="60"
                      step="0.5"
                      value={voteValue}
                      onChange={(e) => setVoteValue(parseFloat(e.target.value))}
                      className="w-full accent-emerald-500 h-2 bg-neutral-800 rounded-lg appearance-none cursor-pointer"
                    />
                    <div className="flex justify-between text-xs text-neutral-500 mt-2">
                      <span>2%</span>
                      <span>30%</span>
                      <span>60%</span>
                    </div>
                  </div>
                  
                  <button
                    type="submit"
                    disabled={isVoting}
                    className="w-full flex justify-center items-center py-4 px-6 border border-transparent rounded-xl shadow-lg text-lg font-bold text-neutral-950 bg-emerald-500 hover:bg-emerald-400 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-emerald-500 focus:ring-offset-neutral-950 transition-colors"
                  >
                    {isVoting ? <Loader2 className="w-6 h-6 animate-spin" /> : t("ui.detail.confirmVote")}
                  </button>
                </form>
              </div>
            )}

            {/* Estimates List */}
            {data.estimates && (
              <div className="bg-neutral-900/30 border border-neutral-800 rounded-3xl p-8">
                <h3 className="text-lg font-bold text-white mb-6 flex items-center justify-between">
                  {t("ui.detail.history")}
                  <span className="text-sm font-normal text-neutral-400">{data.estimates.length} {t("ui.detail.records")}</span>
                </h3>

                <div className="space-y-3">
                  {data.estimates.map((est) => (
                    <div key={est.id} className="flex items-center justify-between p-4 bg-neutral-950 rounded-2xl border border-neutral-800">
                      <div className="flex flex-col">
                        <span className={`text-xs font-bold uppercase tracking-wider mb-1 ${est.source === 'quiz' ? 'text-cyan-400' : est.source === 'community_vote' ? 'text-emerald-400' : 'text-purple-400'}`}>
                          {est.source.replace("_", " ")}
                        </span>
                        <span className="text-xs text-neutral-500 flex items-center gap-1">
                          <Calendar className="w-3 h-3" />
                          {new Date(est.created_at).toLocaleDateString("it-IT")}
                        </span>
                      </div>
                      <div className="text-xl font-black text-white flex items-center gap-4">
                        {est.bf_value.toFixed(1)}%
                        {est.is_mine && est.source === 'community_vote' && (
                          <button
                            onClick={() => handleDeleteVote(est.id)}
                            className="p-1.5 bg-red-500/10 hover:bg-red-500/20 text-red-400 hover:text-red-300 rounded-lg transition-colors"
                            title={t("ui.dashboard.deleteVoteTitle")}
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

          </div>
        </div>
      </main>
    </div>
  );
}
