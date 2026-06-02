import { useEffect, useState } from "react";
import { useParams, useLocation } from "react-router-dom";
import { Sparkles, Mail } from "lucide-react";
import axios from "axios";

export default function ResultPage() {
  const { imageId } = useParams<{ imageId: string }>();
  const location = useLocation();
  const [bfValue, setBfValue] = useState<number | null>(null);

  const [displayBf, setDisplayBf] = useState(0);
  const targetBf = location.state?.estimatedBf || 15.0; // fallback

  useEffect(() => {
    // Wow effect: count up to targetBf
    const duration = 2000;
    const steps = 60;
    const stepTime = duration / steps;
    const increment = targetBf / steps;
    
    let current = 0;
    const timer = setInterval(() => {
      current += increment;
      if (current >= targetBf) {
        current = targetBf;
        clearInterval(timer);
      }
      setDisplayBf(current);
    }, stepTime);
    
    return () => clearInterval(timer);
  }, [targetBf]);

  return (
    <div className="flex-1 flex items-center justify-center p-6 bg-gradient-to-br from-neutral-950 via-emerald-950/20 to-neutral-950">
      <div className="max-w-2xl w-full flex flex-col items-center text-center space-y-8">
        
        <div className="inline-flex items-center justify-center p-4 bg-emerald-500/10 rounded-full mb-4">
          <Sparkles className="w-12 h-12 text-emerald-400" />
        </div>
        
        <h1 className="text-4xl md:text-5xl font-bold text-white">
          La tua Stima Body Fat
        </h1>
        
        <div className="relative">
          <div className="absolute inset-0 bg-emerald-500 blur-3xl opacity-20 rounded-full"></div>
          <div className="relative text-8xl md:text-9xl font-black bg-clip-text text-transparent bg-gradient-to-br from-white to-neutral-400 tabular-nums">
            {displayBf.toFixed(1)}%
          </div>
        </div>
        
        <p className="text-xl text-neutral-300 max-w-lg mt-8">
          Questa è una stima basata sul confronto visivo e sui tuoi dati antropometrici.
        </p>

        <div className="mt-12 bg-neutral-900/50 backdrop-blur-xl border border-neutral-800 rounded-2xl p-8 max-w-lg w-full">
          <div className="flex items-center justify-center gap-4 mb-4 text-emerald-400">
            <Mail className="w-8 h-8" />
          </div>
          <h2 className="text-2xl font-bold text-white mb-2">Non perdere i tuoi progressi</h2>
          <p className="text-neutral-400">
            Abbiamo inviato un'email all'indirizzo che hai inserito. Clicca sul link nell'email per impostare la tua password, salvare questo risultato nel tuo profilo e continuare a tracciare il tuo fisico!
          </p>
        </div>
        
      </div>
    </div>
  );
}
