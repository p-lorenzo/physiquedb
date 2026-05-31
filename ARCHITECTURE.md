# PhysiqueDB - Documento di Architettura e Specifica di Progetto

## 1. Visione del Prodotto e Dominio

**PhysiqueDB** è una piattaforma web globale e collaborativa (crowdsourced) mirata alla stima visiva accurata della composizione corporea (Body Fat percentage - BF%). Il progetto risolve il problema dell'approssimazione empirica nel mondo del fitness, fornendo un punto di riferimento oggettivo basato su dati statistici reali estratti da immagini reali.

Il dominio si articola in due macro-sezioni interconnesse:
1. **Body Fat Estimate Wizard (Il Quiz Adattivo):** Un flusso interattivo guidato da un algoritmo di ricerca dicotomica/adattiva. L'utente risponde a una sequenza calibrata di comparazioni visive ("Il mio corpo ha una percentuale di grasso maggiore o minore di questa foto?"). Filtrando il pool di immagini per genere, livello di massa muscolare, altezza ed età, il sistema converge rapidamente su una stima accurata della BF% dell'utente in ~10 passaggi.
2. **Image DB & Crowdsourced Voting:** Un database relazionale strutturato in cui gli utenti caricano i propri fisici associando i parametri antropometrici e una stima iniziale. La community agisce da organo di validazione attraverso una revisione "peer-to-peer", fornendo stime sulla BF% percepita di ogni foto. Queste stime vengono salvate come entità `BfEstimate` con sorgente `COMMUNITY_VOTE`. I valori vengono poi aggregati matematicamente escludendo gli outlier per stabilire il valore reale e definitivo dell'immagine.

---

## 2. Scelte Tecnologiche (Technical Stack)

L'infrastruttura è progettata per massimizzare le performance computazionali asincrone, minimizzare i costi fissi e di banda, e blindare i contratti di interfaccia grazie alla tipizzazione end-to-end.

* **Repository Pattern:** Monorepo Git.
* **Backend:** Python 3.11+ con FastAPI.
* **Frontend:** React 18+ con TypeScript gestito tramite Vite. Gestione dello stato con Zustand.
* **Database:** PostgreSQL.
* **Storage Immagini:** Cloudflare R2.

---

## 3. Architettura Esagonale (Ports & Adapters)

Il backend adotta i principi dell'Architettura Esagonale per isolare la logica di business dalle dipendenze infrastrutturali esterne (Database, Storage).

### Struttura delle Cartelle (Monorepo)

```text
📂 physiquedb
├── 📂 backend
│   ├── 📂 app
│   │   ├── 📂 core              # Logica di Dominio Pura (Casi d'uso, Calcoli BF)
│   │   ├── 📂 domain            # Entità di business (Modelli Pydantic) e Ports (ABC)
│   │   ├── 📂 adapters          # Implementazioni concrete (Postgres, R2)
│   │   ├── 📂 routers           # Endpoint API FastAPI
│   │   └── main.py              # Entrypoint dell'applicazione
│   ├── Dockerfile
│   └── requirements.txt
└── 📂 frontend
    ├── 📂 src
    │   ├── 📂 components        # Componenti UI
    │   ├── 📂 hooks             # Data fetching e stato
    │   ├── 📂 types             # Interfacce TypeScript generate via OpenAPI
    │   └── main.tsx
    ├── package.json
    └── vite.config.ts
```

## 4. Logica di Business e Algoritmi Chiave

### A. Algoritmo del Quiz (Adaptive Binary Search)
Ricerca binaria all'interno del sottoinsime di immagini omogenee:

1. Inizializza il range di ricerca [BF_min, BF_max]
2. Estrae l'immagine mediana (BF_target = (BF_min + BF_max)/2)
3. "Sono più magro" -> restringe il range superiore
4. "Sono più grasso" -> restringe il range inferiore
5. Ripete per N iterazioni fino alla convergenza

### B. Pulizia degli Outlier nelle Stime (Trimmed Mean)
Per evitare stime malevole/spam:

1. Ordina le stime in ordine crescente.
2. Applica un troncamento simmetrico del p% (es. 10% superiori e 10% inferiori eliminati)
3. Calcola la media aritmetica sui restanti elementi centrali.
