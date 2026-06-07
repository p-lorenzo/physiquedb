import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import {
  Filter,
  Search,
  Activity,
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
}

interface GalleryResponse {
  items: GalleryImage[];
  total: number;
  page: number;
  pages: number;
}

export default function GalleryPage() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  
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

  useEffect(() => {
    const fetchGallery = async () => {
      try {
        setIsLoading(true);
        setError("");
        
        // Build query string directly from searchParams
        const params = new URLSearchParams();
        params.append("page", page.toString());
        params.append("limit", "12");
        
        const gender = searchParams.get("gender");
        const minAge = searchParams.get("min_age");
        const maxAge = searchParams.get("max_age");
        const minWeight = searchParams.get("min_weight");
        const maxWeight = searchParams.get("max_weight");
        const muscleTier = searchParams.get("muscle_tier");
        const sortWithDir = searchParams.get("sort_by_with_dir") || "uploaded_at_desc";

        if (gender) params.append("gender", gender);
        if (minAge) params.append("min_age", minAge);
        if (maxAge) params.append("max_age", maxAge);
        if (minWeight) params.append("min_weight", minWeight);
        if (maxWeight) params.append("max_weight", maxWeight);
        if (muscleTier) params.append("muscle_tiers", muscleTier);
        
        const sortParts = sortWithDir.split("_");
        const dir = sortParts.pop(); // 'asc' or 'desc'
        const sortBy = sortParts.join("_");
        params.append("sort_by", sortBy);
        params.append("sort_desc", dir === "desc" ? "true" : "false");

        const res = await api.get(`/api/gallery?${params.toString()}`);
        setData(res.data);
      } catch (err) {
        console.error(err);
        setError("Impossibile caricare la galleria.");
      } finally {
        setIsLoading(false);
      }
    };

    fetchGallery();
  }, [page, searchParams]);

  const handleFilterChange = (e: React.ChangeEvent<HTMLSelectElement | HTMLInputElement>) => {
    setFilters({ ...filters, [e.target.name]: e.target.value });
  };

  const applyFilters = () => {
    const newParams = new URLSearchParams();
    Object.entries(filters).forEach(([k, v]) => {
      if (v) newParams.append(k, v);
    });
    newParams.append("page", "1"); // Reset to page 1 on new filter
    setSearchParams(newParams);
    setShowFilters(false);
  };

  return (
    <div className="flex-1 min-h-screen bg-neutral-950 text-neutral-200">
      <main className="max-w-7xl mx-auto px-6 py-10">
        
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-8">
          <div>
            <h1 className="text-4xl font-extrabold text-white tracking-tight flex items-center gap-3">
              Community Gallery <Activity className="w-8 h-8 text-emerald-400" />
            </h1>
            <p className="text-neutral-400 mt-2 text-lg">
              Esplora i fisici, confrontati e vota per scoprire il body fat stimato!
            </p>
          </div>

          <button
            onClick={() => setShowFilters(!showFilters)}
            className="inline-flex items-center justify-center gap-2 px-5 py-3 rounded-xl bg-neutral-900 border border-neutral-800 hover:bg-neutral-800 text-white font-semibold transition-all"
          >
            <Filter className="w-5 h-5" />
            {showFilters ? "Nascondi Filtri" : "Mostra Filtri"}
          </button>
        </div>

        {/* Filters Panel */}
        {showFilters && (
          <div className="mb-10 p-6 bg-neutral-900/50 backdrop-blur-xl border border-neutral-800 rounded-3xl shadow-2xl animate-in slide-in-from-top-4 fade-in duration-300">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-6">
              <div className="space-y-2">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider">Genere</label>
                <select name="gender" value={filters.gender} onChange={handleFilterChange} className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-emerald-500/50">
                  <option value="">Tutti</option>
                  <option value="male">Uomo</option>
                  <option value="female">Donna</option>
                </select>
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider">Età</label>
                <div className="flex items-center gap-2">
                  <input type="number" name="min_age" placeholder="Min" value={filters.min_age} onChange={handleFilterChange} className="w-1/2 bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-emerald-500/50" />
                  <span className="text-neutral-500">-</span>
                  <input type="number" name="max_age" placeholder="Max" value={filters.max_age} onChange={handleFilterChange} className="w-1/2 bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-emerald-500/50" />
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
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider">Muscolatura</label>
                <select name="muscle_tier" value={filters.muscle_tier} onChange={handleFilterChange} className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-emerald-500/50">
                  <option value="">Tutti</option>
                  <option value="beginner">Principiante</option>
                  <option value="intermediate">Intermedio</option>
                  <option value="advanced">Avanzato</option>
                  <option value="elite">Elite / Pro</option>
                </select>
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider">Ordina Per</label>
                <select name="sort_by_with_dir" value={filters.sort_by_with_dir} onChange={handleFilterChange} className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-emerald-500/50">
                  <option value="uploaded_at_desc">Più recenti</option>
                  <option value="uploaded_at_asc">Meno recenti</option>
                  <option value="vote_count_desc">Più votati</option>
                  <option value="vote_count_asc">Meno votati</option>
                  <option value="age_desc">Età (maggiore-minore)</option>
                  <option value="age_asc">Età (minore-maggiore)</option>
                  <option value="weight_desc">Peso (maggiore-minore)</option>
                  <option value="weight_asc">Peso (minore-maggiore)</option>
                </select>
              </div>
            </div>

            <div className="flex justify-end">
              <button onClick={applyFilters} className="px-6 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-neutral-950 font-bold rounded-xl flex items-center gap-2 transition-colors">
                <Search className="w-4 h-4" /> Applica Filtri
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
          <div className="py-32 flex flex-col items-center justify-center text-neutral-400">
            <Loader2 className="w-12 h-12 animate-spin text-emerald-400 mb-4" />
            <p className="text-lg">Caricamento galleria...</p>
          </div>
        ) : data && data.items.length === 0 ? (
          <div className="py-32 text-center text-neutral-400">
            <p className="text-xl">Nessuna immagine trovata con i filtri attuali.</p>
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
                    <div className="absolute top-4 inset-x-4 flex items-center justify-between">
                      <div className="px-3 py-1.5 bg-neutral-950/80 backdrop-blur border border-neutral-800 rounded-xl text-xs font-bold text-neutral-300 flex items-center gap-1.5">
                        <Heart className={`w-3.5 h-3.5 ${item.has_voted ? 'fill-emerald-500 text-emerald-500' : 'text-neutral-400'}`} />
                        {item.vote_count} voti
                      </div>
                      
                      {item.average_bf !== null ? (
                        <div className="px-3 py-1.5 bg-emerald-500/90 backdrop-blur border border-emerald-400 rounded-xl text-xs font-bold text-neutral-950 shadow-lg">
                          BF {item.average_bf.toFixed(1)}%
                        </div>
                      ) : (
                        <div className="px-3 py-1.5 bg-cyan-500/90 backdrop-blur border border-cyan-400 rounded-xl text-xs font-bold text-neutral-950 shadow-lg">
                          Vota per vedere!
                        </div>
                      )}
                    </div>

                    {/* Stats Bottom */}
                    <div className="absolute bottom-4 inset-x-4">
                      <div className="flex flex-wrap gap-2">
                        <span className="px-2.5 py-1 bg-neutral-950/80 backdrop-blur border border-neutral-800 rounded-lg text-xs text-neutral-300 flex items-center gap-1">
                          <User className="w-3 h-3" /> {item.gender === "male" ? "Uomo" : "Donna"}, {item.age}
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
            {data && data.pages > 1 && (
              <div className="mt-16 flex items-center justify-center gap-4">
                <button 
                  onClick={() => {
                    const p = new URLSearchParams(searchParams);
                    p.set("page", (page - 1).toString());
                    setSearchParams(p);
                  }}
                  disabled={page <= 1}
                  className="p-3 rounded-xl bg-neutral-900 border border-neutral-800 hover:bg-neutral-800 disabled:opacity-50 disabled:cursor-not-allowed text-white transition-colors"
                >
                  <ChevronLeft className="w-5 h-5" />
                </button>
                <span className="text-neutral-400 font-medium">
                  Pagina <span className="text-white">{page}</span> di {data.pages}
                </span>
                <button 
                  onClick={() => {
                    const p = new URLSearchParams(searchParams);
                    p.set("page", (page + 1).toString());
                    setSearchParams(p);
                  }}
                  disabled={page >= data.pages}
                  className="p-3 rounded-xl bg-neutral-900 border border-neutral-800 hover:bg-neutral-800 disabled:opacity-50 disabled:cursor-not-allowed text-white transition-colors"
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
