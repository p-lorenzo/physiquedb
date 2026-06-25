# Feature Specification: Recupero Password

**Feature Branch**: `[001-recupero-password]`

**Created**: 2026-06-25

**Status**: Draft

**Input**: User description: "Aggiungiamo la spec per una nuova feature: il recupero password persa, deve essere un link cliccabile nella pagina di login, invia un link prefillato di un token simile a quello di verify e permette di ri-attivare un account e cambiare la password"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Richiedere il recupero dalla login (Priority: P1)

Un utente che non ricorda la password deve poter avviare il recupero dalla pagina di login tramite un link chiaramente cliccabile, inserendo l'indirizzo email associato al proprio account e ricevendo una conferma neutra dell'invio.

**Why this priority**: Senza questo accesso dalla login l'utente bloccato non ha un percorso autonomo per rientrare nel proprio account.

**Independent Test**: Si verifica aprendo la pagina di login, selezionando il link di recupero, inserendo una email e controllando che venga mostrata una conferma di richiesta senza richiedere autenticazione.

**Acceptance Scenarios**:

1. **Given** un visitatore nella pagina di login, **When** seleziona il link "password dimenticata", **Then** vede un flusso dedicato per richiedere il recupero password.
2. **Given** un utente che inserisce una email in formato valido, **When** invia la richiesta di recupero, **Then** riceve un messaggio che conferma che, se l'account esiste, verranno inviate istruzioni via email.
3. **Given** un utente che inserisce una email non valida o vuota, **When** tenta di inviare la richiesta, **Then** viene invitato a correggere il campo prima dell'invio.

---

### User Story 2 - Usare il link email con token precompilato (Priority: P1)

Un utente che riceve l'email di recupero deve poter aprire un link che include automaticamente il token di recupero, arrivando a una pagina dove non deve copiare o incollare codici manualmente.

**Why this priority**: Il link con token precompilato riduce attrito ed errori nel momento in cui l'utente sta cercando di recuperare l'accesso.

**Independent Test**: Si verifica generando una richiesta per un account esistente, aprendo il link ricevuto e controllando che il flusso riconosca il token senza input manuale.

**Acceptance Scenarios**:

1. **Given** un account associato alla email inserita, **When** viene richiesta la password dimenticata, **Then** l'utente riceve un messaggio email con un link di recupero contenente un token precompilato.
2. **Given** un utente che apre un link valido, **When** arriva alla pagina di recupero, **Then** puo impostare una nuova password senza dover reinserire il token.
3. **Given** un utente che apre un link mancante, scaduto, gia usato o non valido, **When** arriva alla pagina di recupero, **Then** vede un messaggio chiaro e puo tornare alla richiesta di un nuovo link.

---

### User Story 3 - Riattivare l'account e cambiare password (Priority: P1)

Un utente con link di recupero valido deve poter scegliere una nuova password e completare il ripristino dell'accesso; se l'account era inattivo, il completamento del recupero deve riattivarlo.

**Why this priority**: La feature deve risolvere sia la perdita della password sia il caso richiesto di account da riattivare, senza passaggi di supporto manuale.

**Independent Test**: Si verifica con un account attivo e con un account inattivo: in entrambi i casi il link valido permette di impostare una nuova password e accedere con le nuove credenziali.

**Acceptance Scenarios**:

1. **Given** un link di recupero valido, **When** l'utente inserisce e conferma una nuova password valida, **Then** la password dell'account viene aggiornata e il token non e piu riutilizzabile.
2. **Given** un account inattivo con link di recupero valido, **When** l'utente completa il cambio password, **Then** l'account viene riattivato e puo accedere con la nuova password.
3. **Given** due password inserite che non coincidono o non rispettano le regole minime, **When** l'utente tenta di completare il recupero, **Then** il sistema mostra un errore e non modifica l'account.

### Edge Cases

- Se la email inserita non corrisponde ad alcun account, l'esperienza deve restare indistinguibile da una richiesta valida per non rivelare l'esistenza degli account.
- Se un utente richiede piu link di recupero, solo il link piu recente deve essere valido.
- Se il link di recupero viene aperto dopo la scadenza, l'utente deve poter richiedere un nuovo link.
- Se il token e gia stato usato, l'utente deve ricevere un messaggio di link non valido e non deve poter modificare nuovamente la password con quel link.
- Se l'email non puo essere consegnata, l'utente non deve vedere dettagli tecnici; l'evento deve essere gestibile dal servizio senza esporre informazioni sensibili.
- Se l'utente e gia autenticato e apre un link di recupero, il flusso deve comunque chiedere la nuova password e applicarsi all'account identificato dal token.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: La pagina di login MUST mostrare un link cliccabile per avviare il recupero password.
- **FR-002**: Gli utenti MUST poter richiedere un link di recupero fornendo una email in formato valido senza essere autenticati.
- **FR-003**: Dopo ogni richiesta con email formalmente valida, il sistema MUST mostrare una conferma neutra che non riveli se l'account esiste.
- **FR-004**: Per un account esistente, il sistema MUST rendere disponibile un link di recupero inviato all'indirizzo email dell'account.
- **FR-005**: Il link di recupero MUST includere un token precompilato che consenta al sistema di riconoscere la richiesta senza input manuale del codice.
- **FR-006**: Il token di recupero MUST essere valido per un solo completamento del cambio password.
- **FR-007**: Quando viene emesso un nuovo link di recupero per lo stesso account, eventuali link precedenti MUST non consentire piu il cambio password.
- **FR-008**: Gli utenti MUST poter inserire e confermare una nuova password quando aprono un link di recupero valido.
- **FR-009**: Il sistema MUST verificare che la nuova password e la conferma coincidano e rispettino le regole minime di password prima di aggiornare l'account.
- **FR-010**: Al completamento riuscito del recupero, il sistema MUST aggiornare la password dell'account associato al token.
- **FR-011**: Al completamento riuscito del recupero, il sistema MUST riattivare l'account se risulta inattivo.
- **FR-012**: Dopo il completamento riuscito, il sistema MUST impedire il riutilizzo dello stesso link di recupero.
- **FR-013**: Gli utenti MUST ricevere feedback comprensibile per link mancanti, scaduti, gia usati o non validi, includendo un percorso per richiedere un nuovo link.
- **FR-014**: Il sistema MUST mantenere coerente il comportamento del recupero password con il flusso esistente di verifica account per quanto riguarda link con token precompilato e impostazione password.
- **FR-015**: Il sistema MUST registrare gli eventi rilevanti del recupero password in modo utilizzabile per audit e assistenza, senza includere password o token in chiaro nei messaggi visibili agli operatori.

### Key Entities

- **Account utente**: Rappresenta l'identita dell'utente, l'indirizzo email, lo stato attivo/inattivo e le credenziali aggiornabili tramite recupero.
- **Richiesta di recupero password**: Rappresenta una richiesta temporanea associata a un account, con token, stato di validita, scadenza e completamento.
- **Messaggio email di recupero**: Rappresenta la comunicazione inviata all'utente con le istruzioni e il link precompilato.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Almeno il 95% degli utenti che hanno accesso alla propria email completa il recupero password in meno di 5 minuti dal momento della richiesta.
- **SC-002**: Il 100% dei link di recupero gia usati o superati da una richiesta piu recente non consente un secondo cambio password.
- **SC-003**: Il 100% dei tentativi con email non registrata riceve una risposta indistinguibile da una richiesta valida dal punto di vista dell'utente.
- **SC-004**: Almeno il 90% degli utenti che apre un link valido completa il cambio password senza richiedere supporto manuale.
- **SC-005**: I ticket di supporto relativi a password dimenticata si riducono di almeno il 50% entro 30 giorni dal rilascio della feature.

## Assumptions

- Il recupero password e disponibile per gli account basati su email e password gestiti dal prodotto.
- La pagina di login e il flusso di verifica account esistenti sono il riferimento di esperienza utente per layout, tono e comportamento del link con token.
- La durata di validita del link di recupero segue una finestra breve e standard per flussi di sicurezza, definita in fase di pianificazione senza modificare gli obiettivi funzionali della spec.
- La riattivazione tramite recupero password e consentita solo quando l'utente possiede un link valido inviato all'email dell'account.
- La feature non include recupero tramite SMS, supporto manuale o autenticazione con provider esterni.
