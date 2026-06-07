import { Link } from "react-router-dom";
import {
  Sparkles,
  Camera,
  Activity,
  Users,
  ChevronRight,
  TrendingUp,
  ShieldCheck,
  Target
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
          <span className="text-sm font-medium text-neutral-300">L'Intelligenza Artificiale incontra il Fitness</span>
        </div>
        
        <h1 className="text-5xl md:text-7xl font-extrabold text-white tracking-tight leading-tight mb-8 animate-in fade-in slide-in-from-bottom-6 duration-700 delay-100">
          Scopri il tuo Body Fat <br className="hidden md:block" />
          con la potenza <span className="text-transparent bg-clip-text bg-gradient-to-r from-emerald-400 to-cyan-400">dell'IA e della Community</span>
        </h1>
        
        <p className="text-lg md:text-xl text-neutral-400 max-w-2xl mb-12 animate-in fade-in slide-in-from-bottom-8 duration-700 delay-200">
          PhysiqueDB è la piattaforma definitiva per stimare la tua percentuale di massa grassa, tracciare i tuoi progressi fisici e confrontarti anonimamente con migliaia di appassionati.
        </p>
        
        <div className="flex flex-col sm:flex-row items-center gap-4 animate-in fade-in slide-in-from-bottom-10 duration-700 delay-300">
          <Link
            to="/quiz"
            className="group w-full sm:w-auto inline-flex items-center justify-center gap-2 px-8 py-4 rounded-2xl bg-gradient-to-r from-emerald-500 to-cyan-500 text-neutral-950 font-bold text-lg hover:shadow-xl hover:shadow-emerald-500/20 transition-all hover:scale-105 active:scale-95"
          >
            Fai il Quiz Ora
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
            <p className="text-neutral-400 text-lg">Un ecosistema completo per il tracciamento della tua composizione corporea.</p>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            {/* Feature 1 */}
            <div className="bg-neutral-950/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-8 hover:-translate-y-2 hover:shadow-2xl hover:border-emerald-500/30 transition-all duration-300 group">
              <div className="w-14 h-14 bg-emerald-500/10 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                <Camera className="w-7 h-7 text-emerald-400" />
              </div>
              <h3 className="text-xl font-bold text-white mb-3">AI Quiz Istantaneo</h3>
              <p className="text-neutral-400 leading-relaxed">
                Carica una tua foto frontale e inserisci pochi dati (altezza, peso, età). Il nostro algoritmo IA analizzerà l'immagine restituendoti una stima accurata del tuo Body Fat in pochi secondi.
              </p>
            </div>

            {/* Feature 2 */}
            <div className="bg-neutral-950/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-8 hover:-translate-y-2 hover:shadow-2xl hover:cyan-500/30 hover:border-cyan-500/30 transition-all duration-300 group">
              <div className="w-14 h-14 bg-cyan-500/10 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                <Users className="w-7 h-7 text-cyan-400" />
              </div>
              <h3 className="text-xl font-bold text-white mb-3">Saggezza della Community</h3>
              <p className="text-neutral-400 leading-relaxed">
                Nessuna IA è perfetta da sola. Accedi alla Galleria pubblica e ricevi i voti di altri utenti. Scopri la stima "Consensus" calcolata dinamicamente su una base di centinaia di pareri esperti.
              </p>
            </div>

            {/* Feature 3 */}
            <div className="bg-neutral-950/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-8 hover:-translate-y-2 hover:shadow-2xl hover:border-emerald-500/30 transition-all duration-300 group">
              <div className="w-14 h-14 bg-emerald-500/10 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                <TrendingUp className="w-7 h-7 text-emerald-400" />
              </div>
              <h3 className="text-xl font-bold text-white mb-3">Dashboard Progressi</h3>
              <p className="text-neutral-400 leading-relaxed">
                Mantieni uno storico visivo e matematico di tutte le tue stime nel tempo. Osserva come il tuo fisico cambia e traccia il tuo percorso verso i tuoi obiettivi di composizione corporea.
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
            <h2 className="text-3xl md:text-4xl font-bold text-white">Privacy e Anonimato al Primo Posto</h2>
            <p className="text-neutral-400 text-lg leading-relaxed">
              Sappiamo che le foto del tuo fisico sono personali. Nella Galleria di PhysiqueDB i volti possono essere tagliati, e <strong>le immagini sono completamente disconnesse dal tuo nome o dalla tua email</strong>. Gli altri utenti possono votare la tua % di massa grassa, ma nessuno saprà che sei tu.
            </p>
            <ul className="space-y-4 pt-4">
              <li className="flex items-center gap-3 text-neutral-300 font-medium">
                <ShieldCheck className="w-6 h-6 text-emerald-400" />
                Nessun dato personale esposto nella Galleria
              </li>
              <li className="flex items-center gap-3 text-neutral-300 font-medium">
                <Target className="w-6 h-6 text-emerald-400" />
                Controllo totale: cancella le tue foto in un click
              </li>
              <li className="flex items-center gap-3 text-neutral-300 font-medium">
                <Activity className="w-6 h-6 text-emerald-400" />
                Voti aggregati per combattere bias e errori
              </li>
            </ul>
          </div>

          <div className="flex-1 w-full flex justify-center z-10">
            <div className="w-full max-w-sm aspect-square bg-neutral-900/50 border border-neutral-800 rounded-3xl p-6 shadow-2xl rotate-3 hover:rotate-0 transition-transform duration-500 backdrop-blur-md">
              <div className="w-full h-full bg-neutral-950 rounded-2xl flex flex-col items-center justify-center border border-neutral-800/50 relative overflow-hidden">
                <div className="absolute inset-0 bg-[url('https://www.transparenttextures.com/patterns/carbon-fibre.png')] opacity-20"></div>
                <Activity className="w-16 h-16 text-emerald-400 mb-4 animate-pulse" />
                <div className="text-4xl font-black text-white mb-2">14.5%</div>
                <div className="text-xs text-neutral-500 font-bold tracking-widest uppercase">Body Fat Stimato</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Bottom CTA */}
      <section className="px-6 py-24 text-center">
        <h2 className="text-4xl font-bold text-white mb-8">Pronto a scoprire la verità sul tuo fisico?</h2>
        <Link
          to="/quiz"
          className="inline-flex items-center justify-center gap-2 px-10 py-5 rounded-full bg-white text-neutral-950 font-black text-xl hover:bg-neutral-200 transition-all hover:scale-105 active:scale-95 shadow-[0_0_40px_rgba(255,255,255,0.1)] hover:shadow-[0_0_60px_rgba(255,255,255,0.2)]"
        >
          Inizia Subito
          <ChevronRight className="w-6 h-6" />
        </Link>
      </section>
      
    </div>
  );
}
