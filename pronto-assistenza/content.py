"""Sceneggiatura e casi interamente fittizi. Nessun servizio reale viene contattato."""


def choice(label, ok, feedback):
    return {"label": label, "ok": ok, "feedback": feedback}


def stage(title, question, required, choices=None, **extra):
    return dict(title=title, question=question, required=required, choices=choices or [], **extra)


CASES = [
    {
        "id": "multa",
        "title": "Una multa inattesa",
        "client": "Signora Rosa",
        "character": "rosa",
        "role": "Pensionata · phishing e verifica",
        "location": "Casa di Rosa",
        "image": "home.png",
        "color": "#FFBF69",
        "subtitle": "Una scadenza di trenta minuti e un dominio che imita il Comune.",
        "goal": "Distinguere i veri segnali di phishing dai falsi miti e verificare la richiesta su un canale indipendente.",
        "intro": [
            ("ROSA", "Pronto, assistenza? Mi è arrivata una multa via email. Dice che se non pago entro mezz'ora l'importo raddoppia. Ho paura di combinare un guaio!"),
            ("TU", "Niente fretta, signora Rosa: le scadenze di pochi minuti sono quasi sempre un campanello d'allarme. Ha già cliccato qualcosa?"),
            ("ROSA", "No, non ho toccato niente. Però c'è lo stemma del Comune e il collegamento inizia con https… anche se ieri la mia auto non si è mossa dal garage."),
            ("MARTA · COLLEGA", "Consulta le prove nel fascicolo a destra: quelle richieste dal passaggio sono evidenziate. Puoi rileggerle mentre rispondi; nuove prove si sbloccano man mano che l'indagine avanza.")
        ],
        "unlocks": {"rosa": 1, "comune": 2},
        "evidence": [
            (
                "email",
                "Email ricevuta",
                "MESSAGGIO",
                "Da: Ufficio Verbali <avvisi@pagamenti-verbali.example>\n"
                "A: rosa@posta.example\n"
                "Oggetto: ULTIMO AVVISO — verbale n. 0841\n\n"
                "Gentile cittadino, risulta insoluto un verbale di € 84,50.\n"
                "Mancano 30 MINUTI prima del raddoppio automatico della sanzione.\n\n"
                "Pulsante: [Consulta il verbale e paga subito]\n"
                "Assistenza telefonica dedicata: 899-014-882.example\n\n"
                "Non contatti il centralino del Comune: la pratica è gestita solo tramite questo avviso.\n"
                "(Nota: lo stemma grafico del Comune è presente nell'intestazione)."
            ),
            (
                "link",
                "Ispezione del collegamento",
                "ANALISI DEL LINK",
                "Testo mostrato sul pulsante: «Consulta il verbale e paga subito»\n"
                "Indirizzo effettivo rilevato (anteprima simulata, non aperta):\n"
                "https://comune.borgoluce.it.pagamenti-rapidi.example/verbale?id=0841\n\n"
                "Scomposizione dell'indirizzo:\n"
                "• Protocollo: https:// (connessione cifrata verso il server di destinazione)\n"
                "• Sottodomini ingannevoli: comune.borgoluce.it\n"
                "• Dominio reale registrato: pagamenti-rapidi.example\n\n"
                "Chiunque registri un dominio può creare sottodomini con parole a scelta e attivare un certificato HTTPS gratuito."
            ),
            (
                "rosa",
                "Colloquio con Rosa",
                "TESTIMONIANZA",
                "ROSA: «Non ho cliccato il pulsante e non ho inserito carte o password. Nell'email non c'è scritta nemmeno la targa della mia auto.»\n\n"
                "ROSA: «Nel cassetto ho una bolletta dell'acqua del Comune di Borgoluce con il numero del centralino ufficiale, diverso da quello scritto nell'email.»\n\n"
                "Nota tecnica: il ricordo dell'auto in garage ieri non basta da solo a escludere un verbale di giorni precedenti; serve una verifica sul canale autentico."
            ),
            (
                "comune",
                "Riscontro del Comune",
                "RISCONTRO",
                "Canale usato: centralino ufficiale del Comune (ricavato dalla bolletta cartacea di Rosa, non dall'email).\n\n"
                "OPERATORE UFFICIO VERBALI: «Il dominio pagamenti-rapidi.example non appartiene al Comune e non inviamo solleciti con raddoppio in trenta minuti. I nostri avvisi riportano sempre targa e codice PagoPA verificabile sul portale istituzionale. Conservi l'email per segnalarla.»"
            ),
        ],
        "stages": [
            stage(
                "Analizza gli indizi tecnici",
                "Esamina email e link: seleziona tutti i veri segnali di phishing (evitando i falsi miti).",
                ["email", "link"],
                kind="inspect",
                items=[
                    "Il dominio effettivo è pagamenti-rapidi.example; 'comune.borgoluce.it' è solo un sottodominio.",
                    "Impone un conto alla rovescia di 30 minuti e scoraggia il contatto con gli uffici comunali.",
                    "Il mittente avvisi@pagamenti-verbali.example non appartiene a un dominio istituzionale del Comune.",
                    "L'indirizzo inizia con https://, quindi il sito è certificato come ente pubblico.",
                    "L'importo contiene centesimi (€ 84,50), dettaglio impossibile in un vero verbale."
                ],
                answer=[0, 1, 2],
                hint="Controlla dove finisce il dominio prima della barra '/', la pressione psicologica e l'indirizzo del mittente. Ricorda che HTTPS non certifica l'identità del Comune.",
                partial="Hai individuato indizi reali, ma ne manca almeno un altro tra dominio effettivo, mittente incoerente e pressione per isolare la vittima.",
                success="Ottima analisi: hai smascherato sottodominio ingannevole, mittente estraneo e urgenza artificiale, senza cadere nel falso mito del lucchetto HTTPS.",
                failure="Attenzione a distinguere anomalie reali e falsi miti: HTTPS può essere attivo anche su siti truffaldini e i centesimi sono normali; concentrati su dominio reale, mittente e pressione."
            ),
            stage(
                "Scegli il canale di verifica",
                "Rosa teme comunque la scadenza. Come verifichi in modo sicuro se esiste davvero una multa?",
                ["rosa"],
                [
                    choice(
                        "Chiamo il numero di assistenza riportato in fondo all'email per chiedere conferma della targa.",
                        False,
                        "Chi invia un'email fraudolenta controlla anche i numeri di telefono scritti nel messaggio: risponderà un complice."
                    ),
                    choice(
                        "Apro il collegamento in modalità in incognito: così posso controllare il sito senza correre rischi.",
                        False,
                        "La navigazione in incognito non protegge dal phishing e può comunque confermare all'attaccante che l'indirizzo email è attivo."
                    ),
                    choice(
                        "Contatto il Comune usando un recapito indipendente, come il centralino sulla bolletta di Rosa o il sito istituzionale cercato a parte.",
                        True,
                        "Perfetto: una verifica fuori banda (out-of-band) usa solo recapiti ottenuti da fonti ufficiali indipendenti dal messaggio sospetto."
                    ),
                    choice(
                        "Archivio il caso senza verifiche: se ieri l'auto era in garage è impossibile avere multe.",
                        False,
                        "Un verbale reale potrebbe riferirsi a settimane prima. Il metodo corretto si basa sulla verifica del canale ufficiale, non solo sulla memoria."
                    ),
                ],
                hint="Confronta i due recapiti disponibili: quello dentro l'email sospetta e quello già in possesso di Rosa su un documento ufficiale."
            ),
            stage(
                "Interpreta il riscontro",
                "Ora hai la risposta del Comune nel fascicolo. Come spieghi la situazione a Rosa?",
                ["comune"],
                [
                    choice(
                        "Il riscontro indipendente conferma che dominio e procedura sono falsi: è phishing e la scadenza di 30 minuti serve solo a non far riflettere.",
                        True,
                        "Spiegazione chiara e fondata: colleghi gli indizi tecnici alla conferma dell'ente, togliendo efficacia alla leva della paura."
                    ),
                    choice(
                        "Conviene pagare comunque € 84,50 per sicurezza e poi chiedere il rimborso allo sportello comunale.",
                        False,
                        "Pagare su un portale di phishing consegna denaro e dati della carta direttamente ai truffatori, senza alcun verbale reale da rimborsare."
                    ),
                    choice(
                        "Rispondo al mittente allegando la carta d'identità di Rosa per chiedere l'annullamento della pratica.",
                        False,
                        "Rispondere a un indirizzo di phishing inviando documenti espone la cliente a furto d'identità."
                    ),
                    choice(
                        "Lo stemma del Comune nell'email dimostra che i server comunali sono stati violati.",
                        False,
                        "Copiare un logo pubblico in un'email non richiede alcuna intrusione nei sistemi del Comune."
                    ),
                ],
                hint="Leggi la prova appena sbloccata «Riscontro del Comune» e unisci la conferma dell'operatore agli indizi trovati."
            ),
            stage(
                "Chiudi con misura",
                "Rosa non ha cliccato il link né inserito dati. Quale intervento conclusivo è proporzionato?",
                [],
                [
                    choice(
                        "Formatto il portatile e faccio bloccare tutte le carte bancarie di Rosa.",
                        False,
                        "Senza clic, download o inserimento di dati, formattare e bloccare carte crea disagio inutile e sproporzionato ai fatti."
                    ),
                    choice(
                        "Segnalo e archivio l'email come phishing, lasciando a Rosa due regole pratiche su dominio reale e contatti indipendenti.",
                        True,
                        "Intervento proporzionato ed educativo: risolvi il caso senza allarmismi e rafforzi l'autonomia della cliente."
                    ),
                    choice(
                        "Inoltro l'email originale agli amici di Rosa chiedendo loro di provare ad aprire il link.",
                        False,
                        "Rilanciare un link malevolo attivo mette a rischio altre persone. Gli avvisi si danno descrivendo la truffa, mai diffondendo il link."
                    ),
                    choice(
                        "Imposto un filtro che cancella qualsiasi futura email contenente la parola 'verbale' o 'Comune'.",
                        False,
                        "Un blocco per parole generiche nasconderebbe anche comunicazioni civiche legittime."
                    ),
                ],
                hint="Valuta cosa è effettivamente successo sul computer di Rosa: nessuna interazione col link e nessun dato inviato."
            ),
        ],
        "outro": "ROSA: «Adesso guardo dove finisce davvero l'indirizzo prima della barra, non lo stemma. E se mettono fretta, io chiamo il numero vero!»",
        "lessons": [
            "Il lucchetto HTTPS e un logo copiato non garantiscono l'identità del mittente: conta il dominio reale.",
            "Verifica sempre richieste urgenti tramite un recapito ufficiale indipendente dal messaggio ricevuto.",
            "Commisura la risposta ai fatti accertati: se non c'è stata interazione, segnala ed educa senza interventi distruttivi."
        ],
    },
    {
        "id": "accesso",
        "title": "La chiave dimenticata",
        "client": "Signor Carlo",
        "character": "carlo",
        "role": "Artigiano · recupero account",
        "location": "Bottega di Carlo",
        "image": "studio.png",
        "color": "#71DCCD",
        "subtitle": "Un telefono nuovo, tre buste nel cassetto e un codice monouso da individuare.",
        "goal": "Guidare un recupero account autorizzato abbinando servizio, ID e codice monouso valido, senza raccogliere password.",
        "intro": [
            ("CARLO", "Si è rotto il telefono vecchio e sul nuovo non entro più nell'archivio dei disegni dei mobili! Non ricordo la password… proviamo col nome del mio cane e qualche data?"),
            ("TU", "Meglio evitare tentativi a caso che bloccano l'account. Vediamo prima quali strumenti ufficiali di recupero ha conservato, lasciando a lei la digitazione delle credenziali."),
            ("CARLO", "Ho qui il portatile della bottega e una scatola con tre buste di codici stampati, ma ho fatto un po' di confusione con le etichette."),
            ("MARTA · COLLEGA", "Ricorda: tutti i codici qui sono fittizi. Controlla con precisione nome del servizio, identificativo dell'account e stato di utilizzo dei codici monouso.")
        ],
        "unlocks": {"buste": 1},
        "evidence": [
            (
                "consenso",
                "Incarico e titolarità",
                "AUTORIZZAZIONE",
                "Titolare presente in bottega: Carlo, artigiano.\n"
                "Autorizzazione: assistenza guidata al recupero dell'account professionale.\n\n"
                "Servizio da recuperare: ArchivioPro\n"
                "Utente: carlo.falegnameria\n"
                "Identificativo account: AP-204\n\n"
                "Regola operativa: il tecnico guida la procedura ma Carlo inserisce personalmente password e segreti."
            ),
            (
                "device",
                "Portatile della bottega",
                "DISPOSITIVO",
                "Stato del browser su PC-BOTTEGA:\n"
                "• Pagina aperta dai segnalibri locali fidati di ArchivioPro.\n"
                "• Account rilevato: carlo.falegnameria (ID: AP-204).\n"
                "• Messaggio di sicurezza: «Sessione scaduta. Per reimpostare l'accesso senza il vecchio telefono MFA, verifica l'email del titolare e inserisci un codice di recupero monouso non ancora utilizzato.»"
            ),
            (
                "procedura",
                "Procedura di ArchivioPro",
                "ISTRUZIONI",
                "Flusso ufficiale di recupero ArchivioPro:\n"
                "1. Conferma di titolarità sull'email registrata di Carlo (completata).\n"
                "2. Inserimento di un codice di recupero MONOUSO valido associato esattamente all'ID account.\n"
                "3. Scelta di una nuova password unica da parte del titolare.\n"
                "4. Registrazione della nuova app MFA sul nuovo telefono e stampa di nuovi codici (che invalidano il foglio precedente)."
            ),
            (
                "buste",
                "Buste dei codici nel cassetto",
                "INDIZIO",
                "BUSTA A — Servizio: ArchivioPro · Account: AP-119 (vecchio profilo di prova)\n"
                "• Codice dimostrativo: 846-210 [NON UTILIZZATO]\n\n"
                "BUSTA B — Servizio: FotoCasa · Account: FC-204\n"
                "• Codice dimostrativo: 592-318 [NON UTILIZZATO]\n\n"
                "BUSTA C — Servizio: ArchivioPro · Account: AP-204\n"
                "• Codice 1: 418-605 [annotato a matita: GIÀ USATO il 14/03]\n"
                "• Codice 2: 731-924 [NON UTILIZZATO]\n\n"
                "(Tutti i codici presenti sono inventati per la simulazione)."
            ),
        ],
        "stages": [
            stage(
                "Imposta il recupero autorizzato",
                "Qual è il modo corretto per avviare il rientro nell'account di Carlo?",
                ["consenso", "device", "procedura"],
                [
                    choice(
                        "Provo combinazioni con nome del cane, anno di nascita e nome della bottega finché non si sblocca.",
                        False,
                        "Indovinare la password può attivare blocchi anti-intrusione e non risolve l'assenza dell'app MFA sul nuovo telefono."
                    ),
                    choice(
                        "Seguo con Carlo il flusso ufficiale di ArchivioPro dai suoi segnalibri, usando un codice di recupero valido.",
                        True,
                        "Esatto: titolarità verificata, indirizzo aperto da fonte fidata e strumento di recupero previsto dal servizio."
                    ),
                    choice(
                        "Chiedo a Carlo di scrivermi su un foglio tutte le password che usa sugli altri siti per testarle.",
                        False,
                        "Un tecnico corretto non raccoglie le password del cliente: riduce l'esposizione lasciando al titolare i campi riservati."
                    ),
                    choice(
                        "Scarico da un forum uno strumento non ufficiale per aggirare la schermata MFA del browser.",
                        False,
                        "Programmi di bypass trovati online sono spesso trojan ruba-credenziali e violano le procedure di sicurezza."
                    ),
                ],
                hint="Controlla l'ID dell'account sul portatile e i quattro passaggi previsti nella procedura ufficiale di ArchivioPro."
            ),
            stage(
                "Abbina il codice monouso",
                "Consulta le buste sbloccate e inserisci il codice di recupero valido per l'account di Carlo.",
                ["buste"],
                kind="code",
                answer="731924",
                wrong_codes={
                    "846210": "846-210 appartiene alla Busta A (ArchivioPro · AP-119), un vecchio profilo di prova: a Carlo serve AP-204.",
                    "592318": "592-318 ha il numero 204, ma appartiene al servizio FotoCasa (FC-204), non ad ArchivioPro!",
                    "418605": "Hai trovato la Busta C giusta (ArchivioPro · AP-204), ma 418-605 è già stato usato a marzo! I codici di recupero sono monouso."
                },
                hint="Devono coincidere tre elementi: servizio ArchivioPro, ID AP-204 e stato NON UTILIZZATO.",
                success="Perfetto! Hai abbinato servizio (ArchivioPro), identificativo (AP-204) e codice monouso non ancora consumato (731-924).",
                failure="Codice non valido per questo recupero. Verifica insieme nome del servizio, ID AP-204 e che il codice non sia già stato usato."
            ),
            stage(
                "Metti al sicuro il nuovo accesso",
                "Carlo è rientrato nell'archivio. Seleziona tutte le azioni corrette per completare la messa in sicurezza.",
                [],
                kind="multi",
                options=[
                    "Far scegliere a Carlo una password unica e robusta (es. con un gestore di password), diversa da FotoCasa e dall'email.",
                    "Configurare l'app MFA sul nuovo telefono e generare nuovi codici di recupero, etichettando chiaramente la nuova busta.",
                    "Rimuovere il vecchio telefono rotto dai dispositivi MFA autorizzati nell'account.",
                    "Conservare una copia della nuova password di Carlo nel PC del tuo laboratorio per future emergenze.",
                    "Disattivare del tutto la MFA così al prossimo cambio telefono basterà una password semplice."
                ],
                answer=[0, 1, 2],
                hint="Pensa a credenziali uniche, continuità della MFA sul nuovo dispositivo, pulizia del vecchio telefono e riservatezza esclusiva del titolare.",
                partial="Le azioni scelte sono corrette, ma il piano non è ancora completo: verifica password unica, nuova MFA/codici e rimozione del vecchio dispositivo.",
                success="Lavoro impeccabile: password unica sotto il controllo esclusivo di Carlo, MFA aggiornata con nuovi codici e vecchio dispositivo revocato.",
                failure="Nel piano c'è un errore o manca un passaggio essenziale: non conservare mai copie delle password dei clienti e non disattivare la MFA."
            ),
        ],
        "outro": "CARLO: «Il nome del cane resta al cane! Ho il gestore di password, l'app sul telefono nuovo e una busta etichettata come si deve.»",
        "lessons": [
            "Assisti il titolare tramite i canali ufficiali senza farti consegnare le sue password.",
            "I codici di recupero vanno associati a servizio e ID esatti e sono monouso: una volta usati vanno rigenerati.",
            "Evita il riuso delle password tra servizi diversi e aggiorna dispositivi MFA e codici di emergenza."
        ],
    },
    {
        "id": "vishing",
        "title": "Chiamata dall'antifrode",
        "client": "Matteo · Caffè Centrale",
        "character": "matteo",
        "role": "Titolare bar · vishing e teleassistenza",
        "location": "Caffè Centrale · bancone",
        "image": "cafe.png",
        "color": "#FFA366",
        "subtitle": "Un SMS nella chat della banca, il numero verde sul display e una richiesta urgente.",
        "goal": "Riconoscere spoofing telefonico/SMS, trappola del codice OTP e abuso di software di teleassistenza.",
        "intro": [
            ("MATTEO", "Meno male che sei passato al bar! Mi ha appena chiamato l'ufficio antifrode di BancaRocca: dicono che sta partendo un bonifico sospetto da 1.480 euro dal conto del locale!"),
            ("TU", "Fermati un attimo, Matteo. Hai già comunicato codici o installato qualcosa mentre eri al telefono?"),
            ("MATTEO", "Mi hanno fatto scaricare un programma di supporto sul portatile della cassa. Poi è arrivato un codice SMS per 'annullare il bonifico', ma è entrato un cliente, li ho messi in attesa e ho chiamato te!"),
            ("MARTA · COLLEGA", "Caso delicatissimo: i truffatori combinano SMS falsificati, numero chiamante contraffatto (spoofing) e strumenti legittimi di accesso remoto. Leggi bene il testo esatto dell'OTP!")
        ],
        "unlocks": {"portatile_bar": 1, "banca_vera": 2},
        "evidence": [
            (
                "sms_chiamata",
                "SMS e registro chiamate",
                "MESSAGGIO",
                "Smartphone di Matteo — Conversazione «BancaRocca»:\n"
                "• Ore 11:04 (SMS precedente autentico): «Addebito POS fornitura caffè € 190,00.»\n"
                "• Ore 11:06 (Nuovo SMS nella stessa chat): «AVVISO: accesso anomalo rilevato. Conferma subito i dati su https://bancarocca-verifica.example o attendi chiamata operatore.»\n\n"
                "Registro chiamate:\n"
                "• Ore 11:08 — Chiamata ricevuta da +39 800 120 990 (coincide col Numero Verde stampato sui volantini della banca).\n"
                "MATTEO: «Prima della chiamata avevo aperto quel link dell'SMS e inserito utente e password, ma la pagina dava errore di caricamento.»"
            ),
            (
                "otp",
                "Testo del codice OTP ricevuto",
                "MESSAGGIO",
                "Ore 11:14 — SMS da BancaRocca:\n"
                "«CODICE OTP: 492817 — Usa questo codice SOLO per AUTORIZZARE il bonifico istantaneo di EUR 1.480,00 verso IBAN LT00-xxxx. NON comunicarlo MAI a nessuno: nessun operatore BancaRocca chiede codici OTP per annullare operazioni.»\n\n"
                "MATTEO: «Al telefono l'operatore insisteva: 'Mi legga subito le 6 cifre entro un minuto così blocchiamo il bonifico prima che parta!'»"
            ),
            (
                "portatile_bar",
                "Ispezione postazione cassa",
                "CONTROLLO",
                "Controllo rapido su PC-CASSA (ore 11:16):\n"
                "• [ATTIVO] Processo TeleSupporto_Client.exe avviato alle 11:11 — sessione remota ID 994-102 connessa in attesa di conferma condivisione schermo.\n"
                "• [RETE] PC-CASSA è collegato alla rete Wi-Fi aperta «CaffeCentrale_Ospiti» condivisa con i tavolini dei clienti, senza rete separata.\n"
                "• [USB] Stampante fiscale collegata localmente via cavo USB.\n"
                "• [SISTEMA] Aggiornamento definizioni di sicurezza completato ieri alle 22:00."
            ),
            (
                "banca_vera",
                "Verifica con la vera banca",
                "RISCONTRO",
                "Chiamata effettuata da un altro telefono componendo a mano il numero antifrode sul retro della carta di Matteo:\n\n"
                "VERO SERVIZIO ANTIFRODE: «Il nostro numero verde 800 riceve soltanto e non effettua mai chiamate in uscita: il numero sul suo display è stato falsificato (Caller ID spoofing). Qualcuno ha usato le sue credenziali per predisporre un bonifico da € 1.480 e aspettava il suo OTP per autorizzarlo. Abbiamo bloccato l'accesso e annullato l'operazione in sospeso.»"
            ),
        ],
        "stages": [
            stage(
                "Smonta l'inganno telefonico",
                "Il finto operatore è ancora in attesa del codice OTP e il numero sul display era identico al numero verde. Cosa sta succedendo?",
                ["sms_chiamata", "otp"],
                [
                    choice(
                        "L'SMS è nella conversazione ufficiale e il numero verde coincide: l'operatore è autentico, conviene dettargli subito l'OTP.",
                        False,
                        "Sia il mittente alfanumerico degli SMS sia il numero chiamante possono essere falsificati (spoofing), facendo apparire il messaggio nella chat vera."
                    ),
                    choice(
                        "È vishing con spoofing di SMS e numero: hanno rubato la password col link e chiedono l'OTP per AUTORIZZARE il bonifico, non per bloccarlo.",
                        True,
                        "Diagnosi perfetta! L'SMS dell'OTP lo dice chiaramente: quel codice autorizza l'uscita di 1.480 €, esattamente l'opposto di quanto racconta la voce al telefono."
                    ),
                    choice(
                        "Leggo solo le prime tre cifre del codice OTP per mettere alla prova l'operatore.",
                        False,
                        "Restare al telefono con un ingegnere sociale aumenta la pressione psicologica. La chiamata va interrotta subito."
                    ),
                    choice(
                        "È solo un falso allarme: visto che Matteo non ha letto l'OTP, non c'è alcun rischio né per l'account né per il portatile.",
                        False,
                        "Matteo ha già inserito utente e password sul link dell'SMS e ha avviato un programma di accesso remoto sul PC della cassa!"
                    ),
                ],
                hint="Confronta ciò che Matteo ha inserito alle 11:06 sul link dell'SMS con la frase esatta scritta dentro l'SMS del codice OTP delle 11:14."
            ),
            stage(
                "Ispeziona la postazione del bar",
                "Esamina i rilievi su PC-CASSA: seleziona tutti i rischi di sicurezza reali su cui intervenire.",
                ["portatile_bar"],
                kind="inspect",
                items=[
                    "Sessione attiva di TeleSupporto_Client.exe avviata su indicazione dello sconosciuto.",
                    "Credenziali home banking già compromesse sul falso link bancarocca-verifica.example.",
                    "PC gestionale della cassa collegato alla stessa rete Wi-Fi aperta usata dai clienti del bar.",
                    "Stampante fiscale collegata direttamente via cavo USB alla cassa.",
                    "Aggiornamento automatico delle definizioni di sicurezza eseguito la sera precedente."
                ],
                answer=[0, 1, 2],
                hint="Cerca i tre fronti esposti: controllo remoto sul PC, password bancaria già digitata sul sito truffa e mancata separazione della rete Wi-Fi.",
                partial="Hai individuato rischi reali, ma controlla tutti e tre i punti critici: software di accesso remoto, credenziali bancarie esposte e Wi-Fi condiviso.",
                success="Occhio clinico: accesso remoto da troncare, credenziali bancarie già in mano agli attaccanti e rete Wi-Fi clienti non separata dalla cassa.",
                failure="Distingui le normali dotazioni del negozio (stampante USB, aggiornamenti regolari) dalle tre esposizioni attive: teleassistenza, credenziali e Wi-Fi unico."
            ),
            stage(
                "Contieni la frode in corso",
                "Con il riscontro della vera banca, quali azioni includi subito nel piano di intervento?",
                ["banca_vera"],
                kind="multi",
                options=[
                    "Chiudere immediatamente la chiamata, scollegare PC-CASSA dalla rete e disinstallare TeleSupporto_Client verificando il sistema.",
                    "Con il vero servizio antifrode, bloccare le credenziali compromesse e impostarne di nuove da un dispositivo pulito.",
                    "Configurare sul router una rete Wi-Fi ospiti isolata da PC-CASSA e dai sistemi di pagamento.",
                    "Usare il tasto 'Richiama' del registro telefonico per contestare la truffa all'operatore.",
                    "Condividere lo schermo per pochi secondi così da fotografare il volto del truffatore."
                ],
                answer=[0, 1, 2],
                hint="Interrompi ogni canale aperto dall'attaccante (telefono e software remoto), metti in sicurezza il conto tramite il canale autentico e separa la rete del locale.",
                partial="Azioni giuste, ma assicurati di coprire tutti e tre gli ambiti: rimozione accesso remoto, reset bancario su canale autentico e separazione Wi-Fi.",
                success="Contenimento completo: bonifico sventato, accesso remoto eliminato, credenziali rigenerate in sicurezza e rete del bar finalmente separata da quella ospiti.",
                failure="Non richiamare e non concedere mai condivisione schermo. Includi disconnessione/rimozione del tool remoto, blocco credenziali con la vera banca e separazione Wi-Fi."
            ),
            stage(
                "Prevenzione al bancone",
                "Quale regola pratica lasci a Matteo e ai collaboratori del Caffè Centrale?",
                [],
                [
                    choice(
                        "Nessuna banca chiede codici OTP o teleassistenza per annullare pagamenti: si riaggancia e si compone a mano il numero ufficiale.",
                        True,
                        "Regola chiara, memorabile e decisiva contro vishing e spoofing telefonico."
                    ),
                    choice(
                        "Fidarsi degli SMS solo quando compaiono dentro la conversazione storica della banca.",
                        False,
                        "È proprio il tranello appena visto: lo spoofing del mittente fa inserire l'SMS falso nella conversazione legittima."
                    ),
                    choice(
                        "Disattivare gli SMS informativi della banca per evitare confusione durante l'orario di punta.",
                        False,
                        "Gli avvisi ufficiali e il testo chiaro dell'OTP sono stati preziosi per accorgersi dell'importo e dell'operazione reale."
                    ),
                    choice(
                        "Fornire codici OTP al telefono solo se l'interlocutore conosce già la partita IVA del bar.",
                        False,
                        "Partita IVA, indirizzo e nome del titolare sono dati facilmente reperibili e non provano mai l'identità bancaria."
                    ),
                ],
                hint="Ricorda perché né il nome nella chat SMS né il numero verde sul display bastano a fidarsi di una telefonata in ingresso."
            ),
        ],
        "outro": "MATTEO: «Caffè pagato! Se non leggevo la parola AUTORIZZARE nell'SMS, a quest'ora i 1.480 euro erano già spariti. E il Wi-Fi clienti ora sta per conto suo.»",
        "lessons": [
            "Numero chiamante e mittente SMS possono essere falsificati (spoofing) anche dentro la chat della banca.",
            "Leggi sempre cosa autorizza un codice OTP: nessun servizio legittimo ti chiede un OTP o un software remoto per 'annullare' un pagamento.",
            "Nelle piccole attività, separa sempre la rete Wi-Fi degli ospiti dai dispositivi di cassa e amministrazione."
        ],
    },
    {
        "id": "account",
        "title": "Messaggi che non ho scritto",
        "client": "Giulia",
        "character": "giulia",
        "role": "Illustratrice · assistenza da remoto",
        "location": "Laboratorio · assistenza da remoto",
        "image": "workshop.png",
        "color": "#B9A1FF",
        "subtitle": "Notifiche insistenti al mattino e una regola nascosta nella posta.",
        "goal": "Correlare phishing, abuso di notifiche MFA (MFA fatigue), sessioni attive e regole di persistenza.",
        "intro": [
            ("GIULIA", "Ti chiamo in emergenza: tre clienti mi hanno appena scritto chiedendomi perché sto inviando link a fatture strane. Io stamattina non ho mandato nessuna email!"),
            ("TU", "Controlliamo subito da remoto gli eventi del tuo account, Giulia. Prima che iniziasse tutto, hai ricevuto avvisi o notifiche sul telefono?"),
            ("GIULIA", "Un messaggio che diceva 'spazio casella esaurito'… e poco dopo una raffica di notifiche di accesso sul telefono mentre ero in fila. Una l'ho toccata su 'Approva' solo per farle smettere!"),
            ("MARTA · COLLEGA", "Classico scenario da ricostruire incrociando gli orari: un singolo dettaglio isolato non basta, e dopo un accesso abusivo bisogna sempre cercare eventuali meccanismi di persistenza.")
        ],
        "unlocks": {"regole": 1},
        "evidence": [
            (
                "chat",
                "Avviso del falso supporto",
                "MESSAGGIO",
                "Ore 08:52 — Messaggio ricevuto da «Team Quota PostaFacile»:\n"
                "«Attenzione: spazio al 99%. Conferma subito la tua password su https://posta-verifica-quota.example per non perdere le email dei clienti.»\n\n"
                "GIULIA: «Ero di fretta e ho inserito la mia password alle 08:53. Dopo l'invio è rimasta una pagina bianca.»"
            ),
            (
                "log",
                "Registro degli accessi",
                "REGISTRO",
                "08:41 — Sessione S-12 · PC-Studio di Giulia (connessione abituale).\n"
                "08:58 — Tentativo login · Nuovo browser Linux, IP non abituale: password ACCETTATA.\n"
                "08:59 — Richiesta push MFA inviata allo smartphone -> RIFIUTATA.\n"
                "09:00 — Richiesta push MFA inviata allo smartphone -> RIFIUTATA.\n"
                "09:01 — Richiesta push MFA inviata allo smartphone -> SCADUTA.\n"
                "09:02 — Richiesta push MFA inviata allo smartphone -> APPROVATA. Aperta sessione S-88.\n"
                "09:05 — Sessione S-88: invio automatico di 42 email con link esterni ai contatti in rubrica."
            ),
            (
                "testimonianza",
                "Dichiarazione di Giulia",
                "TESTIMONIANZA",
                "GIULIA: «Alle 09:02 il mio portatile era chiuso nello zaino e non stavo facendo alcun login. Il telefono continuava a vibrare con le richieste di conferma e ho premuto Approva senza pensarci.»\n\n"
                "Giulia ha ancora accesso al proprio PC-Studio verificato e autorizza la messa in sicurezza dell'account."
            ),
            (
                "regole",
                "Impostazioni e regole della casella",
                "CONTROLLO",
                "Modifiche registrate nella casella dopo l'apertura della sessione S-88:\n"
                "• Ore 09:06 — Creata regola automatica «Backup_Silenzioso»:\n"
                "  - Inoltra copia invisibile di tutti i messaggi in arrivo a: archivio@posta-esterna.example\n"
                "  - Sposta nel Cestino le risposte contenenti le parole 'truffa', 'strano' o 'hacker'.\n"
                "• Sessione S-88: ANCORA ATTIVA al momento del controllo.\n"
                "• Telefono di recupero secondario: invariato."
            ),
        ],
        "stages": [
            stage(
                "Formula la diagnosi",
                "Incrociando messaggio, registro e testimonianza, quale ricostruzione è dimostrata dalle prove?",
                ["chat", "log", "testimonianza"],
                [
                    choice(
                        "L'indirizzo IP insolito delle 08:58 basta da solo a identificare nome e posizione fisica del colpevole.",
                        False,
                        "Un IP insolito può appartenere a una VPN o a un server intermedio: è un indizio utile, ma non identifica una persona."
                    ),
                    choice(
                        "Password sottratta col phishing delle 08:52 e approvazione per stanchezza della notifica MFA alle 09:02 hanno aperto la sessione abusiva S-88.",
                        True,
                        "Ricostruzione esatta: furto credenziali + bombardamento di notifiche MFA (MFA fatigue) spiegano l'apertura della sessione S-88 e i 42 invii."
                    ),
                    choice(
                        "Essendo attiva la MFA, nessuno può essere entrato: i 42 messaggi partono sicuramente da un virus nel PC chiuso nello zaino.",
                        False,
                        "La MFA protegge solo se le richieste non avviate dall'utente vengono rifiutate: approvare una notifica altrui apre la porta all'attaccante."
                    ),
                    choice(
                        "Si tratta di un ritardo del server di posta che ha duplicato vecchi messaggi di Giulia.",
                        False,
                        "Il registro documenta una nuova sessione autenticata (S-88) da un altro browser subito dopo l'approvazione MFA delle 09:02."
                    ),
                ],
                hint="Segui la catena oraria: 08:52 (falso avviso quota), 08:58–09:02 (raffica MFA) e 09:05 (42 messaggi dalla sessione S-88)."
            ),
            stage(
                "Contieni l'accesso e la persistenza",
                "Esamina le impostazioni appena controllate: seleziona tutte le azioni necessarie per riprendere il controllo completo.",
                ["regole"],
                kind="multi",
                options=[
                    "Da un dispositivo fidato, cambiare subito la password compromessa tramite il pannello ufficiale di sicurezza.",
                    "Terminare la sessione attiva S-88 (e tutte le sessioni non riconosciute) e verificare dispositivi MFA e recapiti di recupero.",
                    "Documentare e rimuovere la regola nascosta di inoltro verso archivio@posta-esterna.example e il filtro sul Cestino.",
                    "Cambiare solo la password lasciando attiva la sessione S-88 per non dover rifare l'accesso sugli altri dispositivi.",
                    "Svuotare subito tutti i log di accesso prima di annotare cosa ha fatto la sessione S-88."
                ],
                answer=[0, 1, 2],
                hint="Cambiare la sola password spesso non chiude i cookie di sessione già attivi né cancella i filtri di inoltro automatico creati dall'intruso!",
                partial="Buona direzione, ma mancano elementi chiave: servono insieme nuova password, revoca della sessione S-88 e rimozione delle regole nascoste nella posta.",
                success="Eradicazione completa! Hai chiuso credenziali, sessione attiva S-88 e regola di inoltro/occultamento che avrebbe continuato a spiare le email.",
                failure="Attenzione: lasciare sessioni aperte mantiene dentro l'attaccante e cancellare i log elimina tracce preziose. Agisci su password, sessioni e regole di inoltro."
            ),
            stage(
                "Proteggi i contatti e previeni",
                "L'account ora è pulito, ma 42 contatti hanno ricevuto i link alle 09:05. Come concludi?",
                [],
                [
                    choice(
                        "Non avviso i clienti per evitare brutte figure: ormai abbiamo chiuso la sessione S-88, quindi quei link sono innocui.",
                        False,
                        "Chiudere l'account di Giulia non disattiva il sito esterno già inviato ai suoi 42 contatti, che potrebbero cliccarlo fidandosi di lei."
                    ),
                    choice(
                        "Avviso subito i destinatari di ignorare quel messaggio (senza inoltrare di nuovo il link) e spiego a Giulia di rifiutare e segnalare notifiche MFA non richieste.",
                        True,
                        "Gestione responsabile: proteggi i clienti di Giulia dal phishing a catena e previeni futuri attacchi di MFA fatigue."
                    ),
                    choice(
                        "Disattivo la MFA sull'account di Giulia così non riceverà più notifiche fastidiose.",
                        False,
                        "Togliere la MFA lascerebbe l'account esposto al primo furto di password. Serve non approvare richieste inattese (o usare codici/chiavi resistenti al phishing)."
                    ),
                    choice(
                        "Rispondo all'indirizzo archivio@posta-esterna.example minacciando azioni legali e allegando i dati di Giulia.",
                        False,
                        "Contattare la casella dell'attaccante non recupera nulla e fornisce ulteriori informazioni."
                    ),
                ],
                hint="Pensa a due persone: chi ha già ricevuto i 42 messaggi nella propria casella e Giulia davanti a una futura notifica MFA imprevista."
            ),
        ],
        "outro": "GIULIA: «Pensavo che premere 'Approva' togliesse solo un avviso fastidioso, e invece stavo consegnando le chiavi dello studio. E quella regola nel Cestino non l'avrei mai vista da sola!»",
        "lessons": [
            "Non approvare mai notifiche push MFA che non corrispondono a un accesso che stai eseguendo tu in quel preciso istante.",
            "Dopo una compromissione email, cambiare password non basta: revoca le sessioni attive e controlla regole di inoltro e filtri nel Cestino.",
            "Avvisa tempestivamente i contatti che hanno ricevuto messaggi fraudolenti dal tuo account, senza rilanciare i link malevoli."
        ],
    },
    {
        "id": "azienda",
        "title": "Lunedì, ore 09:17",
        "client": "Elena · Officina Forma",
        "character": "elena",
        "role": "Piccola impresa · incidente finale",
        "location": "Officina Forma · ufficio",
        "image": "company.png",
        "color": "#FF8C86",
        "subtitle": "I file condivisi si bloccano uno dopo l'altro. Serve sangue freddo e metodo.",
        "goal": "Coordinare il contenimento di un attacco ransomware, ricostruire la cronologia su 5 eventi e separare fatti accertati e ipotesi.",
        "intro": [
            ("ELENA", "Siamo nel panico: i progetti nella cartella condivisa stanno cambiando estensione e non si aprono più! Marco dice che è iniziato dopo l'aggiornamento di stamattina. Paghiamo subito quello che chiedono per sbloccarli?"),
            ("TU", "Non pagate nulla e non spegnete i computer a caso, Elena. Prima fermiamo la propagazione insieme al vostro referente IT, poi analizziamo le prove senza distruggerle."),
            ("ELENA", "Ti autorizzo a coordinarti col nostro referente IT: è già in linea su un telefono separato. Abbiamo conservato email, log delle macchine e un disco di backup offline di venerdì sera."),
            ("MARTA · COLLEGA", "Intervento finale: prima contieni l'emorragia, poi allinea tutti gli orari dei registri per verificare il racconto di Marco, e infine costruisci una ripartenza onesta sui limiti delle prove.")
        ],
        "unlocks": {"mail": 1, "marco": 1, "endpoint": 1, "server": 1, "backup": 3},
        "evidence": [
            (
                "allarme",
                "Allarme in corso (09:17)",
                "ALLARME",
                "Ore 09:17 — Monitoraggio rete Officina Forma:\n"
                "• La postazione PC-MARCO sta rinominando e cifrando rapidamente centinaia di file sulla cartella di rete condivisa.\n"
                "• Sul desktop di PC-MARCO è comparsa una nota di riscatto.\n\n"
                "Risorse immediate disponibili:\n"
                "• Il referente IT può isolare subito PC-MARCO dalla rete (cavo/Wi-Fi/switch) lasciandolo acceso per non perdere le tracce volatili in memoria.\n"
                "• Canale telefonico indipendente attivo per coordinarsi fuori dalla rete aziendale."
            ),
            (
                "mail",
                "Email al reparto acquisti",
                "MESSAGGIO",
                "Ore 08:42 — Ricevuta su acquisti@officinaforma.example\n"
                "Da: Ufficio Ordini <ordini@fornitore-listini.example>\n"
                "Oggetto: Listino prezzi aggiornato — urgente conferma entro oggi\n"
                "Allegato: Listino_2026.zip\n\n"
                "Riscontro rubrica contrattuale: il vero fornitore usa un dominio diverso.\n"
                "Analisi allegato: l'archivio .zip non conteneva un PDF, ma l'eseguibile camuffato «Listino_2026.pdf.exe»."
            ),
            (
                "marco",
                "Testimonianza di Marco",
                "TESTIMONIANZA",
                "MARCO: «Verso le nove ho aperto lo zip del listino perché aspettavamo un preventivo. Non avevo fatto caso alla doppia estensione. Si è aperta per un lampo una finestra scura e si è richiusa: ho pensato dipendesse dall'aggiornamento del PC di stamattina!»\n\n"
                "Nota: i ricordi sull'orario e sulla causa ('è colpa dell'aggiornamento') sono percezioni soggettive da confrontare con i log sincronizzati."
            ),
            (
                "endpoint",
                "Log sincronizzato di PC-MARCO",
                "REGISTRO",
                "07:30 — Servizio aggiornamenti di sistema: installazione completata con esito OK.\n"
                "08:48 — Utente marco: estrazione archivio Listino_2026.zip in cartella Download.\n"
                "08:49 — Avviato processo non firmato Listino_2026.pdf.exe.\n"
                "08:50 — Il processo apre connessioni in uscita verso un indirizzo esterno non riconosciuto.\n"
                "09:12 — Avvio scrittura/cifratura massiva verso l'unità condivisa \\\\SERVER\\Progetti.\n"
                "09:17 — Creazione file LEGGIMI_RISCATTO.txt e segnalazione allarme."
            ),
            (
                "server",
                "Riscontri del server aziendale",
                "RISCONTRO",
                "• Tutte le modifiche anomale delle 09:12 sulla cartella condivisa provengono esclusivamente dall'account/sessione di PC-MARCO.\n"
                "• L'aggiornamento centralizzato delle 07:30 si è concluso regolarmente su tutte le macchine oltre un'ora prima dell'email.\n"
                "• Limite probatorio: la connessione esterna delle 08:50 richiede ulteriori analisi di rete; al momento i log locali NON permettono né di escludere né di confermare un'esfiltrazione di dati, né identificano gli autori."
            ),
            (
                "backup",
                "Stato backup e piano IT",
                "RISORSE",
                "• Ultimo backup offline (scollegato dalla rete): venerdì scorso, ore 18:00.\n"
                "• Ultimo test di ripristino: eseguito 14 giorni fa con successo.\n"
                "• Finestra scoperta (RPO): le modifiche salvate dopo venerdì alle 18:00 (incluso il lavoro di lunedì mattina prima delle 09:12) non sono nel backup offline.\n"
                "• Il referente IT è pronto a: acquisire copia forense di PC-MARCO, verificare gli altri PC/credenziali, bonificare l'ambiente e ripristinare il backup verificato su sistemi puliti."
            ),
        ],
        "stages": [
            stage(
                "Contieni subito il danno",
                "Alle 09:17 la cifratura dei file condivisi è ancora in corso. Qual è la prima decisione?",
                ["allarme"],
                [
                    choice(
                        "Con il referente IT isolo subito PC-MARCO dalla rete senza spegnerlo, preservando le prove e coordinandomi sul canale telefonico separato.",
                        True,
                        "Manuale d'emergenza rispettato: staccare la rete ferma subito la cifratura delle cartelle condivise, mentre non spegnere la macchina preserva tracce volatili utili all'analisi."
                    ),
                    choice(
                        "Pago immediatamente il riscatto indicato nella finestra per ricevere la chiave prima di pranzo.",
                        False,
                        "Pagare il riscatto non garantisce il recupero dei file, non cancella un eventuale furto di dati e finanzia nuovi attacchi."
                    ),
                    choice(
                        "Formatto all'istante PC-MARCO e azzero i log del server per eliminare il programma malevolo.",
                        False,
                        "Formattare subito distrugge le prove necessarie a capire come è entrato l'attacco e se altri sistemi sono stati toccati."
                    ),
                    choice(
                        "Lascio PC-MARCO collegato alla rete ancora per un'ora così posso osservare con calma cosa modifica.",
                        False,
                        "Con una cifratura attiva ogni minuto in rete compromette altri progetti condivisi: il contenimento ha priorità immediata."
                    ),
                ],
                hint="Cerca nella prova d'allarme come fermare l'accesso alla cartella condivisa senza distruggere lo stato della postazione."
            ),
            stage(
                "Ricostruisci la cronologia",
                "Ordina i 5 eventi dal primo all'ultimo confrontando email, testimonianza e log sincronizzati.",
                ["mail", "marco", "endpoint", "server"],
                kind="timeline",
                events=[
                    "Termina regolarmente l'aggiornamento programmato del sistema (mattina presto).",
                    "Arriva al reparto acquisti l'email col falso listino .zip.",
                    "Su PC-MARCO viene estratto ed eseguito Listino_2026.pdf.exe.",
                    "Inizia la cifratura massiva dei file nella cartella condivisa.",
                    "Scatta l'allarme in ufficio e compare la richiesta di riscatto."
                ],
                initial=[3, 1, 0, 4, 2],
                answer=[0, 1, 2, 3, 4],
                hint="Allinea gli orari dei registri sincronizzati: 07:30 (aggiornamento), 08:42 (email), 08:49 (eseguibile), 09:12 (modifiche massive) e 09:17 (allarme).",
                success="Cronologia cristallina! Mettere in fila 07:30 → 08:42 → 08:49 → 09:12 → 09:17 dimostra che l'aggiornamento era già concluso e collega il danno al falso listino .exe.",
                failure="Controlla gli orari esatti nei log di PC-MARCO e dell'email: l'aggiornamento di sistema avviene prima dell'arrivo della mail, e la cifratura precede l'allarme delle 09:17."
            ),
            stage(
                "Distingui fatti e ipotesi",
                "Elena ti chiede una sintesi per la direzione. Quale conclusione è rigorosa e sostenuta dalle prove?",
                [],
                [
                    choice(
                        "Marco ha sabotato volontariamente l'azienda ed è certo al 100% che tutti i dati dei clienti sono già stati pubblicati online.",
                        False,
                        "Confondi un errore indotto da phishing (doppia estensione .pdf.exe) con dolo intenzionale, e dichiari come certa un'esfiltrazione ancora da verificare."
                    ),
                    choice(
                        "La cifratura deriva dall'esecuzione del falso allegato Listino_2026.pdf.exe; l'eventuale sottrazione di dati durante la connessione delle 08:50 va ancora accertata.",
                        True,
                        "Rigoroso e trasparente: separi ciò che i log dimostrano (catena email → .exe → cifratura) da ciò che richiede ulteriori verifiche forensi (connessione delle 08:50)."
                    ),
                    choice(
                        "La causa è sicuramente un difetto dell'aggiornamento delle 07:30, come ricordava Marco.",
                        False,
                        "Le testimonianze aiutano ma vanno verificate: i log mostrano che l'aggiornamento delle 07:30 era regolare e il processo anomalo nasce da Listino_2026.pdf.exe alle 08:49."
                    ),
                    choice(
                        "Poiché abbiamo isolato PC-MARCO alle 09:17, possiamo garantire per iscritto che nessun dato è uscito dalla rete.",
                        False,
                        "Alle 08:50 il processo aveva già aperto connessioni esterne: promettere assenza di esfiltrazione senza verifiche espone l'azienda a gravi rischi legali e reputazionali."
                    ),
                ],
                hint="Un buon rapporto tecnico afferma ciò che è provato dai log e dichiara apertamente quali verifiche sono ancora aperte (pensa alle 08:50)."
            ),
            stage(
                "Pianifica la ripartenza",
                "Consulta le risorse di backup e seleziona tutte le azioni da includere nel piano di ripristino con il referente IT.",
                ["backup"],
                kind="multi",
                options=[
                    "Preservare le evidenze di PC-MARCO e controllare che nessun'altra postazione o credenziale aziendale sia compromessa.",
                    "Verificare l'integrità del backup offline di venerdì 18:00 e ripristinarlo solo su sistemi bonificati e affidabili.",
                    "Informare con trasparenza direzione e team che il lavoro successivo a venerdì ore 18:00 andrà ricostruito e proseguire gli accertamenti sull'eventuale esfiltrazione.",
                    "Ricollegare subito PC-MARCO alla cartella condivisa appena copiati i file dal backup, senza bonifica.",
                    "Garantire immediatamente ai clienti zero perdita di file e zero esposizione dati prima di finire i controlli."
                ],
                answer=[0, 1, 2],
                hint="Un backup offline è prezioso ma va verificato, ripristinato su macchine pulite e accompagnato da una comunicazione onesta sulla finestra temporale scoperta (venerdì 18:00 – lunedì).",
                partial="Ottimi punti, ma il piano completo richiede tutti e tre i pilastri: verifica del perimetro/prove, ripristino controllato su sistemi bonificati e trasparenza sui limiti temporali del backup.",
                success="Piano da vero professionista: prove preservate, perimetro controllato, ripristino verificato da backup offline su macchine pulite e comunicazione onesta su RPO e verifiche in corso.",
                failure="Evita riconnessioni senza bonifica (cifrerebbero anche il backup!) e non fare promesse assolute non verificate. Includi verifica perimetro, ripristino pulito e comunicazione dei limiti."
            ),
        ],
        "outro": "ELENA: «Niente panico e niente promesse magiche: abbiamo fermato il danno, capito la sequenza vera e rimesso in piedi i progetti dal backup di venerdì.»",
        "lessons": [
            "Durante un incidente attivo, isola subito i sistemi coinvolti dalla rete senza distruggere le prove volatili e usa canali di comunicazione separati.",
            "Confronta sempre i ricordi dei testimoni con log sincronizzati: la cronologia oggettiva distingue coincidenze e cause reali.",
            "Ripristina backup offline solo dopo verifica e bonifica, dichiarando con trasparenza i dati fuori finestra (RPO) e gli accertamenti ancora aperti."
        ],
    },
]
