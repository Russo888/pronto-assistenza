# Pronto, assistenza? — Manuale del gioco

Avventura investigativa didattica in italiano: sei il tecnico informatico di fiducia di Borgoluce. Cinque chiamate, diciotto passaggi decisionali, cinque meccaniche interattive, difficoltà crescente e ambientazioni originali in stile cartoon europeo.

## Avvio da terminale

Richiede **Python 3.10 o successivo con Tkinter**. Su Windows Tkinter è incluso nell'installazione standard di Python (opzione Tcl/Tk). Nessuna libreria da installare con `pip`, nessun account e nessuna connessione necessari per giocare.

```powershell
cd pronto-assistenza
python main.py
```

In alternativa su Windows: `py main.py` oppure doppio clic su `avvia.cmd`. Su Linux può essere necessario installare il pacchetto di sistema `python3-tk` e usare `python3 main.py`.

## Campagna (5 casi · 18 passaggi)

1. **Una multa inattesa** (*Signora Rosa · Casa di Rosa*) — riconoscere i segnali tecnici di phishing (sottodomini ingannevoli, mittente estraneo, pressione temporale), sfatare il falso mito del lucchetto `https://`, verificare su un canale indipendente e chiudere con un intervento proporzionato.
2. **La chiave dimenticata** (*Signor Carlo · Bottega di Carlo*) — recupero account autorizzato senza raccogliere password del cliente, abbinamento tra servizio, ID account e codice monouso non consumato, prevenzione con password uniche e MFA aggiornata.
3. **Chiamata dall'antifrode** (*Matteo · Caffè Centrale*) — difendersi da vishing e spoofing di SMS/numero chiamante, leggere il testo reale dei codici OTP (autorizzazione vs finto annullamento), rimuovere sessioni non autorizzate di teleassistenza e separare la rete Wi-Fi ospiti dalla cassa.
4. **Messaggi che non ho scritto** (*Giulia · Assistenza da remoto*) — correlare phishing, attacco *MFA fatigue* (raffica di notifiche push), sessione abusiva attiva e persistenza tramite regole nascoste di inoltro e filtri sul Cestino.
5. **Lunedì, ore 09:17** (*Elena · Officina Forma*) — contenimento immediato di un incidente ransomware preservando le tracce volatili, ricostruzione cronologica verticale su 5 eventi sincronizzati, distinzione tra fatti provati e ipotesi aperte (possibile esfiltrazione) e piano di ripristino da backup offline con comunicazione trasparente dell'RPO.

## Palco a tutto schermo, fumetti e meccaniche

Il gioco si avvia a **schermo intero**. Con **F11** o il pulsante in basso puoi passare alla modalità in finestra e tornare a schermo intero. Anche **Esc** permette di uscire dallo schermo intero.

Lo sfondo riempie lo spazio fra le barre dei comandi e mantiene le proporzioni originali. Se necessario, parte dei bordi resta fuori campo. Con **Ingrandisci scena** puoi vedere l'illustrazione completa. Il fumetto adatta il testo e i pulsanti alle dimensioni della finestra e all'ingrandimento dello schermo.

- **Personaggi e fumetti in scena**: il personaggio attivo compare grande in primo piano sul lato sinistro dell'ambiente e parla in un fumetto arrotondato con codina, ombra e pulsanti di avanzamento integrati. Nel Laboratorio Marta accoglie il giocatore nel fumetto accanto al pannello flottante del **Registro interventi**.
- **Fascicolo d'indagine a comparsa (`📁 Fascicolo`)**: si apre in sovrimpressione sul lato destro della scena (tramite il pulsante nella barra superiore, i tasti `Apri:` o le pillole rapide delle prove nel dock) e si chiude con **Torna alla decisione** o `Esc`. Include le prove sbloccate progressivamente (`●` richieste, `✓` lette) e la voce **💬 Rileggi chiamata**, con vesti grafiche dedicate per email/SMS, console scura monospazio (log, allarmi, analisi URL) e schede cartacee.
- **Dock decisionale compatto (in basso a destra)**: non copre né il personaggio né il fumetto, mantiene visibile un promemoria della domanda anche quando Marta mostra un indizio e offre cinque meccaniche senza scorrimento:
  - **Scelta singola (`choice`)** a 4 opzioni bilanciate su griglia 2×2;
  - **Ispezione forense (`inspect`)** con indicatori `🚩 SEGNALATO` per distinguere anomalie reali e falsi allarmi;
  - **Codice monouso (`code`)** con feedback diagnostico specifico sulle buste errate o già usate;
  - **Piano multi-azione (`multi`)** con selezione multipla `☑` e feedback su piani parziali o rischiosi;
  - **Cronologia verticale (`timeline`)** ordinata dall'alto al basso (`1º … 5º`) tramite `▲ Sposta su` / `▼ Sposta giù`.

La barra superiore mostra in ogni istante una **barra di avanzamento** (`Chiamata → 1 → 2 → 3 → …`) per orientarsi nel caso. Le barre di scorrimento dei documenti sono personalizzate in tema scuro e compaiono automaticamente solo quando il testo supera l'altezza del riquadro.

## Progressi, punteggi e rapporti

Salvataggio automatico atomico in `saves/progress.json`. Ogni caso parte da **100 punti**: −10 per ogni passaggio con almeno una risposta errata confermata, −5 per ogni passaggio in cui viene richiesto l'indizio di Marta. Errori ripetuti o rilettura dell'indizio nello stesso passaggio non aggiungono penalità; conferme vuote vengono bloccate con un avviso senza togliere punti.

Dal **Taccuino del tecnico** è possibile rivedere decisioni e lezioni consolidate ed esportare un rapporto `.txt`, oppure avviare una **Nuova campagna** previa conferma. Per usare un profilo separato:

```powershell
python main.py --save saves/dimostrazione.json
```

## File del progetto

- `main.py`: finestra High-DPI, barra di avanzamento, Hub del laboratorio a 2 colonne, Taccuino e guida.
- `case_ui.py`: postazione investigativa a 2 colonne, visualizzatore documenti stilizzato e 5 meccaniche di puzzle.
- `conversation.py`: gestione ritratti trasparenti, scena non ostruita e riquadro dialoghi paginato.
- `engine.py`: regole di gioco, sblocco progressivo delle prove, feedback diagnostici, punteggi, migrazione salvataggi e rapporto.
- `content.py`: dialoghi, prove progressive e soluzioni dei 5 casi (18 passaggi).
- `scenes.py`: adattamento proporzionale delle 5 ambientazioni complete.
- `assets/originals/` e `assets/scenes/`: i 5 sfondi originali (`workshop`, `home`, `studio`, `cafe`, `company`) e le 85 varianti scalate.
- `assets/characters/`: i 7 personaggi trasparenti (`rosa`, `carlo`, `matteo`, `giulia`, `elena`, `marta`, `tecnico`) e relative varianti.
- `tools/prepare_scene_images.py` e `tools/prepare_characters.py`: rigenerano le varianti scalate dagli originali (richiedono Pillow solo in fase di sviluppo).
- `tests/test_engine.py` e `tests/test_ui.py` verificano logica, salvataggi e interfaccia grafica a diverse risoluzioni.

## Verifica automatica

```powershell
python -m unittest discover -s tests -v
python -m py_compile main.py engine.py content.py scenes.py conversation.py case_ui.py
```

## Scelte didattiche e riferimenti

Tutti i clienti, domini `.example`, numeri, IBAN, registri, codici e servizi sono inventati. Il software non apre collegamenti esterni, non contatta server e non modifica impostazioni del computer.

Riferimenti di sicurezza utilizzati per i contenuti didattici:

- [CISA — Four easy ways to stay safe online](https://www.cisa.gov/sites/default/files/2024-09/Secure-Our-World-4-Easy-Ways-Stay-Safe-Online-Tip-Sheet.pdf): phishing, password manager e MFA.
- [CERT-AgID / Banca d'Italia — Campagne di sensibilizzazione anti-vishing e spoofing](https://www.bancaditalia.it/servizi-cittadino/cultura-finanziaria/informazioni-base/truffe-finanziarie/): spoofing telefonico/SMS, codici OTP di autorizzazione e abuso di software di accesso remoto.
- [CISA e partner — StopRansomware Guide](https://www.cisa.gov/sites/default/files/2023-10/StopRansomware-Guide-508C-v3_1.pdf): contenimento coordinato, isolamento senza distruzione di prove volatili e gestione del riscatto.
- [Canadian Centre for Cyber Security — Ransomware playbook](https://www.cyber.gc.ca/en/guidance/ransomware-playbook-itsm00099): verifica e bonifica prima del ripristino dei backup offline.
