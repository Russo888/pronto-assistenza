# Pronto, assistenza?

Avventura didattica in italiano: sei il tecnico informatico di fiducia di Borgoluce. Quattro chiamate, tredici passaggi decisionali, difficoltà crescente e sfondi cartoon da sala giochi.

## Avvio da terminale

Richiede **Python 3.10 o successivo con Tkinter**. Su Windows Tkinter è incluso nell'installazione standard di Python (opzione Tcl/Tk). Nessuna libreria da installare con pip, nessun account e nessuna connessione necessari.

```powershell
cd pronto-assistenza
python main.py
```

In alternativa su Windows: `py main.py` oppure `avvia.cmd`. Il comando apre una **finestra grafica**, non un gioco testuale nel terminale. Su Linux può essere necessario installare il pacchetto di sistema `python3-tk`; usare `python3 main.py`.

## Campagna

1. **Una multa inattesa** — riconoscere e verificare una richiesta di pagamento sospetta.
2. **La chiave dimenticata** — recupero autorizzato dell'accesso, confronto tra identificativi e codice fittizio.
3. **Messaggi che non ho scritto** — correlare phishing, notifiche MFA e sessioni; scegliere un piano di contenimento.
4. **Lunedì, ore 09:17** — contenimento coordinato, cronologia ordinabile, valutazione delle prove e piano di recupero aziendale.

Ogni caso include chiamata iniziale, prove consultabili, decisioni con spiegazione e rapporto finale. I casi si sbloccano in sequenza. Non esiste un timer né un limite ai tentativi. I dialoghi sono testuali, in nuvolette accanto al personaggio che sta parlando: non è previsto doppiaggio. Gli effetti arcade sono attivi su Windows; sulle altre piattaforme il gioco funziona senza suoni.

Durante gli interventi, la scena occupa la parte superiore della finestra: il personaggio compare in primo piano e parla in una nuvoletta sovrapposta allo sfondo. Le risposte sono disposte in basso su due colonne, con i pulsanti di conferma sempre visibili, dalla dimensione minima di 1000×690. La domanda compare nella nuvoletta del tecnico. La barra superiore apre il fascicolo o il riepilogo dei dialoghi; il registro degli interventi rimane nel laboratorio. Le battute più lunghe si leggono con **Continua il testo ›**. Anche Marta dà indizi e spiegazioni nelle nuvolette. I sei personaggi originali sono Rosa, Carlo, Giulia, Elena, Marta e il tecnico. Gli sfondi mantengono le proporzioni e restano interi; lo spazio ai lati dipende dalle dimensioni della finestra.

Aprendo il caso di Rosa si entra a casa sua; riavviando il gioco durante un intervento già iniziato si riprende nella sua ambientazione. Al termine dell'intervento la scena cambia nel laboratorio per il rapporto conclusivo. **Torna al laboratorio** riapre il banco delle chiamate: da lì si avvia il caso successivo. La chiamata di Giulia si svolge da remoto, dal laboratorio.

Le quattro ambientazioni sono distinte: piccolo negozio di riparazioni informatiche, salotto di Rosa, bottega di falegnameria di Carlo e ufficio contemporaneo di Officina Forma. Nel salotto di Rosa compaiono un ritratto di Padre Pio e Castel del Monte in lontananza dalla finestra.

## Comandi

- Mouse: pulsanti, documenti, selezioni.
- Rotella / barra laterale: scorrimento del registro, dei documenti e dei rapporti; le decisioni non richiedono scorrimento.
- **Continua il testo ›**: pagina successiva della stessa battuta; poi **Continua la conversazione** cambia interlocutore.
- Tab e Spazio: navigazione e attivazione dei controlli.
- Invio: verifica del codice di recupero.
- F11: schermo intero.
- **Ingrandisci scena**: apre l'illustrazione completa in una finestra ridimensionabile; **Torna al gioco** o Esc la chiude.
- Esc: ritorno al laboratorio (prima esce dallo schermo intero, se attivo).
- Nel puzzle cronologico: selezionare un evento e usare **Sposta su / Sposta giù**.

## Progressi, punteggi e rapporti

Salvataggio automatico in `saves/progress.json`, relativo alla cartella del gioco indipendentemente da dove viene avviato. Gli indizi letti, i passaggi completati, la conversazione e le impostazioni audio vengono conservati. Durante la sessione, consultare le prove o chiedere un indizio conserva il codice inserito, le caselle selezionate e l'ordine della cronologia. Queste risposte non ancora confermate non vengono salvate alla chiusura del gioco.

Ogni caso parte da 100 punti: −10 per ogni passaggio nel quale è stato commesso almeno un errore, −5 per ogni passaggio per cui è stato chiesto un indizio. Ripetere errori o chiedere lo stesso indizio non cumula penalità. I punteggi dei casi incompleti sono provvisori. Il punteggio riguarda le decisioni della partita e **non certifica competenze professionali**.

Il taccuino contiene spiegazioni già sbloccate e consente di esportare il rapporto in `.txt`. **Nuova campagna** chiede conferma prima di sostituire i progressi. Non ci sono dati personali richiesti.

Per un altro profilo o una dimostrazione senza toccare la partita principale:

```powershell
python main.py --save saves/dimostrazione.json
```

## File del progetto

- `main.py`: finestra Tkinter e navigazione.
- `case_ui.py`: interventi, fascicolo e puzzle senza scorrimento delle decisioni.
- `conversation.py`: personaggi, nuvolette e paginazione delle battute.
- `engine.py`: progressione, controlli, punteggi, salvataggi e rapporto.
- `content.py`: dialoghi e tutti i contenuti dei quattro casi.
- `scenes.py`: visualizzazione delle scene intere, proporzionate allo spazio disponibile.
- `assets/*.png`: ritagli della prima versione, conservati come riserva.
- `assets/originals/`: i quattro originali generati.
- `assets/scenes/`: copie complete a varie dimensioni, per adattarsi allo schermo senza tagliare l'immagine. I titoli compaiono sotto la scena.
- `tools/prepare_scene_images.py`: rigenera queste copie dagli originali (richiede Pillow solo per lo sviluppo, non per giocare).
- `assets/prompts.json`: prompt completi, generati con lo strumento integrato **Imagegen**.
- `assets/prompts-v2.json`: prompt delle modifiche alle quattro ambientazioni, eseguite con Imagegen integrato.
- `assets/prompts-v3.json`: ritratto di Padre Pio semplificato in stile cartoon, con Imagegen integrato.
- `assets/characters/originals/`: sei personaggi con sfondo trasparente, creati con Imagegen integrato.
- `assets/characters/prompts.json`: prompt completi dei personaggi.
- `assets/characters/index.json`: varianti dei personaggi a diverse dimensioni.
- `tools/prepare_characters.py`: prepara le varianti dagli originali (Pillow richiesto solo per lo sviluppo).
- `assets/archive/v1/`: illustrazioni precedenti conservate come riferimento.
- `assets/archive/v2/home.png`: casa di Rosa prima della semplificazione del ritratto.
- `assets/*.wav`: brevi effetti originali sintetizzati per il gioco.
- `tests/test_engine.py`: test della campagna e dei salvataggi.
- `tests/test_ui.py`: percorso completo attraverso i controlli grafici, puzzle ed esportazione del rapporto.

## Verifica

```powershell
python -m unittest discover -s tests -v
python -m py_compile main.py engine.py content.py scenes.py conversation.py case_ui.py
```

I 17 test controllano un percorso completo con salvataggio/ripresa dopo ogni passaggio, prove obbligatorie, sblocco progressivo, penalità non cumulabili, puzzle, reset, errori del disco e recupero dei salvataggi non validi. Le prove dell'interfaccia azionano i controlli di tutti e quattro i casi, esportano un rapporto temporaneo e verificano scene intere, risposte visibili a diverse dimensioni della finestra, corrispondenza tra battuta e personaggio, paginazione dei dialoghi, conservazione delle selezioni e ripresa del caso di Rosa nella sua casa. Richiedono un ambiente con Tkinter e un display disponibile; altrimenti i test grafici vengono saltati. Sono verifiche del software, **non uno studio di efficacia educativa**. Un beta test con utenti del pubblico scelto resta da svolgere.

## Scelte didattiche e limiti

Tutti i clienti, domini `.example`, registri, codici e servizi sono inventati. Non vengono aperti link, inviate email, analizzati dispositivi reali o modificate impostazioni di sicurezza. Il recupero account è una procedura fittizia: nella realtà si seguono i canali e i requisiti del servizio interessato. Il caso aziendale introduce ragionamento e limiti delle prove, non sostituisce un piano professionale di risposta agli incidenti.

Riferimenti usati per orientare i contenuti:

- [CISA — Four easy ways to stay safe online](https://www.cisa.gov/sites/default/files/2024-09/Secure-Our-World-4-Easy-Ways-Stay-Safe-Online-Tip-Sheet.pdf): phishing, password manager e MFA.
- [CISA e partner — StopRansomware Guide](https://www.cisa.gov/sites/default/files/2023-10/StopRansomware-Guide-508C-v3_1.pdf): contenimento coordinato e conservazione delle prove.
- [Canadian Centre for Cyber Security — Ransomware playbook](https://www.cyber.gc.ca/en/guidance/ransomware-playbook-itsm00099): verifica di copie e sistemi prima del ripristino.

Struttura didattica ispirata alle dispense del corso fornite: planning, meccaniche di Schell, task analysis, coerenza narrativa, istruzioni contestuali e feedback.
