import json

def update_json(filepath, new_data):
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Merge new_data into data
    for key, val in new_data.items():
        if isinstance(val, dict) and key in data:
            data[key].update(val)
        else:
            data[key] = val
            
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

en_additions = {
  "ui": {
    "landing": {
      "heroTag": "Crowd-sourcing & Statistical Data for your Fitness",
      "heroTitle1": "Discover your Body Fat",
      "heroTitle2": "with the power of Data and Community",
      "heroSubtitle": "PhysiqueDB is a large collaborative dataset to estimate your body fat percentage through mathematical calculations, track your progress, and leverage the opinion of thousands of enthusiasts for increasingly accurate statistical analysis.",
      "startCalc": "Start Calculation",
      "loginSignup": "Login / Sign up",
      "howItWorks": "How does PhysiqueDB Work?",
      "howItWorksSub": "A statistical and crowd-sourced ecosystem for body tracking.",
      "feat1Title": "Quick Mathematical Calculation",
      "feat1Desc": "Enter a few key metrics (height, weight, age, and muscle level). Our model uses statistical calculations to immediately provide a theoretical baseline estimate of your current Body Fat.",
      "feat2Title": "The Wisdom of Crowd-Sourcing",
      "feat2Desc": "Theoretical calculation is not enough. By anonymously publishing your photo in the Gallery, you will receive visual votes from other users to obtain a much more truthful aggregated Consensus.",
      "feat3Title": "Statistical Dataset",
      "feat3Desc": "Your photos and anonymized data contribute to building one of the largest free datasets on physiques and body fat, allowing the study of trends and refining statistical models on fitness.",
      "privacyTitle": "Absolute Privacy on your Data",
      "privacyDesc": "We know photos of your physique are personal. Images in the Gallery are completely disconnected from your real identity (no name, no email). We use crowd-sourcing for aggregation purposes only.",
      "priv1": "No personal data exposed in the Public Gallery",
      "priv2": "Total control: delete images and history in one click",
      "priv3": "Private dashboard for long-term tracking",
      "avgConsensus": "Average Consensus",
      "joinTitle": "Join the collective statistical survey",
      "evaluatePhysique": "Evaluate your Physique"
    },
    "result": {
      "title": "Your Body Fat Estimate",
      "subtitle": "This is an estimate based on visual comparison and your anthropometric data.",
      "saveProgress": "Don't lose your progress",
      "saveDesc": "We sent an email to the address you provided. Click the link in the email to set your password, save this result to your profile, and continue tracking your physique!"
    },
    "verify": {
      "invalidToken": "Missing or invalid token. Check the link in your email.",
      "pwdMismatch": "Passwords do not match.",
      "pwdLength": "Password must be at least 8 characters.",
      "actError": "Error during activation. The token may have expired.",
      "actUnknown": "Unknown error during activation.",
      "actSuccess": "Account Activated!",
      "actSuccessDesc": "Your registration is complete and you have been automatically logged in. You can now access your personal dashboard and view your Body Fat estimate.",
      "goToDash": "Go to Dashboard",
      "completion": "Completion",
      "completionDesc": "Set your password to complete the account and save your Body Fat.",
      "password": "Password",
      "confirmPassword": "Confirm Password",
      "activateAccount": "Activate Account"
    }
  }
}

it_additions = {
  "ui": {
    "landing": {
      "heroTag": "Crowd-sourcing & Dati Statistici per il tuo Fitness",
      "heroTitle1": "Scopri il tuo Body Fat",
      "heroTitle2": "con la potenza dei Dati e della Community",
      "heroSubtitle": "PhysiqueDB è un grande dataset collaborativo per stimare la percentuale di massa grassa tramite calcoli matematici, tracciare i tuoi progressi e sfruttare il parere di migliaia di appassionati per analisi statistiche sempre più accurate.",
      "startCalc": "Inizia il Calcolo",
      "loginSignup": "Accedi / Iscriviti",
      "howItWorks": "Come Funziona PhysiqueDB?",
      "howItWorksSub": "Un ecosistema statistico e crowd-sourced per il tracking corporeo.",
      "feat1Title": "Calcolo Matematico Rapido",
      "feat1Desc": "Inserisci pochi dati chiave (altezza, peso, età e livello muscolare). Il nostro modello sfrutta calcoli statistici per fornirti subito una stima di base teorica del tuo Body Fat attuale.",
      "feat2Title": "La Saggezza del Crowd-Sourcing",
      "feat2Desc": "Il calcolo teorico non basta da solo. Pubblicando anonimamente la tua foto in Galleria, riceverai i voti visivi degli altri utenti per ottenere un \"Consensus\" aggregato molto più veritiero.",
      "feat3Title": "Dataset Statistico",
      "feat3Desc": "Le tue foto e i dati anonimizzati contribuiscono a costruire uno dei più grandi dataset liberi sui fisici e body fat, consentendo di studiare trend e perfezionare modelli statistici sul fitness.",
      "privacyTitle": "Privacy Assoluta sui tuoi Dati",
      "privacyDesc": "Sappiamo che le foto del tuo fisico sono personali. Le immagini nella Galleria sono completamente disconnesse dalla tua identità reale (niente nome, niente email). Usiamo il crowd-sourcing solo a scopo aggregativo.",
      "priv1": "Nessun dato personale esposto nella Galleria Pubblica",
      "priv2": "Controllo totale: elimina immagini e storico in un click",
      "priv3": "Dashboard privata per il tracciamento sul lungo periodo",
      "avgConsensus": "Media Consensus",
      "joinTitle": "Unisciti all'indagine statistica collettiva",
      "evaluatePhysique": "Valuta il tuo Fisico"
    },
    "result": {
      "title": "La tua Stima Body Fat",
      "subtitle": "Questa è una stima basata sul confronto visivo e sui tuoi dati antropometrici.",
      "saveProgress": "Non perdere i tuoi progressi",
      "saveDesc": "Abbiamo inviato un'email all'indirizzo che hai inserito. Clicca sul link nell'email per impostare la tua password, salvare questo risultato nel tuo profilo e continuare a tracciare il tuo fisico!"
    },
    "verify": {
      "invalidToken": "Token mancante o non valido. Verifica il link nella tua email.",
      "pwdMismatch": "Le password non coincidono.",
      "pwdLength": "La password deve essere di almeno 8 caratteri.",
      "actError": "Errore durante l'attivazione. Il token potrebbe essere scaduto.",
      "actUnknown": "Errore sconosciuto durante l'attivazione.",
      "actSuccess": "Account Attivato!",
      "actSuccessDesc": "La tua registrazione è completa ed è stato effettuato l'accesso automatico. Ora puoi accedere alla tua dashboard personale e visualizzare la tua stima del Body Fat.",
      "goToDash": "Vai alla Dashboard",
      "completion": "Completamento",
      "completionDesc": "Imposta la tua password per completare l'account e salvare il tuo Body Fat.",
      "password": "Password",
      "confirmPassword": "Conferma Password",
      "activateAccount": "Attiva Account"
    }
  }
}

update_json('src/locales/en/translation.json', en_additions)
update_json('src/locales/it/translation.json', it_additions)
print("Updated translations")
