import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import {
  Filter,
  Search,
  User,
  Scale,
  Ruler,
  Heart,
  ChevronLeft,
  ChevronRight,
  Eye,
  Loader2,
  AlertCircle
} from "lucide-react";
import api from "@/lib/api";
import { CustomSelect } from "@/components/ui/CustomSelect";
import { useTranslation } from "react-i18next";
import { AIBadge } from "@/components/AIBadge";

interface GalleryImage {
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
}

interface GalleryResponse {
  items: GalleryImage[];
  total: number;
  page: number;
  total_pages: number;
}

export default function GalleryPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();
  const { t } = useTranslation();
  
  const [data, setData] = useState<GalleryResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [showFilters, setShowFilters] = useState(false);

  // Form state from URL or defaults
  const [filters, setFilters] = useState({
    gender: searchParams.get("gender") || "",
    min_age: searchParams.get("min_age") || "",
    max_age: searchParams.get("max_age") || "",
    min_weight: searchParams.get("min_weight") || "",
    max_weight: searchParams.get("max_weight") || "",
    muscle_tier: searchParams.get("muscle_tier") || "",
    sort_by_with_dir: searchParams.get("sort_by_with_dir") || "uploaded_at_desc",
  });

  const page = parseInt(searchParams.get("page") || "1", 10);

  const setPage = (newPage: number) => {
    const params = new URLSearchParams(searchParams);
    params.set("page", newPage.toString());
    setSearchParams(params);
  };

  useEffect(() => {
    const fetchGallery = async () => {
      try {
        setIsLoading(true);
        setError("");
        
        // Build query string directly from searchParams
        const params = new URLSearchParams(searchParams);
        params.append("limit", "12");
        
        // Handle sorting
        const sortWithDir = searchParams.get("sort_by_with_dir") || "uploaded_at_desc";
        const sortParts = sortWithDir.split("_");
        const dir = sortParts.pop();
        const sortBy = sortParts.join("_");
        params.set("sort_by", sortBy);
        params.set("sort_desc", dir === "desc" ? "true" : "false");

        const res = await api.get(`/api/gallery?${params.toString()}`);
        setData(res.data);
      } catch (err) {
        console.error(err);
        setError(t("ui.gallery.loadError"));
      } finally {
        setIsLoading(false);
      }
    };

    fetchGallery();
  }, [searchParams, t]);

  const handleFilterChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFilters({ ...filters, [e.target.name]: e.target.value });
  };

  const handleSelectChange = (name: string, value: string) => {
    setFilters({ ...filters, [name]: value });
  };

  const applyFilters = () => {
    const newParams = new URLSearchParams();
    Object.entries(filters).forEach(([k, v]) => {
      if (v) newParams.append(k, v);
    });
    newParams.append("page", "1");
    setSearchParams(newParams);
    setShowFilters(false);
  };

  return (
    <div className="flex-1 min-h-screen bg-neutral-950 text-neutral-200">
      <main className="max-w-7xl mx-auto px-6 py-10">
        
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-8">
          <div>
            <h1 className="text-3xl font-extrabold text-white tracking-tight">{t("ui.gallery.title")}</h1>
            <p className="text-neutral-400 mt-1">
              {t("ui.gallery.subtitle")}
            </p>
          </div>

          <button
            onClick={() => setShowFilters(!showFilters)}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-neutral-900 border border-neutral-800 hover:bg-neutral-800 text-white font-medium transition-colors md:hidden"
          >
            <Filter className="w-4 h-4" />
            {showFilters ? t("ui.gallery.hideFilters") : t("ui.gallery.showFilters")}
          </button>
        </div>

        {/* Filters Panel */}
        {showFilters && (
          <div className="mb-10 p-6 bg-neutral-900/50 backdrop-blur-xl border border-neutral-800 rounded-3xl shadow-2xl animate-in slide-in-from-top-4 fade-in duration-300">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-6">
              <div className="space-y-2">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider">{t("ui.gallery.gender")}</label>
                <CustomSelect 
                  value={filters.gender} 
                  onChange={(val) => handleSelectChange('gender', val)} 
                  options={[
                    { value: '', label: t('ui.common.all') },
                    { value: 'male', label: t('ui.common.male') },
                    { value: 'female', label: t('ui.common.female') }
                  ]}
                />
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider">{t("ui.gallery.age")}</label>
                <div className="flex items-center gap-2">
                  <input type="number" name="min_age" placeholder="Min" value={filters.min_age} onChange={handleFilterChange} className="w-1/2 bg-neutral-950 border border-neutral-800 rounded-xl px-3 py-2.5 text-sm focus:ring-2 focus:ring-emerald-500/50" />
                  <input type="number" name="max_age" placeholder="Max" value={filters.max_age} onChange={handleFilterChange} className="w-1/2 bg-neutral-950 border border-neutral-800 rounded-xl px-3 py-2.5 text-sm focus:ring-2 focus:ring-emerald-500/50" />
                </div>
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider">Peso (kg)</label>
                <div className="flex items-center gap-2">
                  <input type="number" name="min_weight" placeholder="Min" value={filters.min_weight} onChange={handleFilterChange} className="w-1/2 bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-emerald-500/50" />
                  <span className="text-neutral-500">-</span>
                  <input type="number" name="max_weight" placeholder="Max" value={filters.max_weight} onChange={handleFilterChange} className="w-1/2 bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-emerald-500/50" />
                </div>
              </div>
              <div className="space-y-2">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider">{t("ui.gallery.muscle")}</label>
                <CustomSelect 
                  value={filters.muscle_tier} 
                  onChange={(val) => handleSelectChange('muscle_tier', val)} 
                  options={[
                    { value: '', label: t('ui.common.all') },
                    { value: 'beginner', label: t('ui.common.beginner') },
                    { value: 'intermediate', label: t('ui.common.intermediate') },
                    { value: 'advanced', label: t('ui.common.advanced') },
                    { value: 'elite', label: t('ui.common.elite') }
                  ]}
                />
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider">{t("ui.gallery.sortBy")}</label>
                <CustomSelect 
                  value={filters.sort_by_with_dir} 
                  onChange={(val) => handleSelectChange('sort_by_with_dir', val)} 
                  options={[
                    { value: 'uploaded_at_desc', label: t('ui.gallery.sortRecentDesc') },
                    { value: 'uploaded_at_asc', label: t('ui.gallery.sortRecentAsc') },
                    { value: 'vote_count_desc', label: t('ui.gallery.sortVotesDesc') },
                    { value: 'vote_count_asc', label: t('ui.gallery.sortVotesAsc') },
                    { value: 'age_desc', label: t('ui.gallery.sortAgeDesc') },
                    { value: 'age_asc', label: t('ui.gallery.sortAgeAsc') },
                    { value: 'weight_desc', label: t('ui.gallery.sortWeightDesc') },
                    { value: 'weight_asc', label: t('ui.gallery.sortWeightAsc') }
                  ]}
                />
              </div>
            </div>

            <div className="flex justify-end">
              <button
                onClick={applyFilters}
                className="inline-flex items-center gap-2 px-6 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-neutral-950 font-bold rounded-xl transition-colors shadow-lg shadow-emerald-500/20"
              >
                <Search className="w-4 h-4" />
                {t("ui.gallery.applyFilters")}
              </button>
            </div>
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="p-4 mb-8 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 flex items-center gap-3">
            <AlertCircle className="w-5 h-5" /> <p>{error}</p>
          </div>
        )}

        {/* Loading */}
        {isLoading ? (
          <div className="flex flex-col items-center justify-center py-24 text-neutral-400">
            <Loader2 className="w-10 h-10 animate-spin text-emerald-400 mb-4" />
            <p>{t("ui.gallery.loadingMsg")}</p>
          </div>
        ) : data && data.items.length === 0 ? (
          <div className="text-center py-20 bg-neutral-900/30 backdrop-blur-sm border border-neutral-900 rounded-3xl p-8 max-w-xl mx-auto">
            <div className="w-16 h-16 bg-neutral-900 border border-neutral-800 rounded-2xl flex items-center justify-center mx-auto mb-6 text-neutral-400">
              <Search className="w-8 h-8" />
            </div>
            <h3 className="text-xl font-bold text-white mb-2">{t("ui.gallery.noImages")}</h3>
          </div>
        ) : (
          <>
            {/* Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
              {data?.items.map((item) => (
                <div key={item.image_id} onClick={() => navigate(`/gallery/${item.image_id}`)} className="group cursor-pointer bg-neutral-900/30 backdrop-blur-md border border-neutral-800 hover:border-emerald-500/50 rounded-3xl overflow-hidden transition-all duration-500 hover:shadow-2xl hover:shadow-emerald-500/10 hover:-translate-y-1">
                  
                  {/* Image wrapper */}
                  <div className="relative aspect-[4/5] overflow-hidden bg-neutral-950">
                    <img src={item.storage_key} alt="Fisico" className="w-full h-full object-cover opacity-90 group-hover:scale-105 group-hover:opacity-100 transition-all duration-700" loading="lazy" />
                    
                    {/* Overlay Gradient */}
                    <div className="absolute inset-0 bg-gradient-to-t from-neutral-950 via-neutral-950/20 to-transparent opacity-80 group-hover:opacity-60 transition-opacity"></div>
                    
                    {/* Badges Top */}
                    <div className="absolute top-4 inset-x-4 flex items-start justify-between">
                      <div className="bg-neutral-950/80 backdrop-blur-md border border-neutral-800 px-3 py-1.5 rounded-xl flex items-center gap-1.5 shadow-lg">
                        <Heart className={`w-3.5 h-3.5 ${item.has_voted ? 'fill-emerald-500 text-emerald-500' : 'text-neutral-400'}`} />
                        <span className="text-xs font-bold text-neutral-200">{item.vote_count} {t("ui.gallery.votes")}</span>
                      </div>
                      
                      <div className="flex flex-col items-end gap-2">
                        {item.average_bf !== null ? (
                          <div className="px-3 py-1.5 bg-emerald-500/90 backdrop-blur border border-emerald-400 rounded-xl text-xs font-bold text-neutral-950 shadow-lg">
                            BF {item.average_bf.toFixed(1)}%
                          </div>
                        ) : (
                          <div className="px-3 py-1.5 bg-cyan-500/90 backdrop-blur border border-cyan-400 rounded-xl text-xs font-bold text-neutral-950 shadow-lg">
                            {t("ui.gallery.voteToSee")}
                          </div>
                        )}
                        {item.is_ai_generated && <AIBadge />}
                      </div>
                    </div>

                    {/* Stats Bottom */}
                    <div className="absolute bottom-4 inset-x-4">
                      <div className="flex flex-wrap gap-2">
                        <span className="px-2.5 py-1 bg-neutral-950/80 backdrop-blur border border-neutral-800 rounded-lg text-xs text-neutral-300 flex items-center gap-1">
                          <User className="w-3 h-3" /> {item.gender === "male" ? t("ui.common.male") : t("ui.common.female")}, {item.age}
                        </span>
                        <span className="px-2.5 py-1 bg-neutral-950/80 backdrop-blur border border-neutral-800 rounded-lg text-xs text-neutral-300 flex items-center gap-1">
                          <Scale className="w-3 h-3" /> {item.weight} kg
                        </span>
                        <span className="px-2.5 py-1 bg-neutral-950/80 backdrop-blur border border-neutral-800 rounded-lg text-xs text-neutral-300 flex items-center gap-1">
                          <Ruler className="w-3 h-3" /> {item.height} cm
                        </span>
                      </div>
                    </div>
                    
                    {/* Hover Overlay Action */}
                    <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                      <div className="w-14 h-14 bg-emerald-500/20 backdrop-blur-md rounded-full flex items-center justify-center border border-emerald-500/50 text-emerald-400">
                        <Eye className="w-6 h-6" />
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* Pagination */}
            {data && data.total_pages > 1 && (
              <div className="mt-12 flex items-center justify-center gap-4">
                <button
                  disabled={page === 1}
                  onClick={() => setPage(page - 1)}
                  className="p-2 rounded-xl bg-neutral-900 border border-neutral-800 hover:bg-neutral-800 text-neutral-400 hover:text-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <ChevronLeft className="w-5 h-5" />
                </button>
                <span className="text-sm font-medium text-neutral-400 bg-neutral-900/50 border border-neutral-800 px-4 py-2 rounded-xl">
                  {t("ui.gallery.page")} <span className="text-white">{page}</span> {t("ui.gallery.of")} <span className="text-white">{data.total_pages}</span>
                </span>
                <button
                  disabled={page === data.total_pages}
                  onClick={() => setPage(page + 1)}
                  className="p-2 rounded-xl bg-neutral-900 border border-neutral-800 hover:bg-neutral-800 text-neutral-400 hover:text-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <ChevronRight className="w-5 h-5" />
                </button>
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}
