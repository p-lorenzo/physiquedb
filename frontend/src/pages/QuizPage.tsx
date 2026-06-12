import { useState, useEffect, useMemo } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { ArrowDown, ArrowUp, Loader2 } from "lucide-react";
import api from "@/lib/api";
import { useTranslation } from "react-i18next";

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
  const { t } = useTranslation();

  const state = location.state as {
    onboardingData: OnboardingData;
    optimizedImage: string;
  } | null;

  const [catalog, setCatalog] = useState<CatalogImage[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  // Continuous Binary Search State
  const maxSteps = Number(import.meta.env.VITE_QUIZ_TOTAL_STEPS) || 10;
  const [step, setStep] = useState(1);
  const [bfMin, setBfMin] = useState(0);
  const [bfMax, setBfMax] = useState(0);
  const [seenImageIds, setSeenImageIds] = useState<Set<string>>(new Set());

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
          setError(t("ui.quiz.noImages"));
        } else {
          setCatalog(data);
          setBfMin(data[0].bf_value);
          setBfMax(data[data.length - 1].bf_value);
          setStep(1);
        }
      } catch (err) {
        console.error(err);
        setError(t("ui.quiz.loadError"));
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [state, navigate, t]);

  const midBf = useMemo(() => (bfMin + bfMax) / 2, [bfMin, bfMax]);

  const currentImage = useMemo(() => {
    if (catalog.length === 0) return null;
    
    const unseenImages = catalog.filter((img) => !seenImageIds.has(img.image_id));
    const pool = unseenImages.length > 0 ? unseenImages : catalog;
    
    return pool.reduce((prev, curr) => {
      return Math.abs(curr.bf_value - midBf) < Math.abs(prev.bf_value - midBf) ? curr : prev;
    });
  }, [catalog, midBf, seenImageIds]);

  const finishQuiz = async (finalBf: number) => {
    if (!state) return;
    setSubmitting(true);
    try {
      const estimatedBf = finalBf;
      // Submit everything atomically
      const res = await api.post(`/api/quiz/complete`, {
        ...state.onboardingData,
        image_base64: state.optimizedImage,
        bf_value: estimatedBf,
      });

      navigate(`/result/${res.data.image_id}`, { state: { estimatedBf } });
    } catch (err) {
      console.error(err);
      setError(t("ui.quiz.saveError"));
      setSubmitting(false);
    }
  };

  const handleChoice = (choice: "UP" | "DOWN" | "UNSURE") => {
    if (currentImage) {
      setSeenImageIds((prev) => new Set(prev).add(currentImage.image_id));
    }

    let newBfMin = bfMin;
    let newBfMax = bfMax;

    if (choice === "UP") {
      // My BF is higher -> throw away bottom half
      newBfMin = midBf;
    } else if (choice === "DOWN") {
      // My BF is lower -> throw away top half
      newBfMax = midBf;
    } else if (choice === "UNSURE") {
      // Unsure -> narrow range around mid by half
      const quarter = (bfMax - bfMin) / 4;
      newBfMin = bfMin + quarter;
      newBfMax = bfMax - quarter;
    }

    if (step >= maxSteps) {
      finishQuiz((newBfMin + newBfMax) / 2);
    } else {
      setBfMin(newBfMin);
      setBfMax(newBfMax);
      setStep(step + 1);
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
          {t("ui.quiz.processing")}
        </p>
      </div>
    );
  }

  if (!currentImage) {
    return null;
  }

  return (
    <div className="flex-1 flex flex-col p-6 max-w-5xl mx-auto w-full">
      <div className="text-center mb-10">
        <h2 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-400">
          {t("ui.quiz.title")}
        </h2>
        <p className="text-neutral-400 mt-2">
          {t("ui.quiz.subtitle")}
        </p>
      </div>

      <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-8 items-center justify-center min-h-[500px]">
        {/* User Image Side (placeholder for now since we don't have user image URL returned easily, but we can just say "La tua foto") */}
        <div className="flex flex-col items-center space-y-4">
          <h3 className="text-xl font-medium text-neutral-300">{t("ui.quiz.yourPhoto")}</h3>
          <div className="w-full max-w-sm aspect-[3/4] bg-neutral-900 rounded-2xl border-2 border-neutral-800 shadow-2xl flex items-center justify-center overflow-hidden">
            {state?.optimizedImage ? (
              <img
                src={state.optimizedImage}
                alt="Uploaded"
                className="w-full h-full object-cover"
              />
            ) : (
              <p className="text-neutral-600 font-medium">{t("ui.quiz.originalImage")}</p>
            )}
          </div>
        </div>
        {/* Catalog Image Side */}
        <div className="flex flex-col items-center space-y-4">
          <h3 className="text-xl font-medium text-emerald-400">
            {t("ui.quiz.dbPhoto")}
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
          <span className="font-semibold text-lg text-white">{t("ui.quiz.lessFat")}</span>
        </button>
        <button
          onClick={() => handleChoice("UNSURE")}
          className="w-full sm:w-auto px-8 py-4 bg-neutral-900 hover:bg-neutral-800 border border-neutral-700 hover:border-emerald-500 rounded-xl flex items-center justify-center gap-3 transition-all hover:scale-105"
        >
          <span className="font-semibold text-lg text-white">{t("ui.quiz.unsure")}</span>
        </button>
        <button
          onClick={() => handleChoice("UP")}
          className="w-full sm:w-auto px-8 py-4 bg-neutral-900 hover:bg-neutral-800 border border-neutral-700 hover:border-red-500 rounded-xl flex items-center justify-center gap-3 transition-all hover:scale-105"
        >
          <span className="font-semibold text-lg text-white">{t("ui.quiz.moreFat")}</span>
          <ArrowUp className="w-6 h-6 text-red-400" />
        </button>
      </div>
    </div>
  );
}
