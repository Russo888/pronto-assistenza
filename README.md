# Pronto, assistenza?

**Una chiamata. Un problema da capire.**

Un serious game in italiano sulla cybersecurity: vesti i panni del tecnico informatico di fiducia di Borgoluce e aiuta quattro clienti a risolvere problemi sempre più complessi. Ascolta le testimonianze, confronta email e registri, scegli come intervenire e scopri il ragionamento dietro ogni decisione.

Il gioco è un'applicazione desktop realizzata con **Python e Tkinter**. Si avvia da riga di comando e apre una finestra grafica; funziona completamente **offline**, senza account o servizi esterni.

![La casa di Rosa, una delle quattro ambientazioni del gioco](pronto-assistenza/assets/scenes/home-960.png)

*La casa di Rosa: un'ambientazione originale in stile cartoon, con Castel del Monte sullo sfondo.*

## Avvio rapido

Serve **Python 3.10 o successivo con Tkinter**. Non occorre installare pacchetti con `pip` per giocare.

```bash
git clone https://github.com/Russo888/pronto-assistenza.git
cd pronto-assistenza
python pronto-assistenza/main.py
```

Su Windows puoi anche aprire **`pronto-assistenza/avvia.cmd`**, oppure usare `py` al posto di `python`. Il programma conserva i progressi nella cartella del gioco, indipendentemente da dove viene avviato.

Su macOS e Linux usa `python3`; se Tkinter non è presente, installa il componente Tcl/Tk previsto dalla tua distribuzione di Python. Puoi controllarne la disponibilità con `python -m tkinter`.

Non usi Git? Dalla pagina della repository scegli **Code → Download ZIP**, estrai la cartella e avvia il gioco con le stesse istruzioni.

## Come si gioca

1. **Ascolta il cliente.** Il personaggio che sta parlando compare davanti all'ambiente, con il dialogo in una nuvoletta. Le battute più lunghe proseguono con un pulsante.
2. **Apri il fascicolo.** Consulta messaggi, testimonianze e registri. Le prove necessarie devono essere lette prima di rispondere.
3. **Prendi una decisione.** Le scelte sono sotto la scena, su due colonne, senza scorrimento. Alcuni passaggi richiedono un codice fittizio, una selezione multipla o una cronologia ordinata.
4. **Leggi la spiegazione.** Marta, la collega, commenta il ragionamento e offre indizi. Puoi correggere gli errori e consultare le lezioni nel taccuino.

Gli interventi si sbloccano in sequenza. Non ci sono timer né limiti ai tentativi. Al termine di ogni incarico si torna al laboratorio; alla riapertura del gioco, un intervento già iniziato riprende nella sua ambientazione.

## I quattro interventi

| Caso | Cliente | Cosa impari |
| --- | --- | --- |
| **Una multa inattesa** | Signora Rosa | Valutare un messaggio sospetto e verificare una richiesta tramite un canale indipendente. |
| **La chiave dimenticata** | Carlo, artigiano | Seguire un recupero autorizzato dell'accesso usando identificativi e indizi coerenti. |
| **Messaggi che non ho scritto** | Giulia | Collegare phishing, richieste MFA e sessioni non riconosciute; costruire un piano di contenimento. |
| **Lunedì, ore 09:17** | Elena, Officina Forma | Ricostruire un incidente aziendale, ordinare gli eventi e distinguere fatti e ipotesi. |

La campagna comprende **13 passaggi decisionali**, **6 personaggi** e **4 ambientazioni**. Il caso di Giulia si svolge da remoto, dal laboratorio.

| Il laboratorio | La bottega di Carlo | Officina Forma |
| :---: | :---: | :---: |
| ![Laboratorio informatico](pronto-assistenza/assets/scenes/workshop-512.png) | ![Bottega di falegnameria](pronto-assistenza/assets/scenes/studio-512.png) | ![Ufficio aziendale](pronto-assistenza/assets/scenes/company-512.png) |

## Comandi

| Comando | Azione |
| --- | --- |
| Mouse | Scegli una risposta, consulta le prove e prosegui i dialoghi. |
| Tab / Spazio | Naviga tra i controlli e attiva i pulsanti. |
| Invio | Verifica il codice di recupero nel relativo campo. |
| F11 | Attiva o disattiva lo schermo intero. |
| Esc | Esce dallo schermo intero o torna al laboratorio. |
| Rotella | Scorre i documenti lunghi, il registro e i rapporti. |
| Ingrandisci scena | Mostra l'illustrazione completa in una finestra dedicata. |

La finestra supporta dimensioni da **1000 × 690** in su. Gli sfondi mantengono le proporzioni e restano interi. I dialoghi sono testuali, senza doppiaggio; gli effetti sonori arcade sono disponibili su Windows.

## Salvataggi e punteggio

I progressi si salvano automaticamente in `pronto-assistenza/saves/progress.json`. Ogni caso parte da **100 punti**: il primo errore di un passaggio costa 10 punti, un indizio costa 5 punti. Ripetere errori o richieste di indizio nello stesso passaggio non accumula ulteriori penalità.

Durante la sessione, consultare le prove conserva le risposte ancora in preparazione; queste non vengono mantenute alla chiusura del gioco. Il taccuino consente di esportare un rapporto `.txt`. **Nuova campagna** chiede conferma prima di sostituire i progressi.

Per giocare con un profilo separato, dalla radice della repository:

```bash
python pronto-assistenza/main.py --save pronto-assistenza/saves/dimostrazione.json
```

Salvataggi, log e file temporanei sono esclusi dal controllo di versione.

## Struttura del progetto

```text
pronto-assistenza/
├── main.py                 # Finestra, navigazione e avvio
├── case_ui.py              # Interventi, decisioni e fascicolo
├── conversation.py         # Personaggi e nuvolette
├── engine.py               # Regole, punteggi e salvataggi
├── content.py              # Dialoghi, prove e soluzioni
├── scenes.py               # Adattamento degli sfondi
├── assets/                 # Immagini, suoni, varianti e prompt
├── tests/                  # Test della logica e dell'interfaccia
├── tools/                  # Preparazione delle immagini
└── avvia.cmd               # Avvio su Windows
documentazione/
└── Pronto_assistenza_Game_Design_Document.docx
```

Il [manuale del gioco](pronto-assistenza/README.md) approfondisce le scelte didattiche, i file e i riferimenti. Il [Game Design Document](documentazione/Pronto_assistenza_Game_Design_Document.docx) descrive il progetto iniziale; l'implementazione continua a evolvere.

## Verifiche e sviluppo

Dalla cartella del gioco:

```bash
cd pronto-assistenza
python -m unittest discover -s tests -v
python -m py_compile main.py engine.py content.py scenes.py conversation.py case_ui.py
```

I **17 test** coprono progressione, salvataggi, punteggi, puzzle, percorso completo attraverso l'interfaccia, visibilità delle risposte, personaggi, dialoghi e cambio scena. I test grafici richiedono Tkinter e un display disponibile e aprono finestre temporanee. Utilizzano salvataggi di prova separati dalla partita principale.

Solo per rigenerare le varianti delle immagini serve **Pillow**:

```bash
python -m pip install Pillow
python tools/prepare_scene_images.py
python tools/prepare_characters.py
```

Gli originali e le varianti pronte all'uso sono già inclusi nella repository.

## Progetto e crediti

Progetto didattico per **Serious Games for Cyber Security**, realizzato da:

- Nicola Russo
- Francesco Troiano
- Francesco Squarcella Gorgoglione

Sfondi e personaggi sono stati generati con **Imagegen** e integrati nell'applicazione. I prompt delle ambientazioni sono conservati in [`assets/prompts.json`](pronto-assistenza/assets/prompts.json) e nelle revisioni successive; quelli dei personaggi in [`assets/characters/prompts.json`](pronto-assistenza/assets/characters/prompts.json). Gli effetti sonori sono sintetizzati per il gioco.

Tutti i casi, i servizi, i codici e i domini `.example` sono fittizi. Il gioco non apre collegamenti, non analizza dispositivi reali e non modifica impostazioni di sicurezza. Il punteggio misura le decisioni nella simulazione; le verifiche software non costituiscono una valutazione dell'efficacia educativa.
