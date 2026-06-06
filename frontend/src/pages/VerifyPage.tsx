import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Lock, CheckCircle2, ChevronRight, Loader2 } from "lucide-react";
import api from "@/lib/api";
import { useAuthStore } from "@/lib/authStore";
import axios from "axios";

export default function VerifyPage() {
  const [searchParams] = useSearchParams();
  const token = searchParams.get("token");
  const login = useAuthStore((state) => state.login);
  
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);

  if (!token) {
    return (
      <div className="flex-1 flex items-center justify-center p-6">
        <div className="bg-red-500/10 text-red-400 p-6 rounded-xl border border-red-500/20 text-center max-w-md w-full">
          Token mancante o non valido. Verifica il link nella tua email.
        </div>
      </div>
    );
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (password !== confirmPassword) {
      setError("Le password non coincidono.");
      return;
    }
    if (password.length < 8) {
      setError("La password deve essere di almeno 8 caratteri.");
      return;
    }
    
    setIsLoading(true);
    setError("");
    
    try {
      // 1. Activate the user via verification token
      const activateRes = await api.post("/api/auth/activate", {
        token: token,
        password: password
      });
      
      const activatedUser = activateRes.data;
      
      // 2. Perform auto-login to create a session immediately
      await login(activatedUser.email, password);
      
      setSuccess(true);
    } catch (err: unknown) {
      console.error(err);
      if (axios.isAxiosError(err)) {
        setError(err.response?.data?.detail || "Errore durante l'attivazione. Il token potrebbe essere scaduto.");
      } else {
        setError("Errore sconosciuto durante l'attivazione.");
      }
    } finally {
      setIsLoading(false);
    }
  };

  if (success) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center p-6 bg-gradient-to-br from-neutral-950 via-neutral-900 to-neutral-950">
        <div className="max-w-md w-full bg-neutral-900/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-8 shadow-2xl text-center">
          <div className="inline-flex items-center justify-center p-4 bg-emerald-500/10 rounded-full mb-6">
            <CheckCircle2 className="w-16 h-16 text-emerald-400" />
          </div>
          <h2 className="text-3xl font-bold text-white mb-2">Account Attivato!</h2>
          <p className="text-neutral-400 mb-8">
            La tua registrazione è completa ed è stato effettuato l'accesso automatico. Ora puoi accedere alla tua dashboard personale e visualizzare la tua stima del Body Fat.
          </p>
          <a href="/dashboard" className="inline-flex items-center justify-center gap-2 px-6 py-3 bg-emerald-500 hover:bg-emerald-600 text-white rounded-xl font-medium transition-colors w-full">
            Vai alla Dashboard <ChevronRight className="w-5 h-5" />
          </a>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col items-center justify-center p-6 bg-gradient-to-br from-neutral-950 via-neutral-900 to-neutral-950">
      <div className="max-w-md w-full bg-neutral-900/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-8 shadow-2xl">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-400">
            Completamento
          </h1>
          <p className="text-neutral-400 mt-2">Imposta la tua password per completare l'account e salvare il tuo Body Fat.</p>
        </div>
        
        {error && (
          <div className="mb-6 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm text-center">
            {error}
          </div>
        )}
        
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-4">
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                <Lock className="w-3.5 h-3.5" /> Password
              </label>
              <input 
                required type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500/50 text-white"
                placeholder="Almeno 8 caratteri"
              />
            </div>
            
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                <Lock className="w-3.5 h-3.5" /> Conferma Password
              </label>
              <input 
                required type="password" value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)}
                className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500/50 text-white"
                placeholder="Ripeti la password"
              />
            </div>
          </div>

          <button 
            type="submit" 
            disabled={isLoading}
            className="w-full relative group overflow-hidden rounded-xl p-[1px]"
          >
            <span className="absolute inset-0 bg-gradient-to-r from-emerald-500 to-cyan-500 opacity-70 group-hover:opacity-100 transition-opacity"></span>
            <div className="relative flex items-center justify-center gap-2 bg-neutral-950/80 backdrop-blur-sm px-6 py-4 rounded-xl text-white font-medium transition-colors group-hover:bg-transparent">
              {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : "Attiva Account"}
              {!isLoading && <ChevronRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />}
            </div>
          </button>
        </form>
      </div>
    </div>
  );
}

