import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Loader2, AlertCircle, RefreshCw, Sparkles, User, Scale, Ruler, Dumbbell } from "lucide-react";
import api from "@/lib/api";

interface AdminImage {
  image_id: string;
  storage_key: string;
  age: number;
  gender: string;
  height: number;
  weight: number;
  muscle_tier: string;
  bf_value: number;
}

export default function AdminDashboardPage() {
  const { t } = useTranslation();
  const [images, setImages] = useState<AdminImage[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [regeneratingIds, setRegeneratingIds] = useState<Set<string>>(new Set());

  useEffect(() => {
    const fetchImages = async () => {
      try {
        setIsLoading(true);
        const res = await api.get("/api/admin/ai-images");
        setImages(res.data);
      } catch (err) {
        console.error(err);
        setError(t("ui.admin.loadError"));
      } finally {
        setIsLoading(false);
      }
    };
    fetchImages();
  }, [t]);

  const handleRegenerate = async (imageId: string) => {
    if (!window.confirm("Are you sure you want to regenerate this image? It will be deleted immediately and queued for background generation.")) return;

    try {
      setRegeneratingIds(prev => new Set(prev).add(imageId));
      await api.post(`/api/admin/ai-images/${imageId}/regenerate`);
      alert(t("ui.admin.regenerateSuccess"));
      setImages(prev => prev.filter(img => img.image_id !== imageId));
    } catch (err) {
      console.error(err);
      alert("Error regenerating image.");
    } finally {
      setRegeneratingIds(prev => {
        const next = new Set(prev);
        next.delete(imageId);
        return next;
      });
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

  return (
    <div className="flex-1 min-h-screen bg-neutral-950 text-neutral-200">
      <main className="max-w-7xl mx-auto px-6 py-10">
        
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-8">
          <div>
            <h1 className="text-3xl font-extrabold text-white tracking-tight flex items-center gap-2">
              <Sparkles className="w-8 h-8 text-fuchsia-400" />
              {t("ui.admin.title")}
            </h1>
            <p className="text-neutral-400 mt-1">
              {t("ui.admin.subtitle")}
            </p>
          </div>
        </div>

        {error && (
          <div className="p-4 mb-8 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 flex items-center gap-3">
            <AlertCircle className="w-5 h-5" /> <p>{error}</p>
          </div>
        )}

        {isLoading ? (
          <div className="flex flex-col items-center justify-center py-24 text-neutral-400">
            <Loader2 className="w-10 h-10 animate-spin text-fuchsia-400 mb-4" />
            <p>Loading...</p>
          </div>
        ) : images.length === 0 ? (
          <div className="text-center py-20 bg-neutral-900/30 backdrop-blur-sm border border-neutral-900 rounded-3xl p-8 max-w-xl mx-auto">
            <Sparkles className="w-12 h-12 text-neutral-600 mx-auto mb-4" />
            <h3 className="text-xl font-bold text-white mb-2">{t("ui.admin.noImages")}</h3>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {images.map((item) => (
              <div key={item.image_id} className="group bg-neutral-900/30 backdrop-blur-md border border-neutral-800 rounded-3xl overflow-hidden transition-all duration-300 flex flex-col">
                
                <div className="relative aspect-[3/4] overflow-hidden bg-neutral-950">
                  <img src={item.storage_key} alt="Fisico AI" className="w-full h-full object-cover" loading="lazy" />
                  
                  <div className="absolute inset-0 bg-gradient-to-t from-neutral-950 via-transparent to-transparent opacity-80"></div>
                  
                  <div className="absolute top-3 right-3 px-3 py-1.5 bg-fuchsia-500/90 backdrop-blur border border-fuchsia-400 rounded-xl text-xs font-bold text-neutral-950 shadow-lg">
                    BF {item.bf_value.toFixed(1)}%
                  </div>
                </div>

                <div className="p-5 flex-1 flex flex-col justify-between space-y-4">
                  <div className="grid grid-cols-2 gap-2 text-xs">
                    <div className="flex items-center gap-1.5 text-neutral-300">
                      <User className="w-3.5 h-3.5 text-neutral-500" />
                      <span>{item.gender === "male" ? t("ui.common.male") : t("ui.common.female")}, {item.age}</span>
                    </div>
                    <div className="flex items-center gap-1.5 text-neutral-300">
                      <Scale className="w-3.5 h-3.5 text-neutral-500" />
                      <span>{item.weight} kg</span>
                    </div>
                    <div className="flex items-center gap-1.5 text-neutral-300">
                      <Ruler className="w-3.5 h-3.5 text-neutral-500" />
                      <span>{item.height} cm</span>
                    </div>
                    <div className="flex items-center gap-1.5 text-neutral-300">
                      <Dumbbell className="w-3.5 h-3.5 text-neutral-500" />
                      <span className="truncate">{getMuscleTierLabel(item.muscle_tier)}</span>
                    </div>
                  </div>

                  <button
                    onClick={() => handleRegenerate(item.image_id)}
                    disabled={regeneratingIds.has(item.image_id)}
                    className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-neutral-800 hover:bg-fuchsia-500/20 text-fuchsia-400 border border-neutral-700 hover:border-fuchsia-500/50 rounded-xl font-bold transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {regeneratingIds.has(item.image_id) ? (
                      <>
                        <Loader2 className="w-4 h-4 animate-spin" />
                        {t("ui.admin.regenerating")}
                      </>
                    ) : (
                      <>
                        <RefreshCw className="w-4 h-4" />
                        {t("ui.admin.regenerate")}
                      </>
                    )}
                  </button>
                </div>

              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
