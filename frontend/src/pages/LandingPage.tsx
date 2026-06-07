import { Link } from "react-router-dom";
import {
  Sparkles,
  Calculator,
  Activity,
  Users,
  ChevronRight,
  TrendingUp,
  ShieldCheck,
  Target,
  Database
} from "lucide-react";

export default function LandingPage() {
  return (
    <div className="flex-1 bg-neutral-950 text-neutral-200 overflow-hidden relative">
      
      {/* Background Gradients */}
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full max-w-6xl h-[600px] bg-emerald-500/10 blur-[120px] rounded-full pointer-events-none" />
      <div className="absolute -top-32 -right-32 w-96 h-96 bg-cyan-500/10 blur-[100px] rounded-full pointer-events-none" />
      
      {/* Hero Section */}
      <section className="relative px-6 pt-32 pb-24 md:pt-48 md:pb-32 max-w-6xl mx-auto flex flex-col items-center text-center">
        
        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-neutral-900/50 border border-neutral-800 backdrop-blur-sm mb-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
          <Sparkles className="w-4 h-4 text-emerald-400" />
          <span className="text-sm font-medium text-neutral-300">Crowd-sourcing & Dati Statistici per il tuo Fitness</span>
        </div>
        
        <h1 className="text-5xl md:text-7xl font-extrabold text-white tracking-tight leading-tight mb-8 animate-in fade-in slide-in-from-bottom-6 duration-700 delay-100">
          Scopri il tuo Body Fat <br className="hidden md:block" />
          con la potenza <span className="text-transparent bg-clip-text bg-gradient-to-r from-emerald-400 to-cyan-400">dei Dati e della Community</span>
        </h1>
        
        <p className="text-lg md:text-xl text-neutral-400 max-w-2xl mb-12 animate-in fade-in slide-in-from-bottom-8 duration-700 delay-200">
          PhysiqueDB è un grande dataset collaborativo per stimare la percentuale di massa grassa tramite calcoli matematici, tracciare i tuoi progressi e sfruttare il parere di migliaia di appassionati per analisi statistiche sempre più accurate.
        </p>
        
        <div className="flex flex-col sm:flex-row items-center gap-4 animate-in fade-in slide-in-from-bottom-10 duration-700 delay-300">
          <Link
            to="/quiz"
            className="group w-full sm:w-auto inline-flex items-center justify-center gap-2 px-8 py-4 rounded-2xl bg-gradient-to-r from-emerald-500 to-cyan-500 text-neutral-950 font-bold text-lg hover:shadow-xl hover:shadow-emerald-500/20 transition-all hover:scale-105 active:scale-95"
          >
            Inizia il Calcolo
            <ChevronRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
          </Link>
          <Link
            to="/login"
            className="group w-full sm:w-auto inline-flex items-center justify-center gap-2 px-8 py-4 rounded-2xl bg-neutral-900 border border-neutral-800 text-white font-bold text-lg hover:bg-neutral-800 transition-all hover:scale-105 active:scale-95"
          >
            Accedi / Iscriviti
          </Link>
        </div>
      </section>

      {/* Features Grid */}
      <section className="relative px-6 py-24 bg-neutral-900/20 border-t border-neutral-900">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-5xl font-bold text-white mb-4">Come Funziona PhysiqueDB?</h2>
            <p className="text-neutral-400 text-lg">Un ecosistema statistico e crowd-sourced per il tracking corporeo.</p>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            {/* Feature 1 */}
            <div className="bg-neutral-950/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-8 hover:-translate-y-2 hover:shadow-2xl hover:border-emerald-500/30 transition-all duration-300 group">
              <div className="w-14 h-14 bg-emerald-500/10 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                <Calculator className="w-7 h-7 text-emerald-400" />
              </div>
              <h3 className="text-xl font-bold text-white mb-3">Calcolo Matematico Rapido</h3>
              <p className="text-neutral-400 leading-relaxed">
                Inserisci pochi dati chiave (altezza, peso, età e livello muscolare). Il nostro modello sfrutta calcoli statistici per fornirti subito una stima di base teorica del tuo Body Fat attuale.
              </p>
            </div>

            {/* Feature 2 */}
            <div className="bg-neutral-950/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-8 hover:-translate-y-2 hover:shadow-2xl hover:border-cyan-500/30 transition-all duration-300 group">
              <div className="w-14 h-14 bg-cyan-500/10 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                <Users className="w-7 h-7 text-cyan-400" />
              </div>
              <h3 className="text-xl font-bold text-white mb-3">La Saggezza del Crowd-Sourcing</h3>
              <p className="text-neutral-400 leading-relaxed">
                Il calcolo teorico non basta da solo. Pubblicando anonimamente la tua foto in Galleria, riceverai i voti visivi degli altri utenti per ottenere un "Consensus" aggregato molto più veritiero.
              </p>
            </div>

            {/* Feature 3 */}
            <div className="bg-neutral-950/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-8 hover:-translate-y-2 hover:shadow-2xl hover:border-emerald-500/30 transition-all duration-300 group">
              <div className="w-14 h-14 bg-emerald-500/10 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                <Database className="w-7 h-7 text-emerald-400" />
              </div>
              <h3 className="text-xl font-bold text-white mb-3">Dataset Statistico</h3>
              <p className="text-neutral-400 leading-relaxed">
                Le tue foto e i dati anonimizzati contribuiscono a costruire uno dei più grandi dataset liberi sui fisici e body fat, consentendo di studiare trend e perfezionare modelli statistici sul fitness.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Info Section */}
      <section className="relative px-6 py-24 max-w-6xl mx-auto">
        <div className="bg-gradient-to-br from-neutral-900 to-neutral-950 border border-neutral-800 rounded-[3rem] p-8 md:p-16 flex flex-col md:flex-row items-center gap-12 overflow-hidden relative shadow-2xl">
          <div className="absolute top-0 right-0 w-64 h-64 bg-cyan-500/5 blur-[80px] rounded-full pointer-events-none" />
          
          <div className="flex-1 space-y-6 z-10">
            <h2 className="text-3xl md:text-4xl font-bold text-white">Privacy Assoluta sui tuoi Dati</h2>
            <p className="text-neutral-400 text-lg leading-relaxed">
              Sappiamo che le foto del tuo fisico sono personali. Le immagini nella Galleria sono completamente disconnesse dalla tua identità reale (niente nome, niente email). Usiamo il crowd-sourcing solo a scopo aggregativo.
            </p>
            <ul className="space-y-4 pt-4">
              <li className="flex items-center gap-3 text-neutral-300 font-medium">
                <ShieldCheck className="w-6 h-6 text-emerald-400" />
                Nessun dato personale esposto nella Galleria Pubblica
              </li>
              <li className="flex items-center gap-3 text-neutral-300 font-medium">
                <Target className="w-6 h-6 text-emerald-400" />
                Controllo totale: elimina immagini e storico in un click
              </li>
              <li className="flex items-center gap-3 text-neutral-300 font-medium">
                <TrendingUp className="w-6 h-6 text-emerald-400" />
                Dashboard privata per il tracciamento sul lungo periodo
              </li>
            </ul>
          </div>

          <div className="flex-1 w-full flex justify-center z-10">
            <div className="w-full max-w-sm aspect-square bg-neutral-900/50 border border-neutral-800 rounded-3xl p-6 shadow-2xl rotate-3 hover:rotate-0 transition-transform duration-500 backdrop-blur-md">
              <div className="w-full h-full bg-neutral-950 rounded-2xl flex flex-col items-center justify-center border border-neutral-800/50 relative overflow-hidden">
                <div className="absolute inset-0 bg-[url('https://www.transparenttextures.com/patterns/carbon-fibre.png')] opacity-20"></div>
                <Activity className="w-16 h-16 text-emerald-400 mb-4 animate-pulse" />
                <div className="text-4xl font-black text-white mb-2">14.5%</div>
                <div className="text-xs text-neutral-500 font-bold tracking-widest uppercase">Media Consensus</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Bottom CTA */}
      <section className="px-6 py-24 text-center">
        <h2 className="text-4xl font-bold text-white mb-8">Unisciti all'indagine statistica collettiva</h2>
        <Link
          to="/quiz"
          className="inline-flex items-center justify-center gap-2 px-10 py-5 rounded-full bg-white text-neutral-950 font-black text-xl hover:bg-neutral-200 transition-all hover:scale-105 active:scale-95 shadow-[0_0_40px_rgba(255,255,255,0.1)] hover:shadow-[0_0_60px_rgba(255,255,255,0.2)]"
        >
          Valuta il tuo Fisico
          <ChevronRight className="w-6 h-6" />
        </Link>
      </section>
      
    </div>
  );
}
