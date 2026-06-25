import { Link } from "react-router-dom";
import { Coffee, Shield, TriangleAlert } from "lucide-react";

export default function Footer() {
  return (
    <footer className="border-t border-neutral-900 bg-neutral-950 mt-auto">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          
          {/* Credits */}
          <div className="flex flex-col gap-3">
            <h3 className="text-lg font-semibold text-neutral-200">PhysiqueDB</h3>
            <p className="text-sm text-neutral-400">
              Realizzata con ❤️ da Lorenzo Pesce
            </p>
            <div className="flex items-center gap-4 mt-2">
              <a 
                href="https://github.com/p-lorenzo/" 
                target="_blank" 
                rel="noopener noreferrer"
                className="text-neutral-400 hover:text-white transition-colors flex items-center gap-2"
              >
                <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5"><path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"></path><path d="M9 18c-4.51 2-5-2-7-2"></path></svg>
                <span className="sr-only">GitHub</span>
              </a>
              <a 
                href="https://www.linkedin.com/in/p-lorenzo/" 
                target="_blank" 
                rel="noopener noreferrer"
                className="text-neutral-400 hover:text-blue-400 transition-colors flex items-center gap-2"
              >
                <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"></path><rect width="4" height="12" x="2" y="9"></rect><circle cx="4" cy="4" r="2"></circle></svg>
                <span className="sr-only">LinkedIn</span>
              </a>
            </div>
            <a
              href="https://ko-fi.com/lorenzopesce"
              target="_blank"
              rel="noopener noreferrer"
              className="mt-2 inline-flex w-fit items-center gap-2 rounded-lg border border-pink-400/30 bg-gradient-to-r from-pink-500/15 via-amber-400/15 to-cyan-400/15 px-4 py-2 text-sm font-semibold text-neutral-100 shadow-sm shadow-pink-500/10 transition-all hover:-translate-y-0.5 hover:border-pink-300/60 hover:text-white hover:shadow-pink-500/20 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-pink-300"
              aria-label="Supporta Lorenzo Pesce su Ko-fi"
            >
              <span aria-hidden="true">☕</span>
              <Coffee className="h-4 w-4 text-amber-300" />
              <span>Buy me a coffee</span>
              <span aria-hidden="true">💖</span>
            </a>
          </div>

          {/* Links */}
          <div className="flex flex-col gap-3">
            <h3 className="text-lg font-semibold text-neutral-200">Link Utili</h3>
            <Link 
              to="/privacy" 
              className="text-sm text-neutral-400 hover:text-emerald-400 transition-colors flex items-center gap-2"
            >
              <Shield className="w-4 h-4" />
              Privacy Policy & GDPR
            </Link>
          </div>

          {/* Disclaimer */}
          <div className="flex flex-col gap-3">
            <h3 className="text-lg font-semibold text-neutral-200 flex items-center gap-2">
              <TriangleAlert className="w-5 h-5 text-amber-500" />
              Disclaimer Medico
            </h3>
            <p className="text-xs text-neutral-400 leading-relaxed">
              Questa applicazione non fornisce diagnosi sanitarie o mediche. Le stime fornite sono calcolate matematicamente e non hanno fondamento scientifico o validità medica. Per qualsiasi dubbio sulla propria salute, consultare un medico professionista.
            </p>
          </div>

        </div>
        
        <div className="mt-8 pt-6 border-t border-neutral-900 text-center text-xs text-neutral-500">
          &copy; {new Date().getFullYear()} PhysiqueDB. Tutti i diritti riservati.
        </div>
      </div>
    </footer>
  );
}
