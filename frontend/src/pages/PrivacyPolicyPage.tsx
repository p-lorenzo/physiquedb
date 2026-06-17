export default function PrivacyPolicyPage() {
  return (
    <div className="max-w-4xl mx-auto px-4 py-12 sm:px-6 lg:px-8 text-neutral-200">
      <h1 className="text-3xl font-bold mb-8 bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-400">
        Privacy Policy
      </h1>
      
      <div className="space-y-8 text-neutral-300 leading-relaxed">
        
        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">1. Contesto Operativo del Titolare</h2>
          <p className="mb-2">
            Benvenuto in PhysiqueDB. La tua privacy e la sicurezza dei tuoi dati personali sono di fondamentale importanza per noi. Di seguito trovi le informazioni sul Titolare del Trattamento ai sensi dell'Art. 13 del GDPR:
          </p>
          <ul className="list-disc list-inside space-y-1 ml-2">
            <li><strong>Titolare del Trattamento:</strong> Lorenzo Pesce (operante come persona fisica privata)</li>
            <li><strong>Sede:</strong> Nuvolento (BS), Italia</li>
            <li><strong>Contatto Email:</strong> privacy@physiquedb.com</li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">2. Minimizzazione dei Dati e Assenza di Tracciamento</h2>
          <p className="mb-2">
            PhysiqueDB adotta un approccio <strong>"privacy-by-design"</strong>. Raccogliamo esclusivamente i dati strettamente necessari per il funzionamento del servizio:
          </p>
          <ul className="list-disc list-inside space-y-1 ml-2 mb-4">
            <li><strong>Indirizzo Email:</strong> Necessario esclusivamente per la creazione e la gestione dell'account.</li>
            <li><strong>Immagini Corporee:</strong> Caricate attivamente dall'utente per effettuare l'analisi matematica delle proporzioni.</li>
          </ul>
          <p>
            <strong>Nessun tracciamento o profilazione:</strong> L'applicazione non utilizza cookie di profilazione, non implementa tracker di terze parti (come Google Analytics o Meta Pixel) e non raccoglie dati di navigazione superflui. Gli unici cookie (o token locali) utilizzati sono strettamente <strong>tecnici</strong> e necessari esclusivamente per mantenere attiva la sessione di login in modo sicuro.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">3. Responsabili Esterni del Trattamento (Sub-processors)</h2>
          <p className="mb-2">
            Per offrire il servizio, la nostra infrastruttura si avvale di alcuni servizi cloud altamente sicuri, che agiscono come <strong>Responsabili del Trattamento</strong> per nostro conto:
          </p>
          <ul className="list-disc list-inside space-y-2 ml-2">
            <li>
              <strong>Cloudflare (R2):</strong> Utilizzato come bucket per lo storage criptato e sicuro delle immagini caricate dagli utenti.
            </li>
            <li>
              <strong>Cloudflare API (AI):</strong> Utilizzato per processare le immagini tramite modelli di Intelligenza Artificiale ed estrarre le misurazioni corporee. <em>Importante: le immagini inviate tramite API a Cloudflare NON vengono utilizzate per addestrare i loro modelli AI fondazionali, ma unicamente processate e scartate dopo aver restituito il risultato a PhysiqueDB.</em>
            </li>
            <li>
              <strong>Neon DB:</strong> Utilizzato come database relazionale in cui vengono salvate le email, le password (crittografate in modo irreversibile) e i dati matematici risultanti dalle analisi.
            </li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">4. Trasferimento Dati Extra-UE</h2>
          <p>
            I fornitori di infrastruttura cloud menzionati (Cloudflare e Neon DB) sono aziende con sede negli Stati Uniti. Il trasferimento dei dati al di fuori dello Spazio Economico Europeo (SEE) avviene nel pieno rispetto del GDPR, basandosi sull'adesione di tali fornitori al <strong>Data Privacy Framework (DPF) USA-UE</strong> e/o avvalendosi delle <strong>Clausole Contrattuali Standard (SCC)</strong> approvate dalla Commissione Europea per garantire che i tuoi dati mantengano un livello di protezione equiparabile a quello europeo.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">5. Basi Giuridiche del Trattamento</h2>
          <p className="mb-2">In conformità al GDPR, i tuoi dati vengono trattati seguendo basi giuridiche distinte:</p>
          <ul className="list-disc list-inside space-y-2 ml-2">
            <li>
              <strong>Dati di Account (Email e Password):</strong> La base giuridica è l'<strong>esecuzione di un contratto</strong> (Art. 6(1)(b) GDPR) o l'esecuzione di misure precontrattuali per permetterti l'accesso e l'utilizzo dell'applicazione.
            </li>
            <li>
              <strong>Immagini (Dati Sensibili/Biometrici):</strong> Trattandosi di dati che possono rivelare informazioni sanitarie o fisiche, il trattamento avviene esclusivamente tramite il tuo <strong>consenso esplicito</strong> (Art. 9(2)(a) GDPR). Fornendo le immagini, autorizzi PhysiqueDB a elaborarle per fornirti il servizio richiesto.
            </li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold text-white mb-3 border-b border-neutral-800 pb-2">6. I Tuoi Diritti (Art. 15-22 GDPR)</h2>
          <p className="mb-2">Hai il pieno controllo sui tuoi dati personali. In qualsiasi momento, puoi esercitare i seguenti diritti:</p>
          <ul className="list-disc list-inside space-y-1 ml-2">
            <li><strong>Diritto di Accesso:</strong> Richiedere la conferma del trattamento dei tuoi dati e ottenerne una copia.</li>
            <li><strong>Diritto di Rettifica:</strong> Correggere dati personali inesatti o incompleti.</li>
            <li><strong>Diritto alla Cancellazione ("Diritto all'Oblio"):</strong> Richiedere la rimozione permanente del tuo account e di tutti i dati e le immagini associati.</li>
            <li><strong>Diritto di Limitazione:</strong> Richiedere di limitare il trattamento dei dati in casi specifici.</li>
            <li><strong>Diritto alla Portabilità:</strong> Ricevere i tuoi dati (inclusi i risultati delle misurazioni) in un formato strutturato e leggibile da dispositivo automatico, e trasferirli a un altro titolare.</li>
            <li><strong>Revoca del Consenso:</strong> Revocare il consenso al trattamento dei dati biometrici in qualsiasi momento (senza pregiudicare la liceità del trattamento effettuato prima della revoca).</li>
            <li><strong>Diritto di Reclamo:</strong> Proporre esplicito reclamo all'autorità di controllo competente (il <em>Garante per la Protezione dei Dati Personali</em> in Italia).</li>
          </ul>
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
