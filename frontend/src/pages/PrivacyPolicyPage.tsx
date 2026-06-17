export default function PrivacyPolicyPage() {
  return (
    <div className="max-w-4xl mx-auto px-4 py-12 sm:px-6 lg:px-8 text-neutral-200">
      <h1 className="text-3xl font-bold mb-8 bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-400">
        Privacy Policy
      </h1>
      
      <div className="space-y-8 text-neutral-300 leading-relaxed">
        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">1. Introduzione</h2>
          <p>
            Benvenuto in PhysiqueDB. La tua privacy e la sicurezza dei tuoi dati personali sono di fondamentale importanza per noi. Questa Privacy Policy spiega come raccogliamo, utilizziamo, divulghiamo e proteggiamo le tue informazioni quando visiti e utilizzi la nostra applicazione web.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">2. Dati Sensibili e Immagini</h2>
          <p>
            Al fine di fornire il nostro servizio, raccogliamo e processiamo le immagini corporee da te caricate. 
            Questi dati sono considerati <strong>dati biometrici o sanitari</strong> (ai sensi del GDPR) e pertanto li trattiamo con la massima attenzione e sicurezza.
          </p>
          <ul className="list-disc list-inside mt-2 space-y-1 ml-2">
            <li>Le immagini originali vengono processate tramite modelli di intelligenza artificiale per estrarre misure corporee.</li>
            <li>Ci impegniamo a conservare queste immagini in server sicuri.</li>
            <li>Le immagini non vengono condivise con terze parti non autorizzate.</li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">3. Finalità del Trattamento</h2>
          <p>Utilizziamo i tuoi dati esclusivamente per le seguenti finalità:</p>
          <ul className="list-disc list-inside mt-2 space-y-1 ml-2">
            <li>Analizzare le immagini corporee per fornire stime matematiche relative alle tue proporzioni (senza alcuna validità medica).</li>
            <li>Permetterti di monitorare e storicizzare i tuoi progressi nel tempo tramite la dashboard e la galleria.</li>
            <li>Migliorare e ottimizzare l'esperienza utente sulla piattaforma.</li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">4. Conservazione dei Dati</h2>
          <p>
            Conserviamo i tuoi dati personali, incluse le immagini e i risultati delle analisi, per il tempo strettamente necessario a fornire i servizi richiesti o fino alla richiesta di cancellazione del tuo account. Una volta cancellato l'account, tutti i dati sensibili e le immagini ad esso associati verranno rimossi permanentemente dai nostri sistemi, salvo ove diversamente richiesto da obblighi di legge.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">5. Base Giuridica del Trattamento (GDPR)</h2>
          <p>
            Il trattamento dei tuoi dati personali, in particolare dei dati sensibili/biometrici (immagini del corpo), si basa sul tuo <strong>consenso esplicito</strong> (Art. 9(2)(a) GDPR). Fornendo le tue immagini e accettando i termini del servizio, acconsenti al trattamento per le finalità indicate.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">6. I Tuoi Diritti</h2>
          <p>Ai sensi del Regolamento Generale sulla Protezione dei Dati (GDPR), hai il diritto di:</p>
          <ul className="list-disc list-inside mt-2 space-y-1 ml-2">
            <li>Accedere ai tuoi dati personali e richiederne una copia.</li>
            <li>Richiedere la rettifica di dati inesatti o incompleti.</li>
            <li>Richiedere la cancellazione dei tuoi dati ("diritto all'oblio").</li>
            <li>Revocare il consenso in qualsiasi momento (senza pregiudicare la liceità del trattamento basata sul consenso prestato prima della revoca).</li>
            <li>Opporti al trattamento o richiederne la limitazione.</li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">7. Sicurezza dei Dati</h2>
          <p>
            Adottiamo misure tecniche e organizzative adeguate per proteggere i tuoi dati personali da accessi non autorizzati, perdita o alterazione, in conformità con i più recenti standard di sicurezza informatica.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">8. Contatti</h2>
          <p>
            Per qualsiasi domanda riguardo questa Privacy Policy o per esercitare i tuoi diritti, puoi contattare il responsabile del trattamento dei dati o lo sviluppatore (Lorenzo Pesce) tramite i link presenti nel footer.
          </p>
        </section>

        <div className="mt-12 p-4 bg-neutral-900 border border-neutral-800 rounded-lg text-sm text-neutral-400">
          <p className="font-semibold text-amber-500 mb-2">Disclaimer Medico Importante</p>
          <p>
            PhysiqueDB è un'applicazione puramente a scopo informativo e matematico. I risultati forniti derivano da stime e algoritmi che non hanno fondamento scientifico né validità clinica. Non stiamo effettuando diagnosi sanitarie o mediche. Per qualsiasi necessità o preoccupazione legata alla salute e al benessere fisico, si prega di consultare personale medico o sanitario qualificato.
          </p>
        </div>
      </div>
    </div>
  );
}
