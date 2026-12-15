# Pronto, assistenza?

**Una chiamata. Un problema da capire.**

Un serious game investigativo in italiano sulla cybersecurity: vesti i panni del tecnico informatico di fiducia di Borgoluce e aiuta **cinque clienti** a risolvere problemi reali sempre più articolati. Ascolta le chiamate, esamina email, URL e log di sistema nel fascicolo affiancato, individua le anomalie e scopri il ragionamento dietro ogni decisione.

Il gioco è un'applicazione desktop realizzata con **Python e Tkinter**. Si avvia da riga di comando, supporta schermi ad alta densità (High-DPI) e funziona completamente **offline**, senza librerie esterne da installare per giocare, senza account e senza contattare servizi reali.

![La casa di Rosa, una delle cinque ambientazioni del gioco](pronto-assistenza/assets/scenes/home-960.png)

*La casa di Rosa: una delle cinque ambientazioni originali in stile cartoon europeo, con Castel del Monte sullo sfondo.*

## Avvio rapido

Serve **Python 3.10 o successivo con Tkinter**. Non occorre installare pacchetti con `pip` per giocare.

```bash
git clone https://github.com/Russo888/pronto-assistenza.git
cd pronto-assistenza
python pronto-assistenza/main.py
```

Su Windows puoi anche aprire **`pronto-assistenza/avvia.cmd`**, oppure usare `py` al posto di `python`. Il programma conserva i progressi nella cartella del gioco, indipendentemente da dove viene avviato.

Su macOS e Linux usa `python3`; se Tkinter non è presente, installa il componente Tcl/Tk previsto dalla tua distribuzione di Python (`python3-tk`). Puoi controllarne la disponibilità con `python -m tkinter`.

## Palco a tutto schermo e gameplay

L'interfaccia mette al centro l'immersione visiva dell'avventura grafica, mantenendo comandi e documenti ordinati e immediati:

1. **Scena a schermo intero con personaggi e fumetti.** Il gioco si avvia a schermo intero. Lo sfondo riempie lo spazio fra le barre dei comandi e mantiene le proporzioni. Se i bordi restano fuori campo, **Ingrandisci scena** mostra l'illustrazione completa. I personaggi poggiano sul bordo inferiore e i pulsanti dei fumetti si adattano all'ingrandimento dello schermo.
2. **Fascicolo d'indagine a comparsa (`📁 Fascicolo`).** Si apre in sovrimpressione sul lato destro (lasciando visibili scena e personaggio a sinistra) dalla barra superiore, dai pulsanti `Apri:` o dalle pillole rapide delle prove, e si richiude con `Torna alla decisione` o `Esc`. Email, ispezioni di URL, log in stile terminale scuro e testimonianze si sbloccano progressivamente evitando anticipazioni premature, insieme alla voce `💬 Rileggi chiamata`.
3. **Dock compatto con cinque meccaniche decisionali.** Si posiziona in basso a destra accanto al personaggio, senza scorrimento e senza coprire il fumetto:
   - **Scelta ragionata** a 4 opzioni realistiche;
   - **Ispezione forense (`🚩`)** per segnalare anomalie reali distinguendole dai falsi miti (es. il lucchetto `https://`);
   - **Codice di recupero monouso** da abbinare a servizio, ID account e stato di utilizzo;
   - **Piano d'azione multiplo (`☑`)** per il contenimento e la messa in sicurezza;
   - **Cronologia verticale (`▲ / ▼`)** per riordinare gli eventi dai registri sincronizzati.
4. **Guida contestuale di Marta.** Chiedere un indizio o ricevere una spiegazione su un errore fa intervenire Marta nel fumetto, mentre la domanda rimane visibile anche nel dock decisionale.

Gli interventi si sbloccano in sequenza. Non ci sono timer né limiti ai tentativi.

## I cinque interventi

| Caso | Cliente e ambiente | Cosa impari |
| --- | --- | --- |
| **01 · Una multa inattesa** | Signora Rosa · Casa di Rosa | Smascherare sottodomini ingannevoli e il falso mito di `https://`; verificare richieste urgenti su canali indipendenti. |
| **02 · La chiave dimenticata** | Signor Carlo · Bottega di falegnameria | Seguire un recupero autorizzato abbinando servizio, ID e codici monouso non consumati; usare password uniche e MFA. |
| **03 · Chiamata dall'antifrode** | Matteo · Caffè Centrale | Riconoscere vishing, spoofing del numero verde e degli SMS, la trappola dei codici OTP e l'abuso di software di teleassistenza; separare il Wi-Fi ospiti. |
| **04 · Messaggi che non ho scritto** | Giulia · Assistenza da remoto | Collegare phishing, bombardamento di notifiche MFA (*MFA fatigue*), sessioni attive e regole nascoste di inoltro/cestino. |
| **05 · Lunedì, ore 09:17** | Elena · Officina Forma | Contenere un attacco ransomware senza distruggere prove volatili, ordinare 5 eventi sui log e distinguere fatti accertati, ipotesi e limiti del backup (RPO). |

La campagna comprende **5 casi**, **18 passaggi decisionali**, **7 personaggi** e **5 ambientazioni**.

| Il laboratorio | La bottega di Carlo | Caffè Centrale | Officina Forma |
| :---: | :---: | :---: | :---: |
| ![Laboratorio](pronto-assistenza/assets/scenes/workshop-512.png) | ![Bottega](pronto-assistenza/assets/scenes/studio-512.png) | ![Caffè Centrale](pronto-assistenza/assets/scenes/cafe-512.png) | ![Officina Forma](pronto-assistenza/assets/scenes/company-512.png) |

## Comandi

| Comando | Azione |
| --- | --- |
| Mouse | Consulta prove, seleziona anomalie, riordina eventi e conferma decisioni. |
| Tab / Spazio | Naviga tra i controlli e attiva i pulsanti. |
| Invio | Verifica il codice di recupero nel relativo campo. |
| Rotella | Scorre i documenti lunghi, la trascrizione della chiamata e il taccuino. |
| F11 o pulsante in basso | Alterna schermo intero e modalità in finestra. |
| Esc | Esce dallo schermo intero o torna al laboratorio. |
| Ingrandisci scena | Mostra l'illustrazione completa ad alta risoluzione in una finestra dedicata. |

La finestra supporta dimensioni da **1000 × 690** in su e si adatta automaticamente alla scala DPI su Windows. Gli effetti sonori arcade sono attivi su Windows e disattivabili dalla barra superiore.

## Salvataggi e punteggio

I progressi si salvano automaticamente in modo atomico in `pronto-assistenza/saves/progress.json`. Ogni caso parte da **100 punti**: il primo errore confermato in un passaggio costa 10 punti, chiedere l'indizio di Marta costa 5 punti. Ripetere errori o rileggere l'indizio nello stesso passaggio non accumula ulteriori penalità; invii vuoti vengono bloccati senza penalità.

Il **Taccuino del tecnico** raccoglie i ragionamenti sbloccati e le lezioni consolidate e consente di esportare un rapporto `.txt`. Per giocare con un profilo separato:

```bash
python pronto-assistenza/main.py --save pronto-assistenza/saves/dimostrazione.json
```

## Struttura del progetto

```text
pronto-assistenza/
├── main.py                 # Finestra, barra di avanzamento, Hub a 2 colonne e Taccuino
├── case_ui.py              # Postazione investigativa affiancata, fascicolo stilizzato e 5 tipi di puzzle
├── conversation.py         # Scena non ostruita, ritratti trasparenti e riquadro dialoghi
├── engine.py               # Regole, prove progressive, feedback diagnostici, punteggi e salvataggi
├── content.py              # Sceneggiatura, prove e soluzioni dei 5 casi (18 passaggi)
├── scenes.py               # Adattamento proporzionale degli sfondi
├── assets/                 # 5 ambientazioni, 7 personaggi, suoni, varianti scalate e prompt
├── tests/                  # Test automatici della logica e dell'interfaccia Tkinter
├── tools/                  # Script di preparazione varianti immagini (sviluppo)
└── avvia.cmd               # Avvio rapido su Windows
documentazione/             # Documenti di progettazione in italiano e inglese
```

Il [manuale tecnico del gioco](pronto-assistenza/README.md) approfondisce le scelte didattiche, i riferimenti di sicurezza e i dettagli dei file.

## Documenti di progettazione

- [Capitolo 3 · Progettazione](documentazione/Pronto_assistenza_Documento_Design_ita.docx)
- [Chapter 3 · Design](documentazione/Pronto_assistenza_Game_Design_Document_EN.docx)
- [Game Design Document · versione corretta](documentazione/Pronto_assistenza_Game_Design_Document_corretto.docx)
- [Game Design Document · versione originale](documentazione/Pronto_assistenza_Game_Design_Document.docx)

## Verifiche e sviluppo

Dalla cartella `pronto-assistenza`:

```bash
cd pronto-assistenza
python -m unittest discover -s tests -v
python -m py_compile main.py engine.py content.py scenes.py conversation.py case_ui.py
```

I **21 test automatici** verificano i 5 casi e i 18 passaggi della campagna, i salvataggi, lo sblocco delle prove, il punteggio e i messaggi di aiuto. I test grafici controllano anche la posizione dei 7 personaggi, l'ordine degli eventi nella cronologia e la leggibilità dei pulsanti dei fumetti a diverse risoluzioni, con ingrandimenti dal 100% al 200%.

Solo per rigenerare le varianti delle immagini dagli originali serve **Pillow**:

```bash
python -m pip install Pillow
python tools/prepare_scene_images.py
python tools/prepare_characters.py
```

## Progetto e crediti

Progetto didattico per **Serious Games for Cyber Security**, realizzato da:

- Nicola Russo
- Francesco Troiano
- Francesco Squarcella Gorgoglione

Tutti i casi, i servizi, i codici e i domini `.example` sono fittizi. Il gioco non apre collegamenti, non analizza dispositivi reali e non modifica impostazioni di sicurezza.
