"""Sceneggiatura e casi interamente fittizi. Nessun servizio reale viene contattato."""

def choice(label, ok, feedback):
    return {"label": label, "ok": ok, "feedback": feedback}

def stage(title, question, required, choices=None, **extra):
    return dict(title=title, question=question, required=required, choices=choices or [], **extra)

CASES = [
    {
        "id": "multa", "title": "Una multa inattesa", "client": "Signora Rosa",
        "role": "Pensionata · primo intervento", "image": "home.png", "color": "#FFBF69",
        "subtitle": "Una scadenza urgente. Un dettaglio che non torna.",
        "goal": "Esaminare una richiesta di pagamento e verificarla senza usare il collegamento ricevuto.",
        "intro": [
            ("ROSA", "Pronto, assistenza? Mi è arrivata una multa via email. Dice che se non pago entro mezz'ora l'importo raddoppia. Ho paura di combinare un guaio."),
            ("TU", "La guardiamo insieme, signora Rosa. Prima di fare qualsiasi pagamento, mi racconta cosa è successo?"),
            ("ROSA", "Non ho ancora aperto il collegamento. Il logo sembra proprio quello del Comune… ma ieri l'auto era in garage."),
            ("MARTA · COLLEGA", "Apri gli elementi del fascicolo. Le prove lette si segnano automaticamente. Poi scegli una risposta: un errore si può correggere, ma la prima decisione conta nel rapporto.")
        ],
        "evidence": [
            ("email", "Email ricevuta", "MESSAGGIO", "Da: Ufficio verbali <avvisi@pagamenti-verbali.example>\nA: rosa@posta.example\nOggetto: ULTIMO AVVISO — verbale n. 0841\n\nGentile cittadino, saldi subito € 84,50. Mancano 30 minuti prima del raddoppio.\n\n[Consulta il verbale e paga]\n\nNon contatti gli uffici: la pratica è gestita esclusivamente online.\n\nIl logo del Comune è presente, ma può essere copiato."),
            ("link", "Destinazione del pulsante", "ANALISI DEL LINK", "Il testo del pulsante è «Consulta il verbale e paga».\n\nLa destinazione effettiva è:\nhttps://comune.borgoluce.it.pagamenti-rapidi.example/verbale\n\nIl dominio termina in pagamenti-rapidi.example. Il nome del Comune compare solo nella parte precedente.\n\nQuesta è un'anteprima simulata: il collegamento non viene aperto."),
            ("rosa", "Chiedi a Rosa", "TESTIMONIANZA", "ROSA: «Non ho fatto pagamenti né inserito dati. L'email non riporta la mia targa. Ho cercato il numero del Comune sulla bolletta dell'acqua, che conservavo da mesi.»\n\nL'auto in garage è un indizio di contesto, non dimostra da sola che il messaggio sia falso."),
            ("comune", "Verifica indipendente", "RISCONTRO", "Hai consultato la rubrica ufficiale del Comune, senza usare i recapiti dell'email.\n\nOPERATORE: «Quel dominio non appartiene al Comune. Non utilizziamo quella modalità di pagamento. Conservi il messaggio per la segnalazione.»\n\nIl riscontro è parte della simulazione, nessuna telefonata reale viene effettuata.")
        ],
        "stages": [
            stage("Esamina il messaggio", "Qual è il segnale più concreto da approfondire?", ["email", "link"], [
                choice("Il logo è ufficiale: il messaggio è autentico.", False, "Un logo si può copiare. L'aspetto grafico non dimostra la provenienza."),
                choice("Il link porta a un dominio estraneo al Comune e fa pressione per pagare.", True, "Hai confrontato destinazione e contesto. Sono indizi che richiedono una verifica indipendente."),
                choice("Qualsiasi email che parla di multe è sempre falsa.", False, "Una regola assoluta non aiuta a valutare il caso. Conta verificare il mittente e il canale ufficiale.")
            ], hint="Guarda dove termina il dominio, non solo il nome che compare all'inizio."),
            stage("Verifica la richiesta", "Come rispondi alla preoccupazione di Rosa?", ["rosa", "comune"], [
                choice("Chiamo il numero scritto nell'email per chiedere conferma.", False, "Il mittente sospetto controlla anche i recapiti nel messaggio. Scegli un contatto indipendente."),
                choice("Pago una piccola cifra per evitare problemi.", False, "La pressione sul tempo è parte dell'inganno. Il pagamento non è una verifica."),
                choice("Uso il riscontro del Comune e spiego che questa richiesta è phishing.", True, "La conclusione ora è sostenuta da un riscontro esterno al messaggio, non solo da un'impressione.")
            ], hint="Hai già una risposta del Comune nel fascicolo: considera da dove hai ricavato il contatto."),
            stage("Chiudi l'intervento", "Rosa non ha aperto il link. Quale intervento è proporzionato?", [], [
                choice("Formatto il computer: tutte le email sospette installano malware.", False, "Non ci sono prove di infezione e Rosa non ha interagito con il link. Evita interventi distruttivi ingiustificati."),
                choice("Conservo il messaggio, lo segnalo come phishing e spiego come verificare le prossime richieste.", True, "Hai risolto il problema e lasciato a Rosa una strategia riutilizzabile."),
                choice("Inoltro il messaggio a tutti gli amici chiedendo di provare il link.", False, "Diffondere il collegamento espone altre persone. Un avviso può descrivere la truffa senza invitare a visitarla.")
            ], hint="Intervieni sui fatti osservati: qui non sono stati comunicati dati né aperti allegati.")
        ],
        "outro": "ROSA: «Adesso ho capito: prima verifico, poi decido. E quel conto alla rovescia può aspettare!»",
        "lessons": ["Un logo non prova l'autenticità.", "Verifica il dominio effettivo e usa contatti indipendenti.", "Scegli un intervento proporzionato a ciò che è realmente accaduto."]
    },
    {
        "id": "accesso", "title": "La chiave dimenticata", "client": "Signor Carlo",
        "role": "Artigiano · recupero account", "image": "studio.png", "color": "#71DCCD",
        "subtitle": "Tre buste, due account e una strada per rientrare.",
        "goal": "Ricostruire un percorso di recupero autorizzato senza indovinare o chiedere la password.",
        "intro": [
            ("CARLO", "Ho cambiato telefono e non entro più nel mio archivio di progetti. La password non la ricordo. Non possiamo provare il nome del mio cane?"),
            ("TU", "Prima vediamo quali strumenti di recupero ha preparato. Mi autorizza a seguirla, lasciando a lei l'inserimento dei dati riservati?"),
            ("CARLO", "Certo. Ho portato il portatile e le buste dei codici. Non so quale sia quella giusta."),
            ("MARTA · COLLEGA", "Nella simulazione trovi solo codici inventati. Non inserire mai tue password reali. Confronta gli identificativi: non tutti i fogli appartengono allo stesso account.")
        ],
        "evidence": [
            ("consenso", "Incarico e titolarità", "AUTORIZZAZIONE", "Carlo è presente e autorizza il recupero del proprio account.\nLa verifica del titolare prevista dal servizio è stata completata nella simulazione.\n\nServizio: ArchivioPro\nAccount: carlo.falegnameria\nID account: AP-204\n\nIl tecnico assiste; Carlo mantiene il controllo dei passaggi riservati."),
            ("device", "Portatile di Carlo", "DISPOSITIVO", "Il portatile è ancora autenticato su ArchivioPro.\nProfilo visualizzato: carlo.falegnameria · AP-204\n\nLa schermata di sicurezza indica: «Per recuperare l'accesso, avvia il percorso ufficiale. È disponibile un codice di recupero non utilizzato.»\n\nIl nuovo telefono non ha ancora l'app di autenticazione."),
            ("buste", "Tre buste nel cassetto", "INDIZIO", "BUSTA A — ArchivioPro / AP-119\nCodice dimostrativo: 846-210\n\nBUSTA B — FotoCasa / FC-204\nCodice dimostrativo: 592-318\n\nBUSTA C — ArchivioPro / AP-204\nCodice dimostrativo non utilizzato: 731-924\n\nTutti i codici di questo gioco sono fittizi."),
            ("procedura", "Percorso del servizio", "ISTRUZIONI", "ArchivioPro viene aperto dall'indirizzo salvato in precedenza, non da messaggi ricevuti.\n\nLa procedura simulata prevede:\n1. Verifica del titolare.\n2. Uso di un codice di recupero associato all'account.\n3. Nuova password unica, scelta dal titolare.\n4. Nuova configurazione MFA e nuovi codici di recupero.\n\nIn un caso reale si segue sempre la procedura del servizio specifico.")
        ],
        "stages": [
            stage("Individua il percorso", "Da dove inizi il recupero?", ["consenso", "device", "procedura"], [
                choice("Provo compleanno e nome del cane fino a entrare.", False, "Indovinare la password non è un percorso affidabile di recupero. Hai un canale ufficiale e il titolare presente."),
                choice("Uso il percorso ufficiale di ArchivioPro con Carlo e il suo codice di recupero.", True, "Hai verificato il contesto e individuato un fattore di recupero previsto dal servizio."),
                choice("Chiedo a Carlo di inviarmi tutte le sue password via email.", False, "Non serve raccogliere altre credenziali. Il titolare può eseguire i passaggi riservati con la tua assistenza.")
            ], hint="Il portatile e l'incarico riportano lo stesso identificativo dell'account."),
            stage("Abbina il codice", "Quale codice dimostrativo appartiene all'account da recuperare?", ["buste"], kind="code", answer="731924", hint="Confronta sia il nome del servizio sia l'ID AP-204. Il solo numero 204 non basta.", success="La busta C corrisponde a servizio e identificativo. Il recupero simulato è riuscito: non hai dovuto indovinare la vecchia password.", failure="Questo codice non corrisponde a servizio e account. Rileggi le tre buste e confronta entrambi gli identificativi."),
            stage("Metti al sicuro l'accesso", "Carlo è rientrato. Come completi il lavoro?", [], [
                choice("Rimetto una password facile da ricordare e disattivo ogni altra verifica.", False, "Togliere le protezioni risolve una difficoltà momentanea ma lascia l'account più esposto."),
                choice("Conservo io la nuova password: così la prossima volta facciamo prima.", False, "Il titolare deve mantenere il controllo delle credenziali. Non creare una copia personale della sua password."),
                choice("Carlo sceglie una password unica, configura MFA e conserva nuovi codici in un luogo sicuro.", True, "Hai affiancato recupero e prevenzione. Un gestore di password può aiutare Carlo a usare credenziali uniche.")
            ], hint="Il recupero deve ridurre la probabilità di ritrovarsi nella stessa situazione.")
        ],
        "outro": "CARLO: «Il nome del cane resta al cane. E sulle buste, da oggi, scrivo bene a quale account appartengono.»",
        "lessons": ["Assisti solo il titolare autorizzato e segui la procedura del servizio.", "Abbina gli strumenti di recupero all'account corretto.", "Password uniche, MFA e codici conservati bene facilitano sicurezza e recupero."]
    },
    {
        "id": "account", "title": "Messaggi che non ho scritto", "client": "Giulia",
        "role": "Illustratrice · assistenza da remoto", "image": "workshop.png", "color": "#B9A1FF",
        "subtitle": "Un accesso riuscito non racconta tutta la storia.",
        "goal": "Incrociare testimonianze e registri, poi contenere un accesso non autorizzato.",
        "intro": [
            ("GIULIA", "I clienti mi chiedono perché sto mandando link strani. Io oggi non ho scritto a nessuno!"),
            ("TU", "Guardiamo l'attività dell'account e gli eventi di questa mattina. Ha ricevuto richieste insolite?"),
            ("GIULIA", "Un messaggio sulla mia casella piena. E poi tante notifiche da approvare sul telefono… una l'ho accettata per farle smettere."),
            ("MARTA · COLLEGA", "Questa volta non basta un solo indizio. Confronta orari e azioni. Una posizione geografica diversa, da sola, non identifica un intruso.")
        ],
        "evidence": [
            ("chat", "Messaggio del falso supporto", "MESSAGGIO", "08:52 — Supporto PostaFacile\n«Spazio esaurito. Conferma la password su posta-verifica.example per evitare il blocco.»\n\nGIULIA: «Ho inserito la password. La pagina poi è diventata bianca.»"),
            ("log", "Registro degli accessi", "REGISTRO", "08:41 — Sessione abituale, PC di Giulia.\n08:58 — Nuovo browser, indirizzo IP insolito, password accettata.\n08:59 — MFA rifiutata.\n09:00 — MFA rifiutata.\n09:02 — MFA approvata. Nuova sessione S-88.\n09:05 — S-88: invio di 42 messaggi.\n\nGli orari sono tutti locali e riferiti alla stessa mattina."),
            ("testimonianza", "Chiedi a Giulia", "TESTIMONIANZA", "GIULIA: «Alle 09:02 ero al bar. Non stavo accedendo. Ho approvato una richiesta perché continuavano ad arrivare. Il mio PC era chiuso.»\n\nGiulia non riconosce i 42 messaggi inviati."),
            ("regole", "Impostazioni dell'account", "CONTROLLO", "09:06 — Sessione S-88 crea una regola di inoltro.\nDestinazione: archivio@posta-esterna.example\nFiltro: tutti i nuovi messaggi.\n\nÈ disponibile un dispositivo verificato e affidabile per eseguire il recupero ufficiale. Giulia autorizza l'intervento sul proprio account.")
        ],
        "stages": [
            stage("Formula una diagnosi", "Quale spiegazione è sostenuta dalle prove?", ["chat", "log", "testimonianza"], [
                choice("Il solo IP diverso dimostra chi è il colpevole.", False, "Un IP non identifica da solo una persona. Qui contano la sequenza, l'MFA non richiesta e le azioni non riconosciute."),
                choice("Credenziali raccolte dal falso supporto e richiesta MFA approvata hanno consentito una sessione abusiva.", True, "Messaggio, testimonianza e registro concordano. Hai ricostruito il meccanismo senza inventare l'identità dell'attaccante."),
                choice("Con MFA attiva nessun accesso abusivo è possibile.", False, "Giulia ha approvato una richiesta non iniziata da lei. La protezione dipende anche da come viene usata.")
            ], hint="Allinea le 08:52, le 09:02 e le 09:05: cosa cambia a ogni evento?"),
            stage("Contieni l'accesso", "Quali azioni includi nel piano? Seleziona tutte quelle pertinenti.", ["regole"], kind="multi", options=[
                "Da un dispositivo affidabile, seguire il recupero ufficiale e cambiare la password compromessa.",
                "Revocare le sessioni non riconosciute e controllare MFA e metodi di recupero.",
                "Rimuovere l'inoltro non autorizzato dopo averne documentato i dettagli.",
                "Cancellare ogni traccia prima di capire cosa è successo.",
                "Approvare altre richieste MFA per vedere se l'attacco si ferma."
            ], answer=[0,1,2], hint="Non fermarti alla password: considera sessioni, metodi di accesso e persistenza nell'account.", success="Hai considerato credenziali, sessioni e inoltro. Cambiare solo la password non sostituisce il controllo delle altre impostazioni.", failure="Il piano deve coprire credenziali, sessioni e regola di inoltro. Non cancellare le prove e non approvare richieste sconosciute."),
            stage("Avvisa e previeni", "Cosa consigli a Giulia e ai destinatari dei messaggi?", [], [
                choice("Non avviso nessuno: se io sono rientrato, i link inviati non sono più pericolosi.", False, "Il recupero dell'account non annulla i messaggi già consegnati."),
                choice("Spiego l'accaduto ai contatti interessati, senza rilanciare i link, e rifiuto e segnalo future richieste MFA inattese.", True, "Hai ridotto il rischio per gli altri e spiegato come reagire a una nuova pressione sulle notifiche."),
                choice("Consiglio di disattivare MFA perché le notifiche sono fastidiose.", False, "Il problema è stata un'approvazione inattesa, non l'esistenza della protezione.")
            ], hint="Pensa anche a chi ha ricevuto i messaggi, non soltanto all'account di Giulia.")
        ],
        "outro": "GIULIA: «Quelle notifiche non erano un fastidio da chiudere. Erano una richiesta che non avevo fatto io.»",
        "lessons": ["Incrocia registri e testimonianze: un singolo indizio può ingannare.", "Controlla sessioni, MFA, recupero e regole di inoltro.", "Non approvare richieste di accesso che non hai iniziato."]
    },
    {
        "id": "azienda", "title": "Lunedì, ore 09:17", "client": "Elena · Officina Forma",
        "role": "Piccola impresa · incidente finale", "image": "company.png", "color": "#FF8C86",
        "subtitle": "I progetti sono illeggibili. Le prove sono ancora lì.",
        "goal": "Contenere un incidente simulato e ricostruire una cronologia distinguendo i fatti dalle ipotesi.",
        "intro": [
            ("ELENA", "Siamo bloccati. I file dei clienti hanno nomi strani e non si aprono. Marco dice che è iniziato dopo un aggiornamento. Puoi aiutarci?"),
            ("TU", "Prima limitiamo i danni e coinvolgiamo chi gestisce i sistemi. Poi ricostruiamo gli eventi senza distruggere le prove."),
            ("ELENA", "Ti autorizzo ad assisterci. Il nostro referente IT è collegato da un dispositivo separato. Abbiamo conservato email, registri e una copia offline di venerdì."),
            ("MARTA · COLLEGA", "L'ultimo caso richiede le competenze degli altri. Non attribuire colpe senza prove: le testimonianze descrivono percezioni, i registri aiutano a verificarle.")
        ],
        "evidence": [
            ("allarme", "Situazione iniziale", "ALLARME", "09:17 — PC-MARCO sta modificando molti file nella cartella condivisa.\nI documenti diventano illeggibili e compare una richiesta di riscatto.\n\nIl referente IT può isolare la postazione dalla rete senza spegnerla. È disponibile un canale telefonico separato. Non è ancora noto quali altri sistemi siano coinvolti."),
            ("mail", "Email al reparto acquisti", "MESSAGGIO", "08:42 — Da: Ordini <ordini@fornitore-documenti.example>\nOggetto: Listino aggiornato — conferma entro oggi\nAllegato: Listino_2026.zip\n\nIl mittente si presenta come un fornitore abituale. L'indirizzo non coincide con quello nella rubrica contrattuale.\n\nL'allegato conteneva Listino_2026.exe, non un documento PDF."),
            ("marco", "Testimonianza di Marco", "TESTIMONIANZA", "MARCO: «Alle nove circa ho aperto il listino. Non vedevo bene l'estensione. È comparsa una finestra e l'ho chiusa. Pensavo fosse un aggiornamento. Più tardi i file non si aprivano.»\n\nMarco non conosce l'ora esatta: la sua stima va confrontata con i registri."),
            ("endpoint", "Registro della postazione", "REGISTRO", "08:48 — PC-MARCO: estratto Listino_2026.zip.\n08:49 — PC-MARCO: eseguito Listino_2026.exe.\n08:50 — Nuovo processo avvia connessioni non abituali.\n09:12 — PC-MARCO: modifica massiva dei file condivisi.\n09:17 — Allarme e richiesta di riscatto.\n\nOrari sincronizzati, stesso fuso orario."),
            ("server", "Registro e aggiornamenti", "RISCONTRO", "09:12 — La cartella condivisa registra modifiche provenienti da PC-MARCO.\nL'aggiornamento programmato è terminato alle 07:30, senza errori.\n\nI registri disponibili non provano se siano state sottratte copie dei dati. Non sono sufficienti per identificare la persona responsabile dell'attacco."),
            ("backup", "Copia e piano di recupero", "RISORSE", "Ultima copia offline: venerdì, ore 18:00.\nUltima prova di ripristino: due settimane fa, riuscita.\n\nLa copia deve comunque essere verificata prima dell'uso. Le modifiche successive a venerdì potrebbero andare perse.\nIl referente IT coordina conservazione delle prove, bonifica, verifica del perimetro e ripristino su sistemi affidabili.")
        ],
        "stages": [
            stage("Prima limita i danni", "L'attività è ancora in corso. Qual è la prima decisione?", ["allarme"], [
                choice("Con il referente IT isolo la postazione dalla rete, preservo le prove e coordino la risposta sul canale separato.", True, "Nel contesto descritto l'isolamento è disponibile e limita la propagazione; preservare la postazione permette le analisi successive."),
                choice("Formatto subito il PC e cancello tutti i registri.", False, "Distruggeresti prove prima di capire il perimetro dell'incidente e senza fermare eventuali altre fonti."),
                choice("Aspetto di finire l'indagine mentre il PC continua a modificare i file.", False, "L'attività è in corso: contenimento e raccolta delle prove vanno coordinati senza lasciare proseguire il danno.")
            ], hint="Il fascicolo specifica una possibilità di isolamento senza spegnimento e un referente autorizzato."),
            stage("Ricostruisci la sequenza", "Ordina gli eventi dal primo all'ultimo. Seleziona una riga e usa Sposta su / Sposta giù.", ["mail", "marco", "endpoint", "server"], kind="timeline", events=[
                "Arriva l'email con il falso listino.",
                "Viene eseguito Listino_2026.exe su PC-MARCO.",
                "Iniziano le modifiche massive dei file condivisi.",
                "Scatta l'allarme e compare la richiesta di riscatto."
            ], initial=[2,0,3,1], answer=[0,1,2,3], hint="Usa gli orari dei registri: 08:42, 08:49, 09:12 e 09:17. La stima di Marco è meno precisa.", success="La cronologia collega il messaggio all'esecuzione e poi al danno. L'aggiornamento delle 07:30 non spiega questa sequenza.", failure="La sequenza non coincide con i registri. Rileggi gli orari, distinguendo esecuzione dell'allegato e comparsa dei danni."),
            stage("Scrivi una conclusione", "Quale conclusione puoi sostenere nel rapporto?", [], [
                choice("Marco ha attaccato deliberatamente l'azienda e tutti i dati sono stati rubati.", False, "Confondi un'azione osservata con un'intenzione e un'esfiltrazione non dimostrate."),
                choice("Il falso listino è collegato all'esecuzione e alla cifratura; eventuale sottrazione di dati e identità dell'attaccante restano da accertare.", True, "Hai separato evidenze, ipotesi e limiti. Un rapporto utile dichiara anche ciò che non sappiamo."),
                choice("La causa è sicuramente l'aggiornamento, perché Marco lo ricorda così.", False, "La testimonianza va verificata. I registri collocano l'aggiornamento prima degli eventi e collegano il danno a un altro processo.")
            ], hint="Una conclusione può essere utile anche se non identifica il colpevole e non risolve ogni dubbio."),
            stage("Prepara la ripartenza", "Quali elementi includi nel piano concordato con il referente IT?", ["backup"], kind="multi", options=[
                "Conservare le prove e verificare quali sistemi e account sono coinvolti.",
                "Bonificare, verificare la copia offline e ripristinare su sistemi affidabili.",
                "Comunicare i limiti del recupero: i dati successivi alla copia potrebbero mancare.",
                "Ricollegare immediatamente ogni macchina senza controlli.",
                "Promettere il recupero completo e l'assenza di furto di dati."
            ], answer=[0,1,2], hint="Una copia utile non elimina la necessità di verifiche. Considera anche cosa dire ai clienti e alla direzione.", success="Hai progettato una ripartenza verificabile, con limiti espliciti. La formazione del personale e controlli aggiornati fanno parte del lavoro successivo.", failure="Seleziona conservazione delle prove, ripristino verificato e comunicazione dei limiti. Evita riconnessioni premature e garanzie senza riscontri.")
        ],
        "outro": "ELENA: «Finalmente abbiamo una sequenza comprensibile e un piano. Non una promessa magica: sappiamo da dove ripartire.»",
        "lessons": ["Contieni e preserva le prove con chi coordina la risposta.", "Incrocia email, registri e testimonianze su una cronologia comune.", "Distingui i fatti dalle ipotesi e comunica i limiti del recupero."]
    }
]
