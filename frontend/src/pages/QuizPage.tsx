import { useState, useEffect, useMemo } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { ArrowDown, ArrowUp, Loader2 } from "lucide-react";
import api from "@/lib/api";

interface CatalogImage {
  image_id: string;
  storage_key: string;
  bf_value: number;
}

interface OnboardingData {
  email: string;
  age: string;
  gender: string;
  height: string;
  weight: string;
  muscle_tier: string;
}

export default function QuizPage() {
  const location = useLocation();
  const navigate = useNavigate();

  const state = location.state as {
    onboardingData: OnboardingData;
    optimizedImage: string;
  } | null;

  const [catalog, setCatalog] = useState<CatalogImage[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  // Binary Search State
  const [left, setLeft] = useState(0);
  const [right, setRight] = useState(0);

  useEffect(() => {
    if (!state) {
      navigate("/");
      return;
    }

    const fetchData = async () => {
      try {
        const { gender, muscle_tier } = state.onboardingData;
        const res = await api.get(`/api/quiz/catalog-query`, {
          params: { gender, muscle_tier },
        });

        const data = res.data;
        if (data.length === 0) {
          setError(
            "Nessuna immagine nel catalogo per questi parametri demografici.",
          );
        } else {
          setCatalog(data);
          setLeft(0);
          setRight(data.length - 1);
        }
      } catch (err) {
        console.error(err);
        setError("Errore nel caricamento dei dati del quiz.");
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [state, navigate]);

  const mid = useMemo(() => Math.floor((left + right) / 2), [left, right]);

  const finishQuiz = async (finalLeft: number, finalRight: number) => {
    if (!state) return;
    setSubmitting(true);
    try {
      // Calculate final estimate
      let estimatedBf = 15.0; // fallback
      if (finalRight < 0) {
        estimatedBf = catalog[0].bf_value;
      } else if (finalLeft >= catalog.length) {
        estimatedBf = catalog[catalog.length - 1].bf_value;
      } else {
        estimatedBf =
          (catalog[finalRight].bf_value + catalog[finalLeft].bf_value) / 2;
      }

      // Submit everything atomically
      const res = await api.post(`/api/quiz/complete`, {
        ...state.onboardingData,
        image_base64: state.optimizedImage,
        bf_value: estimatedBf,
      });

      navigate(`/result/${res.data.image_id}`, { state: { estimatedBf } });
    } catch (err) {
      console.error(err);
      setError("Errore nel salvataggio della stima.");
      setSubmitting(false);
    }
  };

  const handleChoice = (choice: "UP" | "DOWN") => {
    let newLeft = left;
    let newRight = right;

    if (choice === "UP") {
      // My BF is higher -> throw away bottom half
      newLeft = mid + 1;
    } else {
      // My BF is lower -> throw away top half
      newRight = mid - 1;
    }

    if (newLeft > newRight) {
      // Search is over
      finishQuiz(newLeft, newRight);
    } else {
      setLeft(newLeft);
      setRight(newRight);
    }
  };

  if (loading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <Loader2 className="w-10 h-10 animate-spin text-emerald-500" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex-1 flex items-center justify-center p-6">
        <div className="bg-red-500/10 text-red-400 p-6 rounded-xl border border-red-500/20 text-center">
          {error}
        </div>
      </div>
    );
  }

  if (submitting) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center">
        <Loader2 className="w-12 h-12 animate-spin text-emerald-500 mb-4" />
        <p className="text-xl font-medium text-emerald-400 animate-pulse">
          Elaborazione stima in corso...
        </p>
      </div>
    );
  }

  const currentImage = catalog[mid];

  return (
    <div className="flex-1 flex flex-col p-6 max-w-5xl mx-auto w-full">
      <div className="text-center mb-10">
        <h2 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-400">
          Guess Up / Down
        </h2>
        <p className="text-neutral-400 mt-2">
          Confronta la tua foto col database. Hai più o meno grasso di questa
          persona?
        </p>
      </div>

      <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-8 items-center justify-center min-h-[500px]">
        {/* User Image Side (placeholder for now since we don't have user image URL returned easily, but we can just say "La tua foto") */}
        <div className="flex flex-col items-center space-y-4">
          <h3 className="text-xl font-medium text-neutral-300">La tua foto</h3>
          <div className="w-full max-w-sm aspect-[3/4] bg-neutral-900 rounded-2xl border-2 border-neutral-800 shadow-2xl flex items-center justify-center overflow-hidden">
            {state?.optimizedImage ? (
              <img
                src={state.optimizedImage}
                alt="Uploaded"
                className="w-full h-full object-cover"
              />
            ) : (
              <p className="text-neutral-600 font-medium">Immagine Originale</p>
            )}
          </div>
        </div>
        {/* Catalog Image Side */}
        <div className="flex flex-col items-center space-y-4">
          <h3 className="text-xl font-medium text-emerald-400">
            Foto del Database
          </h3>
          <div className="relative w-full max-w-sm aspect-[3/4] bg-neutral-900 rounded-2xl border-2 border-emerald-900/50 shadow-[0_0_40px_rgba(16,185,129,0.15)] flex items-center justify-center overflow-hidden">
            <img
              key={currentImage.image_id}
              src={currentImage.storage_key}
              alt="Reference"
              className="w-full h-full object-cover animate-in fade-in zoom-in-95 duration-300"
            />
          </div>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mt-12 mb-8">
        <button
          onClick={() => handleChoice("DOWN")}
          className="w-full sm:w-auto px-8 py-4 bg-neutral-900 hover:bg-neutral-800 border border-neutral-700 hover:border-cyan-500 rounded-xl flex items-center justify-center gap-3 transition-all hover:scale-105"
        >
          <ArrowDown className="w-6 h-6 text-cyan-400" />
          <span className="font-semibold text-lg text-white">Meno Grasso</span>
        </button>
        <button
          onClick={() => handleChoice("UP")}
          className="w-full sm:w-auto px-8 py-4 bg-neutral-900 hover:bg-neutral-800 border border-neutral-700 hover:border-red-500 rounded-xl flex items-center justify-center gap-3 transition-all hover:scale-105"
        >
          <span className="font-semibold text-lg text-white">Più Grasso</span>
          <ArrowUp className="w-6 h-6 text-red-400" />
        </button>
      </div>
    </div>
  );
}
