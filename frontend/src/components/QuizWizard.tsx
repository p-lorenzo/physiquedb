import { useState, useCallback } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { Slider } from "@/components/ui/slider";

// ── Constants ──────────────────────────────────────────
const TOTAL_STEPS = 10;
const PLACEHOLDER_IMAGE =
  "https://placehold.co/400x520/1a1a2e/e0e0e0?text=Physique+Reference&font=Inter";

// ── Types ──────────────────────────────────────────────
interface QuizState {
  currentStep: number;
  bfMin: number;
  bfMax: number;
  isComplete: boolean;
}

// ── Component ──────────────────────────────────────────

/**
 * QuizWizard — Body Fat Estimate Wizard
 *
 * Implements an adaptive binary search through a pool of reference
 * physique images. The user compares their body to the displayed
 * image and clicks "Più magro" or "Più grasso" to narrow the
 * BF% estimate range.
 */
export function QuizWizard() {
  const [quiz, setQuiz] = useState<QuizState>({
    currentStep: 1,
    bfMin: 4,
    bfMax: 40,
    isComplete: false,
  });

  const currentBfTarget = (quiz.bfMin + quiz.bfMax) / 2;
  const progressPercent = (quiz.currentStep / TOTAL_STEPS) * 100;

  const handleChoice = useCallback(
    (choice: "leaner" | "fatter") => {
      setQuiz((prev) => {
        const midpoint = (prev.bfMin + prev.bfMax) / 2;
        const nextStep = prev.currentStep + 1;

        const newState: QuizState =
          choice === "leaner"
            ? { ...prev, bfMax: midpoint, currentStep: nextStep }
            : { ...prev, bfMin: midpoint, currentStep: nextStep };

        if (nextStep > TOTAL_STEPS) {
          return { ...newState, isComplete: true };
        }
        return newState;
      });
    },
    []
  );

  const handleReset = useCallback(() => {
    setQuiz({ currentStep: 1, bfMin: 4, bfMax: 40, isComplete: false });
  }, []);

  // ── Result View ────────────────────────────────────
  if (quiz.isComplete) {
    const finalEstimate = ((quiz.bfMin + quiz.bfMax) / 2).toFixed(1);
    return (
      <div className="flex min-h-screen items-center justify-center bg-background p-4">
        <Card className="w-full max-w-md text-center">
          <CardHeader>
            <CardTitle className="text-2xl">Risultato</CardTitle>
            <CardDescription>
              La tua stima di Body Fat
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="text-6xl font-bold tracking-tight text-primary">
              {finalEstimate}%
            </div>
            <p className="text-sm text-muted-foreground">
              Range finale: {quiz.bfMin.toFixed(1)}% – {quiz.bfMax.toFixed(1)}%
            </p>
          </CardContent>
          <CardFooter className="justify-center">
            <Button onClick={handleReset} variant="outline" size="lg">
              Rifai il Quiz
            </Button>
          </CardFooter>
        </Card>
      </div>
    );
  }

  // ── Quiz Step View ─────────────────────────────────
  return (
    <div className="flex min-h-screen items-center justify-center bg-background p-4">
      <div className="w-full max-w-lg space-y-6">
        {/* ── Progress indicator ──────────────────── */}
        <div className="space-y-2">
          <div className="flex items-center justify-between text-sm text-muted-foreground">
            <span>
              Step {quiz.currentStep} / {TOTAL_STEPS}
            </span>
            <span>
              BF target: {currentBfTarget.toFixed(1)}%
            </span>
          </div>
          <Progress value={progressPercent} className="h-2" />
        </div>

        {/* ── Image comparison card ───────────────── */}
        <Card className="overflow-hidden">
          <CardHeader className="pb-2">
            <CardTitle className="text-lg">
              Confronta il tuo fisico
            </CardTitle>
            <CardDescription>
              Questa immagine rappresenta circa{" "}
              <strong>{currentBfTarget.toFixed(1)}% BF</strong>. Il tuo
              corpo ha più o meno grasso di così?
            </CardDescription>
          </CardHeader>
          <CardContent className="flex justify-center p-4">
            <div className="relative aspect-[3/4] w-full max-w-xs overflow-hidden rounded-lg bg-muted">
              <img
                src={PLACEHOLDER_IMAGE}
                alt={`Fisico di riferimento a ${currentBfTarget.toFixed(1)}% body fat`}
                className="h-full w-full object-cover"
                loading="eager"
              />
              {/* ── BF% overlay badge ──────────────── */}
              <div className="absolute bottom-3 left-3 rounded-md bg-black/70 px-3 py-1.5 text-sm font-semibold text-white backdrop-blur-sm">
                ~{currentBfTarget.toFixed(1)}% BF
              </div>
            </div>
          </CardContent>

          {/* ── Manual BF slider (optional tuning) ── */}
          <div className="px-6 pb-2">
            <div className="flex items-center justify-between text-xs text-muted-foreground mb-1">
              <span>{quiz.bfMin.toFixed(0)}%</span>
              <span className="font-medium text-foreground">
                Range corrente
              </span>
              <span>{quiz.bfMax.toFixed(0)}%</span>
            </div>
            <Slider
              value={[currentBfTarget]}
              min={quiz.bfMin}
              max={quiz.bfMax}
              step={0.5}
              disabled
              className="pointer-events-none opacity-60"
            />
          </div>

          {/* ── Choice buttons ────────────────────── */}
          <CardFooter className="grid grid-cols-2 gap-4 pt-4">
            <Button
              variant="outline"
              size="lg"
              onClick={() => handleChoice("leaner")}
              className="text-base"
            >
              ← Più magro
            </Button>
            <Button
              size="lg"
              onClick={() => handleChoice("fatter")}
              className="text-base"
            >
              Più grasso →
            </Button>
          </CardFooter>
        </Card>

        {/* ── Step info ───────────────────────────── */}
        <p className="text-center text-xs text-muted-foreground">
          L'algoritmo converge su una stima precisa in {TOTAL_STEPS} passaggi
          tramite ricerca binaria adattiva.
        </p>
      </div>
    </div>
  );
}
