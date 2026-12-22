# -*- coding: utf-8 -*-
"""
Le tre lingue dell'app.

Ci sono DUE lingue, non una, e tenerle separate e' la scelta importante di
questo file:

- la lingua dell'APP e' di chi la usa: menu, pagine, messaggi. Una sola, si
  cambia col tasto in alto.
- la lingua dei DOCUMENTI e' del CLIENTE: la fattura e la mail le legge lui,
  non chi le scrive. Chi lavora a Zurigo ha clienti che parlano tedesco e
  clienti che parlano inglese, e un'impostazione sola non puo' servirli tutti.
  Legarle insieme vorrebbe dire che il giorno che uno mette l'app in italiano
  i suoi clienti ricevono fatture in italiano, senza averlo chiesto.

Le chiavi del dizionario sono le FRASI ITALIANE, non delle sigle. Due motivi:
i template restano leggibili («Nuova fattura», non «menu.nuova.titolo»), e
quando una traduzione manca esce l'italiano. Una pagina con una frase nella
lingua sbagliata si usa lo stesso; una piena di sigle no.
"""

import sys

LINGUE = (('it', 'Italiano'), ('en', 'English'), ('de', 'Deutsch'))
CODICI = tuple(c for c, _n in LINGUE)
PREDEFINITA = 'it'


def normalizza(codice):
    """Un codice che non conosciamo non e' un errore: si torna all'italiano."""
    return codice if codice in CODICI else PREDEFINITA


# Parole che hanno senso solo su un Mac. L'app ha una frase sola per tutti i
# sistemi: su un altro sistema la parola si cambia al momento di mostrarla,
# cosi' chi usa Windows non legge di un «Finder» che non ha.
_SENZA_MAC = {
    'it': (('nel Finder', 'in Esplora file'), ('sul tuo Mac', 'sul tuo computer'),
           ('questo Mac', 'questo computer'), ('dal Mac', 'dal computer')),
    'en': (('in Finder', 'in File Explorer'), ('off this Mac', 'off this computer'),
           ('off the Mac', 'off the computer'), ('your Mac', 'your computer'),
           ('this Mac', 'this computer')),
    'de': (('im Finder', 'im Explorer'), ('Im Finder', 'Im Explorer'),
           ('ausserhalb des Macs', 'ausserhalb des Computers'),
           ('deinem Mac', 'deinem Computer'), ('diesem Mac', 'diesem Computer')),
}


def _per_il_sistema(testo, lingua, sistema=None):
    if (sistema or sys.platform) == 'darwin':
        return testo
    for da, a in _SENZA_MAC.get(lingua or PREDEFINITA, ()):
        testo = testo.replace(da, a)
    return testo


def t(frase, lingua=None, sistema=None):
    """La frase nella lingua chiesta, o in italiano se non c'e'."""
    if not lingua or lingua == PREDEFINITA:
        return _per_il_sistema(frase, PREDEFINITA, sistema)
    return _per_il_sistema(TESTI.get(lingua, {}).get(frase, frase), lingua, sistema)


def mancanti(lingua):
    """Le frasi che l'italiano ha e questa lingua no. Serve al collaudo."""
    fatte = set(TESTI.get(lingua, {}))
    return sorted(f for f in TUTTE if f not in fatte)


# ---------------------------------------------------------------------------
# I dizionari. Ogni blocco corrisponde a un pezzo dell'app, cosi' quando se ne
# aggiunge uno si sa dove mettere le frasi nuove.
# ---------------------------------------------------------------------------

TESTI = {
    'en': {
        'Guarda cosa cambia e installala':
            'See what changes and install it',
        'È uscita una versione nuova dell’app.':
            'A new version of the app is out.',
        'Aggiornamenti':
            'Updates',
        'cerca e installa la versione nuova dell’app, con un click':
            'check for and install the new version of the app, in one click',
        'Attenzione: in questa copia qualcuno ha modificato dei file del programma. Aggiornando, quelle modifiche si perdono. I dati non c’entrano.':
            'Warning: someone has modified program files in this copy. Updating will lose those changes. Your data is not involved.',
        'Cerca adesso':
            'Check now',
        'Cosa cambia':
            'What changes',
        'C’è una versione nuova dell’app.':
            'There is a new version of the app.',
        'Da dove gira questa app':
            'Where this app runs from',
        'Hai già la versione più recente.':
            'You already have the latest version.',
        'Installa adesso':
            'Install now',
        'La storia del programma su GitHub è stata riscritta, quindi la tua copia non riconosce più le versioni nuove da sola. Rimetterla in pari sostituisce solo i file del programma.':
            'The program’s history on GitHub was rewritten, so your copy no longer recognises new versions by itself. Bringing it back in line replaces only the program files.',
        'La tua copia va rimessa in pari con quella pubblicata.':
            'Your copy needs to be brought back in line with the published one.',
        'Non ho ancora controllato. Premi «Cerca adesso»: ci vogliono pochi secondi.':
            'I have not checked yet. Press “Check now”: it takes a few seconds.',
        'Non riesco a raggiungere GitHub. Controlla di essere collegato a internet e riprova.':
            'I cannot reach GitHub. Check that you are connected to the internet and try again.',
        'Prima fa una copia dei dati, poi aggiorna e si riavvia da sola. Ci vuole meno di un minuto.':
            'It backs up your data first, then updates and restarts by itself. It takes less than a minute.',
        'Questa copia contiene modifiche che su GitHub non ci sono: per non perderle non la aggiorno da sola.':
            'This copy contains changes that are not on GitHub: to avoid losing them, I do not update it by myself.',
        'Questa copia dell’app non può aggiornarsi da sola: è stata copiata senza il collegamento a GitHub (manca la cartella nascosta .git). Per riceverne gli aggiornamenti va installata di nuovo da GitHub; i dati si possono poi riportare dentro.':
            'This copy of the app cannot update itself: it was copied without its link to GitHub (the hidden .git folder is missing). To receive updates it must be installed again from GitHub; the data can then be moved back in.',
        'Qui vedi se è uscita una versione nuova dell’app e la installi con un click. I tuoi dati non vengono toccati: prima di aggiornare l’app ne fa comunque una copia.':
            'Here you can see whether a new version of the app is out and install it in one click. Your data is not touched: before updating, the app backs it up anyway.',
        'Su questo computer manca git, il programma che scarica gli aggiornamenti: installalo e poi riapri l’app.':
            'git, the program that downloads updates, is missing on this computer: install it and then reopen the app.',
        'È la cartella che contiene il programma e i dati che stai vedendo. Se sullo stesso computer ci sono due cartelle dell’app, ognuna ha i suoi dati: usane sempre una sola.':
            'This is the folder holding the program and the data you are looking at. If the same computer has two app folders, each has its own data: always use just one.',
        'Aggiornamento':
            'Update',
        'Aggiornamento installato.':
            'Update installed.',
        'Ci sta mettendo più del solito. Chiudi l’app e riaprila dall’icona.':
            'It is taking longer than usual. Close the app and reopen it from the icon.',
        'L’app si sta riavviando con la versione nuova: questa pagina si ricarica da sola fra pochi secondi.':
            'The app is restarting with the new version: this page will reload by itself in a few seconds.',
        'Questa versione ha bisogno di librerie nuove: chiudi l’app con il pulsante di spegnimento in fondo al menu e riaprila dall’icona. Le installa da sola, ci vogliono un paio di minuti.':
            'This version needs new libraries: close the app with the power button at the foot of the menu and reopen it from the icon. It installs them by itself; it takes a couple of minutes.',
        'Nel frattempo è cambiato qualcosa: ho ricontrollato, guarda di nuovo cosa c’è da installare.':
            'Something changed in the meantime: I checked again, have another look at what there is to install.',
        'Non sono riuscito a fare la copia dei dati, quindi non ho toccato niente.':
            'I could not back up the data, so I did not touch anything.',
        'Non riesco a scrivere nella cartella dell’app, quindi non ho toccato niente.':
            'I cannot write to the app folder, so I did not touch anything.',
        'L’aggiornamento non è andato a buon fine: l’app è rimasta com’era.':
            'The update did not go through: the app is as it was.',
        '1. L’oggetto':
            '1. The subject',
        '2. La tua frase':
            '2. Your sentence',
        '3. Il saluto':
            '3. The sign-off',
        '4. La firma':
            '4. The signature',
        'Avanzate: come sono messi in fila i pezzi della mail':
            'Advanced: the order of the pieces of the email',
        'Così la riceve il cliente':
            'What the client receives',
        'Del Lei':
            'Formal',
        'Del tu':
            'Informal',
        'Di solito non serve toccarlo. Le parole tra graffe sono i posti dove l’app mette i pezzi qui sopra: per aggiungerne uno, metti il cursore nel testo e premi un pulsante.':
            'Usually there is no need to touch this. The words in braces are where the app puts the pieces above: to add one, place the cursor in the text and press a button.',
        'Evidenziate':
            'Highlighted:',
        'La riga che il cliente vede nella sua casella di posta. Nell’abbonamento {mese} diventa il mese della fattura (per esempio {a}, oppure {b} se il periodo sta a cavallo di due mesi).':
            'The line the client sees in their inbox. In the subscription, {mese} becomes the month of the invoice (for example {a}, or {b} if the period spans two months).',
        'Lingua del cliente':
            'Client language',
        'Nella scheda di ogni cliente scegli se gli dai del tu o del Lei. Gli a capo contano: una riga vuota in fondo lascia spazio prima della firma.':
            'In each client’s card you choose whether you address them formally or informally. Line breaks count: an empty line at the end leaves space before the signature.',
        'Nome, titolo, recapiti: va in fondo a ogni mail. È una sola per tutte le lingue, così se cambi numero di telefono lo cambi una volta.':
            'Name, title, contact details: it goes at the bottom of every email. There is only one for all languages, so if you change your phone number you change it once.',
        'Oggetto:':
            'Subject:',
        'Puoi scrivere una versione per lingua: l’app usa quella della lingua del cliente. Dove non scrivi niente vale quella «Per tutti».':
            'You can write one version per language: the app uses the one in the client’s language. Where you write nothing, the “For everyone” one applies.',
        'Quello che vuoi dire al cliente, dopo le frasi che scrive l’app. L’app sceglie da sola quale delle due usare guardando la fattura; prima di mandare la mail puoi comunque cambiarla.':
            'What you want to tell the client, after the sentences the app writes. The app picks which of the two to use by looking at the invoice; you can still change it before sending the email.',
        'Qui scrivi le parti della mail che sono tue. Il riquadro qui sotto ti mostra subito la mail intera, con un cliente inventato, mentre scrivi.':
            'Here you write the parts of the email that are yours. The box below shows you the whole email, with a made-up client, while you type.',
        'Tipo di fattura':
            'Type of invoice',
        'firma':
            'signature',
        'frase d’apertura':
            'opening sentence',
        'frase sul codice QR':
            'QR code sentence',
        'frase sull’ordine permanente':
            'standing order sentence',
        'la tua frase':
            'your sentence',
        'le frasi che scrive l’app da sola, già tradotte nella lingua del cliente: l’apertura e quella sul pagamento (codice QR, oppure ordine permanente per chi ha la spunta «Abbonamento mensile» nella sua scheda).':
            'the sentences the app writes by itself, already translated into the client’s language: the opening and the one about payment (QR code, or standing order for clients with “Monthly subscription” ticked in their card).',
        'mese':
            'month',
        'nome del cliente':
            'client name',
        'nome del servizio':
            'service name',
        'numero della fattura':
            'invoice number',
        'paga con ordine permanente':
            'pays by standing order',
        'saluto':
            'sign-off',
        'L’app non conosce questi segnaposti: {elenco}. Usa i pulsanti qui sotto per inserirne uno giusto.':
            'The app does not know these placeholders: {elenco}. Use the buttons below to insert a correct one.',
        'Nel modello c’è una graffa { o } senza la sua compagna: così la mail non si può montare.':
            'The template has a { or } brace without its partner: the email cannot be put together like this.',
        'Il bollettino QR':
            'The QR payment slip',
        'Accendi il bollettino QR':
            'Turn on the QR slip',
        "Il foglio svizzero col codice QR, in coda alla fattura: chi paga lo inquadra e non digita più niente. È anche quello che fa riconoscere da soli i versamenti nella pagina Banca. La prima fattura che esce, inquadrala con l'app della tua banca prima di mandarla.":
            'The Swiss slip with the QR code, on a page at the end of the invoice: whoever pays scans it and types nothing at all. It is also what lets payments recognise themselves on the Bank page. Scan the first invoice that comes out with your own bank app before you send it.',
        'Nessuna sessione con questi filtri. Prova a togliere il cliente o l’anno.':
            'No session matches these filters. Try removing the client or the year.',
        'Ancora nessuna seduta. L’agenda si riempie da sola leggendo il tuo calendario: l’indirizzo iCal si mette in Impostazioni.':
            'No sessions yet. The agenda fills itself by reading your calendar: the iCal address goes in Settings.',
        'Ancora nessun anno da consegnare. Appena emetti la prima fattura, l’anno compare qui col suo pacchetto pronto da generare.':
            'No year to hand over yet. As soon as you issue your first invoice, the year appears here with its package ready to build.',
        'Nota: per {anni} il pacchetto contiene i dati disponibili nelle fatture; i totali ufficiali di quegli anni vengono dai riepiloghi Excel dello storico.':
            'Note: for {anni} the package contains the data available in the invoices; the official totals for those years come from the Excel summaries of the archive.',
        "Tutto quello che serve a {chi}, pronto in un click: Excel col registro fatture, riepilogo PDF e copia di tutte le fatture dell'anno, in un unico zip.":
            'Everything {chi} needs, ready in one click: Excel with the invoice register, PDF summary and a copy of every invoice of the year, in a single zip.',
        "Tutto quello che serve alla tua commercialista, pronto in un click: Excel col registro fatture, riepilogo PDF e copia di tutte le fatture dell'anno, in un unico zip.":
            'Everything your accountant needs, ready in one click: Excel with the invoice register, PDF summary and a copy of every invoice of the year, in a single zip.',
        'Ancora nessun cliente. Aggiungilo qui sotto — oppure non fare niente: il cliente nuovo si può scrivere anche mentre fai la fattura, e finisce qui da solo.':
            'No clients yet. Add one below — or do nothing: you can write a new client while making the invoice too, and it lands here by itself.',
        'Ancora nessuna fattura. Falla con «+ Nuova» qui sopra: appena c’è, compare in questo elenco con il suo stato — da incassare, pagata, in ritardo.':
            'No invoices yet. Make one with «+ New» above: as soon as it exists, it appears in this list with its status — to collect, paid, overdue.',
        'Nessuna fattura con questi filtri. Prova a togliere l’anno o lo stato.':
            'No invoice matches these filters. Try removing the year or the status.',
        # --- menu ---
        'Dashboard': 'Dashboard',
        'Performance': 'Performance',
        'Nuova fattura': 'New invoice',
        'Fatture': 'Invoices',
        'Email inviate': 'Sent emails',
        'Clienti': 'Clients',
        'Crediti': 'Credits',
        'Agenda': 'Sessions',
        'Banca': 'Bank',
        'Commercialista': 'Accountant',
        'Controlli': 'Checks',
        'Cestino': 'Trash',
        'Impostazioni': 'Settings',
        'Il file del logo da caricare': 'The logo file to upload',
        'I tuoi dati': 'Your details',
        'Sono le righe stampate in cima a ogni fattura. Si scrivono una volta sola: da qui in avanti l’app le mette da sé. Il resto — posta, banca, calendario — si aggiunge quando serve, in Impostazioni.': 'These are the lines printed at the top of every invoice. You write them once: from here on the app fills them in itself. The rest — mail, bank, calendar — you add when you need it, in Settings.',
        'Il nome con cui fatturi. Va sulla prima riga e sul bollettino QR.': 'The name you invoice under. It goes on the first line and on the QR slip.',
        'Il numero d’impresa svizzero, se ce l’hai. Se non ce l’hai, lascia vuoto: la riga sparisce.': 'The Swiss business number, if you have one. If you do not, leave it empty: the line disappears.',
        'Via e numero da una parte, CAP e città dall’altra: il bollettino QR li vuole separati e non li sa indovinare.': 'Street and number on one line, postcode and town on the other: the QR slip wants them apart and cannot guess.',
        'Il conto su cui vuoi essere pagato. È la cosa che si dimentica più facilmente e che costa di più.': 'The account you want to be paid into. It is the thing most easily forgotten, and the most expensive to forget.',
        'Non vanno sulla fattura: servono solo perché l’app sappia come chiamarti.': 'These do not go on the invoice: they are only so the app knows what to call you.',
        'Salva e vai avanti': 'Save and carry on',
        'In cima alla fattura': 'At the top of the invoice',
        'logo': 'logo',
        'Mario Rossi Personal Training': 'John Smith Personal Training',
        'Salvato.': 'Saved.',
        'Salvato: adesso l’app ha tutto quello che le serve per fare una fattura.': 'Saved: the app now has everything it needs to make an invoice.',
        'Stato dell’app': 'App status',
        'Da guardare quando ti va, non ogni giorno: se qualcosa non torna te lo dice la barra da sola.': 'Look at it when you feel like it, not every day: if something is off, the sidebar tells you by itself.',
        'numerazione e dati delle fatture, reti di sicurezza, backup': 'invoice numbering and data, safety nets, backups',
        'l’app rifà i suoi conti da zero e ti mostra il risultato': 'the app redoes its own arithmetic from scratch and shows you the result',
        'le fatture buttate, che si possono ancora recuperare': 'the invoices you threw away, which can still be brought back',
        'Primi passi': 'First steps',
        'Fatturare': 'Invoicing',
        'Chi segui': 'Your clients',
        'Incassi e fisco': 'Payments and tax',
        "L'app": 'The app',
        # --- cornice, presente su ogni pagina ---
        'Indietro': 'Back',
        'Torna alla schermata precedente': 'Back to the previous screen',
        'App locale · dati sul tuo computer':
            'Local app · your data stays on your computer',
        'Chiudi l’app':
            'Close the app',
        'Chiudo l’app? Il lavoro fatto è già salvato.':
            'Close the app? Everything you did is already saved.',
        'App chiusa':
            'App closed',
        'L’app è chiusa.':
            'The app is closed.',
        'Puoi chiudere questa scheda del browser.':
            'You can close this browser tab.',
        'Per riaprirla, fai doppio clic su Invoice come al solito.':
            'To open it again, double-click Invoice as usual.',
        'Da qui non riesco a chiuderla.':
            'I cannot close it from here.',
        'Questa copia dell’app è stata accesa in un altro modo. Chiudila dalla finestra da cui è partita.':
            'This copy of the app was started some other way. Close it from the window it started in.',
        'Il lavoro fatto è già salvato: non c’è niente da confermare.':
            'Everything you did is already saved: there is nothing to confirm.',
        'Se ricapita spesso, chiudi l’app e riaprila.':
            'If it keeps happening, close the app and open it again.',
        'Nascondi gli importi (screenshot, luogo pubblico)':
            'Hide amounts (screenshots, public places)',
        'Importi nascosti — clicca per mostrarli': 'Amounts hidden — click to show',
        'Lingua': 'Language',
        # --- Dashboard ---
        'Fatturato {anno} ad oggi': 'Revenue {anno} to date',
        'rispetto allo stesso periodo del {anno}': 'compared with the same period in {anno}',
        'Vedi le performance': 'See performance',
        'Da fare': 'To do',
        'Ultime cose': 'Latest activity',
        'Da incassare': 'To collect',
        'Fatte e non ancora spedite': 'Created but not sent',
        'Pacchetti finiti': 'Packages used up',
        'Estratto conto da aggiornare': 'Bank statement out of date',
        'Niente in sospeso. Tutte le fatture sono partite e non aspetti soldi da nessuno.':
            'Nothing pending. Every invoice has gone out and no one owes you money.',
        'Ancora niente da raccontare.': 'Nothing to report yet.',
        'fatture': 'invoices',
        'clienti': 'clients',
        'fattura': 'invoice',
        'cliente': 'client',
        # --- le voci del «Da fare», composte dal codice ---
        '{tardi} ferme da oltre {giorni} giorni': '{tardi} outstanding for over {giorni} days',
        'nessuna in ritardo, sono tutte recenti': 'none overdue, they are all recent',
        "sono nell'app ma non sono partite per email":
            'they are in the app but have not been emailed',
        '{chi} — va emessa la prossima fattura': '{chi} — the next invoice is due',
        ' e altri': ' and others',
        "non ne hai ancora caricato nessuno: l'app non sa chi ti ha pagato":
            "you haven't loaded one yet: the app cannot tell who has paid you",
        "l'ultimo arriva al {data}, {giorni} giorni fa":
            'the latest one ends on {data}, {giorni} days ago',
        # --- «Ultime cose» ---
        'Fattura #{n} a {cliente}': 'Invoice #{n} for {cliente}',
        'Prova su di te': 'Test to yourself',
        ' — non è partita': ' — it did not go out',
        'Invio fallito della #{n}': 'Sending #{n} failed',
        'Fattura #{n} spedita a {a}': 'Invoice #{n} sent to {a}',
        'Fattura #{n} spedita': 'Invoice #{n} sent',
        'Sessione di {cliente}': 'Session with {cliente}',
        ' (annullata)': ' (cancelled)',
        'Crediti finiti: {pacchetto} ({cliente})': 'Credits used up: {pacchetto} ({cliente})',
        # --- il resto della Dashboard ---
        'gen — dic {anno}': 'Jan — Dec {anno}',
        'Manca ancora una cosa da mettere a posto: {elenco}.':
            'One thing still to set up: {elenco}.',
        'Mancano ancora {n} cose da mettere a posto: {elenco}.':
            '{n} things still to set up: {elenco}.',
        'Vedi i primi passi': 'See the first steps',
        # --- Performance ---
        "Come sta andando l'attività.": 'How the business is doing.',
        'Fatturato {anno}': 'Revenue {anno}',
        ' (ad oggi)': ' (to date)',
        'Proiezione fine {anno}': 'Projection to end of {anno}',
        'al ritmo attuale (media giornaliera)': 'at the current rate (daily average)',
        # numeri chiave della pagina Performance
        'I numeri chiave': 'Key numbers',
        'Gli ultimi 12 mesi, ad oggi. Sotto ogni numero, quando di solito è un buon segno.': 'The last 12 months, up to today. Under each number, what is usually a good sign.',
        'Sedute a settimana': 'Sessions per week',
        'media delle ultime {n} settimane': 'average of the last {n} weeks',
        "l'anno scorso: {n}": 'last year: {n}',
        'arriva con le prime sedute del calendario': 'appears with the first sessions from the calendar',
        'Clienti attivi': 'Active clients',
        'negli ultimi 90 giorni:': 'in the last 90 days:',
        'nuovi': 'new',
        'persi': 'lost',
        'buon segno: più nuovi che persi': 'good sign: more new than lost',
        'Rinnovo pacchetti': 'Package renewals',
        '{r} su {f} pacchetti finiti': '{r} of {f} finished packages',
        'buon segno: 75% o più': 'good sign: 75% or more',
        'Ricavo per seduta': 'Revenue per session',
        'a listino: {x}': 'list price: {x}',
        'sotto il listino: sconti, omaggi e sedute in più': 'below list price: discounts, free and extra sessions',
        'Giorni per incassare': 'Days to get paid',
        'una in ritardo: {x}': 'one overdue: {x}',
        '{n} in ritardo: {x}': '{n} overdue: {x}',
        'buon segno: entro 30 giorni': 'good sign: within 30 days',
        'Sedute pagate da fare': 'Paid sessions still to do',
        '{x} già incassati per lavoro da fare': '{x} already paid for work still to do',
        '{n} sedute scadute ({x})': '{n} sessions expired ({x})',
        'nessuna seduta scaduta': 'no expired sessions',
        'Primi 3 clienti': 'Top 3 clients',
        'del fatturato: {nomi}': 'of revenue: {nomi}',
        'più sicuro sotto il 50%': 'safer below 50%',
        'Fattura media': 'Average invoice',
        '{n} fatture nel {anno}': '{n} invoices in {anno}',
        'Miglior cliente {anno}': 'Top client {anno}',
        'Andamento mensile {anno}': 'Monthly trend {anno}',
        'Per il {anno} lo storico è per totali annui (da Excel), senza dettaglio mensile.':
            'For {anno} the history is kept as yearly totals (from Excel), with no monthly detail.',
        'valori in CHF': 'values in CHF',
        'Fatturato per anno': 'Revenue by year',
        'Allenamenti {anno}': 'Training sessions {anno}',
        'Quanto hai lavorato, che non è quanto hai fatturato: un pacchetto si fattura in un giorno e si consuma in tre mesi.':
            'How much you worked, which is not how much you invoiced: a package '
            'is billed in a day and used up over three months.',
        'Sedute fatte': 'Sessions done',
        'più {n} non conteggiate': 'plus {n} not counted',
        'più una non conteggiata': 'plus one not counted',
        '{n} cancellate': '{n} cancelled',
        'una cancellata': 'one cancelled',
        'tutte a credito': 'all against credits',
        'Guadagno teorico': 'Notional earnings',
        'valore a listino delle sedute a credito':
            'list-price value of the sessions charged to credits',
        'Media a seduta': 'Average per session',
        'scende se lavori di più con chi paga meno':
            'it falls when more of your work goes to the clients who pay less',
        'Sedute per mese': 'Sessions per month',
        'a credito': 'against credits',
        'non conteggiate': 'not counted',
        'Guadagno teorico per mese': 'Notional earnings per month',
        'Il registro delle sedute parte dal {anno}: prima di quella data non è che non lavorassi, è che il registro non c’era. Il confronto con l’anno prima arriverà da solo.':
            'The session register starts in {anno}: before that date it is not '
            'that you were not working, it is that the register did not exist. '
            'The comparison with the year before will come on its own.',
        'Il guadagno teorico è il valore a listino del tempo lavorato, non un totale di cassa: non deve quadrare col fatturato. Il prezzo a seduta si cambia in':
            'Notional earnings are the list-price value of the time you worked, '
            'not a cash total: it does not have to match what you invoiced. The '
            'price per session is changed in',
        'da fatture': 'from invoices',
        'da Excel storico (2022–23)': 'from historical Excel (2022–23)',
        'Top clienti {anno}': 'Top clients {anno}',
        'fatt.': 'inv.',
        'Per tipo di servizio {anno}': 'By service {anno}',
        'Totale (coincide col fatturato)': 'Total (matches revenue)',
        "Nessun dettaglio servizi per quest'anno. I servizi si scrivono in":
            'No breakdown by service for this year. Services are defined in',
        'Stato fatture {anno}': 'Invoice status {anno}',
        'Emesse': 'Issued',
        'Pagate': 'Paid',
        'In ritardo': 'Overdue',
        'da spedire': 'to send',
        'non va spedita': 'not to be sent',
        'Non ancora spedita.': 'Not sent yet.',
        'Questa non va spedita': 'This one is not to be sent',
        'Rimettila fra quelle da spedire': 'Put it back among those to send',
        'Segnata come da non spedire il {data}.': 'Marked as not to be sent on {data}.',
        'Torna fra quelle da spedire.': 'Back among those to send.',
        'Non te la ricordo più: la #{n} resta qui, ma non è più fra le cose da fare. Puoi ripensarci quando vuoi.': 'I will not remind you again: #{n} stays here, but it is no longer among the things to do. You can change your mind whenever you like.',
        'ferma da un giorno': 'waiting one day',
        'ferma da {n} giorni': 'waiting {n} days',
        'Spedite per email': 'Sent by email',
        "Fatte con l'app, non ancora spedite": 'Created in the app, not yet sent',
        # --- Fatture, l'elenco ---
        '{n} fatture': '{n} invoices',
        'totale': 'total',
        'Tutti gli anni': 'All years',
        'Tutti gli stati': 'All statuses',
        'Cerca cliente o numero…': 'Search client or number…',
        'Cerca': 'Search',
        '+ Nuova': '+ New',
        'Nr.': 'No.',
        'Cliente': 'Client',
        'Email': 'Email',
        'Data': 'Date',
        'Importo': 'Amount',
        'Stato': 'Status',
        'Inviata': 'Sent',
        'Origine': 'Origin',
        'emessa': 'issued',
        'pagata': 'paid',
        'Clicca per cambiare stato': 'Click to change status',
        'storico': 'history',
        # --- Fattura, la singola ---
        'Fattura #{n}': 'Invoice #{n}',
        'Qta': 'Qty',
        'Descrizione': 'Description',
        'Prezzo unit.': 'Unit price',
        'Totale': 'Total',
        'TOTALE': 'TOTAL',
        'Apri PDF': 'Open PDF',
        'Scarica docx': 'Download docx',
        'Mostra nel Finder': 'Show in Finder',
        'Apri file originale (storico)': 'Open the original file (history)',
        'Manda per email': 'Send by email',
        'Segna DA INCASSARE': 'Mark as UNPAID',
        'Segna PAGATA': 'Mark as PAID',
        'Elimina': 'Delete',
        "Eliminare la fattura #{n}? I file finiscono nel Cestino dell'app.":
            "Delete invoice #{n}? The files go to the app's Trash.",
        'Inviata per email il {data}': 'Sent by email on {data}',
        'Origine:': 'Origin:',
        'creata con questa app': 'created in this app',
        'importata dallo storico ({file})': 'imported from the history ({file})',
        # --- Nuova fattura ---
        "Numero assegnato automaticamente. Il totale lo calcola l'app: zero errori.":
            'The number is assigned automatically. The app does the maths: no slips.',
        '— scegli cliente —': '— choose a client —',
        'Nuovo cliente': 'New client',
        'Nome e cognome': 'First and last name',
        'Mario Rossi': 'John Smith',
        'Indirizzo — riga 1 (via e numero)': 'Address — line 1 (street and number)',
        'Via Roma 1': 'Bahnhofstrasse 1',
        'Indirizzo — riga 2 (CAP e città)': 'Address — line 2 (postcode and town)',
        'Data fattura': 'Invoice date',
        'Numero (auto: {n})': 'Number (auto: {n})',
        'Il #{n} si è liberato: la fattura di {cliente} con questo numero è nel '
        'Cestino. Riusandolo non lasci buchi nella numerazione.':
            'Number {n} is free again: the invoice for {cliente} with that number is in '
            'the Trash. Reusing it leaves no gap in the sequence.',
        'Numero fattura: {n}': 'Invoice number: {n}',
        'Cambialo solo se stai continuando la numerazione di un altro programma.':
            'Change it only if you are continuing the numbering of another program.',
        'Servizio': 'Service',
        'Righe fattura': 'Invoice lines',
        'Totale riga': 'Line total',
        '+ Aggiungi riga': '+ Add line',
        'Puoi scrivere i prezzi come preferisci:': 'Write the prices however you like:',
        'Se lasci vuoto il totale riga, lo calcolo io (quantità × prezzo).':
            'Leave the line total empty and I work it out (quantity × price).',
        'Crea fattura (docx + PDF)': 'Create invoice (docx + PDF)',
        # --- Nuova fattura: le frasi che scrive il browser ---
        'Descrizione del servizio': 'Description of the service',
        'Rimuovi': 'Remove',
        "Periodo proposto in automatico (mese successivo all'ultima fattura: "
        '{periodo}). Controlla le date e correggi se serve.':
            'Period filled in automatically (the month after the last invoice: '
            '{periodo}). Check the dates and correct them if needed.',
        'La fattura sarà intestata a {chi}, non a {cliente}.':
            'The invoice will be made out to {chi}, not to {cliente}.',
        # --- Clienti ---
        "Il registro clienti dell'app. Le modifiche valgono per le prossime fatture.":
            "The app's client register. Changes apply to the next invoices.",
        'Indirizzo': 'Address',
        'Fatturato tot.': 'Total revenue',
        'Ultima': 'Last',
        '(archiviato)': '(archived)',
        'abbonamento mensile': 'monthly subscription',
        'fattura a {chi}': 'invoiced to {chi}',
        'modifica': 'edit',
        'Nome': 'Name',
        'Indirizzo riga 1': 'Address line 1',
        'Indirizzo riga 2': 'Address line 2',
        'Etichetta nome file': 'Label used in file names',
        'Come ti firmi con lui/lei': 'How you sign off with them',
        'Lingua della fattura e della mail': 'Language of the invoice and the email',
        'È la lingua dei documenti che riceve lui, non quella con cui usi tu l’app.':
            'This is the language of the documents they receive, not the one you use the app in.',
        'Informale': 'Informal',
        'Formale': 'Formal',
        '(non ancora scritto)': '(not written yet)',
        'Abbonamento mensile (ordine permanente)': 'Monthly subscription (standing order)',
        'Intesta la fattura a': 'Make the invoice out to',
        'lascia vuoto: la fattura va intestata a {nome}':
            'leave empty: the invoice goes to {nome}',
        'Quando chi fa le sedute e chi riceve la fattura sono due persone diverse. '
        'Il documento e il registro portano questo nome; il nome del file resta «{file}».':
            'For when the person training and the person paying are not the same. The '
            'document and the register carry this name; the file name stays «{file}».',
        "Sull'estratto conto paga come": 'On the bank statement pays as',
        'lascia vuoto se paga col suo nome': 'leave empty if they pay under their own name',
        "Serve alla pagina Banca quando i soldi arrivano da un'altra persona (marito, "
        'moglie, azienda). Più nomi separati da punto e virgola.':
            'Used by the Bank page when the money comes from someone else (spouse, '
            'company). Several names separated by semicolons.',
        'Note': 'Notes',
        'Archiviato': 'Archived',
        'Salva': 'Save',
        'Aggiungi cliente': 'Add a client',
        'Indirizzo — via e numero': 'Address — street and number',
        'Indirizzo — CAP e città': 'Address — postcode and town',
        'Aggiungi': 'Add',
        'nome@esempio.ch': 'name@example.ch',
        # --- Crediti ---
        'Crediti sessioni': 'Session credits',
        'Ogni sessione svolta consuma un credito. Quando il pacchetto finisce, si rifattura.':
            'Every session done uses up a credit. When the pack runs out, you invoice again.',
        'Registro dal {data}.': 'Register since {data}.',
        'Chi lavora a crediti': 'Who works on credits',
        'Il calendario non è ancora collegato: le sessioni non si registrano da sole.':
            'The calendar is not connected yet: sessions do not record themselves.',
        'Collega il calendario': 'Connect the calendar',
        "Il calendario non risponde — qui sotto vedi l'ultima lettura riuscita.":
            'The calendar is not answering — below is the last successful reading.',
        'Riprova adesso': 'Try again now',
        'Sessioni lette da {calendario}': 'Sessions read from {calendario}',
        ' · ultima lettura {data} alle {ora}': ' · last read {data} at {ora}',
        'Aggiorna adesso': 'Refresh now',
        'Crediti terminati per {n} cliente:': 'Credits used up for {n} client:',
        'Crediti terminati per {n} clienti:': 'Credits used up for {n} clients:',
        'i pacchetti si pagano in anticipo: emetti la prossima fattura per ridare crediti.':
            'packs are paid up front, so issue the next invoice to give the credits back.',
        'Nessun cliente a crediti': 'No clients on credits',
        'I crediti servono a chi vende pacchetti di sessioni prepagate: il cliente compra dieci sedute, ogni incontro ne consuma una, quando finiscono si rifattura.':
            'Credits are for anyone selling prepaid session packs: the client buys ten sessions, each meeting uses one, and when they run out you invoice again.',
        "Perché l'app possa contarle, deve sapere chi sono e quale nome cercare nei titoli del tuo calendario.":
            'For the app to count them, it needs to know who they are and which word to look for in your calendar titles.',
        'Aggiungi il primo': 'Add the first one',
        'Pacchetto': 'Pack',
        'Usati': 'Used',
        'Rimasti': 'Left',
        'Dal': 'Since',
        'Ultima sessione': 'Last session',
        'Clicca per ordinare': 'Click to sort',
        'pacchetto {chi}': 'pack of {chi}',
        'pacchetto': 'pack',
        'Crediti terminati': 'Credits used up',
        'In esaurimento': 'Running low',
        'In corso': 'In progress',
        '✓ incassata': '✓ collected',
        'da incassare': 'to collect',
        'Senza fattura':
            'No invoice',
        'Pacchetti senza fattura':
            'Packs without an invoice',
        '{chi} — fa sedute che nessuna fattura copre':
            '{chi} — has sessions that no invoice covers',
        '{cliente}: pacchetto senza fattura, {sedute} sedute fatte non coperte':
            '{cliente}: pack without an invoice, {sedute} sessions done and not covered',
        'pacchetto senza fattura, {sedute} sedute fatte non coperte':
            'pack without an invoice, {sedute} sessions done and not covered',
        'Pacchetto senza fattura per {n} cliente:':
            'Pack without an invoice for {n} client:',
        'Pacchetti senza fattura per {n} clienti:':
            'Packs without an invoice for {n} clients:',
        'il pacchetto finito è ricominciato da solo col calendario, ma nessuna fattura lo copre. Fai la fattura del pacchetto a questo cliente: si collega da sola.':
            'the used-up pack started again by itself from the calendar, but no invoice covers it. Make the pack invoice for this client: it links by itself.',
        'Fai la fattura →':
            'Make the invoice →',
        'poi fattura #{n}: {sedute} sedute già fatturate, partono quando finisce questo pacchetto':
            'then invoice #{n}: {sedute} sessions already invoiced, they start when this pack ends',
        'poi fattura #{n}: già fatturata, parte quando finisce questo pacchetto':
            'then invoice #{n}: already invoiced, it starts when this pack ends',
        'fatturato ({rif}) — numero non registrato':
            'invoiced ({rif}) — number not recorded',
        'Cambia fattura': 'Change invoice',
        'Collega fattura': 'Link an invoice',
        'Numero della fattura che copre {pacchetto}':
            'Number of the invoice that covers {pacchetto}',
        'intestata a {chi}': 'made out to {chi}',
        'es. 84': 'e.g. 84',
        'Collega e chiudi pacchetto': 'Link and close the pack',
        'Prima creo la fattura →': 'Let me create the invoice first →',
        'Registra quale fattura copre questo pacchetto e marca le {n} sessioni. Non sostituisce la prossima fattura: il pacchetto nuovo si apre da solo alla prossima sessione.':
            'Records which invoice covers this pack and marks its {n} sessions. It does not replace the next invoice: the new pack opens by itself at the next session.',
        'Aggiornare i crediti dal calendario': 'Updating credits from the calendar',
        "Non c'è ancora nulla da leggere: la lettura del calendario parte dal {inizio} e oggi è il {oggi}.":
            'Nothing to read yet: the calendar is read from {inizio} onwards and today is {oggi}.',
        'Intervallo da leggere su {calendario}:': 'Range to read on {calendario}:',
        "Il calendario lo legge l'app da sola, ogni volta che apri questa pagina (al massimo una volta ogni quarto d'ora); con «Aggiorna adesso» lo rileggi subito. Le sessioni già registrate non vengono mai duplicate (ogni evento porta il suo ID Google), e lo storico validato non viene mai riscritto.":
            'The app reads the calendar by itself every time you open this page (at most once every quarter of an hour); «Refresh now» reads it again straight away. Sessions already recorded are never duplicated (every event carries its Google ID), and validated history is never rewritten.',
        'Gli appuntamenti futuri non consumano crediti: contano solo le sessioni fino a oggi. Una sessione cancellata consuma comunque il credito.':
            'Future appointments use no credits: only sessions up to today count. A cancelled session still uses its credit.',
        'Ultime fatture': 'Latest invoices',
        # --- Clienti a crediti ---
        'Clienti a crediti': 'Clients on credits',
        "Chi compra un pacchetto di sessioni prepagate. Per ognuno l'app sa quale parola cercare nei titoli del calendario, quante sessioni vale un pacchetto e a che prezzo lo riconosce sulle fatture.":
            'Anyone who buys a prepaid pack of sessions. For each one the app knows which word to look for in the calendar titles, how many sessions a pack is worth and at which price it recognises one on the invoices.',
        'Torna ai crediti': 'Back to credits',
        "Non c'è ancora nessuno": 'Nobody here yet',
        "Finché questo elenco è vuoto, la pagina Crediti resta vuota anche lei: l'app non sa quali nomi cercare nel calendario. Aggiungi qui sotto il primo cliente che lavora a pacchetto.":
            'While this list is empty the Credits page stays empty too: the app does not know which names to look for in the calendar. Add the first client who works on packs below.',
        'Chi paga a sessione singola o a fattura mensile non va messo qui: questa pagina serve solo ai pacchetti prepagati.':
            'Anyone paying per single session or by monthly invoice does not belong here: this page is only for prepaid packs.',
        'Nel calendario': 'In the calendar',
        'Pacchetti': 'Packs',
        'Prezzo': 'Price',
        'supplemento di {chi}': 'add-on to {chi}',
        '({n} nel registro)': '({n} in the register)',
        'Sessioni per pacchetto': 'Sessions per pack',
        'Sigla del pacchetto': 'Pack code',
        'I pacchetti si chiamano {sigla}-01, {sigla}-02 e così via.':
            'The packs are called {sigla}-01, {sigla}-02 and so on.',
        'Prezzo del pacchetto': 'Price of the pack',
        "Quando emetti una fattura di questo importo, l'app capisce da sola che ha comprato un pacchetto e gli ridà i crediti. Più prezzi separati da virgola, se ne hai più di uno.":
            'When you issue an invoice for this amount, the app works out by itself that they bought a pack and gives the credits back. Several prices separated by commas, if you have more than one.',
        'lascia vuoto: la fattura va a {nome}': 'leave empty: the invoice goes to {nome}',
        'È il supplemento di': 'Is the add-on to',
        'lascia vuoto quasi sempre': 'leave empty almost always',
        "Solo per chi fa le sedute in coppia e paga un pacchetto ridotto in aggiunta a quello dell'altro. Scrivi qui la parola-calendario dell'altro. Nei giorni in cui l'altro non c'è, la sessione è piena e scala dal pacchetto dell'altro.":
            'Only for someone who trains as a pair and pays a reduced pack on top of the other person\\u2019s. Write the other person\\u2019s calendar word here. On days when the other one is away, the session counts in full and comes off the other pack.',
        'Archiviato — non è più cliente, ma il suo nome si riconosce ancora nei titoli':
            'Archived — no longer a client, but the name is still recognised in the titles',
        'Tolgo {nome} dai clienti a crediti?': 'Remove {nome} from the clients on credits?',
        "Togli dall'elenco": 'Remove from the list',
        'Aggiungi un cliente a crediti': 'Add a client on credits',
        'Parola da cercare nei titoli del calendario':
            'Word to look for in the calendar titles',
        'lascia vuoto: usa il nome': 'leave empty: the name is used',
        'Un evento che si chiama «Anna», «anna pt» o «Anna - cancelled» conta come una sua sessione. Scegli una parola che non compaia per caso in altri appuntamenti.':
            'An event called «Anna», «anna pt» or «Anna - cancelled» counts as one of their sessions. Pick a word that does not turn up by chance in other appointments.',
        'lascia vuoto: le prime tre lettere': 'leave empty: the first three letters',
        # --- Pacchetto ---
        'Pacchetto {id}': 'Pack {id}',
        '{n} sessioni su {crediti} crediti': '{n} sessions out of {crediti} credits',
        'dal {inizio}': 'from {inizio}',
        ' al {fine}': ' to {fine}',
        ' (aperto)': ' (open)',
        'fatturato:': 'invoiced:',
        'si': 'yes',
        'no': 'no',
        'Titolo sul calendario': 'Title in the calendar',
        'cancellata — credito consumato': 'cancelled — credit used',
        'da calendario': 'from the calendar',
        # --- Agenda ---
        'Le sedute davvero svolte: una per credito consumato. Gli appuntamenti ancora da fare non compaiono.':
            'The sessions actually done: one for each credit used. Appointments still to come do not show up.',
        'sessioni': 'sessions',
        'sessioni nel {anno}': 'sessions in {anno}',
        'di cui con orario:': 'of which with a time:',
        'annullate (credito consumato):': 'cancelled (credit used):',
        'Aggiorna gli orari dal calendario': 'Refresh the times from the calendar',
        'Anno': 'Year',
        'tutti': 'all',
        'Filtra': 'Filter',
        'Azzera': 'Clear',
        "Di {n} sessioni non conosco l'ora. Sono quelle dei calendari vecchi, che «{calendario}» non contiene più. Se incolli in":
            'For {n} sessions I do not know the time. They come from old calendars, which «{calendario}» no longer holds. If you paste into',
        "anche l'indirizzo iCal del calendario storico, si riempiono da sole.":
            'the iCal address of the old calendar too, they fill in by themselves.',
        'Giorno': 'Day',
        'Ora': 'Time',
        'Sul calendario': 'In the calendar',
        'Credito': 'Credit',
        'Fattura': 'Invoice',
        'annullata': 'cancelled',
        'Nessuna sessione con questi filtri.': 'No sessions with these filters.',
        # --- Banca ---
        'Gli accrediti del tuo estratto conto, accostati alle fatture.':
            'The money in on your bank statement, set side by side with your invoices.',
        "L'app non segna niente da sola": 'The app marks nothing by itself',
        ': propone, confermi tu.': ': it suggests, you confirm.',
        'Propone, confermi tu': 'It suggests, you confirm',
        ': solo i casi senza dubbi li collega da sola, e si annullano con un click.':
            ': only the cases with no doubt are linked by itself, and each can be undone with one click.',
        'versamenti da decidere': 'payments to decide on',
        'di cui {n} con una proposta chiara': 'of which {n} with a clear match',
        '{n} già sistemati': '{n} already sorted',
        "Nella cartella non c'è ancora nessun estratto conto.":
            'There is no bank statement in the folder yet.',
        "Scarica dall'e-banking i movimenti (CSV, oppure il formato {a} / {b} in XML, che è quello standard svizzero e funziona meglio) e appoggia i file qui:":
            'Download the transactions from your e-banking (CSV, or the {a} / {b} format in XML, which is the Swiss standard and works better) and drop the files here:',
        "Poi ricarica questa pagina. I file restano tuoi e sul tuo Mac: l'app li legge e basta, non li sposta e non li modifica. Legge {sole}: quello che spendi non lo guarda.":
            'Then reload this page. The files stay yours and stay on your Mac: the app only reads them, it does not move or change them. It reads {sole}: what you spend it never looks at.',
        'solo le entrate': 'only the money coming in',
        'arrivati il {data}': 'arrived on {data}',
        '(nessuna causale)': '(no reference text)',
        'il riferimento del pagamento combacia': 'the payment reference matches',
        'importo e nome combaciano': 'amount and name match',
        "combacia solo l'importo": 'only the amount matches',
        '{n} giorni prima': '{n} days earlier',
        'il riferimento è di questa fattura, già segnata pagata: sembra un ordine permanente':
            'the reference is this invoice’s, already ticked paid: it looks like a standing order',
        'il riferimento del pagamento è quello della fattura':
            'the payment reference is the one on the invoice',
        'importo esatto e la causale cita la data di questa fattura':
            'exact amount, and the reference text quotes the date of this invoice',
        'importo esatto e il nome compare nella causale':
            'exact amount and the name appears in the reference text',
        'importo esatto, ma il nome non compare nella causale':
            'exact amount, but the name does not appear in the reference text',
        ' — già segnata pagata, confermando aggiungo solo la data':
            ' — already marked paid; confirming only adds the date',
        '{quante} fatture dello stesso cliente che insieme fanno esattamente questo importo':
            '{quante} invoices from the same client that together make exactly this amount',
        'Segnare la #{n} pagata il {data}?': 'Mark #{n} as paid on {data}?',
        'Conferma': 'Confirm',
        'È questa': 'This is the one',
        'Nessuna fattura da sola fa questo importo, ma queste insieme sì:':
            'No single invoice makes this amount, but these together do:',
        'Segnare {numeri} pagate il {data}?': 'Mark {numeri} as paid on {data}?',
        'Sono queste': 'These are the ones',
        "Nessuna fattura aperta con questo importo nei giorni intorno. Può essere un rimborso, un giroconto o un pagamento che non c'entra.":
            'No open invoice with this amount in the days around it. It could be a refund, a transfer between your own accounts, or a payment that has nothing to do with this.',
        'Oppure dimmelo tu — numero della fattura:':
            'Or just tell me — invoice number:',
        'es. 53, 58': 'e.g. 53, 58',
        "anche se l'importo non torna": 'even if the amount does not add up',
        'Collega': 'Link',
        'Non è una fattura — metti da parte': 'Not an invoice — set it aside',
        'Già sistemati': 'Already sorted',
        "dall'app": 'by the app',
        'messo da parte': 'set aside',
        # --- gli abbonamenti ---
        'Abbonamenti': 'Subscriptions',
        'In quel mese questo cliente ha già la fattura #{n}. Se è la stessa cosa, salta il mese invece di rifarla.':
            'That month this client already has invoice #{n}. If it is the same thing, skip the month instead of doing it again.',
        'Abbonamenti da fatturare': 'Subscriptions to invoice',
        '{chi} — sono già compilate, basta confermarle':
            '{chi} — they are already filled in, they just need confirming',
        'Abbonamento cancellato. Le fatture già fatte restano dove sono.':
            'Subscription deleted. The invoices already made stay where they are.',
        'Abbonamento di {cliente}, {mese}: ho compilato io. Controlla e premi Crea — finché non lo fai, non esiste nessuna fattura.':
            '{cliente}’s subscription, {mese}: I filled this in. Check it and press Create — until you do, no invoice exists.',
        "Abbonamento salvato. Da qui in avanti te lo ricordo io: l'app prepara la fattura, la crei tu.":
            'Subscription saved. From here on I will remember it for you: the app prepares the invoice, you create it.',
        'Aggiungi un abbonamento': 'Add a subscription',
        'Cancella': 'Delete',
        'Cancello questo abbonamento? Le fatture già fatte restano dove sono.':
            'Delete this subscription? The invoices already made stay where they are.',
        'Ce ne sono altri {n} più vecchi, non elencati qui: se non ti aspettavi arretrati, controlla il mese di inizio dell’abbonamento.':
            'There are {n} older ones not listed here: if you were not expecting a backlog, check the subscription’s starting month.',
        'Da fatturare adesso': 'To invoice now',
        'Giorno del mese': 'Day of the month',
        'Gli abbonamenti che hai': 'The subscriptions you have',
        'Le fatture che tornano uguali ogni mese. L’app non ne emette nessuna da sola: te le prepara compilate, e la crei tu con un clic — come per i versamenti in banca.':
            'The invoices that come back the same every month. The app issues none of them by itself: it prepares them filled in, and you create them with one click — the same way it works for bank payments.',
        "Mese saltato: non te lo chiedo più. Se cambi idea lo rimetti da qui, in fondo alla riga dell'abbonamento.":
            'Month skipped: I will not ask again. If you change your mind you can put it back from here, at the end of the subscription’s row.',
        'Metti un mese passato solo se vuoi recuperare degli arretrati: te li chiederò tutti, uno per uno.':
            'Put a past month only if you want to catch up on a backlog: I will ask you for all of them, one by one.',
        'Niente da fatturare adesso.': 'Nothing to invoice right now.',
        'Ultime {n} pagate: di solito {g} giorni dopo la fattura.':
            'Last {n} paid: usually {g} days after the invoice.',
        'Sempre durante il periodo che la fattura copre: paga il mese in corso, non quello passato.':
            'Always within the period the invoice covers: they pay for the current month, not the past one.',
        'Sempre dopo la fine del periodo che la fattura copre: paga il mese passato.':
            'Always after the period the invoice covers has ended: they pay for the past month.',
        '{durante} durante il periodo coperto, {dopo} dopo la fine, {prima} prima della fattura.':
            '{durante} within the covered period, {dopo} after it ended, {prima} before the invoice.',
        'Per un abbonamento servono il cliente, la riga della fattura e un importo maggiore di zero.':
            'A subscription needs the client, the invoice line and an amount greater than zero.',
        'Personal training – {mese} {anno}':
            'Personal training – {mese} {anno}',
        'Prepara la fattura': 'Prepare the invoice',
        'Prima di quel giorno non te lo chiedo. Il 31 sui mesi corti diventa l’ultimo giorno che c’è.':
            'Before that day I will not ask you. On short months the 31st becomes the last day there is.',
        'Primo mese da fatturare': 'First month to invoice',
        'Quando arriva il giorno del mese che hai scelto, l’abbonamento compare qui.':
            'When the day of the month you chose comes round, the subscription appears here.',
        'Quel mese risulta già fatturato: non ne faccio una seconda. Se la prima non va bene, buttala nel Cestino e il mese torna da fare.':
            'That month is already invoiced: I will not make a second one. If the first is wrong, throw it in the Bin and the month comes back to be done.',
        'Questo mese no': 'Not this month',
        'Riattiva': 'Resume',
        'Riga della fattura': 'Invoice line',
        'Rimesso fra i mesi da fatturare.':
            'Put back among the months to invoice.',
        'Salva abbonamento': 'Save subscription',
        'Scrivi {mese} e {anno} dove vuoi che finiscano il mese e l’anno: l’app li mette nella lingua del cliente. Se sulle tue fatture ci sono le date, usa {dal} e {al}: diventano il periodo coperto, che parte dal giorno in cui fatturi.':
            'Write {mese} and {anno} where you want the month and the year to land: the app puts them in the client’s language. If your invoices carry the dates, use {dal} and {al}: they become the period covered, which starts on the day you bill.',
        'Sospendi': 'Pause',
        'dal {mese}': 'from {mese}',
        'il {g} di ogni mese': 'on the {g} of every month',
        'rimettilo fra i mesi da fatturare':
            'put it back among the months to invoice',
        'saltati:': 'skipped:',
        'sospeso': 'paused',
        'QR-fattura': 'QR-bill',
        'Il bollettino svizzero con il codice QR, su un foglio in coda alla fattura. Chi paga lo inquadra con l’app della sua banca e non digita più niente: né importo, né IBAN, né causale. Sul codice va un riferimento tuo, e quando il versamento torna indietro l’app riconosce la fattura senza doverla indovinare.':
            'The Swiss payment slip with the QR code, on a sheet after the invoice. '
            'Whoever pays scans it with their banking app and types nothing at all: '
            'no amount, no IBAN, no message. The code carries a reference of yours, '
            'so when the payment comes back the app recognises the invoice instead '
            'of guessing it.',
        'Lo standard è pubblico: non serve chiedere niente alla banca né a nessun altro.':
            'The standard is public: you need no permission from your bank or anyone else.',
        'Pronta. Sul bollettino uscirà:': 'Ready. The slip will show:',
        'Compleanni in arrivo':
            'Upcoming birthdays',
        'oggi':
            'today',
        'domani':
            'tomorrow',
        'tra {n} giorni':
            'in {n} days',
        'compie {anni} anni':
            'turns {anni}',
        'Compleanno':
            'Birthday',
        'gg.mm — l’anno solo se lo sai':
            'dd.mm — the year only if you know it',
        'Cliente «{nome}» aggiunto, ma senza compleanno. {motivo}':
            'Client «{nome}» added, but without a birthday. {motivo}',
        'Cliente aggiornato, ma il compleanno è rimasto quello di prima. {motivo}':
            'Client updated, but the birthday stayed as it was. {motivo}',
        'Sconto sui pacchetti':
            'Discount on packages',
        'Sconto':
            'Discount',
        '— nessuno sconto —':
            '— no discount —',
        'In percentuale (es. sconto studente 10%)':
            'Percentage (e.g. student discount 10%)',
        'Importo fisso in CHF':
            'Fixed amount in CHF',
        'Quanto':
            'How much',
        '10 per il 10%, oppure 50 per 50 franchi':
            '10 for 10%, or 50 for 50 francs',
        'Testo della riga in fattura':
            'Line text on the invoice',
        'es. Loyalty discount':
            'e.g. Loyalty discount',
        'Quando nella nuova fattura premi il pulsante di un pacchetto per questo cliente, l’app aggiunge da sola una riga con lo sconto col meno. Non tocca le sedute. Se una volta non va, cancella la riga prima di premere Crea.':
            'When you press a package button on a new invoice for this client, the app adds a line with the discount as a minus on its own. It does not touch the sessions. If it does not apply one time, delete the line before pressing Create.',
        'sconto {quanto}':
            'discount {quanto}',
        'Cliente aggiornato, ma lo sconto è rimasto quello di prima. {motivo}':
            'Client updated, but the discount stayed as it was. {motivo}',
        "Scrivi l'importo dello sconto in franchi, per esempio 50.":
            'Write the discount amount in francs, for example 50.',
        'Scrivi la percentuale dello sconto fra 1 e 100, per esempio 10.':
            'Write the discount percentage between 1 and 100, for example 10.',
        'Il compleanno non si capisce: scrivilo come giorno e mese, per esempio 15.03, e aggiungi l’anno solo se lo sai.':
            'The birthday is not clear: write day and month, for example 15.03, and add the year only if you know it.',
        'Quel giorno nel calendario non c’è: controlla giorno e mese.':
            'That day does not exist in the calendar: check day and month.',
        'L’anno di nascita non torna: controllalo, oppure lascialo fuori.':
            'The year of birth does not add up: check it, or leave it out.',
        'Il tuo IBAN è un QR-IBAN, quindi sul bollettino va il riferimento QR di 27 cifre. L’app lo compone da sola.':
            'Your IBAN is a QR-IBAN, so the slip carries the 27-digit QR reference. The app builds it for you.',
        'Sul bollettino va un riferimento RF, quello che vale su ogni IBAN normale. L’app lo compone da sola.':
            'The slip carries an RF reference, the one that works on any regular IBAN. The app builds it for you.',
        'Numero della banca per il riferimento QR':
            'Bank number for the QR reference',
        'Alcune banche vogliono che il riferimento QR cominci con un numero loro: a volte si chiama BESR-ID o ID cliente. Se la tua banca te l’ha dato, scrivilo qui. Se non ti ha detto niente, lascia vuoto.':
            'Some banks want the QR reference to start with a number of their own, sometimes called BESR-ID or customer ID. If your bank gave you one, enter it here. If it told you nothing, leave this empty.',
        'Il numero della banca per il riferimento QR può contenere solo cifre.':
            'The bank number for the QR reference can only contain digits.',
        'Il numero della banca per il riferimento QR è troppo lungo: al massimo 16 cifre.':
            'The bank number for the QR reference is too long: 16 digits at most.',
        'Aggiungi il bollettino QR alle fatture nuove':
            'Add the QR payment slip to new invoices',
        'Vale da qui in avanti: le fatture già fatte restano come sono. La prima che esce, inquadrala con l’app della tua banca prima di mandarla — è l’unica prova che conta.':
            'From here on: invoices already made stay as they are. Scan the first one '
            'with your own banking app before you send it — that is the only proof '
            'that counts.',
        '⚠️ QR-fattura accesa, ma non riesco ancora a farla. {motivo}':
            '⚠️ QR-bill switched on, but I cannot make one yet. {motivo}',
        'Per la QR-fattura serve il tuo IBAN svizzero nelle impostazioni (21 caratteri, comincia per CH o LI).':
            'The QR-bill needs your Swiss IBAN in the settings (21 characters, starting with CH or LI).',
        'Per la QR-fattura serve il nome della tua attività nelle impostazioni.':
            'The QR-bill needs your business name in the settings.',
        'Per la QR-fattura il tuo indirizzo deve essere leggibile a pezzi: via e numero sulla prima riga, CAP e località sulla seconda. Ora c\'è «{r1}» e «{r2}»: scrivi per esempio «Musterstrasse 45» e «8000 Musterstadt».':
            'For the QR-bill your address must be readable in parts: street and number '
            'on the first line, postcode and town on the second. Right now it reads '
            '«{r1}» and «{r2}»: write for example «Musterstrasse 45» and '
            '«8000 Musterstadt».',
        'lo stesso versamento è anche in {file}: non te lo richiedo':
            'the same payment is also in {file}: I am not asking you again',
        'Annulla': 'Undo',
        "Il pallino verde comparirà quando le fatture usciranno come QR-fattura con riferimento: da lì in poi l'accostamento non è più un'ipotesi.":
            'The green dot will appear once invoices go out as QR-invoices with a reference: from then on the match is no longer a guess.',
        'Questa cartella non esiste.': 'This folder does not exist.',
        'Non ho riconosciuto le colonne: manca una intestazione con data e importo.':
            'I did not recognise the columns: there is no header row with a date and an amount.',
        'Per leggere i PDF serve la libreria pypdf.':
            'Reading PDFs needs the pypdf library.',
        # --- Commercialista ---
        'Pacchetto per la commercialista': 'Package for the accountant',
        "Tutto quello che serve a {nome} ({citta}), pronto in un click: Excel col registro fatture, riepilogo PDF e copia di tutte le fatture dell'anno, in un unico zip.":
            'Everything {nome} ({citta}) needs, ready in one click: an Excel invoice register, a PDF summary and a copy of every invoice of the year, in a single zip.',
        'Fatturato': 'Revenue',
        'Incassato': 'Collected',
        'Fonte': 'Source',
        'Excel storico': 'historical Excel',
        'Genera pacchetto {anno}': 'Build the {anno} package',
        'Nota: per 2022–2023 il pacchetto contiene i dati disponibili nelle fatture; i totali ufficiali di quegli anni vengono dai riepiloghi Excel dello storico.':
            'Note: for 2022–2023 the package holds the data available in the invoices; the official totals for those years come from the historical Excel summaries.',
        'Pacchetti generati': 'Packages built',
        'Scarica zip': 'Download zip',
        # --- i messaggi che compaiono in alto dopo un’azione ---
        'Fattura #{n} creata e verificata ✓ — {tot} (importo confermato identico su Word e PDF).':
            'Invoice #{n} created and checked ✓ — {tot} (amount confirmed identical on Word and PDF).',
        ' Il numero #{n} è stato riusato da una fattura nel Cestino.':
            ' Number #{n} was reused from an invoice in the Trash.',
        ' 🎟️ Crediti invariati: questa fattura non compra un pacchetto di sessioni.':
            ' 🎟️ Credits unchanged: this invoice does not buy a pack of sessions.',
        'Collegata al pacchetto {pid} di {nome}, che ha ancora {rimasti} crediti.':
            'Linked to pack {pid} of {nome}, which still has {rimasti} credits.',
        '{nome} ha ancora crediti sul pacchetto {pid}: questa fattura resta in attesa e aprirà il pacchetto successivo alla prima sessione utile.':
            '{nome} still has credits on pack {pid}: this invoice waits and will open the next pack at the first session that comes.',
        'Aperto il pacchetto {pid} per {nome}: {crediti} crediti disponibili.':
            'Opened pack {pid} for {nome}: {crediti} credits available.',
        '⚠️ Crediti NON aggiornati. Questa sembra una fattura-pacchetto per {chi}, ma il totale è {tot} mentre il pacchetto costa {attesi}. Controlla la quantità e il prezzo: per un pacchetto da {crediti} crediti la quantità di solito non è 1. Se invece il prezzo è cambiato davvero, aggiornalo nella scheda del cliente a crediti.':
            '⚠️ Credits NOT updated. This looks like a pack invoice for {chi}, but the total is {tot} while the pack costs {attesi}. Check the quantity and the price: for a pack of {crediti} credits the quantity is usually not 1. If the price really has changed, update it in the card of that client on credits.',
        'Non sono riuscito ad aggiornare i crediti per questa fattura: controlla la pagina Crediti.':
            'I could not update the credits for this invoice: have a look at the Credits page.',
        'La fattura è salvata, ma la copia di sicurezza fuori dal Mac non è riuscita: {guaio} — controlla in Impostazioni.':
            'The invoice is saved, but the backup copy off this Mac did not work: {guaio} — have a look in Settings.',
        'Fattura #{n} spostata nel Cestino. Nulla è andato perso: puoi ripristinarla dalla pagina Cestino.':
            'Invoice #{n} moved to the Trash. Nothing is lost: you can restore it from the Trash page.',
        'Fattura #{n} ripristinata ({quanti} file rimessi al loro posto).':
            'Invoice #{n} restored ({quanti} files put back where they were).',
        'Cliente aggiornato.': 'Client updated.',
        'Cliente «{nome}» aggiunto.': 'Client «{nome}» added.',
        'Pacchetto {anno} pronto: Excel + PDF riepilogo + {quante} fatture PDF. Zip: {zip}':
            '{anno} package ready: Excel + PDF summary + {quante} invoice PDFs. Zip: {zip}',
        ' — PDF non trovati per: {elenco}': ' — no PDF found for: {elenco}',
        '{nome} è ora fra i clienti a crediti.': '{nome} is now one of the clients on credits.',
        'Modifiche salvate per {nome}.': 'Changes saved for {nome}.',
        '{nome} non è più fra i clienti a crediti.':
            '{nome} is no longer one of the clients on credits.',
        'Pacchetto {pid} collegato alla fattura #{n} ({cliente}): {quante} sessioni marcate. Il prossimo pacchetto si apre da solo alla prima sessione nuova.':
            'Pack {pid} linked to invoice #{n} ({cliente}): {quante} sessions marked. The next pack opens by itself at the first new session.',
        'Corretta la fattura #{n} ({cliente}): {cosa}. La correzione resta anche dopo un Reimporta.':
            'Invoice #{n} corrected ({cliente}): {cosa}. The correction stays even after a re-import.',
        'Correzione annullata: il dato è tornato come nel file di origine.':
            'Correction undone: the value is back to what the original file says.',
        'Anomalia archiviata. La trovi in fondo alla pagina se ti serve rivederla.':
            'Issue filed away. You find it at the bottom of the page if you need to see it again.',
        "Anomalia ripristinata: torna nell'elenco dei controlli.":
            'Issue brought back: it returns to the list of checks.',
        'Reimport completato: {dettaglio}': 'Re-import finished: {dettaglio}',
        'Seleziona un cliente.': 'Choose a client.',
        'Inserisci almeno una riga con descrizione e importo.':
            'Put in at least one line with a description and an amount.',
        'Il totale della fattura è negativo ({tot}): controlla gli sconti.':
            'The invoice total is negative ({tot}): check the discounts.',
        'Questa fattura era già stata creata: eccola. Non ne ho fatta una seconda.':
            'This invoice had already been created: here it is. I did not make a second one.',
        'Il numero #{n} esiste già. Il prossimo libero è #{libero}.':
            'Number #{n} already exists. The next free one is #{libero}.',
        'Esiste già un file «{file}» — per sicurezza non sovrascrivo.':
            'A file «{file}» already exists — to be safe I am not overwriting it.',
        '⚠️ Fattura NON creata: la verifica automatica ha trovato un problema. {guai} Nessun file è stato salvato: controlla i dati e riprova.':
            '⚠️ Invoice NOT created: the automatic check found a problem. {guai} No file was saved: check the data and try again.',
        '⚠️ Fattura NON creata: un problema ha impedito di prepararla. Nessun file è stato salvato: controlla i dati e riprova.':
            '⚠️ Invoice NOT created: a problem got in the way of preparing it. No file was saved: check the data and try again.',
        'Fattura inviata a {a} il {data} alle {ora}.': 'Invoice sent to {a} on {data} at {ora}.',
        '{quante} fatture inviate a {a} il {data} alle {ora}.':
            '{quante} invoices sent to {a} on {data} at {ora}.',
        'Le fatture importate dallo storico non si possono eliminare da qui.':
            'Invoices imported from the history cannot be deleted from here.',
        'Nome mancante.': 'Name missing.',
        "Manca l'indirizzo iCal del calendario: si incolla in Impostazioni.":
            'The iCal address of the calendar is missing: you paste it in Settings.',
        'Servono almeno il nome e la parola da cercare nel calendario.':
            'At least the name and the word to look for in the calendar are needed.',
        '«{chi}» non è fra i clienti a crediti: aggiungilo prima.':
            '«{chi}» is not among the clients on credits: add them first.',
        "{nome} ha {quanti} pacchetto nel registro: cancellare la scheda perderebbe quella storia. L'ho archiviata — il nome resta riconosciuto nel calendario, ma non si aprono più pacchetti nuovi.":
            '{nome} has {quanti} pack in the register: deleting the card would lose that history. I have archived it — the name is still recognised in the calendar, but no new packs will open.',
        "{nome} ha {quanti} pacchetti nel registro: cancellare la scheda perderebbe quella storia. L'ho archiviata — il nome resta riconosciuto nel calendario, ma non si aprono più pacchetti nuovi.":
            '{nome} has {quanti} packs in the register: deleting the card would lose that history. I have archived it — the name is still recognised in the calendar, but no new packs will open.',
        "Ho collegato da solo {quanti} versamento, quello su cui non c'era niente da decidere: {quali}{extra}. Lo trovi qui sotto marcato «collegato dall'app»: se sbaglio, Annulla.":
            'I linked {quanti} payment by myself, the one where there was nothing to decide: {quali}{extra}. You find it below marked «linked by the app»: if I got it wrong, Undo.',
        "Ho collegato da solo {quanti} versamenti, quelli su cui non c'era niente da decidere: {quali}{extra}. Li trovi qui sotto marcati «collegato dall'app»: se sbaglio, Annulla.":
            'I linked {quanti} payments by myself, the ones where there was nothing to decide: {quali}{extra}. You find them below marked «linked by the app»: if I got it wrong, Undo.',
        'Quel versamento non è più nei file della cartella.':
            'That payment is no longer in the files in the folder.',
        'Versamento messo da parte: non è una fattura.':
            'Payment set aside: it is not an invoice.',
        'Un calendario non ha risposto: {guaio}': 'A calendar did not answer: {guaio}',
        'Orari trovati: {quanti}.': 'Times found: {quanti}.',
        'Indica il numero della fattura.': 'Give the invoice number.',
        'Non esiste una fattura #{n}.': 'There is no invoice #{n}.',
        'Fattura non trovata.': 'Invoice not found.',
        'Non hai inserito nulla da correggere.': 'You have not entered anything to correct.',
        'Impostazioni salvate.': 'Settings saved.',
        'Logo aggiornato. Lo trovi sulle prossime fatture, in PDF e in Word.':
            'Logo updated. You will find it on the next invoices, in PDF and in Word.',
        'Logo rimosso: al suo posto torna il segnaposto.':
            'Logo removed: the placeholder comes back in its place.',
        "Non c'era nessun logo da rimuovere.": 'There was no logo to remove.',
        "Copia creata e verificata: {file} ({kb} KB). Il database dentro l'archivio è integro.":
            'Copy made and checked: {file} ({kb} KB). The database inside the archive is sound.',
        'Copia NON riuscita: {guaio}': 'Copy did NOT work: {guaio}',
        "Storico ({quanti} documenti): invariato dall'ultima copia, non ne serviva una nuova.":
            'History ({quanti} documents): unchanged since the last copy, a new one was not needed.',
        'Storico copiato: {file} — {quanti} documenti.':
            'History copied: {file} — {quanti} documents.',
        'Copia dello storico NON riuscita: {guaio}': 'Copy of the history did NOT work: {guaio}',
        'Storico: {nota}': 'History: {nota}',
        'Nome del nuovo cliente mancante.': 'Name of the new client missing.',
        'La posta non è ancora collegata: vai in Impostazioni e poi riprova. Intanto il PDF della fattura lo puoi mandare dal tuo programma di posta.':
            'The mail is not connected yet: go to Settings and try again. Meanwhile you can send the invoice PDF from your own mail program.',
        'La posta non è ancora collegata, quindi da qui non si può mandare niente.':
            'The mail is not connected yet, so nothing can be sent from here.',
        'La colleghi in {impostazioni}. Nel frattempo apri il PDF dalla fattura e mandalo col tuo programma di posta.':
            'You connect it in {impostazioni}. Meanwhile open the PDF from the invoice and send it with your own mail program.',
        'Nella stessa mail vuoi allegare anche un’altra fattura di questo cliente?':
            'Do you want to attach another invoice of this client to the same mail?',
        'già spedita, non ancora pagata': 'already sent, not paid yet',
        'Fatture di altri clienti (per esempio marito e moglie)':
            'Invoices of other clients (for example husband and wife)',
        'Attenzione: chi riceve la mail vedrebbe la fattura di un’altra persona. Spunta solo se è davvero giusto.':
            'Careful: whoever receives the mail would see another person’s invoice. Tick only if it is really right.',
        'Allegare la fattura di {nome} alla mail di {cliente}? Il cliente la vedrebbe.':
            'Attach the invoice of {nome} to the mail of {cliente}? The client would see it.',
        'Quella copia non c’è più nella cartella: non ho cambiato niente.':
            'That copy is no longer in the folder: I changed nothing.',
        'Ripristinata la copia del {data}: {fatture} fatture, {file} file rimessi al loro posto. Lo stato di prima è in una copia nella stessa cartella.':
            'Restored the copy of {data}: {fatture} invoices, {file} files put back in place. The state from before is in a copy in the same folder.',
        'Non ho ripristinato niente: {guaio}':
            'I restored nothing: {guaio}',
        'Tornare a com’era il {data}? Le fatture fatte dopo non ci saranno più, ma prima faccio una copia di come è adesso, e la ritrovi in questa lista.':
            'Go back to how it was on {data}? Invoices made after that will be gone, but first I make a copy of how it is now, and you will find it in this list.',
        'Non la ripristino: il numero #{n} è già usato da un’altra fattura. Se serve, buttala nel Cestino e poi ripristina questa.':
            'I am not restoring it: number #{n} is already used by another invoice. If needed, move that one to the Trash and then restore this one.',
        'La fattura #{numero} prende il posto della #{vecchia} (nel Cestino): il pacchetto {pid} di {nome} resta com’è, senza altre sedute.':
            'Invoice #{numero} takes the place of #{vecchia} (in the Trash): the package {pid} of {nome} stays as it is, with no extra sessions.',
        'Non ho cambiato niente: quel pacchetto o quel mese è già chiuso.':
            'I changed nothing: that package or month is already closed.',
        'Esiste già un cliente di nome «{nome}»: sceglilo dall’elenco, oppure aggiungi qualcosa al nome per distinguerli.':
            'There is already a client called «{nome}»: pick them from the list, or add something to the name to tell them apart.',
        'Non hai scelto nessun file.': 'You have not chosen a file.',
        'Immagine troppo pesante ({kb} KB): il massimo è 5 MB.':
            'Image too heavy ({kb} KB): the maximum is 5 MB.',
        "Non riesco a leggere questo file: dev'essere un'immagine (PNG, JPG).":
            'I cannot read this file: it has to be an image (PNG, JPG).',
        ' e altri {n}': ' and {n} more',
        'Riga {n}: importo non riconosciuto («{cosa}»).':
            'Line {n}: amount not recognised («{cosa}»).',
        "Non mando niente finché c'è un problema aperto: {guai}":
            'I am sending nothing while a problem is open: {guai}',
        'Non è partita: {guaio}': 'It did not go out: {guaio}',
        'La mail è partita, ma non sono riuscito a metterne una copia in Inviata: {guaio}':
            'The mail went out, but I could not put a copy of it in Sent: {guaio}',
        "Prova inviata a {a}{dove}. Guarda com'è arrivata prima di mandarla al cliente.":
            'Test sent to {a}{dove}. Have a look at how it arrived before sending it to the client.',
        ' e ne trovi la copia in «{cartella}»': ' and you find the copy in «{cartella}»',
        "Il calendario non risponde: {guaio} — i crediti qui sotto sono quelli dell'ultima lettura riuscita.":
            'The calendar is not answering: {guaio} — the credits below are the ones from the last successful read.',
        'I crediti devono essere un numero.': 'The credits have to be a number.',
        'Collegamento annullato. Il versamento torna fra quelli da decidere.':
            'Link undone. The payment goes back among the ones to decide on.',
        'Fattura {quali} segnata pagata il {data}.': 'Invoice {quali} marked paid on {data}.',
        'Fatture {quali} segnate pagate il {data}.': 'Invoices {quali} marked paid on {data}.',
        'Nessun orario nuovo: il calendario non sa altro di quei giorni.':
            'No new times: the calendar knows nothing more about those days.',
        'Pacchetto inesistente.': 'No such pack.',
        'Importo «{cosa}» non riconosciuto. Scrivilo come 1’800.- oppure 1800.00 e riprova.':
            'Amount «{cosa}» not recognised. Write it as 1’800.- or 1800.00 and try again.',
        'Riga {n}: {qty} × {unit} = {calc}, ma il totale riga indicato è {tot}.{suggerimento} Correggi una delle cifre, oppure lascia vuoto il totale e lo calcolo io.':
            'Line {n}: {qty} × {unit} = {calc}, but the line total given is {tot}.{suggerimento} Fix one of the figures, or leave the total empty and I work it out.',
        ' La descrizione parla di {quante} sessioni: forse la quantità è {quante}?':
            ' The description mentions {quante} sessions: maybe the quantity is {quante}?',
        'Sessioni nuove registrate: {dettaglio}': 'New sessions recorded: {dettaglio}',
        'Calendario letto: nessuna sessione nuova.': 'Calendar read: no new sessions.',
        'Data non valida.': 'Date not valid.',
        'Attenzione: {quali} fa {somma} ma il versamento è di {importo} ({differenza}). Non ho collegato niente. Se è giusto lo stesso, rimetti i numeri e spunta la casella.':
            'Careful: {quali} makes {somma} but the payment is {importo} ({differenza}). I have linked nothing. If it is right anyway, put the numbers back and tick the box.',
        'La fattura numero {n} non esiste.': 'Invoice number {n} does not exist.',
        'Il numero {n} è su più di una fattura e dalla causale non capisco quale: {elenco}. Rinumerane una e riprova.':
            'Number {n} is on more than one invoice and the reference text does not tell me which: {elenco}. Renumber one of them and try again.',
        ' È il {n}° rifiuto: non provo più per {minuti} minuti, altrimenti il server blocca il tuo indirizzo IP. Correggi la password in Impostazioni — salvarla toglie la pausa.':
            ' That is refusal number {n}: I stop trying for {minuti} minutes, otherwise the server blocks your IP address. Fix the password in Settings — saving it lifts the pause.',
        # --- i mesi, per il grafico ---
        'Gen': 'Jan',
        'Feb': 'Feb',
        'Mar': 'Mar',
        'Apr': 'Apr',
        'Mag': 'May',
        'Giu': 'Jun',
        'Lug': 'Jul',
        'Ago': 'Aug',
        'Set': 'Sep',
        'Ott': 'Oct',
        'Nov': 'Nov',
        'Dic': 'Dec',
        # --- i giorni, per l’Agenda ---
        'lun': 'Mon',
        'mar': 'Tue',
        'mer': 'Wed',
        'gio': 'Thu',
        'ven': 'Fri',
        'sab': 'Sat',
        'dom': 'Sun',
        # --- Primi passi ---
        'Benvenuto': 'Welcome',
        'Questa è la tua app per le fatture. Gira sul tuo computer e basta: niente account, niente abbonamento, nessun dato che esce di qui. Scrive le fatture in Word e in PDF, tiene il conto di chi ha pagato e prepara il pacchetto per il commercialista.':
            'This is your invoicing app. It runs on your computer and nowhere else: no account, no subscription, no data leaving this machine. It writes invoices in Word and PDF, keeps track of who has paid, and puts together the package for your accountant.',
        '{fatti} di {totali} fatti.': '{fatti} of {totali} done.',
        'Manca ancora qualcosa di essenziale: senza, le fatture escono incomplete.':
            'Something essential is still missing: without it, the invoices come out incomplete.',
        "L'essenziale c'è. Il resto è comodità, quando ti va.":
            'The essentials are there. The rest is convenience, whenever you feel like it.',
        'serve davvero': 'really needed',
        'rivedi': 'review',
        'Vai alla Dashboard': 'Go to the Dashboard',
        "Finché mancano i tuoi dati e l'IBAN, l'app si apre qui. Appena li scrivi, si apre sulla Dashboard.":
            'While your details and your IBAN are missing, the app opens here. As soon as you write them, it opens on the Dashboard.',
        # --- i passi, uno per uno ---
        'Chi emette le fatture': 'Who issues the invoices',
        'Nome, indirizzo e numero IVA/IDI vanno in cima a ogni fattura.':
            'Name, address and VAT/UID number go at the top of every invoice.',
        'Scrivi i tuoi dati': 'Write your details',
        'Dove ti pagano': 'Where you get paid',
        "Senza IBAN la fattura esce senza il conto su cui incassare: è la cosa che si dimentica più facilmente e che costa di più.":
            'Without an IBAN the invoice goes out with no account to be paid into: the easiest thing to forget and the most expensive one.',
        "Scrivi l'IBAN": 'Write the IBAN',
        'Il tuo logo': 'Your logo',
        'Va sulle fatture e qui in alto a sinistra. Finché manca, sulla fattura quello spazio resta vuoto.':
            'It goes on the invoices and up here on the left. While it is missing, that space on the invoice stays empty.',
        'Carica il logo': 'Upload the logo',
        'I tuoi clienti': 'Your clients',
        'Li puoi anche aggiungere al volo mentre fai la prima fattura.':
            'You can also add them on the fly while making the first invoice.',
        'Aggiungi un cliente': 'Add a client',
        'La prima fattura': 'The first invoice',
        "L'app la scrive in Word e in PDF, controlla che i due documenti dicano lo stesso importo, e la mette in archivio.":
            'The app writes it in Word and in PDF, checks that the two documents say the same amount, and files it away.',
        'Fai la prima fattura': 'Make the first invoice',
        'Come si chiamano i tuoi servizi': 'What your services are called',
        "Serve a due cose: la Dashboard raggruppa il fatturato per servizio, e l'email nomina il servizio giusto. Finché è vuoto l'app non prova a indovinare: mette tutto in «Altro» e nell'email non lo nomina.":
            'Good for two things: the Dashboard groups revenue by service, and the email names the right service. While it is empty the app does not try to guess: it puts everything under «Other» and does not name it in the email.',
        'Scrivi i tuoi servizi': 'Write your services',
        'La posta': 'Email',
        "Serve solo se vuoi spedire le fatture dall'app invece di allegarle a mano.":
            'Only needed if you want to send invoices from the app instead of attaching them by hand.',
        'Collega la casella': 'Connect the mailbox',
        'I pacchetti di sessioni': 'Session packs',
        "Se vendi pacchetti prepagati, l'app tiene il conto delle sessioni leggendole dal tuo calendario.":
            'If you sell prepaid packs, the app keeps count of the sessions by reading them from your calendar.',
        # --- Impostazioni ---
        'Questi dati finiscono sulle fatture e negli esporti. Cambiali solo se cambia qualcosa davvero.':
            'These details end up on the invoices and in the exports. Change them only if something really changes.',
        'Nome attività': 'Business name',
        'UID / IDI': 'UID / VAT no.',
        'Indirizzo — riga 1': 'Address — line 1',
        'Indirizzo — riga 2': 'Address — line 2',
        'Telefono': 'Phone',
        'Sito': 'Website',
        'IBAN': 'IBAN',
        'Termini di pagamento': 'Payment terms',
        'Città commercialista': 'Accountant’s town',
        'Servizi proposti sulla nuova fattura': 'Services offered on a new invoice',
        'uno per riga, per esempio:': 'one per line, for example:',
        'Pacchetto 10 sedute': '10-session pack',
        'Abbonamento mensile': 'Monthly subscription',
        "Diventano i pulsanti sopra le righe della fattura. Se lasci vuoto, l'app propone le descrizioni che hai già usato di più. Per gli abbonamenti non scrivere le date: quando scegli il servizio, l'app riprende l'ultima fattura di quel cliente e sposta il periodo avanti di un mese.":
            'They become the buttons above the invoice lines. If you leave this empty, the app offers the descriptions you have used most. For subscriptions do not write the dates: when you pick the service, the app takes the last invoice of that client and moves the period one month forward.',
        "Servizi che l'app deve riconoscere": 'Services the app should recognise',
        "A cosa servono: la Dashboard raggruppa il fatturato per servizio, e l'email nomina il servizio e sceglie il testo giusto. Una riga per servizio, così: {esempio} — le parole sono quelle che compaiono nelle righe delle tue fatture. Senza {uguale}, il nome fa anche da parola. Vince la prima riga che riconosce, e gli abbonamenti si provano per primi. {vuoto}, l'app non prova a indovinare: l'email non nomina il servizio e la Dashboard mette tutto in «Altro».":
            'What they are for: the Dashboard groups revenue by service, and the email names the service and picks the right text. One line per service, like this: {esempio} — the words are the ones that appear in the lines of your invoices. Without {uguale}, the name doubles as the word. The first line that matches wins, and subscriptions are tried first. {vuoto}, the app does not try to guess: the email does not name the service and the Dashboard puts everything under «Other».',
        'Nome del servizio = parola, parola': 'Name of the service = word, word',
        'Se lasci vuoto': 'If you leave this empty',
        'In abbonamento — si rinnova ogni mese': 'By subscription — renews every month',
        'per esempio:': 'for example:',
        'Fisioterapia = fisioterapia, seduta': 'Physiotherapy = physiotherapy, session',
        'Coaching = coaching': 'Coaching = coaching',
        'A pacchetto — si compra una volta e si consuma':
            'By pack — bought once and used up',
        'Pacchetto sedute = pacchetto, sedute, session': 'Session pack = pack, sessions, session',
        'Cartella storico (solo lettura)': 'History folder (read-only)',
        'vuoto: nessuno storico da importare': 'empty: no history to import',
        'Cartella della copia di sicurezza (fuori dal Mac)':
            'Folder for the backup copy (off this Mac)',
        'Logo': 'Logo',
        "Va sulle fatture — in PDF e in Word — e qui nell'app, in alto a sinistra. Meglio un PNG con lo sfondo trasparente. Se è di un'altra forma non viene stirato: lo centriamo nello spazio che c'è.":
            'It goes on the invoices — in PDF and in Word — and here in the app, top left. A PNG with a transparent background works best. If it is a different shape it does not get stretched: we centre it in the space available.',
        'Questo è il tuo logo.': 'This is your logo.',
        'Non hai ancora caricato un logo: sulle fatture compare questo segnaposto.':
            'You have not uploaded a logo yet: this placeholder appears on the invoices.',
        'Carica': 'Upload',
        'Togli': 'Remove',
        'Tolgo il logo? Sulle fatture torna il segnaposto.':
            'Remove the logo? The placeholder comes back on the invoices.',
        'Calendario — sessioni automatiche': 'Calendar — automatic sessions',
        'Su Google Calendar: il calendario delle sessioni → Impostazioni del calendario → {voce}. Copia quell’indirizzo e incollalo qui. L’app leggerà le sessioni da sola ogni volta che apri la pagina Crediti. Un eventuale calendario storico {mai}: raddoppierebbe i crediti.':
            'In Google Calendar: the sessions calendar → Settings for the calendar → {voce}. Copy that address and paste it here. The app will read the sessions by itself every time you open the Credits page. An old calendar, if you have one, {mai}: it would double the credits.',
        'Indirizzo segreto in formato iCal': 'Secret address in iCal format',
        'non va mai messo qui sotto': 'must never go in the box below',
        'Indirizzo iCal segreto del calendario delle sessioni':
            'Secret iCal address of the sessions calendar',
        'Ultima lettura riuscita: {data} alle {ora}.': 'Last successful read: {data} at {ora}.',
        'Non ancora collegato.': 'Not connected yet.',
        'Chi ha questo indirizzo può leggere il calendario: trattalo come una password.':
            'Anyone with this address can read the calendar: treat it like a password.',
        'Indirizzo iCal del calendario storico — facoltativo':
            'iCal address of the old calendar — optional',
        'Serve {solo}, per sapere a che ora sono state fatte le sedute vecchie: da qui i crediti non passano mai, quindi non c’è modo che vengano contati due volte. Senza questo indirizzo l’Agenda funziona lo stesso, ma delle sessioni più vecchie mostra il giorno e non l’ora.':
            'It is needed {solo}, to know at what time the old sessions took place: credits never come through here, so there is no way they get counted twice. Without this address Sessions works all the same, but for the older ones it shows the day and not the time.',
        "solo all'Agenda": 'only for Sessions',
        'Posta — invio delle fatture': 'Email — sending the invoices',
        'Le mail partono dal tuo server, non da Gmail: se il tuo dominio autorizza solo il proprio server a spedire a suo nome (SPF {spf}), quelle mandate da Gmail finiscono in spam. Attenzione al nome del server: spesso il certificato copre {dominio} ma non {sotto}, e allora va scritto il primo.':
            'The mail leaves from your own server, not from Gmail: if your domain only authorises its own server to send in its name (SPF {spf}), anything sent from Gmail lands in spam. Watch the server name: the certificate often covers {dominio} but not {sotto}, and then it is the first one you have to write.',
        'tuodominio.ch': 'yourdomain.ch',
        'mail.tuodominio.ch': 'mail.yourdomain.ch',
        'Server SMTP': 'SMTP server',
        'Porta': 'Port',
        'Casella': 'Mailbox',
        'Password della casella': 'Password of the mailbox',
        '•••••••• (già salvata) — lascia vuoto per non cambiarla':
            '•••••••• (already saved) — leave empty to keep it',
        'non ancora inserita': 'not entered yet',
        'salvata: {n} caratteri': 'saved: {n} characters',
        'Mittente': 'Sender',
        'Indirizzo per le prove': 'Address for test emails',
        'Server IMAP (per la copia in Inviata)': 'IMAP server (for the copy in Sent)',
        'Cartella Inviata': 'Sent folder',
        'vuoto = la cerca da sola sul server': 'empty = it finds it by itself on the server',
        'Mandane una copia nascosta anche a me (arriva nella posta in arrivo, il cliente non la vede)':
            'Send a blind copy to me as well (it lands in my inbox, the client does not see it)',
        'I due oggetti': 'The two subject lines',
        'Uno per modello, scelto insieme al testo. Nell’abbonamento {mese} diventa il mese coperto dall’abbonamento ({a} se il periodo sta a cavallo di due mesi, {b} se no): l’app lo legge dal periodo scritto sulla fattura, e se manca riparte dall’ultima mail mandata a quella persona avanzando di un mese.':
            'One per template, picked together with the text. In the subscription one, {mese} becomes the month the subscription covers ({a} if the period straddles two months, {b} if not): the app reads it from the period written on the invoice, and if that is missing it starts from the last mail sent to that person and moves one month on.',
        'Abbonamento': 'Subscription',
        'Pacchetto di sedute': 'Session pack',
        'I due modelli della frase centrale': 'The two templates for the middle sentence',
        "L'app sceglie da sola quale usare guardando le righe della fattura, e nell'anteprima puoi passare all'altro con un click. Il resto della mail (apertura, frase sull'ordine permanente, firma) resta automatico.":
            'The app picks which one to use by looking at the invoice lines, and in the preview you can switch to the other with one click. The rest of the mail (opening, the standing-order sentence, the sign-off) stays automatic.',
        'Abbonamento — si rinnova ogni mese': 'Subscription — renews every month',
        'Pacchetto di sedute — si compra una volta': 'Session pack — bought once',
        'Come chiudi la mail': 'How you close the mail',
        'Due versioni: nella scheda di ogni cliente scegli quale usare. Vanno al posto di {saluto} nel modello qui sotto. Gli a capo contano.':
            'Two versions: in each client’s card you choose which one to use. They go in place of {saluto} in the template below. Line breaks count.',
        'Con chi ci si dà del tu': 'For people you are on first-name terms with',
        'Con tutti gli altri': 'For everyone else',
        'Modello del testo': 'Template of the text',
        'Sotto {saluto} va la tua firma: scrivila qui com’è in fondo alle mail che mandi davvero.':
            'Your signature goes under {saluto}: write it here exactly as it is at the bottom of the mails you actually send.',
        'Segnaposti:': 'Placeholders:',
        'Banca — collegamento automatico': 'Bank — automatic linking',
        'Quando metti un estratto nuovo nella cartella {cartella}, l’app può collegare da sola i versamenti su cui non c’è niente da decidere: importo esatto, un solo candidato, e il nome (o la data della fattura) nella causale. Tutto il resto continua a chiederlo a te.':
            'When you drop a new statement into the {cartella} folder, the app can link by itself the payments where there is nothing to decide: exact amount, a single candidate, and the name (or the invoice date) in the reference text. Everything else it still asks you about.',
        'Estratti conto': 'Bank statements',
        'Collega da solo i versamenti senza dubbi': 'Link the payments with no doubt by itself',
        'Nel dubbio non decide: se i candidati sono due, o se il nome non compare, la riga resta a te. Ogni riga decisa dall’app resta marcata «dall’app» nella pagina Banca e si annulla con un click.':
            'When in doubt it does not decide: if there are two candidates, or if the name does not appear, the row stays with you. Every row the app decided stays marked «by the app» on the Bank page and can be undone with one click.',
        'Copia di sicurezza fuori dal Mac': 'Backup copy off this Mac',
        'Uno zip con database, registro delle sessioni e tutti i PDF delle fatture. Viene creato all’avvio (una volta al giorno) e dopo ogni fattura nuova. Appena scritto viene riaperto e controllato: se il database dentro non è integro, l’archivio viene buttato e qui lo vedi scritto.':
            'A zip with the database, the sessions register and every invoice PDF. It is made at startup (once a day) and after each new invoice. As soon as it is written it is opened again and checked: if the database inside is not sound, the archive is thrown away and you see it said here.',
        'Ultima copia: {data} alle {ora} — {kb} KB': 'Last copy: {data} at {ora} — {kb} KB',
        'Nessuna copia ancora presente in questa cartella.':
            'No copy in this folder yet.',
        'Fai una copia adesso': 'Make a copy now',
        'Apri la cartella': 'Open the folder',
        'Quando': 'When',
        'Dimensione': 'Size',
        'Mi fermo qui. Il server ha già rifiutato la password due volte e al terzo tentativo blocca il tuo indirizzo IP per un pezzo. Riprova fra {restano} minuti, oppure correggi prima la password in Impostazioni: salvarla azzera questa pausa.':
            'I am stopping here. The server has already refused the password twice, and on the third try it blocks your IP address for a good while. Try again in {restano} minutes, or fix the password in Settings first: saving it clears this pause.',

        # --- Cestino, Controlli, Manda la fattura, Email, Verifica, Ops ---
        'Cestino e backup': 'Trash and backups',
        'Niente viene mai distrutto davvero. Le fatture eliminate restano qui e si ripristinano con un click; il database viene copiato in automatico prima di ogni operazione rischiosa.':
            'Nothing is ever really destroyed. Deleted invoices stay here and come back with one click; the database is copied automatically before every risky operation.',
        'Fatture nel Cestino': 'Invoices in the Trash',
        'Il file non è più nella cartella dello storico': 'The file is no longer in the history folder',
        'Eliminata il': 'Deleted on',
        'Motivo': 'Reason',
        'Ripristina': 'Restore',
        'Il numero di una fattura nel Cestino resta <strong>riservato</strong>: non può essere riassegnato a un’altra fattura per sbaglio.':
            'The number of an invoice in the Trash stays <strong>reserved</strong>: it cannot be given to another invoice by mistake.',
        'Il Cestino è vuoto: nessuna fattura eliminata.':
            'The Trash is empty: no invoice deleted.',
        'Backup automatici del database': 'Automatic database backups',
        '{n} salvati': '{n} saved',
        'Una copia viene creata da sola a ogni avvio dell’app e <strong>prima</strong> di ogni eliminazione o reimport. Vengono conservate le ultime 40.':
            'A copy is made by itself every time the app starts and <strong>before</strong> every deletion or re-import. The last 40 are kept.',
        'Nessun backup ancora: ne verrà creato uno al prossimo avvio.':
            'No backup yet: one will be made at the next start.',
        'Apri la cartella Cestino nel Finder': 'Open the Trash folder in Finder',
        'Verifiche su numerazione e dati delle fatture. Il controllo viene rifatto da zero ogni volta che apri o ricarichi questa pagina.':
            'Checks on invoice numbering and data. The check is redone from scratch every time you open or reload this page.',
        'Un’anomalia da sistemare.': 'One anomaly to sort out.',
        '{n} anomalie da sistemare.': '{n} anomalies to sort out.',
        'Correggi i dati mancanti, oppure archivia con “So già” quelle che sono fatti storici.':
            'Fill in what is missing, or file away with “I know” the ones that are simply history.',
        'numero doppio': 'duplicate number',
        'numero saltato': 'skipped number',
        'dato mancante': 'missing value',
        'Correggi': 'Correct',
        'So già': 'I know',
        'Importo della fattura': 'Invoice amount',
        'es. 110.- oppure 1’800.00': 'e.g. 110.- or 1’800.00',
        'Data della fattura': 'Invoice date',
        'Nota (facoltativa)': 'Note (optional)',
        'es. importo preso dal PDF cartaceo': 'e.g. amount taken from the paper PDF',
        'Salva correzione': 'Save correction',
        'La correzione viene salvata a parte e <strong>resta anche se premi “Reimporta”</strong>. Il file originale nella cartella storica non viene toccato.':
            'The correction is stored separately and <strong>survives “Re-import”</strong>. The original file in the historical folder is never touched.',
        'Perché va bene così? (facoltativo)': 'Why is this fine? (optional)',
        'es. fattura mai emessa / numero saltato per errore nel 2025':
            'e.g. invoice never issued / number skipped by mistake in 2025',
        'Archivia anomalia': 'File this away',
        'Nessun problema: numerazione e dati delle fatture sono in ordine.':
            'No problems: invoice numbering and data are in order.',
        'Correzioni manuali attive ({n})': 'Manual corrections in force ({n})',
        'Dati che hai inserito tu. Vengono ri-applicati automaticamente dopo ogni Reimporta.':
            'Values you typed in yourself. They are re-applied automatically after every re-import.',
        'numero → #{n}': 'number → #{n}',
        'Annullare questa correzione? Il dato tornerà come nel file originale.':
            'Undo this correction? The value goes back to what the original file says.',
        'Anomalie archiviate ({n})': 'Filed-away anomalies ({n})',
        'Le hai marcate come “so già”. Non compaiono più nei controlli.':
            'You marked these “I know”. They no longer show up in the checks.',
        'Le reti di sicurezza': 'The safety nets',
        'tutto a posto': 'all fine',
        'da guardare': 'worth a look',
        'problema': 'problem',
        'Copie di sicurezza, calendario, verifica dei calcoli, estratto conto, posta: lavorano da sole e non si fanno notare. Vanno guardate proprio per questo — il giorno che smettono, senza un posto dove guardare non se ne accorge nessuno.':
            'Backups, calendar, calculation check, bank statement, mail: they work on their own and never draw attention to themselves. That is exactly why they need a place to be looked at — the day one of them stops, without such a place nobody would notice.',
        'a posto': 'fine',
        'da tenere d’occhio': 'keep an eye on it',
        'da sistemare': 'to sort out',
        'Occupato: database {db} KB · fatture {fat} MB · copie locali {cop} MB · testo delle email {mail} KB.':
            'Space used: database {db} KB · invoices {fat} MB · local copies {cop} MB · email text {mail} KB.',
        'Reimporta lo storico': 'Re-import the history',
        'Rilegge la cartella dello storico (solo lettura) e aggiorna i dati importati. Le fatture create con l’app e le tue correzioni manuali non vengono toccate.':
            'Reads the historical folder again (read-only) and refreshes the imported data. Invoices made with the app and your manual corrections are left alone.',
        'Reimporta adesso': 'Re-import now',
        'Email fattura #{n}': 'Email for invoice #{n}',
        'Manda la fattura #{n}': 'Send invoice #{n}',
        'Gli indirizzi si aggiungono dalla {pagina}.': 'Addresses are added on the {pagina}.',
        'pagina Clienti': 'Clients page',
        'Questa fattura risulta <strong>già inviata</strong> il {data}{ora}.':
            'This invoice is recorded as <strong>already sent</strong> on {data}{ora}.',
        ' alle {ora}': ' at {ora}',
        'Puoi rimandarla, ma controlla di non fare un doppione.':
            'You can send it again, but check you are not making a duplicate.',
        'A': 'To',
        'Da': 'From',
        'Oggetto': 'Subject',
        'Mese <strong>{mese}</strong>, dedotto dalla fattura.':
            'Month <strong>{mese}</strong>, worked out from the invoice.',
        'Il mese non l’ho dedotto: sulla fattura non c’è scritto il periodo e non c’è una mail precedente da cui ripartire. Scrivilo tu al posto di {segnaposto} — la prossima volta lo saprò da solo.':
            'I could not work out the month: the invoice does not name the period and there is no earlier email to start from. Write it yourself in place of {segnaposto} — next time I will know it on my own.',
        'Modello': 'Template',
        'Riscrivi con questo modello': 'Rewrite with this template',
        'Scelto da solo dalle righe della fattura. Cambiando servizio <strong>l’oggetto cambia subito</strong>; il testo invece resta finché non premi «Riscrivi», che perde le modifiche fatte qui sotto. Oggetti e testi si cambiano in {impostazioni}.':
            'Picked on its own from the invoice lines. Changing the service <strong>changes the subject right away</strong>; the text instead stays until you press «Rewrite», which loses the changes made below. Subjects and texts are edited in {impostazioni}.',
        'Testo — quello che il cliente leggerà, riscrivilo pure':
            'Text — what the client will read; feel free to rewrite it',
        'Ne arriva una copia anche a te, in <strong>{dove}</strong>, in copia nascosta: il cliente non la vede. Si disattiva in Impostazioni.':
            'A copy reaches you too, at <strong>{dove}</strong>, as a blind copy: the client does not see it. You can switch this off in Settings.',
        'Allegati:': 'Attachments:',
        'Formattazione': 'Formatting',
        'Grassetto': 'Bold',
        'Corsivo': 'Italic',
        'Sottolineato': 'Underline',
        'Elenco puntato': 'Bulleted list',
        'Elenco numerato': 'Numbered list',
        'Togli formattazione': 'Clear formatting',
        'Seleziona una parola e premi un pulsante. Il testo incollato da altri programmi arriva senza formattazione. Chi legge la posta senza formattazione riceve lo stesso testo, semplice.':
            'Select a word and press a button. Text pasted from other programs comes in without formatting. Anyone whose email program does not show formatting gets the same text, plain.',
        'nessuno': 'none',
        'Nella stessa mail vuoi allegare anche un’altra fattura recente?':
            'Do you want to attach another recent invoice to the same email?',
        'Aggiorna allegati e riscrivi il testo': 'Update attachments and rewrite the text',
        'Attenzione: <em>Aggiorna</em> ricostruisce il testo da capo e perde le modifiche che hai fatto qui sopra. Prima gli allegati, poi il testo.':
            'Careful: <em>Update</em> rebuilds the text from scratch and loses the changes you made above. Attachments first, text after.',
        'Prova su di me ({dove})': 'Test on me ({dove})',
        'Mandare davvero a {a}?': 'Really send to {a}?',
        'Invia a {chi}': 'Send to {chi}',
        'Torna alla fattura': 'Back to the invoice',
        'Tutto quello che è partito dall’app: le fatture ai clienti, le prove su di te e anche i tentativi andati storti.':
            'Everything that left the app: invoices to clients, tests on yourself, and the attempts that went wrong too.',
        'Tutte ({n})': 'All ({n})',
        'Ai clienti ({n})': 'To clients ({n})',
        'Prove ({n})': 'Tests ({n})',
        'Non partite ({n})': 'Did not go out ({n})',
        'Allegati': 'Attachments',
        'Esito': 'Outcome',
        'prova': 'test',
        'apri': 'open',
        'partita': 'sent',
        'non partita': 'not sent',
        'copia in «{dove}»': 'copy in «{dove}»',
        'leggi': 'read',
        'Nessuna email con questo filtro.': 'No email matches this filter.',
        'Ancora nessuna email partita dall’app. Le trovi qui appena ne mandi una.':
            'No email has left the app yet. They appear here as soon as you send one.',
        'Questo elenco è il diario dell’app. Le mail vere restano dove sono sempre state: una copia in «Inviata» sul server e una copia nascosta nella tua posta in arrivo.':
            'This list is the app’s own diary. The real emails stay where they have always been: one copy in «Sent» on the server and a blind copy in your inbox.',
        'Email del {data}': 'Email of {data}',
        'La mail come è partita': 'The email exactly as it went out',
        '{data} alle {ora}': '{data} at {ora}',
        'prova su di te': 'test on yourself',
        '<strong>non è partita</strong>': '<strong>it did not go out</strong>',
        'Ccn': 'Bcc',
        'la copia nascosta a te, il cliente non l’ha vista':
            'the blind copy to you; the client did not see it',
        'Copia in': 'Copy in',
        '«{dove}» sul server': '«{dove}» on the server',
        'Testo': 'Text',
        'Di questa mail il testo non è stato registrato: è stata spedita prima che l’app cominciasse a tenerne copia.':
            'The text of this email was not recorded: it went out before the app started keeping copies.',
        'Tutte le email': 'All emails',
        'Apri il PDF allegato': 'Open the attached PDF',
        'Ops — Fatture': 'Oops — Invoices',
        'Ops, qualcosa è andato storto': 'Oops, something went wrong',
        'L’app è viva, ma questa pagina ha avuto un problema. Non hai perso nulla: i tuoi dati e le fatture sono al sicuro.':
            'The app is alive, but this page ran into trouble. You have lost nothing: your data and your invoices are safe.',
        'Cosa puoi fare adesso:': 'What you can do now:',
        'Torna alla {dashboard} o alle {fatture}.':
            'Go back to the {dashboard} or to {fatture}.',
        'Dettaglio tecnico (utile se me lo mostri)':
            'Technical detail (useful if you show it to me)',
        'Pagina:': 'Page:',
        'Il dettaglio completo è salvato in:': 'The full detail is saved in:',
        'Torna alla Dashboard': 'Back to the Dashboard',
        'Verifica': 'Check',
        'Verifica calcoli': 'Calculation check',
        'Controllo completo del motore matematico e riconciliazione di tutte le fatture create con l’app.':
            'A full check of the maths engine and a reconciliation of every invoice made with the app.',
        '<strong>Tutto corretto.</strong> {ok}/{tot} test di calcolo superati e {ric} fatture riconciliate senza anomalie.':
            '<strong>All correct.</strong> {ok}/{tot} calculation tests passed and {ric} invoices reconciled with no anomalies.',
        '<strong>Attenzione:</strong> ci sono controlli non superati. Guarda i dettagli qui sotto in rosso.':
            '<strong>Careful:</strong> some checks did not pass. Look at the details below in red.',
        'Test del motore di calcolo': 'Tests of the calculation engine',
        '{ok} su {tot} superati — moltiplicazioni, arrotondamenti, formati importi, andata e ritorno.':
            '{ok} of {tot} passed — multiplications, rounding, amount formats, round trip.',
        'Riconciliazione fatture': 'Invoice reconciliation',
        'Per ogni fattura creata con l’app: <em>somma delle righe = totale salvato = importo sul PDF</em>.':
            'For every invoice made with the app: <em>sum of the lines = saved total = amount on the PDF</em>.',
        'Nota: la lettura del PDF non è disponibile; verifico comunque righe e totale salvato.':
            'Note: reading the PDF is not available; I check the lines and the saved total anyway.',
        '<strong>Fattura #{n}</strong> ({chi}):': '<strong>Invoice #{n}</strong> ({chi}):',
        '{n} fatture controllate, tutti gli importi coincidono al centesimo.':
            '{n} invoices checked, every amount matches to the cent.',
        'Cosa garantisce tutto questo': 'What all this guarantees',
        'I calcoli usano <strong>centesimi interi</strong>: niente errori di arrotondamento.':
            'The maths works in <strong>whole cents</strong>: no rounding errors.',
        'Ogni fattura, appena creata, viene <strong>riletta dal file vero</strong> e confermata al centesimo prima di essere salvata.':
            'Every invoice, right after it is made, is <strong>read back from the real file</strong> and confirmed to the cent before being saved.',
        'Se un importo non coincidesse, la fattura <strong>non verrebbe salvata</strong> e ti verrebbe detto perché.':
            'If an amount did not match, the invoice <strong>would not be saved</strong> and you would be told why.',
        'Rilancia la verifica': 'Run the check again',

        # --- le reti di sicurezza e il tempo passato ---
        'Copia fuori dal Mac': 'Copy off the Mac',
        'Nessuna copia fuori dal Mac: se il disco si rompe, le fatture se ne vanno con lui.':
            'No copy off the Mac: if the disk fails, the invoices go with it.',
        "l'ultima è di {giorni} giorni fa": 'the last one is {giorni} days old',
        'non ancora': 'not yet',
        'Se ne fa una da sola appena emetti la prima fattura.':
            'One is made by itself as soon as you issue your first invoice.',
        'mai fatta': 'never made',
        'Nessuno zip nella cartella di destinazione.': 'No zip in the destination folder.',
        '{nome} · {kb} KB · verificata alla creazione':
            '{nome} · {kb} KB · checked when it was made',
        'Copie conservate': 'Copies kept',
        'Le ultime 30, più la prima di ogni mese che non si cancella mai.':
            'The last 30, plus the first of each month, which is never deleted.',
        'Calendario': 'Calendar',
        'non collegato': 'not connected',
        'Le sessioni vanno registrate a mano finché manca l’indirizzo iCal.':
            'Sessions have to be recorded by hand while the iCal address is missing.',
        'mai letto': 'never read',
        'Collegato, ma non ancora interrogato.': 'Connected, but not queried yet.',
        'Si rilegge da solo aprendo la pagina Crediti.':
            'It reads itself again when you open the Credits page.',
        'Verifica dei calcoli': 'Calculation check',
        'mai eseguita': 'never run',
        'Si lancia dalla pagina Verifica calcoli.':
            'You start it from the Calculation check page.',
        '{esito} controlli': '{esito} checks',
        'Ultima {eta}.': 'Last one {eta}.',
        'Estratto conto': 'Bank statement',
        'Scarica i movimenti dall’e-banking e mettili in «{cartella}».':
            'Download the transactions from e-banking and put them in «{cartella}».',
        'fino al {data}': 'up to {data}',
        'Da lì in poi l’app non sa chi ti ha pagato: scaricane uno nuovo.':
            'From then on the app does not know who paid you: download a new one.',
        'I versamenti fino a quella data sono stati esaminati.':
            'Payments up to that date have been examined.',
        'Posta': 'Mail',
        'senza password': 'no password',
        'Le fatture non possono partire finché manca in Impostazioni.':
            'Invoices cannot go out while it is missing in Settings.',
        'configurata': 'set up',
        'Ultima mail partita {eta}. ': 'Last email went out {eta}. ',
        '{n} tentativi falliti in archivio.': '{n} failed attempts on file.',
        'Nessun invio fallito.': 'No failed sends.',
        'pochi minuti fa': 'a few minutes ago',
        'un’ora fa': 'an hour ago',
        '{n} ore fa': '{n} hours ago',
        'ieri': 'yesterday',
        '{n} giorni fa': '{n} days ago',
        'riga ricostruita dalla data segnata sulla fattura: destinatario e oggetto non erano stati registrati':
            'line rebuilt from the date written on the invoice: recipient and subject had not been recorded',

        # --- le famiglie di collaudi, sulla pagina Verifica ---
        'Lettura importi': 'Reading amounts',
        'Quantità × prezzo': 'Quantity × price',
        'Arrotondamento': 'Rounding',
        'Formato CHF': 'CHF format',
        'Formato fattura': 'Invoice format',
        'Andata e ritorno': 'Round trip',
        'Somma righe': 'Sum of the lines',
        'Coerenza interna': 'Internal consistency',
        'Batteria dei collaudi': 'Test battery',
        'Collaudi interrotti': 'Interrupted tests',
        'Registro d’avvio': 'Startup log',
        "La seduta di {giorno} di {cliente} non è più sul calendario. L'hai disdetta?":
            'The session on {giorno} with {cliente} is no longer in the calendar. Did you cancel it?',
        "La seduta di {giorno} di {cliente} sul calendario ora si chiama «{titolo}». L'hai disdetta, o era di qualcun altro?":
            'The session on {giorno} with {cliente} is now called «{titolo}» in the calendar. Did you cancel it, or was it someone else’s?',
        '{testo}: una seduta ha cambiato titolo sul calendario, da confermare in Crediti.':
            '{testo}: a session changed its title in the calendar, to be confirmed in Credits.',
        'Sono sparite {quante} sedute di {cliente}: le hai disdette tutte?':
            '{quante} sessions with {cliente} are gone from the calendar: did you cancel them all?',
        "Non l'ho fatta": 'It did not happen',
        'Tienila': 'Keep it',
        'Credito restituito: {quante} seduta/e.': 'Credit returned: {quante} session(s).',
        'Seduta confermata.': 'Session confirmed.',
        'non fatta': 'not done',
        'non fatte (credito restituito):': 'not done (credit returned):',
        'Per un abbonamento servono il cliente e un servizio «ogni mese».':
            'A subscription needs a client and an «every month» service.',
        'Un abbonamento parte da un servizio «ogni mese»: il nome e il prezzo li prende da lì.':
            'A subscription starts from an «every month» service: it takes the name and the price from there.',
        'Rinnovo il': 'Renews on day',
        'Primo mese': 'First month',
        'Periodo scritto come': 'Period written as',
        'con le date': 'with dates',
        'con il nome del mese': 'with the month name',
        'La riga è il nome del servizio seguito dal periodo, nella lingua del cliente. L’importo è quello dell’ultima fattura di quel servizio a quel cliente, o il prezzo del servizio.':
            'The line is the service name followed by the period, in the client’s language. The amount is the one on that client’s last invoice for the service, or the service price.',
        'Sedute': 'Sessions',
        'Nel calendario si chiama': 'Name in the calendar',
        'Come compare nei titoli del tuo calendario. Più nomi separati da virgola, se divide le sedute con un’altra persona.':
            'How they appear in your calendar titles. Several names separated by commas, if they share sessions with someone else.',
        'Si allena insieme a': 'Trains together with',
        '— nessuno —': '— nobody —',
        'Le sue sedute contano solo se c’è anche l’altra persona; se viene da sola, si scalano dalle sedute dell’altra.':
            'Their sessions count only when the other person is there too; when they come alone, the session comes off the other person’s sessions.',
        'Paga con ordine permanente': 'Pays by standing order',
        'ordine permanente': 'standing order',
        'Cliente aggiornato, ma la parte «Sedute» è rimasta com’era: nel calendario avrebbe lo stesso nome di {altro}. Scrivi un nome che li distingua, per esempio «{proposta}».':
            'Client updated, but the «Sessions» part stayed as it was: in the calendar they would have the same name as {altro}. Write a name that tells them apart, for example «{proposta}».',
        'Cliente aggiornato, ma la parte «Sedute» è rimasta com’era: nel calendario avrebbe lo stesso nome di {altro}. Scrivi un nome che li distingua.':
            'Client updated, but the «Sessions» part stayed as it was: in the calendar they would have the same name as {altro}. Write a name that tells them apart.',
        'I tuoi servizi': 'Your services',
        'Nome, prezzo e sedute di quello che vendi. Diventano i pulsanti della nuova fattura, e da lì l’app conta le sedute e raggruppa il fatturato.':
            'Name, price and sessions of what you sell. They become the buttons of the new invoice, and from there the app counts sessions and groups your revenue.',
        'Aggiungi un servizio': 'Add a service',
        'Nessuna seduta da contare': 'No sessions to count',
        'Le sedute arrivano quando fatturi un servizio che le comprende.':
            'Sessions arrive when you invoice a service that includes them.',
        'Vai ai servizi': 'Go to services',
        '{usate} di {disponibili} usate': '{usate} of {disponibili} used',
        '{nuove} del mese + {riportate} dal mese prima': '{nuove} this month + {riportate} from last month',
        '{n} in più': '{n} extra',
        'mese senza fattura': 'month without invoice',
        'scade il {data}': 'expires on {data}',
        'scaduto il {data}, {n} non usate': 'expired on {data}, {n} unused',
        'Mese di sedute {id}': 'Session month {id}',
        'in più': 'extra',
        'Sedute in più': 'Extra sessions',
        'seduta': 'session',
        'sedute': 'sessions',
        '{chi} — oltre quelle del mese': '{chi} — beyond the month’s sessions',
        'nel Cestino': 'in the Trash',
        'Buttata per rifarla? Rifai la fattura a questo cliente con lo stesso pacchetto: la nuova prende il suo posto e le sedute già fatte restano.':
            'Trashed to redo it? Make the invoice again for this client with the same package: the new one takes its place and the sessions already done stay.',
        'Il pacchetto {pid} di questa fattura era stato tolto e non torna da solo: le sedute già fatte sono state spostate. Controlla i crediti di {cliente} nella pagina Crediti.':
            "Package {pid} of this invoice had been removed and does not come back by itself: the sessions already done were moved. Check {cliente}'s credits on the Credits page.",
        'Togliere il pacchetto {pid}? Smette di contare crediti. Le sedute già fatte restano registrate. Se vuoi rifare la fattura, non toglierlo: rifalla e basta.':
            "Remove package {pid}? It stops counting credits. Sessions already done stay recorded. If you want to redo the invoice, don't remove it: just make it again.",
        'Non è un pacchetto':
            'Not a package',
        'Usalo se questa fattura pagava sedute già fatte e non un pacchetto nuovo.':
            'Use this if this invoice paid for sessions already done, not for a new package.',
        'La fattura #{n} non è un pacchetto nuovo (per esempio sedute in più già fatte)? Chiudendola non aprirà il prossimo pacchetto: quando finisce questo, l’app ti chiederà di fatturarlo. La fattura resta com’è.':
            'Is invoice #{n} not a new package (for example extra sessions already done)? Once closed it will not open the next package: when this one ends, the app will ask you to invoice it. The invoice stays as it is.',
        'Fattura in attesa inesistente.':
            'No such waiting invoice.',
        'Fattura #{n} chiusa: non aprirà un pacchetto. Quando finisce il pacchetto in corso, l’app ti chiederà la fattura del prossimo.':
            'Invoice #{n} closed: it will not open a package. When the current package ends, the app will ask you for the next invoice.',
        'Chiuso':
            'Closed',
        'non si rinnova (dal {data})':
            'not renewed (since {data})',
        'Non rinnovare':
            "Don't renew",
        'Riattiva avviso':
            'Turn reminder back on',
        'Per un pacchetto finito che non rifarai: smette di chiederti la fattura.':
            "For a finished package you won't sell again: stops asking you for the invoice.",
        'Il pacchetto {pid} non verrà rifatto (per esempio era una seduta unica)? L’app smette di chiederti la fattura qui e in Dashboard. Non si cancella niente, e se il cliente torna la seduta nuova ti chiederà la fattura come sempre.':
            "Package {pid} won't be sold again (for example it was a one-off session)? The app stops asking you for the invoice here and on the Dashboard. Nothing is deleted, and if the client comes back the new session will ask you for the invoice as usual.",
        'Il pacchetto {pid} ha ancora sedute: si può chiudere solo quando è finito.':
            'Package {pid} still has sessions left: it can only be closed once it is used up.',
        'Pacchetto {pid}: avviso riattivato. Se è finito, l’app ti chiederà di nuovo la fattura.':
            'Package {pid}: reminder turned back on. If it is used up, the app will ask you for the invoice again.',
        'Pacchetto {pid} chiuso: l’app non ti chiederà più di rifarlo. Se il cliente torna, la seduta nuova ti chiederà la fattura come sempre.':
            "Package {pid} closed: the app won't ask you to sell it again. If the client comes back, the new session will ask you for the invoice as usual.",
        'Togli pacchetto':
            'Remove package',
        'Pacchetto {pid} tolto: non conta più crediti. Sedute già fatte, che restano registrate: {n}.':
            'Package {pid} removed: it no longer counts credits. Sessions already done, which stay recorded: {n}.',
        'Si può togliere solo il pacchetto di una fattura nel Cestino.':
            'You can only remove the package of an invoice in the Trash.',
        'Sedute di {nome} dal {dal} al {al}: {sedute}.': 'Sessions for {nome} from {dal} to {al}: {sedute}.',
        'Sedute dai servizi': 'Sessions from services',
        'Sedute non fatte': 'Sessions not done',
        'Aperto il pacchetto {pid} per {nome}: {crediti} sedute disponibili.':
            'Opened pack {pid} for {nome}: {crediti} sessions available.',
        'Collegata al pacchetto {pid} di {nome}, che ha ancora {rimasti} sedute.':
            'Linked to pack {pid} of {nome}, which still has {rimasti} sessions.',
        '{nome} ha ancora sedute sul pacchetto {pid}: questa fattura resta in attesa e aprirà il pacchetto successivo alla prima seduta utile.':
            '{nome} still has sessions on pack {pid}: this invoice waits and will open the next pack at the first session that comes.',
        '{nome} ha altre fatture più vecchie in attesa: questa aprirà il pacchetto successivo al suo turno.':
            '{nome} has older invoices still waiting: this one will open the next pack once it is their turn.',
        'Nel calendario «{nome}» è anche il nome di un altro cliente: scrivi nella scheda del cliente come compare nel calendario, per esempio «{nome} R.».':
            'In the calendar «{nome}» is also the name of another client: write in the client card how they appear in the calendar, for example «{nome} R.».',
        'Non sono riuscito ad aggiornare le sedute per questa fattura: controlla la pagina Crediti.':
            'I could not update the sessions for this invoice: have a look at the Credits page.',
        'Collegata al pacchetto {pid} di {nome}: paga {sedute} sedute, e quelle già fatte in più ({extra}) passano al pacchetto {nuovo}.':
            'Linked to pack {pid} of {nome}: it pays {sedute} sessions, and the extra sessions already done ({extra}) move to pack {nuovo}.',
        'Migrazione dei servizi': 'Services migration',
        'da riprovare': 'to retry',
        'Aggiornamento dei servizi non riuscito': 'Services update failed',
        'L’app riprova da sola al prossimo avvio. Il dettaglio è in data/error.log.':
            'The app tries again by itself at the next start. The details are in data/error.log.',
        'Righe senza servizio': 'Lines without a service',
        'Righe di fatture vecchie che l’app non ha saputo collegare a un servizio. Scegli una volta: poi Performance le conta al posto giusto. Quelle che lasci su «Scegli…» restano qui per la prossima volta.':
            'Lines from old invoices that the app could not link to a service. Choose once: then Performance counts them in the right place. Those you leave on «Choose…» stay here for next time.',
        'Testo della riga': 'Line text',
        'Righe': 'Lines',
        'Servizio di «{testo}»': 'Service of «{testo}»',
        'Scegli…': 'Choose…',
        'non lo vendi più': 'no longer sold',
        'Nessun servizio': 'No service',
        'Nuovo servizio con questo nome…': 'New service with this name…',
        'Tutte le righe hanno il loro servizio. Qui non resta niente da fare.':
            'All lines have their service. Nothing left to do here.',
        'Fatto': 'Done',
        'Un testo di righe vecchie non ha ancora un servizio.': 'One text of old lines has no service yet.',
        '{n} testi di righe vecchie non hanno ancora un servizio.': '{n} texts of old lines have no service yet.',
        'Sistemali': 'Sort them out',
        'Righe sistemate: {n}.': 'Lines sorted: {n}.',
        '«{nome}» salvato e collegato alle sue righe.': '«{nome}» saved and linked to its lines.',
        'Aggiungi i tuoi servizi': 'Add your services',
        'Quello che vendi. Il nome di un servizio è anche il testo della sua riga in fattura.':
            'What you sell. A service’s name is also the text of its invoice line.',
        'Ancora nessun servizio. Scrivi il primo qui sotto: diventa un pulsante della nuova fattura.':
            'No services yet. Write the first one below: it becomes a button on the new invoice.',
        '+ Nuovo servizio': '+ New service',
        'Non lo vendo più': 'I no longer sell it',
        'Non li vendi più': 'No longer sold',
        'Lo vendo di nuovo': 'I sell it again',
        'Come si chiama?': 'What is it called?',
        'Quanto costa?': 'How much does it cost?',
        'Il prezzo scritto sopra è': 'The price above is',
        'di tutte le sedute insieme': 'for all the sessions together',
        'di ogni seduta': 'for each session',
        'Si paga': 'Paid',
        'Una volta': 'Once',
        'Ogni mese': 'Every month',
        'Comprende sedute?': 'Includes sessions?',
        'No': 'No',
        'Sì': 'Yes',
        'Quante sedute': 'How many sessions',
        'al mese': 'a month',
        'Le sedute scadono?': 'Do the sessions expire?',
        'Mai': 'Never',
        'Dopo': 'After',
        'Quanti mesi': 'How many months',
        'mesi': 'months',
        'Le sedute non usate': 'Unused sessions',
        'Si perdono': 'Are lost',
        'Passano al mese dopo': 'Carry over to the next month',
        'Al massimo': 'At most',
        'Quante al massimo in un mese': 'How many at most in a month',
        'in un mese': 'in a month',
        'Questo servizio è già in qualche fattura: cambiare prezzo o sedute vale per le fatture nuove, non per quelle già fatte.':
            'This service is already on some invoices: changing price or sessions applies to new invoices, not to those already made.',
        '«{nome}» salvato.': '«{nome}» saved.',
        'Non posso rimetterlo in vendita: un altro servizio in vendita ha già lo stesso nome.':
            'I can’t put it back on sale: another service on sale already has the same name.',
        'Di nuovo in vendita: il pulsante torna nella nuova fattura.':
            'On sale again: the button is back on the new invoice.',
        'Tolto dai pulsanti della fattura. Le fatture già fatte non cambiano.':
            'Removed from the invoice buttons. Invoices already made do not change.',
        'Scrivi come si chiama il servizio.': 'Write what the service is called.',
        'C’è già un servizio che si chiama «{nome}».': 'There is already a service called «{nome}».',
        'Scrivi quanto costa il servizio.': 'Write how much the service costs.',
        'Il prezzo «{prezzo}» non si capisce: scrivilo per esempio 110.-':
            'The price «{prezzo}» is not clear: write it like 110.-',
        'Le sedute vanno da 1 a 99.': 'Sessions go from 1 to 99.',
        'I mesi di scadenza vanno da 1 a 60.': 'Expiry months go from 1 to 60.',
        'Il massimo non può essere minore delle sedute del mese ({sedute}).':
            'The maximum cannot be lower than the monthly sessions ({sedute}).',
        '1 seduta': '1 session',
        '{n} sedute': '{n} sessions',
        '1 mese': '1 month',
        '{n} mesi': '{n} months',
        'manca il prezzo': 'price missing',
        'Manca il prezzo.': 'Price missing.',
        '{prezzo} al mese': '{prezzo} a month',
        '{prezzo} al mese.': '{prezzo} a month.',
        '{prezzo}, una volta.': '{prezzo}, one-off.',
        '{prezzo} a seduta.': '{prezzo} per session.',
        '{sedute} al mese': '{sedute} a month',
        '{sedute}, da usare entro {mesi}.': '{sedute}, to be used within {mesi}.',
        '{sedute}, senza scadenza.': '{sedute}, no expiry.',
        'Ogni mese {sedute}; quelle non usate passano al mese dopo, ma in un mese non se ne possono avere più di {massimo}.':
            'Every month {sedute}; unused ones carry over to the next month, but no more than {massimo} can be held in a month.',
        'Ogni mese {sedute}; quelle non usate si perdono.': 'Every month {sedute}; unused ones are lost.',
        'Oggetto email': 'Email subject',
        'Email formattata': 'Formatted email',
        'Intestazione fattura': 'Invoice heading',
        'Marchio': 'Logo',
        'Servizi': 'Services',
        'Icone': 'Icons',
        'Menu': 'Menu',
        'Finestra stretta': 'Narrow window',
        'Cruscotto': 'Dashboard panels',
        'Incassi': 'Money in',
        'Intestatario': 'Invoice recipient',

        # --- il perche' di una copia di sicurezza ---
        'all’avvio dell’app': 'when the app starts',
        'chiesta a mano': 'asked for by hand',
        'prima di reimportare lo storico': 'before re-importing the history',
        'prima di ripristinare una fattura': 'before restoring an invoice',
        'prima di eliminare la #{n}': 'before deleting #{n}',

        # --- la Dashboard rifatta: saluto, mese su mese, attività ---
        'Ciao {nome}': 'Hi {nome}',
        'Ciao': 'Hi',
        'Ecco come vanno le cose oggi, {giorno} {n} {mese}.':
            'Here is how things stand today, {giorno} {n} {mese}.',
        'Questo mese': 'This month',
        'su {mese}': 'on {mese}',
        'a {mese} non c’era niente con cui confrontarlo':
            'there was nothing in {mese} to compare it with',
        'Attività recenti': 'Recent activity',
        'Il tuo nome': 'Your first name',
        'Il tuo cognome': 'Your surname',
        'Servono solo perché l’app sappia come chiamarti. Sulle fatture va il nome dell’attività, qui sotto.':
            'They are only so the app knows what to call you. On invoices goes the business name, below.',
        'La frase sull’ordine permanente la scrive l’app da sé, già tradotta, ai clienti con la spunta «Abbonamento mensile» nella loro scheda: se la riscrivi anche qui, la mail la dirà due volte.':
            'The app writes the standing-order sentence by itself, already translated, for clients ticked «Monthly subscription» on their card: write it here too and the email will say it twice.',

        # --- il pacchetto per la commercialista ---
        'Registro fatture':
            'Invoice register',
        'Registro fatture {anno}':
            'Invoice register {anno}',
        'Generato il {data} — importi in CHF':
            'Generated on {data} — amounts in CHF',
        'Importo CHF':
            'Amount CHF',
        'importo da verificare':
            'amount to be checked',
        'Controllo (calcolo interno esatto):':
            'Check (exact internal calculation):',
        'Riepilogo mensile':
            'Monthly summary',
        'Riepilogo mensile {anno}':
            'Monthly summary {anno}',
        'Mese':
            'Month',
        'Fatturato CHF':
            'Revenue CHF',
        'N. fatture':
            'No. of invoices',
        'Trimestre':
            'Quarter',
        'Per cliente':
            'By client',
        'Fatturato per cliente {anno}':
            'Revenue by client {anno}',
        'Riepilogo fatture {anno} — per {nome} ({citta})':
            'Invoice summary {anno} — for {nome} ({citta})',
        'Generato il {data} — UID {uid} — IBAN {iban}':
            'Generated on {data} — UID {uid} — IBAN {iban}',

        # --- i modelli della mail, uno per lingua ---
        'I modelli della mail':
            'The email templates',
        'Per tutti':
            'For everyone',
        'Come ti firmi':
            'Your sign-off',
        'Il testo delle mail lo scrivi tu, quindi l’app non può tradurlo: sono parole tue. Puoi però scriverne una versione per lingua, e l’app userà quella della lingua del cliente — è lui che la legge. Dove non scrivi niente vale quella «per tutti».':
            'You write the email text yourself, so the app cannot translate it: those are your words. You can however write one version per language, and the app will use the one matching the client’s language — they are the one reading it. Where you write nothing, the «for everyone» one is used.',
        'Come è fatta la mail. {firma} è il posto della tua firma, che si scrive una volta sola qui sotto e non cambia mai lingua.':
            'How the email is built. {firma} is where your sign-off goes: you write it once below and it never changes language.',
        'Le due righe si alternano da sole: a chi paga con ordine permanente va {riga_abbonamento}, a tutti gli altri la richiesta di pagare col codice QR — ma solo sulle fatture che il codice ce l’hanno davvero.':
            'The two lines take turns on their own: whoever pays by standing order gets '
            '{riga_abbonamento}, everyone else gets the request to pay by QR code — but '
            'only on invoices that really carry one.',
        'Nome, titolo, recapiti: va in fondo a ogni mail, al posto di {firma}. Sta fuori dai modelli e non si traduce, così un numero di telefono resta uno solo anche se un giorno scrivi i modelli in tre lingue.':
            'Name, title, contacts: it goes at the end of every email, in place of {firma}. It sits outside the templates and is never translated, so a phone number stays a single one even if one day you write the templates in three languages.',

        'Lingua del pacchetto':
            'Package language',
        'come l’app':
            'same as the app',
        'Il registro e il riepilogo li legge chi tiene la tua contabilità, non tu: se usi l’app in una lingua e lei ne legge un’altra, scegli la sua. Gli importi non cambiano mai.':
            'The register and the summary are read by whoever keeps your books, not by you: if you use the app in one language and they read another, pick theirs. The amounts never change.',

        'Altro': 'Other',
        'Non dettagliato': 'Not itemised',

        'prima di aggiornare il programma': 'before updating the program',


        # report del mese
        'Il primo di ogni mese preparami il report del mese scorso':
            "On the first of every month, prepare last month's report for me",
        'Arriva a {indirizzo}.':
            'It goes to {indirizzo}.',
        'In una cartella':
            'In a folder',
        'Una nota Markdown al mese, per esempio nel tuo vault di Obsidian. Lascia vuoto per non salvarla.':
            'One Markdown note a month, for example in your Obsidian vault. Leave empty not to save it.',
        'Cartella':
            'Folder',
        'Salvalo adesso nella cartella':
            'Save it to the folder now',
        'Questa cartella non esiste: {cartella}':
            'This folder does not exist: {cartella}',
        'Ogni mese salvo il report anche in {cartella}.':
            'Every month I will also save the report in {cartella}.',
        'Il report non si salva più in una cartella.':
            'The report is no longer saved in a folder.',
        'Report salvato in {percorso}.':
            'Report saved in {percorso}.',
        'Report non salvato: {motivo}':
            'Report not saved: {motivo}',
        'la cartella {cartella} non esiste più.':
            'the folder {cartella} no longer exists.',
        'Ti preparo il report dei crediti il primo di ogni mese.':
            "I'll prepare the credits report for you on the first of every month.",
        'Report mensile spento.':
            'Monthly report turned off.',
        'Report del mese':
            'Monthly report',
        'Sedute fatte nel mese e crediti che restano oggi. Il report guarda soltanto: non cambia né il calendario né i crediti.':
            'Sessions done in the month and credits left today. The report only looks: it changes neither the calendar nor the credits.',
        '← Mese prima':
            '← Previous month',
        'Mese dopo →':
            'Next month →',
        'Torna ai Crediti':
            'Back to Credits',
        'Da fatturare presto':
            'To invoice soon',
        '{rimasti} crediti rimasti':
            '{rimasti} credits left',
        '{cliente}: {rimasti} crediti rimasti':
            '{cliente}: {rimasti} credits left',
        'Nessuno: tutti hanno ancora più di 2 crediti.':
            'Nobody: everyone still has more than 2 credits.',
        'Anomalie':
            'Anomalies',
        'Nessuna: tutto torna.':
            'None: everything adds up.',
        'Tutti i clienti':
            'All clients',
        'Sedute nel mese':
            'Sessions in the month',
        'Crediti rimasti':
            'Credits left',
        'Ultima seduta':
            'Last session',
        'Nessun cliente con un pacchetto.':
            'No client with a package.',
        'Per email':
            'By email',
        "Parte la prima volta che apri l'app nel mese nuovo: se il primo è spenta, arriva il giorno in cui la riapri.":
            'It goes out the first time you open the app in the new month: if the app is closed on the first, it arrives the day you open it again.',
        'Mandamelo adesso':
            'Send it to me now',
        'Per ricevere il report per email serve la posta: si configura in Impostazioni.':
            'To receive the report by email, set up email in Settings.',
        'Vai alle Impostazioni':
            'Go to Settings',
        'Report mandato a {indirizzo}.':
            'Report sent to {indirizzo}.',
        'Report non mandato: {motivo}':
            'Report not sent: {motivo}',
        'la posta non è ancora configurata in Impostazioni.':
            'email is not set up yet in Settings.',
        'Report crediti: {mese}':
            'Credits report: {mese}',
        '{cliente}: {sedute} sedute nel mese, {rimasti} crediti rimasti, ultima seduta {ultima}':
            '{cliente}: {sedute} sessions in the month, {rimasti} credits left, last session {ultima}',
        "Report fatto dall'app: non ha cambiato niente, né nel calendario né nei crediti.":
            'Report made by the app: it changed nothing, neither in the calendar nor in the credits.',
        '{testo}: crediti sotto zero ({quanti}). Controlla le sedute del pacchetto.':
            '{testo}: credits below zero ({quanti}). Check the sessions in the package.',
        '{testo}: {quanti} seduta/e sparite dal calendario, da confermare in Crediti.':
            '{testo}: {quanti} session(s) gone from the calendar, to confirm in Credits.',
        '«{testo}»: seduta senza pacchetto né abbonamento, non è stata scalata.':
            '«{testo}»: session with no package or subscription, it was not deducted.',
        '«{testo}»: nessun cliente riconosciuto nel titolo. Correggi il nome nel calendario o nella scheda del cliente.':
            "«{testo}»: no client recognised in the title. Fix the name in the calendar or on the client's card.",
    },
    'de': {
        'Guarda cosa cambia e installala':
            'Schau, was sich ändert, und installiere sie',
        'È uscita una versione nuova dell’app.':
            'Eine neue Version der App ist da.',
        'Aggiornamenti':
            'Updates',
        'cerca e installa la versione nuova dell’app, con un click':
            'die neue Version der App suchen und installieren, mit einem Klick',
        'Attenzione: in questa copia qualcuno ha modificato dei file del programma. Aggiornando, quelle modifiche si perdono. I dati non c’entrano.':
            'Achtung: In dieser Kopie wurden Programmdateien verändert. Beim Aktualisieren gehen diese Änderungen verloren. Deine Daten sind nicht betroffen.',
        'Cerca adesso':
            'Jetzt suchen',
        'Cosa cambia':
            'Was sich ändert',
        'C’è una versione nuova dell’app.':
            'Es gibt eine neue Version der App.',
        'Da dove gira questa app':
            'Von wo diese App läuft',
        'Hai già la versione più recente.':
            'Du hast bereits die neueste Version.',
        'Installa adesso':
            'Jetzt installieren',
        'La storia del programma su GitHub è stata riscritta, quindi la tua copia non riconosce più le versioni nuove da sola. Rimetterla in pari sostituisce solo i file del programma.':
            'Die Geschichte des Programms auf GitHub wurde neu geschrieben, deshalb erkennt deine Kopie neue Versionen nicht mehr von selbst. Beim Angleichen werden nur die Programmdateien ersetzt.',
        'La tua copia va rimessa in pari con quella pubblicata.':
            'Deine Kopie muss an die veröffentlichte angeglichen werden.',
        'Non ho ancora controllato. Premi «Cerca adesso»: ci vogliono pochi secondi.':
            'Ich habe noch nicht nachgesehen. Drück «Jetzt suchen»: Es dauert nur ein paar Sekunden.',
        'Non riesco a raggiungere GitHub. Controlla di essere collegato a internet e riprova.':
            'Ich erreiche GitHub nicht. Prüf, ob du mit dem Internet verbunden bist, und versuch es noch einmal.',
        'Prima fa una copia dei dati, poi aggiorna e si riavvia da sola. Ci vuole meno di un minuto.':
            'Zuerst wird eine Kopie deiner Daten gemacht, dann aktualisiert sich die App und startet von selbst neu. Das dauert weniger als eine Minute.',
        'Questa copia contiene modifiche che su GitHub non ci sono: per non perderle non la aggiorno da sola.':
            'Diese Kopie enthält Änderungen, die es auf GitHub nicht gibt: Damit sie nicht verloren gehen, aktualisiere ich sie nicht von selbst.',
        'Questa copia dell’app non può aggiornarsi da sola: è stata copiata senza il collegamento a GitHub (manca la cartella nascosta .git). Per riceverne gli aggiornamenti va installata di nuovo da GitHub; i dati si possono poi riportare dentro.':
            'Diese Kopie der App kann sich nicht selbst aktualisieren: Sie wurde ohne die Verbindung zu GitHub kopiert (der versteckte Ordner .git fehlt). Um Updates zu bekommen, muss sie neu von GitHub installiert werden; die Daten lassen sich danach wieder hineinlegen.',
        'Qui vedi se è uscita una versione nuova dell’app e la installi con un click. I tuoi dati non vengono toccati: prima di aggiornare l’app ne fa comunque una copia.':
            'Hier siehst du, ob eine neue Version der App da ist, und installierst sie mit einem Klick. Deine Daten werden nicht angefasst: Vor dem Aktualisieren macht die App trotzdem eine Kopie davon.',
        'Su questo computer manca git, il programma che scarica gli aggiornamenti: installalo e poi riapri l’app.':
            'Auf diesem Computer fehlt git, das Programm, das die Updates herunterlädt: Installiere es und öffne die App danach wieder.',
        'È la cartella che contiene il programma e i dati che stai vedendo. Se sullo stesso computer ci sono due cartelle dell’app, ognuna ha i suoi dati: usane sempre una sola.':
            'Das ist der Ordner mit dem Programm und den Daten, die du gerade siehst. Wenn auf demselben Computer zwei Ordner der App liegen, hat jeder seine eigenen Daten: Verwende immer nur einen.',
        'Aggiornamento':
            'Update',
        'Aggiornamento installato.':
            'Update installiert.',
        'Ci sta mettendo più del solito. Chiudi l’app e riaprila dall’icona.':
            'Es dauert länger als sonst. Schliess die App und öffne sie wieder über das Symbol.',
        'L’app si sta riavviando con la versione nuova: questa pagina si ricarica da sola fra pochi secondi.':
            'Die App startet mit der neuen Version neu: Diese Seite lädt sich in ein paar Sekunden von selbst neu.',
        'Questa versione ha bisogno di librerie nuove: chiudi l’app con il pulsante di spegnimento in fondo al menu e riaprila dall’icona. Le installa da sola, ci vogliono un paio di minuti.':
            'Diese Version braucht neue Bibliotheken: Schliess die App mit dem Ausschaltknopf unten im Menü und öffne sie wieder über das Symbol. Sie installiert sie von selbst, das dauert ein paar Minuten.',
        'Nel frattempo è cambiato qualcosa: ho ricontrollato, guarda di nuovo cosa c’è da installare.':
            'In der Zwischenzeit hat sich etwas geändert: Ich habe nochmals nachgesehen, schau dir noch einmal an, was es zu installieren gibt.',
        'Non sono riuscito a fare la copia dei dati, quindi non ho toccato niente.':
            'Ich konnte keine Kopie der Daten machen, deshalb habe ich nichts angefasst.',
        'Non riesco a scrivere nella cartella dell’app, quindi non ho toccato niente.':
            'Ich kann nicht in den Ordner der App schreiben, deshalb habe ich nichts angefasst.',
        'L’aggiornamento non è andato a buon fine: l’app è rimasta com’era.':
            'Das Update hat nicht geklappt: Die App ist geblieben, wie sie war.',
        '1. L’oggetto':
            '1. Der Betreff',
        '2. La tua frase':
            '2. Dein Satz',
        '3. Il saluto':
            '3. Die Grussformel',
        '4. La firma':
            '4. Die Signatur',
        'Avanzate: come sono messi in fila i pezzi della mail':
            'Erweitert: die Reihenfolge der Teile der E-Mail',
        'Così la riceve il cliente':
            'So erhält sie der Kunde',
        'Del Lei':
            'Siezen',
        'Del tu':
            'Duzen',
        'Di solito non serve toccarlo. Le parole tra graffe sono i posti dove l’app mette i pezzi qui sopra: per aggiungerne uno, metti il cursore nel testo e premi un pulsante.':
            'Normalerweise musst du das nicht anfassen. Die Wörter in geschweiften Klammern sind die Stellen, an denen die App die Teile oben einsetzt: Um eines hinzuzufügen, setz den Cursor in den Text und drück eine Schaltfläche.',
        'Evidenziate':
            'Hervorgehoben:',
        'La riga che il cliente vede nella sua casella di posta. Nell’abbonamento {mese} diventa il mese della fattura (per esempio {a}, oppure {b} se il periodo sta a cavallo di due mesi).':
            'Die Zeile, die der Kunde in seinem Posteingang sieht. Beim Abo wird {mese} zum Monat der Rechnung (zum Beispiel {a}, oder {b}, wenn der Zeitraum zwei Monate umfasst).',
        'Lingua del cliente':
            'Sprache des Kunden',
        'Nella scheda di ogni cliente scegli se gli dai del tu o del Lei. Gli a capo contano: una riga vuota in fondo lascia spazio prima della firma.':
            'In der Karte jedes Kunden wählst du, ob du ihn duzt oder siezt. Zeilenumbrüche zählen: Eine leere Zeile am Ende lässt Platz vor der Signatur.',
        'Nome, titolo, recapiti: va in fondo a ogni mail. È una sola per tutte le lingue, così se cambi numero di telefono lo cambi una volta.':
            'Name, Titel, Kontaktdaten: Die Signatur steht am Ende jeder E-Mail. Es gibt nur eine für alle Sprachen, so änderst du eine neue Telefonnummer nur einmal.',
        'Oggetto:':
            'Betreff:',
        'Puoi scrivere una versione per lingua: l’app usa quella della lingua del cliente. Dove non scrivi niente vale quella «Per tutti».':
            'Du kannst eine Version pro Sprache schreiben: Die App verwendet die in der Sprache des Kunden. Wo du nichts schreibst, gilt «Für alle».',
        'Quello che vuoi dire al cliente, dopo le frasi che scrive l’app. L’app sceglie da sola quale delle due usare guardando la fattura; prima di mandare la mail puoi comunque cambiarla.':
            'Was du dem Kunden sagen möchtest, nach den Sätzen, die die App schreibt. Die App wählt anhand der Rechnung selbst, welchen der beiden sie verwendet; vor dem Versand kannst du ihn trotzdem ändern.',
        'Qui scrivi le parti della mail che sono tue. Il riquadro qui sotto ti mostra subito la mail intera, con un cliente inventato, mentre scrivi.':
            'Hier schreibst du die Teile der E-Mail, die von dir stammen. Das Feld unten zeigt dir die ganze E-Mail mit einem erfundenen Kunden, während du schreibst.',
        'Tipo di fattura':
            'Art der Rechnung',
        'firma':
            'Signatur',
        'frase d’apertura':
            'Einleitungssatz',
        'frase sul codice QR':
            'Satz zum QR-Code',
        'frase sull’ordine permanente':
            'Satz zum Dauerauftrag',
        'la tua frase':
            'dein Satz',
        'le frasi che scrive l’app da sola, già tradotte nella lingua del cliente: l’apertura e quella sul pagamento (codice QR, oppure ordine permanente per chi ha la spunta «Abbonamento mensile» nella sua scheda).':
            'die Sätze, die die App selbst schreibt, bereits in die Sprache des Kunden übersetzt: die Einleitung und der Satz zur Zahlung (QR-Code, oder Dauerauftrag für Kunden mit dem Häkchen «Monatsabo» in ihrer Karte).',
        'mese':
            'Monat',
        'nome del cliente':
            'Name des Kunden',
        'nome del servizio':
            'Name der Leistung',
        'numero della fattura':
            'Rechnungsnummer',
        'paga con ordine permanente':
            'zahlt per Dauerauftrag',
        'saluto':
            'Grussformel',
        'L’app non conosce questi segnaposti: {elenco}. Usa i pulsanti qui sotto per inserirne uno giusto.':
            'Die App kennt diese Platzhalter nicht: {elenco}. Nimm die Schaltflächen unten, um einen richtigen einzufügen.',
        'Nel modello c’è una graffa { o } senza la sua compagna: così la mail non si può montare.':
            'In der Vorlage steht eine Klammer { oder } ohne ihr Gegenstück: So lässt sich die E-Mail nicht zusammensetzen.',
        'Il bollettino QR':
            'Der QR-Einzahlungsschein',
        'Accendi il bollettino QR':
            'QR-Einzahlungsschein einschalten',
        "Il foglio svizzero col codice QR, in coda alla fattura: chi paga lo inquadra e non digita più niente. È anche quello che fa riconoscere da soli i versamenti nella pagina Banca. La prima fattura che esce, inquadrala con l'app della tua banca prima di mandarla.":
            'Der Schweizer Einzahlungsschein mit dem QR-Code, auf einem Blatt am Ende der Rechnung: wer zahlt, scannt ihn und tippt gar nichts mehr. Er ist auch das, was die Zahlungen auf der Seite Bank von selbst erkennen lässt. Scanne die erste Rechnung mit der App deiner Bank, bevor du sie verschickst.',
        'Nessuna sessione con questi filtri. Prova a togliere il cliente o l’anno.':
            'Keine Sitzung mit diesen Filtern. Nimm den Kunden oder das Jahr weg.',
        'Ancora nessuna seduta. L’agenda si riempie da sola leggendo il tuo calendario: l’indirizzo iCal si mette in Impostazioni.':
            'Noch keine Sitzungen. Die Agenda füllt sich von selbst aus deinem Kalender: die iCal-Adresse kommt in die Einstellungen.',
        'Ancora nessun anno da consegnare. Appena emetti la prima fattura, l’anno compare qui col suo pacchetto pronto da generare.':
            'Noch kein Jahr zum Abgeben. Sobald du die erste Rechnung stellst, erscheint das Jahr hier mit seinem fertigen Paket.',
        'Nota: per {anni} il pacchetto contiene i dati disponibili nelle fatture; i totali ufficiali di quegli anni vengono dai riepiloghi Excel dello storico.':
            'Hinweis: für {anni} enthält das Paket die in den Rechnungen verfügbaren Daten; die offiziellen Jahrestotale stammen aus den Excel-Zusammenfassungen des Archivs.',
        "Tutto quello che serve a {chi}, pronto in un click: Excel col registro fatture, riepilogo PDF e copia di tutte le fatture dell'anno, in un unico zip.":
            'Alles, was {chi} braucht, in einem Klick bereit: Excel mit dem Rechnungsregister, PDF-Zusammenfassung und eine Kopie aller Rechnungen des Jahres, in einem einzigen Zip.',
        "Tutto quello che serve alla tua commercialista, pronto in un click: Excel col registro fatture, riepilogo PDF e copia di tutte le fatture dell'anno, in un unico zip.":
            'Alles, was dein Treuhänder braucht, in einem Klick bereit: Excel mit dem Rechnungsregister, PDF-Zusammenfassung und eine Kopie aller Rechnungen des Jahres, in einem einzigen Zip.',
        'Ancora nessun cliente. Aggiungilo qui sotto — oppure non fare niente: il cliente nuovo si può scrivere anche mentre fai la fattura, e finisce qui da solo.':
            'Noch keine Kunden. Füge unten einen hinzu — oder lass es: einen neuen Kunden kannst du auch beim Erstellen der Rechnung erfassen, und er landet von selbst hier.',
        'Ancora nessuna fattura. Falla con «+ Nuova» qui sopra: appena c’è, compare in questo elenco con il suo stato — da incassare, pagata, in ritardo.':
            'Noch keine Rechnungen. Erstelle eine mit «+ Neu» oben: sobald sie da ist, erscheint sie in dieser Liste mit ihrem Status — offene Zahlungen, bezahlt, überfällig.',
        'Nessuna fattura con questi filtri. Prova a togliere l’anno o lo stato.':
            'Keine Rechnung mit diesen Filtern. Nimm das Jahr oder den Status weg.',
        # --- Menü ---
        'Dashboard': 'Übersicht',
        'Performance': 'Auswertung',
        'Nuova fattura': 'Neue Rechnung',
        'Fatture': 'Rechnungen',
        'Email inviate': 'Gesendete E-Mails',
        'Clienti': 'Kunden',
        'Crediti': 'Guthaben',
        'Agenda': 'Sitzungen',
        'Banca': 'Bank',
        'Commercialista': 'Treuhänder',
        'Controlli': 'Prüfungen',
        'Cestino': 'Papierkorb',
        'Impostazioni': 'Einstellungen',
        'Il file del logo da caricare': 'Die hochzuladende Logo-Datei',
        'I tuoi dati': 'Deine Angaben',
        'Sono le righe stampate in cima a ogni fattura. Si scrivono una volta sola: da qui in avanti l’app le mette da sé. Il resto — posta, banca, calendario — si aggiunge quando serve, in Impostazioni.': 'Das sind die Zeilen, die oben auf jeder Rechnung stehen. Du schreibst sie einmal: ab dann setzt die App sie selbst ein. Den Rest — Post, Bank, Kalender — fügst du hinzu, wenn du ihn brauchst, in den Einstellungen.',
        'Il nome con cui fatturi. Va sulla prima riga e sul bollettino QR.': 'Der Name, unter dem du Rechnungen stellst. Er steht auf der ersten Zeile und auf dem QR-Beleg.',
        'Il numero d’impresa svizzero, se ce l’hai. Se non ce l’hai, lascia vuoto: la riga sparisce.': 'Die Schweizer Unternehmens-Identifikationsnummer, falls du eine hast. Wenn nicht, lass das Feld leer: die Zeile fällt weg.',
        'Via e numero da una parte, CAP e città dall’altra: il bollettino QR li vuole separati e non li sa indovinare.': 'Strasse und Nummer auf die eine Zeile, PLZ und Ort auf die andere: der QR-Beleg will sie getrennt und kann sie nicht erraten.',
        'Il conto su cui vuoi essere pagato. È la cosa che si dimentica più facilmente e che costa di più.': 'Das Konto, auf das du bezahlt werden willst. Es wird am leichtesten vergessen und kostet am meisten.',
        'Non vanno sulla fattura: servono solo perché l’app sappia come chiamarti.': 'Sie stehen nicht auf der Rechnung: sie sind nur da, damit die App weiss, wie sie dich nennen soll.',
        'Salva e vai avanti': 'Speichern und weiter',
        'In cima alla fattura': 'Oben auf der Rechnung',
        'logo': 'Logo',
        'Mario Rossi Personal Training': 'Hans Muster Personal Training',
        'Salvato.': 'Gespeichert.',
        'Salvato: adesso l’app ha tutto quello che le serve per fare una fattura.': 'Gespeichert: Die App hat jetzt alles, was sie für eine Rechnung braucht.',
        'Stato dell’app': 'Zustand der App',
        'Da guardare quando ti va, non ogni giorno: se qualcosa non torna te lo dice la barra da sola.': 'Schau hin, wenn du magst, nicht jeden Tag: Wenn etwas nicht stimmt, sagt es dir die Leiste von selbst.',
        'numerazione e dati delle fatture, reti di sicurezza, backup': 'Rechnungsnummern und -daten, Sicherheitsnetze, Backups',
        'l’app rifà i suoi conti da zero e ti mostra il risultato': 'die App rechnet alles von Grund auf neu und zeigt dir das Ergebnis',
        'le fatture buttate, che si possono ancora recuperare': 'die weggeworfenen Rechnungen, die sich noch zurückholen lassen',
        'Primi passi': 'Erste Schritte',
        'Fatturare': 'Rechnungen stellen',
        'Chi segui': 'Deine Kunden',
        'Incassi e fisco': 'Zahlungen und Steuern',
        "L'app": 'Die App',
        # --- Rahmen, auf jeder Seite ---
        'Indietro': 'Zurück',
        'Torna alla schermata precedente': 'Zurück zum vorherigen Bildschirm',
        'App locale · dati sul tuo computer':
            'Lokale App · deine Daten bleiben auf deinem Computer',
        'Chiudi l’app':
            'App schliessen',
        'Chiudo l’app? Il lavoro fatto è già salvato.':
            'App schliessen? Alles Erledigte ist bereits gespeichert.',
        'App chiusa':
            'App geschlossen',
        'L’app è chiusa.':
            'Die App ist geschlossen.',
        'Puoi chiudere questa scheda del browser.':
            'Du kannst diesen Browser-Tab schliessen.',
        'Per riaprirla, fai doppio clic su Invoice come al solito.':
            'Zum erneuten Öffnen doppelklicke wie gewohnt auf Invoice.',
        'Da qui non riesco a chiuderla.':
            'Von hier aus kann ich sie nicht schliessen.',
        'Questa copia dell’app è stata accesa in un altro modo. Chiudila dalla finestra da cui è partita.':
            'Diese Kopie der App wurde anders gestartet. Schliesse sie über das Fenster, aus dem sie gestartet wurde.',
        'Il lavoro fatto è già salvato: non c’è niente da confermare.':
            'Alles Erledigte ist bereits gespeichert: es gibt nichts zu bestätigen.',
        'Se ricapita spesso, chiudi l’app e riaprila.':
            'Wenn das öfter passiert, schliess die App und öffne sie erneut.',
        'Nascondi gli importi (screenshot, luogo pubblico)':
            'Beträge ausblenden (Screenshots, öffentliche Orte)',
        'Importi nascosti — clicca per mostrarli':
            'Beträge ausgeblendet — zum Anzeigen klicken',
        'Lingua': 'Sprache',
        # --- Übersicht ---
        'Fatturato {anno} ad oggi': 'Umsatz {anno} bis heute',
        'rispetto allo stesso periodo del {anno}':
            'gegenüber dem gleichen Zeitraum {anno}',
        'Vedi le performance': 'Auswertung ansehen',
        'Da fare': 'Zu erledigen',
        'Ultime cose': 'Letzte Aktivitäten',
        'Da incassare': 'Offene Zahlungen',
        'Fatte e non ancora spedite': 'Erstellt, noch nicht versendet',
        'Pacchetti finiti': 'Aufgebrauchte Pakete',
        'Estratto conto da aggiornare': 'Kontoauszug veraltet',
        'Niente in sospeso. Tutte le fatture sono partite e non aspetti soldi da nessuno.':
            'Nichts offen. Alle Rechnungen sind versendet und niemand schuldet dir Geld.',
        'Ancora niente da raccontare.': 'Noch nichts zu berichten.',
        'fatture': 'Rechnungen',
        'clienti': 'Kunden',
        'fattura': 'Rechnung',
        'cliente': 'Kunde',
        # --- die Einträge unter «Zu erledigen», vom Code zusammengesetzt ---
        '{tardi} ferme da oltre {giorni} giorni': '{tardi} seit über {giorni} Tagen offen',
        'nessuna in ritardo, sono tutte recenti': 'keine überfällig, alle sind neu',
        "sono nell'app ma non sono partite per email":
            'in der App vorhanden, aber noch nicht per E-Mail versendet',
        '{chi} — va emessa la prossima fattura': '{chi} — die nächste Rechnung ist fällig',
        ' e altri': ' und weitere',
        "non ne hai ancora caricato nessuno: l'app non sa chi ti ha pagato":
            'noch keiner geladen: die App weiss nicht, wer bezahlt hat',
        "l'ultimo arriva al {data}, {giorni} giorni fa":
            'der letzte reicht bis {data}, vor {giorni} Tagen',
        # --- «Letzte Aktivitäten» ---
        'Fattura #{n} a {cliente}': 'Rechnung #{n} an {cliente}',
        'Prova su di te': 'Test an dich selbst',
        ' — non è partita': ' — nicht versendet',
        'Invio fallito della #{n}': 'Versand von #{n} fehlgeschlagen',
        'Fattura #{n} spedita a {a}': 'Rechnung #{n} an {a} versendet',
        'Fattura #{n} spedita': 'Rechnung #{n} versendet',
        'Sessione di {cliente}': 'Sitzung mit {cliente}',
        ' (annullata)': ' (abgesagt)',
        'Crediti finiti: {pacchetto} ({cliente})':
            'Guthaben aufgebraucht: {pacchetto} ({cliente})',
        # --- Rest der Übersicht ---
        'gen — dic {anno}': 'Jan — Dez {anno}',
        'Manca ancora una cosa da mettere a posto: {elenco}.':
            'Eine Sache fehlt noch: {elenco}.',
        'Mancano ancora {n} cose da mettere a posto: {elenco}.':
            'Es fehlen noch {n} Dinge: {elenco}.',
        'Vedi i primi passi': 'Erste Schritte ansehen',
        # --- Auswertung ---
        "Come sta andando l'attività.": 'Wie das Geschäft läuft.',
        'Fatturato {anno}': 'Umsatz {anno}',
        ' (ad oggi)': ' (bis heute)',
        'Proiezione fine {anno}': 'Hochrechnung Ende {anno}',
        'al ritmo attuale (media giornaliera)': 'beim aktuellen Tempo (Tagesdurchschnitt)',
        # numeri chiave della pagina Performance
        'I numeri chiave': 'Die wichtigsten Zahlen',
        'Gli ultimi 12 mesi, ad oggi. Sotto ogni numero, quando di solito è un buon segno.': 'Die letzten 12 Monate bis heute. Unter jeder Zahl, was normalerweise ein gutes Zeichen ist.',
        'Sedute a settimana': 'Trainings pro Woche',
        'media delle ultime {n} settimane': 'Durchschnitt der letzten {n} Wochen',
        "l'anno scorso: {n}": 'letztes Jahr: {n}',
        'arriva con le prime sedute del calendario': 'erscheint mit den ersten Trainings aus dem Kalender',
        'Clienti attivi': 'Aktive Kunden',
        'negli ultimi 90 giorni:': 'in den letzten 90 Tagen:',
        'nuovi': 'neu',
        'persi': 'verloren',
        'buon segno: più nuovi che persi': 'gutes Zeichen: mehr neue als verlorene',
        'Rinnovo pacchetti': 'Paket-Verlängerungen',
        '{r} su {f} pacchetti finiti': '{r} von {f} beendeten Paketen',
        'buon segno: 75% o più': 'gutes Zeichen: 75% oder mehr',
        'Ricavo per seduta': 'Ertrag pro Training',
        'a listino: {x}': 'Listenpreis: {x}',
        'sotto il listino: sconti, omaggi e sedute in più': 'unter dem Listenpreis: Rabatte, Gratis- und Zusatztrainings',
        'Giorni per incassare': 'Tage bis zur Zahlung',
        'una in ritardo: {x}': 'eine überfällig: {x}',
        '{n} in ritardo: {x}': '{n} überfällig: {x}',
        'buon segno: entro 30 giorni': 'gutes Zeichen: innerhalb von 30 Tagen',
        'Sedute pagate da fare': 'Bezahlte offene Trainings',
        '{x} già incassati per lavoro da fare': '{x} schon bezahlt für noch offene Arbeit',
        '{n} sedute scadute ({x})': '{n} Trainings verfallen ({x})',
        'nessuna seduta scaduta': 'keine verfallenen Trainings',
        'Primi 3 clienti': 'Top-3-Kunden',
        'del fatturato: {nomi}': 'des Umsatzes: {nomi}',
        'più sicuro sotto il 50%': 'sicherer unter 50%',
        'Fattura media': 'Durchschnittliche Rechnung',
        '{n} fatture nel {anno}': '{n} Rechnungen im Jahr {anno}',
        'Miglior cliente {anno}': 'Bester Kunde {anno}',
        'Andamento mensile {anno}': 'Monatsverlauf {anno}',
        'Per il {anno} lo storico è per totali annui (da Excel), senza dettaglio mensile.':
            'Für {anno} liegt die Historie nur als Jahrestotal vor (aus Excel), ohne Monatsdetail.',
        'valori in CHF': 'Werte in CHF',
        'Fatturato per anno': 'Umsatz nach Jahr',
        'Allenamenti {anno}': 'Trainings {anno}',
        'Quanto hai lavorato, che non è quanto hai fatturato: un pacchetto si fattura in un giorno e si consuma in tre mesi.':
            'Wie viel du gearbeitet hast, und das ist nicht, wie viel du '
            'verrechnet hast: ein Paket wird an einem Tag verrechnet und in drei '
            'Monaten aufgebraucht.',
        'Sedute fatte': 'Absolvierte Trainings',
        'più {n} non conteggiate': 'plus {n} nicht gezählte',
        'più una non conteggiata': 'plus eines nicht gezählt',
        '{n} cancellate': '{n} abgesagt',
        'una cancellata': 'eines abgesagt',
        'tutte a credito': 'alle mit Guthaben',
        'Guadagno teorico': 'Rechnerischer Verdienst',
        'valore a listino delle sedute a credito':
            'Listenwert der Trainings, die Guthaben verbraucht haben',
        'Media a seduta': 'Durchschnitt pro Training',
        'scende se lavori di più con chi paga meno':
            'sinkt, wenn du mehr mit denen arbeitest, die weniger zahlen',
        'Sedute per mese': 'Trainings pro Monat',
        'a credito': 'mit Guthaben',
        'non conteggiate': 'nicht gezählt',
        'Guadagno teorico per mese': 'Rechnerischer Verdienst pro Monat',
        'Il registro delle sedute parte dal {anno}: prima di quella data non è che non lavorassi, è che il registro non c’era. Il confronto con l’anno prima arriverà da solo.':
            'Das Trainingsregister beginnt {anno}: davor hast du nicht etwa nicht '
            'gearbeitet, es gab einfach das Register noch nicht. Der Vergleich mit '
            'dem Vorjahr kommt von selbst.',
        'Il guadagno teorico è il valore a listino del tempo lavorato, non un totale di cassa: non deve quadrare col fatturato. Il prezzo a seduta si cambia in':
            'Der rechnerische Verdienst ist der Listenwert der geleisteten Zeit, '
            'kein Kassentotal: er muss nicht mit dem Umsatz übereinstimmen. '
            'Den Preis pro Training änderst du unter',
        'da fatture': 'aus Rechnungen',
        'da Excel storico (2022–23)': 'aus historischem Excel (2022–23)',
        'Top clienti {anno}': 'Top-Kunden {anno}',
        'fatt.': 'Rg.',
        'Per tipo di servizio {anno}': 'Nach Dienstleistung {anno}',
        'Totale (coincide col fatturato)': 'Total (stimmt mit dem Umsatz überein)',
        "Nessun dettaglio servizi per quest'anno. I servizi si scrivono in":
            'Keine Aufteilung nach Dienstleistung für dieses Jahr. Dienstleistungen stehen unter',
        'Stato fatture {anno}': 'Rechnungsstatus {anno}',
        'Emesse': 'Ausgestellt',
        'Pagate': 'Bezahlt',
        'In ritardo': 'Überfällig',
        'da spedire': 'zu senden',
        'non va spedita': 'wird nicht versendet',
        'Non ancora spedita.': 'Noch nicht versendet.',
        'Questa non va spedita': 'Diese wird nicht versendet',
        'Rimettila fra quelle da spedire': 'Zurück zu den zu versendenden',
        'Segnata come da non spedire il {data}.': 'Am {data} als nicht zu versenden markiert.',
        'Torna fra quelle da spedire.': 'Wieder bei den zu versendenden.',
        'Non te la ricordo più: la #{n} resta qui, ma non è più fra le cose da fare. Puoi ripensarci quando vuoi.': 'Ich erinnere dich nicht mehr daran: Nr. {n} bleibt hier, gehört aber nicht mehr zu den Aufgaben. Du kannst es dir jederzeit anders überlegen.',
        'ferma da un giorno': 'wartet seit einem Tag',
        'ferma da {n} giorni': 'wartet seit {n} Tagen',
        'Spedite per email': 'Per E-Mail versendet',
        "Fatte con l'app, non ancora spedite": 'In der App erstellt, noch nicht versendet',
        # --- Rechnungen, die Liste ---
        '{n} fatture': '{n} Rechnungen',
        'totale': 'Total',
        'Tutti gli anni': 'Alle Jahre',
        'Tutti gli stati': 'Alle Status',
        'Cerca cliente o numero…': 'Kunde oder Nummer suchen…',
        'Cerca': 'Suchen',
        '+ Nuova': '+ Neu',
        'Nr.': 'Nr.',
        'Cliente': 'Kunde',
        'Email': 'E-Mail',
        'Data': 'Datum',
        'Importo': 'Betrag',
        'Stato': 'Status',
        'Inviata': 'Versendet',
        'Origine': 'Herkunft',
        'emessa': 'ausgestellt',
        'pagata': 'bezahlt',
        'Clicca per cambiare stato': 'Klicken, um den Status zu ändern',
        'storico': 'Historie',
        # --- Rechnung, die einzelne ---
        'Fattura #{n}': 'Rechnung #{n}',
        'Qta': 'Menge',
        'Descrizione': 'Beschreibung',
        'Prezzo unit.': 'Einzelpreis',
        'Totale': 'Total',
        'TOTALE': 'TOTAL',
        'Apri PDF': 'PDF öffnen',
        'Scarica docx': 'docx herunterladen',
        'Mostra nel Finder': 'Im Finder anzeigen',
        'Apri file originale (storico)': 'Originaldatei öffnen (Historie)',
        'Manda per email': 'Per E-Mail senden',
        'Segna DA INCASSARE': 'Als OFFEN markieren',
        'Segna PAGATA': 'Als BEZAHLT markieren',
        'Elimina': 'Löschen',
        "Eliminare la fattura #{n}? I file finiscono nel Cestino dell'app.":
            'Rechnung #{n} löschen? Die Dateien landen im Papierkorb der App.',
        'Inviata per email il {data}': 'Per E-Mail versendet am {data}',
        'Origine:': 'Herkunft:',
        'creata con questa app': 'in dieser App erstellt',
        'importata dallo storico ({file})': 'aus der Historie importiert ({file})',
        # --- Neue Rechnung ---
        "Numero assegnato automaticamente. Il totale lo calcola l'app: zero errori.":
            'Die Nummer wird automatisch vergeben. Das Total rechnet die App: keine Fehler.',
        '— scegli cliente —': '— Kunde wählen —',
        'Nuovo cliente': 'Neuer Kunde',
        'Nome e cognome': 'Vor- und Nachname',
        'Mario Rossi': 'Hans Müller',
        'Indirizzo — riga 1 (via e numero)': 'Adresse — Zeile 1 (Strasse und Nummer)',
        'Via Roma 1': 'Bahnhofstrasse 1',
        'Indirizzo — riga 2 (CAP e città)': 'Adresse — Zeile 2 (PLZ und Ort)',
        'Data fattura': 'Rechnungsdatum',
        'Numero (auto: {n})': 'Nummer (automatisch: {n})',
        'Il #{n} si è liberato: la fattura di {cliente} con questo numero è nel '
        'Cestino. Riusandolo non lasci buchi nella numerazione.':
            'Die Nummer {n} ist wieder frei: die Rechnung von {cliente} mit dieser Nummer '
            'liegt im Papierkorb. Wenn du sie wiederverwendest, bleibt keine Lücke.',
        'Numero fattura: {n}': 'Rechnungsnummer: {n}',
        'Cambialo solo se stai continuando la numerazione di un altro programma.':
            'Ändere sie nur, wenn du die Nummerierung eines anderen Programms fortsetzt.',
        'Servizio': 'Dienstleistung',
        'Righe fattura': 'Rechnungszeilen',
        'Totale riga': 'Zeilentotal',
        '+ Aggiungi riga': '+ Zeile hinzufügen',
        'Puoi scrivere i prezzi come preferisci:': 'Schreib die Preise, wie du willst:',
        'Se lasci vuoto il totale riga, lo calcolo io (quantità × prezzo).':
            'Lässt du das Zeilentotal leer, rechne ich es aus (Menge × Preis).',
        'Crea fattura (docx + PDF)': 'Rechnung erstellen (docx + PDF)',
        # --- Neue Rechnung: was der Browser schreibt ---
        'Descrizione del servizio': 'Beschreibung der Dienstleistung',
        'Rimuovi': 'Entfernen',
        "Periodo proposto in automatico (mese successivo all'ultima fattura: "
        '{periodo}). Controlla le date e correggi se serve.':
            'Zeitraum automatisch vorgeschlagen (der Monat nach der letzten Rechnung: '
            '{periodo}). Prüfe die Daten und korrigiere sie bei Bedarf.',
        'La fattura sarà intestata a {chi}, non a {cliente}.':
            'Die Rechnung lautet auf {chi}, nicht auf {cliente}.',
        # --- Kunden ---
        "Il registro clienti dell'app. Le modifiche valgono per le prossime fatture.":
            'Das Kundenregister der App. Änderungen gelten für die nächsten Rechnungen.',
        'Indirizzo': 'Adresse',
        'Fatturato tot.': 'Umsatz total',
        'Ultima': 'Letzte',
        '(archiviato)': '(archiviert)',
        'abbonamento mensile': 'Monatsabo',
        'fattura a {chi}': 'Rechnung an {chi}',
        'modifica': 'bearbeiten',
        'Nome': 'Name',
        'Indirizzo riga 1': 'Adresse Zeile 1',
        'Indirizzo riga 2': 'Adresse Zeile 2',
        'Etichetta nome file': 'Bezeichnung im Dateinamen',
        'Come ti firmi con lui/lei': 'Wie du dich bei ihm/ihr verabschiedest',
        'Lingua della fattura e della mail': 'Sprache der Rechnung und der E-Mail',
        'È la lingua dei documenti che riceve lui, non quella con cui usi tu l’app.':
            'Das ist die Sprache der Dokumente, die er oder sie bekommt, nicht die, in der du die App benutzt.',
        'Informale': 'Informell',
        'Formale': 'Förmlich',
        '(non ancora scritto)': '(noch nicht geschrieben)',
        'Abbonamento mensile (ordine permanente)': 'Monatsabo (Dauerauftrag)',
        'Intesta la fattura a': 'Rechnung ausstellen auf',
        'lascia vuoto: la fattura va intestata a {nome}':
            'leer lassen: die Rechnung lautet auf {nome}',
        'Quando chi fa le sedute e chi riceve la fattura sono due persone diverse. '
        'Il documento e il registro portano questo nome; il nome del file resta «{file}».':
            'Für den Fall, dass die Person, die trainiert, und die Person, die zahlt, '
            'nicht dieselbe ist. Dokument und Register tragen diesen Namen; der Dateiname '
            'bleibt «{file}».',
        "Sull'estratto conto paga come": 'Zahlt auf dem Kontoauszug als',
        'lascia vuoto se paga col suo nome':
            'leer lassen, wenn er oder sie unter dem eigenen Namen zahlt',
        "Serve alla pagina Banca quando i soldi arrivano da un'altra persona (marito, "
        'moglie, azienda). Più nomi separati da punto e virgola.':
            'Wird auf der Seite Bank gebraucht, wenn das Geld von jemand anderem kommt '
            '(Ehepartner, Firma). Mehrere Namen mit Semikolon trennen.',
        'Note': 'Notizen',
        'Archiviato': 'Archiviert',
        'Salva': 'Speichern',
        'Aggiungi cliente': 'Kunde hinzufügen',
        'Indirizzo — via e numero': 'Adresse — Strasse und Nummer',
        'Indirizzo — CAP e città': 'Adresse — PLZ und Ort',
        'Aggiungi': 'Hinzufügen',
        'nome@esempio.ch': 'name@beispiel.ch',
        # --- Guthaben ---
        'Crediti sessioni': 'Sitzungsguthaben',
        'Ogni sessione svolta consuma un credito. Quando il pacchetto finisce, si rifattura.':
            'Jede geleistete Sitzung verbraucht ein Guthaben. Ist das Paket aufgebraucht, stellst du neu Rechnung.',
        'Registro dal {data}.': 'Register seit {data}.',
        'Chi lavora a crediti': 'Wer auf Guthaben arbeitet',
        'Il calendario non è ancora collegato: le sessioni non si registrano da sole.':
            'Der Kalender ist noch nicht verbunden: die Sitzungen tragen sich nicht von selbst ein.',
        'Collega il calendario': 'Kalender verbinden',
        "Il calendario non risponde — qui sotto vedi l'ultima lettura riuscita.":
            'Der Kalender antwortet nicht — unten siehst du die letzte gelungene Abfrage.',
        'Riprova adesso': 'Jetzt nochmals versuchen',
        'Sessioni lette da {calendario}': 'Sitzungen gelesen aus {calendario}',
        ' · ultima lettura {data} alle {ora}': ' · zuletzt gelesen {data} um {ora}',
        'Aggiorna adesso': 'Jetzt aktualisieren',
        'Crediti terminati per {n} cliente:': 'Guthaben aufgebraucht bei {n} Kunden:',
        'Crediti terminati per {n} clienti:': 'Guthaben aufgebraucht bei {n} Kunden:',
        'i pacchetti si pagano in anticipo: emetti la prossima fattura per ridare crediti.':
            'Pakete werden im Voraus bezahlt: stell die nächste Rechnung, damit das Guthaben zurückkommt.',
        'Nessun cliente a crediti': 'Keine Kunden auf Guthaben',
        'I crediti servono a chi vende pacchetti di sessioni prepagate: il cliente compra dieci sedute, ogni incontro ne consuma una, quando finiscono si rifattura.':
            'Guthaben sind für alle, die vorausbezahlte Sitzungspakete verkaufen: der Kunde kauft zehn Sitzungen, jeder Termin verbraucht eine, und wenn sie aufgebraucht sind, stellst du neu Rechnung.',
        "Perché l'app possa contarle, deve sapere chi sono e quale nome cercare nei titoli del tuo calendario.":
            'Damit die App sie zählen kann, muss sie wissen, wer sie sind und welches Wort sie in deinen Kalendertiteln suchen soll.',
        'Aggiungi il primo': 'Den ersten hinzufügen',
        'Pacchetto': 'Paket',
        'Usati': 'Verbraucht',
        'Rimasti': 'Übrig',
        'Dal': 'Seit',
        'Ultima sessione': 'Letzte Sitzung',
        'Clicca per ordinare': 'Zum Sortieren klicken',
        'pacchetto {chi}': 'Paket von {chi}',
        'pacchetto': 'Paket',
        'Crediti terminati': 'Guthaben aufgebraucht',
        'In esaurimento': 'Geht zur Neige',
        'In corso': 'Laufend',
        '✓ incassata': '✓ eingegangen',
        'da incassare': 'offen',
        'Senza fattura':
            'Ohne Rechnung',
        'Pacchetti senza fattura':
            'Pakete ohne Rechnung',
        '{chi} — fa sedute che nessuna fattura copre':
            '{chi} — hat Sitzungen, die keine Rechnung abdeckt',
        '{cliente}: pacchetto senza fattura, {sedute} sedute fatte non coperte':
            '{cliente}: Paket ohne Rechnung, {sedute} Sitzungen gemacht und nicht abgedeckt',
        'pacchetto senza fattura, {sedute} sedute fatte non coperte':
            'Paket ohne Rechnung, {sedute} Sitzungen gemacht und nicht abgedeckt',
        'Pacchetto senza fattura per {n} cliente:':
            'Paket ohne Rechnung für {n} Kunden:',
        'Pacchetti senza fattura per {n} clienti:':
            'Pakete ohne Rechnung für {n} Kunden:',
        'il pacchetto finito è ricominciato da solo col calendario, ma nessuna fattura lo copre. Fai la fattura del pacchetto a questo cliente: si collega da sola.':
            'das aufgebrauchte Paket hat über den Kalender von selbst neu begonnen, aber keine Rechnung deckt es ab. Erstelle die Paketrechnung für diesen Kunden: sie wird automatisch verknüpft.',
        'Fai la fattura →':
            'Rechnung erstellen →',
        'poi fattura #{n}: {sedute} sedute già fatturate, partono quando finisce questo pacchetto':
            'danach Rechnung #{n}: {sedute} Sitzungen bereits verrechnet, sie beginnen, wenn dieses Paket endet',
        'poi fattura #{n}: già fatturata, parte quando finisce questo pacchetto':
            'danach Rechnung #{n}: bereits verrechnet, sie beginnt, wenn dieses Paket endet',
        'fatturato ({rif}) — numero non registrato':
            'fakturiert ({rif}) — Nummer nicht erfasst',
        'Cambia fattura': 'Rechnung ändern',
        'Collega fattura': 'Rechnung verknüpfen',
        'Numero della fattura che copre {pacchetto}':
            'Nummer der Rechnung, die {pacchetto} deckt',
        'intestata a {chi}': 'ausgestellt auf {chi}',
        'es. 84': 'z. B. 84',
        'Collega e chiudi pacchetto': 'Verknüpfen und Paket abschliessen',
        'Prima creo la fattura →': 'Zuerst die Rechnung erstellen →',
        'Registra quale fattura copre questo pacchetto e marca le {n} sessioni. Non sostituisce la prossima fattura: il pacchetto nuovo si apre da solo alla prossima sessione.':
            'Hält fest, welche Rechnung dieses Paket deckt, und markiert seine {n} Sitzungen. Sie ersetzt die nächste Rechnung nicht: das neue Paket öffnet sich bei der nächsten Sitzung von selbst.',
        'Aggiornare i crediti dal calendario': 'Guthaben aus dem Kalender aktualisieren',
        "Non c'è ancora nulla da leggere: la lettura del calendario parte dal {inizio} e oggi è il {oggi}.":
            'Es gibt noch nichts zu lesen: der Kalender wird ab {inizio} gelesen, und heute ist der {oggi}.',
        'Intervallo da leggere su {calendario}:': 'Zu lesender Zeitraum auf {calendario}:',
        "Il calendario lo legge l'app da sola, ogni volta che apri questa pagina (al massimo una volta ogni quarto d'ora); con «Aggiorna adesso» lo rileggi subito. Le sessioni già registrate non vengono mai duplicate (ogni evento porta il suo ID Google), e lo storico validato non viene mai riscritto.":
            'Die App liest den Kalender von selbst, jedes Mal wenn du diese Seite öffnest (höchstens einmal pro Viertelstunde); mit «Jetzt aktualisieren» liest sie ihn sofort neu. Bereits erfasste Sitzungen werden nie doppelt angelegt (jeder Termin trägt seine Google-ID), und geprüfte Historie wird nie überschrieben.',
        'Gli appuntamenti futuri non consumano crediti: contano solo le sessioni fino a oggi. Una sessione cancellata consuma comunque il credito.':
            'Künftige Termine verbrauchen kein Guthaben: es zählen nur Sitzungen bis heute. Eine abgesagte Sitzung verbraucht ihr Guthaben trotzdem.',
        'Ultime fatture': 'Letzte Rechnungen',
        # --- Kunden auf Guthaben ---
        'Clienti a crediti': 'Kunden auf Guthaben',
        "Chi compra un pacchetto di sessioni prepagate. Per ognuno l'app sa quale parola cercare nei titoli del calendario, quante sessioni vale un pacchetto e a che prezzo lo riconosce sulle fatture.":
            'Wer ein vorausbezahltes Sitzungspaket kauft. Für jeden weiss die App, welches Wort sie in den Kalendertiteln suchen soll, wie viele Sitzungen ein Paket wert ist und an welchem Preis sie es auf den Rechnungen erkennt.',
        'Torna ai crediti': 'Zurück zu den Guthaben',
        "Non c'è ancora nessuno": 'Noch niemand da',
        "Finché questo elenco è vuoto, la pagina Crediti resta vuota anche lei: l'app non sa quali nomi cercare nel calendario. Aggiungi qui sotto il primo cliente che lavora a pacchetto.":
            'Solange diese Liste leer ist, bleibt auch die Seite Guthaben leer: die App weiss nicht, welche Namen sie im Kalender suchen soll. Füge unten den ersten Kunden hinzu, der auf Paket arbeitet.',
        'Chi paga a sessione singola o a fattura mensile non va messo qui: questa pagina serve solo ai pacchetti prepagati.':
            'Wer pro Einzelsitzung oder per Monatsrechnung zahlt, gehört nicht hierher: diese Seite ist nur für vorausbezahlte Pakete.',
        'Nel calendario': 'Im Kalender',
        'Pacchetti': 'Pakete',
        'Prezzo': 'Preis',
        'supplemento di {chi}': 'Zusatz zu {chi}',
        '({n} nel registro)': '({n} im Register)',
        'Sessioni per pacchetto': 'Sitzungen pro Paket',
        'Sigla del pacchetto': 'Kürzel des Pakets',
        'I pacchetti si chiamano {sigla}-01, {sigla}-02 e così via.':
            'Die Pakete heissen {sigla}-01, {sigla}-02 und so weiter.',
        'Prezzo del pacchetto': 'Preis des Pakets',
        "Quando emetti una fattura di questo importo, l'app capisce da sola che ha comprato un pacchetto e gli ridà i crediti. Più prezzi separati da virgola, se ne hai più di uno.":
            'Wenn du eine Rechnung über diesen Betrag stellst, erkennt die App von selbst, dass ein Paket gekauft wurde, und gibt das Guthaben zurück. Mehrere Preise mit Komma trennen, falls du mehr als einen hast.',
        'lascia vuoto: la fattura va a {nome}': 'leer lassen: die Rechnung geht an {nome}',
        'È il supplemento di': 'Ist der Zusatz zu',
        'lascia vuoto quasi sempre': 'fast immer leer lassen',
        "Solo per chi fa le sedute in coppia e paga un pacchetto ridotto in aggiunta a quello dell'altro. Scrivi qui la parola-calendario dell'altro. Nei giorni in cui l'altro non c'è, la sessione è piena e scala dal pacchetto dell'altro.":
            'Nur für jemanden, der zu zweit trainiert und zusätzlich zum Paket der anderen Person ein reduziertes Paket bezahlt. Schreib hier das Kalenderwort der anderen Person hin. An Tagen, an denen die andere Person fehlt, zählt die Sitzung voll und geht vom Paket der anderen ab.',
        'Archiviato — non è più cliente, ma il suo nome si riconosce ancora nei titoli':
            'Archiviert — nicht mehr Kunde, aber der Name wird in den Titeln weiterhin erkannt',
        'Tolgo {nome} dai clienti a crediti?': '{nome} aus den Kunden auf Guthaben entfernen?',
        "Togli dall'elenco": 'Aus der Liste entfernen',
        'Aggiungi un cliente a crediti': 'Kunden auf Guthaben hinzufügen',
        'Parola da cercare nei titoli del calendario':
            'Wort, das in den Kalendertiteln gesucht wird',
        'lascia vuoto: usa il nome': 'leer lassen: der Name wird verwendet',
        'Un evento che si chiama «Anna», «anna pt» o «Anna - cancelled» conta come una sua sessione. Scegli una parola che non compaia per caso in altri appuntamenti.':
            'Ein Termin mit dem Titel «Anna», «anna pt» oder «Anna - cancelled» zählt als eine ihrer Sitzungen. Wähl ein Wort, das nicht zufällig in anderen Terminen vorkommt.',
        'lascia vuoto: le prime tre lettere': 'leer lassen: die ersten drei Buchstaben',
        # --- Paket ---
        'Pacchetto {id}': 'Paket {id}',
        '{n} sessioni su {crediti} crediti': '{n} Sitzungen von {crediti} Guthaben',
        'dal {inizio}': 'ab {inizio}',
        ' al {fine}': ' bis {fine}',
        ' (aperto)': ' (offen)',
        'fatturato:': 'fakturiert:',
        'si': 'ja',
        'no': 'nein',
        'Titolo sul calendario': 'Titel im Kalender',
        'cancellata — credito consumato': 'abgesagt — Guthaben verbraucht',
        'da calendario': 'aus dem Kalender',
        # --- Sitzungen ---
        'Le sedute davvero svolte: una per credito consumato. Gli appuntamenti ancora da fare non compaiono.':
            'Die tatsächlich geleisteten Sitzungen: eine pro verbrauchtem Guthaben. Termine, die noch bevorstehen, erscheinen nicht.',
        'sessioni': 'Sitzungen',
        'sessioni nel {anno}': 'Sitzungen im Jahr {anno}',
        'di cui con orario:': 'davon mit Uhrzeit:',
        'annullate (credito consumato):': 'abgesagt (Guthaben verbraucht):',
        'Aggiorna gli orari dal calendario': 'Uhrzeiten aus dem Kalender aktualisieren',
        'Anno': 'Jahr',
        'tutti': 'alle',
        'Filtra': 'Filtern',
        'Azzera': 'Zurücksetzen',
        "Di {n} sessioni non conosco l'ora. Sono quelle dei calendari vecchi, che «{calendario}» non contiene più. Se incolli in":
            'Bei {n} Sitzungen kenne ich die Uhrzeit nicht. Sie stammen aus alten Kalendern, die «{calendario}» nicht mehr enthält. Wenn du unter',
        "anche l'indirizzo iCal del calendario storico, si riempiono da sole.":
            'auch die iCal-Adresse des alten Kalenders einfügst, füllen sie sich von selbst.',
        'Giorno': 'Tag',
        'Ora': 'Uhrzeit',
        'Sul calendario': 'Im Kalender',
        'Credito': 'Guthaben',
        'Fattura': 'Rechnung',
        'annullata': 'abgesagt',
        'Nessuna sessione con questi filtri.': 'Keine Sitzung mit diesen Filtern.',
        # --- Bank ---
        'Gli accrediti del tuo estratto conto, accostati alle fatture.':
            'Die Eingänge auf deinem Kontoauszug, den Rechnungen gegenübergestellt.',
        "L'app non segna niente da sola": 'Die App markiert nichts von selbst',
        ': propone, confermi tu.': ': sie schlägt vor, du bestätigst.',
        'Propone, confermi tu': 'Sie schlägt vor, du bestätigst',
        ': solo i casi senza dubbi li collega da sola, e si annullano con un click.':
            ': nur die Fälle ohne Zweifel verknüpft sie selbst, und jeden kannst du mit einem Klick rückgängig machen.',
        'versamenti da decidere': 'Zahlungen zu entscheiden',
        'di cui {n} con una proposta chiara': 'davon {n} mit einem klaren Vorschlag',
        '{n} già sistemati': '{n} bereits erledigt',
        "Nella cartella non c'è ancora nessun estratto conto.":
            'Im Ordner liegt noch kein Kontoauszug.',
        "Scarica dall'e-banking i movimenti (CSV, oppure il formato {a} / {b} in XML, che è quello standard svizzero e funziona meglio) e appoggia i file qui:":
            'Lade die Bewegungen aus dem E-Banking herunter (CSV, oder das Format {a} / {b} in XML, das der Schweizer Standard ist und besser funktioniert) und leg die Dateien hier ab:',
        "Poi ricarica questa pagina. I file restano tuoi e sul tuo Mac: l'app li legge e basta, non li sposta e non li modifica. Legge {sole}: quello che spendi non lo guarda.":
            'Dann lade diese Seite neu. Die Dateien bleiben deine und bleiben auf deinem Mac: die App liest sie nur, sie verschiebt und ändert sie nicht. Sie liest {sole}: was du ausgibst, schaut sie nie an.',
        'solo le entrate': 'nur die Eingänge',
        'arrivati il {data}': 'eingegangen am {data}',
        '(nessuna causale)': '(kein Verwendungszweck)',
        'il riferimento del pagamento combacia': 'die Zahlungsreferenz stimmt überein',
        'importo e nome combaciano': 'Betrag und Name stimmen überein',
        "combacia solo l'importo": 'nur der Betrag stimmt überein',
        '{n} giorni prima': '{n} Tage vorher',
        'il riferimento è di questa fattura, già segnata pagata: sembra un ordine permanente':
            'die Referenz gehört zu dieser Rechnung, die schon als bezahlt markiert ist: sieht nach einem Dauerauftrag aus',
        'il riferimento del pagamento è quello della fattura':
            'die Zahlungsreferenz ist die der Rechnung',
        'importo esatto e la causale cita la data di questa fattura':
            'genauer Betrag, und der Verwendungszweck nennt das Datum dieser Rechnung',
        'importo esatto e il nome compare nella causale':
            'genauer Betrag, und der Name steht im Verwendungszweck',
        'importo esatto, ma il nome non compare nella causale':
            'genauer Betrag, aber der Name steht nicht im Verwendungszweck',
        ' — già segnata pagata, confermando aggiungo solo la data':
            ' — bereits als bezahlt markiert; die Bestätigung ergänzt nur das Datum',
        '{quante} fatture dello stesso cliente che insieme fanno esattamente questo importo':
            '{quante} Rechnungen desselben Kunden, die zusammen genau diesen Betrag ergeben',
        'Segnare la #{n} pagata il {data}?': '#{n} als bezahlt am {data} markieren?',
        'Conferma': 'Bestätigen',
        'È questa': 'Das ist sie',
        'Nessuna fattura da sola fa questo importo, ma queste insieme sì:':
            'Keine einzelne Rechnung ergibt diesen Betrag, diese zusammen aber schon:',
        'Segnare {numeri} pagate il {data}?': '{numeri} als bezahlt am {data} markieren?',
        'Sono queste': 'Das sind sie',
        "Nessuna fattura aperta con questo importo nei giorni intorno. Può essere un rimborso, un giroconto o un pagamento che non c'entra.":
            'Keine offene Rechnung mit diesem Betrag in den Tagen darum herum. Es kann eine Rückerstattung sein, ein Übertrag zwischen deinen Konten oder eine Zahlung, die nichts damit zu tun hat.',
        'Oppure dimmelo tu — numero della fattura:':
            'Oder sag es mir einfach — Rechnungsnummer:',
        'es. 53, 58': 'z. B. 53, 58',
        "anche se l'importo non torna": 'auch wenn der Betrag nicht aufgeht',
        'Collega': 'Verknüpfen',
        'Non è una fattura — metti da parte': 'Keine Rechnung — beiseitelegen',
        'Già sistemati': 'Bereits erledigt',
        "dall'app": 'von der App',
        'messo da parte': 'beiseitegelegt',
        # --- die Abos ---
        'Abbonamenti': 'Abos',
        'In quel mese questo cliente ha già la fattura #{n}. Se è la stessa cosa, salta il mese invece di rifarla.':
            'In diesem Monat hat dieser Kunde bereits Rechnung #{n}. Wenn es dasselbe ist, überspringe den Monat, statt sie nochmals zu machen.',
        'Abbonamenti da fatturare': 'Zu verrechnende Abos',
        '{chi} — sono già compilate, basta confermarle':
            '{chi} — sie sind schon ausgefüllt, es fehlt nur deine Bestätigung',
        'Abbonamento cancellato. Le fatture già fatte restano dove sono.':
            'Abo gelöscht. Die bereits erstellten Rechnungen bleiben, wo sie sind.',
        'Abbonamento di {cliente}, {mese}: ho compilato io. Controlla e premi Crea — finché non lo fai, non esiste nessuna fattura.':
            'Abo von {cliente}, {mese}: ausgefüllt habe ich. Schau es an und drücke Erstellen — bis dahin gibt es keine Rechnung.',
        "Abbonamento salvato. Da qui in avanti te lo ricordo io: l'app prepara la fattura, la crei tu.":
            'Abo gespeichert. Ab jetzt erinnere ich dich daran: die App bereitet die Rechnung vor, du erstellst sie.',
        'Aggiungi un abbonamento': 'Ein Abo hinzufügen',
        'Cancella': 'Löschen',
        'Cancello questo abbonamento? Le fatture già fatte restano dove sono.':
            'Dieses Abo löschen? Die bereits erstellten Rechnungen bleiben, wo sie sind.',
        'Ce ne sono altri {n} più vecchi, non elencati qui: se non ti aspettavi arretrati, controlla il mese di inizio dell’abbonamento.':
            'Es gibt {n} ältere, die hier nicht stehen: wenn du keinen Rückstand erwartet hast, prüfe den Startmonat des Abos.',
        'Da fatturare adesso': 'Jetzt zu verrechnen',
        'Giorno del mese': 'Tag des Monats',
        'Gli abbonamenti che hai': 'Deine Abos',
        'Le fatture che tornano uguali ogni mese. L’app non ne emette nessuna da sola: te le prepara compilate, e la crei tu con un clic — come per i versamenti in banca.':
            'Die Rechnungen, die jeden Monat gleich wiederkehren. Die App stellt keine davon selbst aus: sie bereitet sie ausgefüllt vor, und du erstellst sie mit einem Klick — genau wie bei den Zahlungen in der Bank.',
        "Mese saltato: non te lo chiedo più. Se cambi idea lo rimetti da qui, in fondo alla riga dell'abbonamento.":
            'Monat übersprungen: ich frage nicht mehr danach. Wenn du es dir anders überlegst, holst du ihn hier zurück, am Ende der Abo-Zeile.',
        'Metti un mese passato solo se vuoi recuperare degli arretrati: te li chiederò tutti, uno per uno.':
            'Setze einen vergangenen Monat nur, wenn du Rückstände nachholen willst: ich frage dich dann nach allen, einen nach dem anderen.',
        'Niente da fatturare adesso.':
            'Im Moment nichts zu verrechnen.',
        'Ultime {n} pagate: di solito {g} giorni dopo la fattura.':
            'Letzte {n} bezahlt: meist {g} Tage nach der Rechnung.',
        'Sempre durante il periodo che la fattura copre: paga il mese in corso, non quello passato.':
            'Immer innerhalb des Zeitraums der Rechnung: bezahlt den laufenden Monat, nicht den vergangenen.',
        'Sempre dopo la fine del periodo che la fattura copre: paga il mese passato.':
            'Immer nach Ende des Zeitraums der Rechnung: bezahlt den vergangenen Monat.',
        '{durante} durante il periodo coperto, {dopo} dopo la fine, {prima} prima della fattura.':
            '{durante} innerhalb des Zeitraums, {dopo} nach dessen Ende, {prima} vor der Rechnung.',
        'Per un abbonamento servono il cliente, la riga della fattura e un importo maggiore di zero.':
            'Für ein Abo braucht es den Kunden, die Rechnungszeile und einen Betrag über null.',
        'Personal training – {mese} {anno}':
            'Personal Training – {mese} {anno}',
        'Prepara la fattura': 'Rechnung vorbereiten',
        'Prima di quel giorno non te lo chiedo. Il 31 sui mesi corti diventa l’ultimo giorno che c’è.':
            'Vor diesem Tag frage ich dich nicht. In kurzen Monaten wird aus dem 31. der letzte Tag, den es gibt.',
        'Primo mese da fatturare': 'Erster zu verrechnender Monat',
        'Quando arriva il giorno del mese che hai scelto, l’abbonamento compare qui.':
            'Wenn der von dir gewählte Tag des Monats kommt, erscheint das Abo hier.',
        'Quel mese risulta già fatturato: non ne faccio una seconda. Se la prima non va bene, buttala nel Cestino e il mese torna da fare.':
            'Dieser Monat ist bereits verrechnet: eine zweite mache ich nicht. Wenn die erste nicht stimmt, wirf sie in den Papierkorb, dann steht der Monat wieder an.',
        'Questo mese no': 'Diesen Monat nicht',
        'Riattiva': 'Wieder aktivieren',
        'Riga della fattura': 'Rechnungszeile',
        'Rimesso fra i mesi da fatturare.':
            'Zurück bei den zu verrechnenden Monaten.',
        'Salva abbonamento': 'Abo speichern',
        'Scrivi {mese} e {anno} dove vuoi che finiscano il mese e l’anno: l’app li mette nella lingua del cliente. Se sulle tue fatture ci sono le date, usa {dal} e {al}: diventano il periodo coperto, che parte dal giorno in cui fatturi.':
            'Schreibe {mese} und {anno} dorthin, wo Monat und Jahr stehen sollen: die App setzt sie in der Sprache des Kunden ein. Wenn auf deinen Rechnungen die Daten stehen, nimm {dal} und {al}: daraus wird der abgedeckte Zeitraum, der an dem Tag beginnt, an dem du verrechnest.',
        'Sospendi': 'Pausieren',
        'dal {mese}': 'ab {mese}',
        'il {g} di ogni mese': 'am {g}. jedes Monats',
        'rimettilo fra i mesi da fatturare':
            'zurück zu den zu verrechnenden Monaten',
        'saltati:': 'übersprungen:',
        'sospeso': 'pausiert',
        'QR-fattura': 'QR-Rechnung',
        'Il bollettino svizzero con il codice QR, su un foglio in coda alla fattura. Chi paga lo inquadra con l’app della sua banca e non digita più niente: né importo, né IBAN, né causale. Sul codice va un riferimento tuo, e quando il versamento torna indietro l’app riconosce la fattura senza doverla indovinare.':
            'Der Schweizer Zahlteil mit QR-Code, auf einem Blatt hinter der Rechnung. '
            'Wer zahlt, scannt ihn mit der App seiner Bank und tippt gar nichts mehr: '
            'weder Betrag noch IBAN noch Mitteilung. Im Code steht deine Referenz, und '
            'wenn die Zahlung zurückkommt, erkennt die App die Rechnung, statt sie zu '
            'erraten.',
        'Lo standard è pubblico: non serve chiedere niente alla banca né a nessun altro.':
            'Der Standard ist öffentlich: du brauchst weder von deiner Bank noch von '
            'sonst jemandem eine Erlaubnis.',
        'Pronta. Sul bollettino uscirà:': 'Bereit. Auf dem Zahlteil steht:',
        'Compleanni in arrivo':
            'Anstehende Geburtstage',
        'oggi':
            'heute',
        'domani':
            'morgen',
        'tra {n} giorni':
            'in {n} Tagen',
        'compie {anni} anni':
            'wird {anni}',
        'Compleanno':
            'Geburtstag',
        'gg.mm — l’anno solo se lo sai':
            'TT.MM — das Jahr nur, wenn du es weisst',
        'Cliente «{nome}» aggiunto, ma senza compleanno. {motivo}':
            'Kunde «{nome}» hinzugefügt, aber ohne Geburtstag. {motivo}',
        'Cliente aggiornato, ma il compleanno è rimasto quello di prima. {motivo}':
            'Kunde aktualisiert, aber der Geburtstag ist geblieben, wie er war. {motivo}',
        'Sconto sui pacchetti':
            'Rabatt auf Pakete',
        'Sconto':
            'Rabatt',
        '— nessuno sconto —':
            '— kein Rabatt —',
        'In percentuale (es. sconto studente 10%)':
            'In Prozent (z. B. Studentenrabatt 10%)',
        'Importo fisso in CHF':
            'Fester Betrag in CHF',
        'Quanto':
            'Wie viel',
        '10 per il 10%, oppure 50 per 50 franchi':
            '10 für 10%, oder 50 für 50 Franken',
        'Testo della riga in fattura':
            'Text der Zeile auf der Rechnung',
        'es. Loyalty discount':
            'z. B. Treuerabatt',
        'Quando nella nuova fattura premi il pulsante di un pacchetto per questo cliente, l’app aggiunge da sola una riga con lo sconto col meno. Non tocca le sedute. Se una volta non va, cancella la riga prima di premere Crea.':
            'Wenn du auf einer neuen Rechnung für diesen Kunden den Knopf eines Pakets drückst, fügt die App selbst eine Zeile mit dem Rabatt als Minus hinzu. Die Sitzungen bleiben unberührt. Passt es einmal nicht, lösch die Zeile, bevor du auf Erstellen drückst.',
        'sconto {quanto}':
            'Rabatt {quanto}',
        'Cliente aggiornato, ma lo sconto è rimasto quello di prima. {motivo}':
            'Kunde aktualisiert, aber der Rabatt ist geblieben, wie er war. {motivo}',
        "Scrivi l'importo dello sconto in franchi, per esempio 50.":
            'Schreib den Rabattbetrag in Franken, zum Beispiel 50.',
        'Scrivi la percentuale dello sconto fra 1 e 100, per esempio 10.':
            'Schreib den Rabatt in Prozent zwischen 1 und 100, zum Beispiel 10.',
        'Il compleanno non si capisce: scrivilo come giorno e mese, per esempio 15.03, e aggiungi l’anno solo se lo sai.':
            'Der Geburtstag ist nicht klar: Schreib Tag und Monat, zum Beispiel 15.03, und das Jahr nur, wenn du es weisst.',
        'Quel giorno nel calendario non c’è: controlla giorno e mese.':
            'Diesen Tag gibt es im Kalender nicht: Prüf Tag und Monat.',
        'L’anno di nascita non torna: controllalo, oppure lascialo fuori.':
            'Das Geburtsjahr geht nicht auf: Prüf es oder lass es weg.',
        'Il tuo IBAN è un QR-IBAN, quindi sul bollettino va il riferimento QR di 27 cifre. L’app lo compone da sola.':
            'Deine IBAN ist eine QR-IBAN, deshalb steht auf dem Zahlteil die 27-stellige QR-Referenz. Die App erstellt sie selbst.',
        'Sul bollettino va un riferimento RF, quello che vale su ogni IBAN normale. L’app lo compone da sola.':
            'Auf dem Zahlteil steht eine RF-Referenz, die bei jeder normalen IBAN gilt. Die App erstellt sie selbst.',
        'Numero della banca per il riferimento QR':
            'Nummer der Bank für die QR-Referenz',
        'Alcune banche vogliono che il riferimento QR cominci con un numero loro: a volte si chiama BESR-ID o ID cliente. Se la tua banca te l’ha dato, scrivilo qui. Se non ti ha detto niente, lascia vuoto.':
            'Manche Banken wollen, dass die QR-Referenz mit einer eigenen Nummer beginnt, manchmal BESR-ID oder Kunden-ID genannt. Wenn deine Bank dir eine gegeben hat, trag sie hier ein. Wenn sie dir nichts gesagt hat, lass das Feld leer.',
        'Il numero della banca per il riferimento QR può contenere solo cifre.':
            'Die Nummer der Bank für die QR-Referenz darf nur Ziffern enthalten.',
        'Il numero della banca per il riferimento QR è troppo lungo: al massimo 16 cifre.':
            'Die Nummer der Bank für die QR-Referenz ist zu lang: höchstens 16 Ziffern.',
        'Aggiungi il bollettino QR alle fatture nuove':
            'Den QR-Zahlteil zu neuen Rechnungen hinzufügen',
        'Vale da qui in avanti: le fatture già fatte restano come sono. La prima che esce, inquadrala con l’app della tua banca prima di mandarla — è l’unica prova che conta.':
            'Gilt ab jetzt: bereits erstellte Rechnungen bleiben, wie sie sind. Scanne '
            'die erste neue mit der App deiner eigenen Bank, bevor du sie verschickst — '
            'das ist der einzige Beweis, der zählt.',
        '⚠️ QR-fattura accesa, ma non riesco ancora a farla. {motivo}':
            '⚠️ QR-Rechnung eingeschaltet, aber ich kann noch keine machen. {motivo}',
        'Per la QR-fattura serve il tuo IBAN svizzero nelle impostazioni (21 caratteri, comincia per CH o LI).':
            'Für die QR-Rechnung braucht es deine Schweizer IBAN in den Einstellungen '
            '(21 Zeichen, beginnt mit CH oder LI).',
        'Per la QR-fattura serve il nome della tua attività nelle impostazioni.':
            'Für die QR-Rechnung braucht es den Namen deines Betriebs in den Einstellungen.',
        'Per la QR-fattura il tuo indirizzo deve essere leggibile a pezzi: via e numero sulla prima riga, CAP e località sulla seconda. Ora c\'è «{r1}» e «{r2}»: scrivi per esempio «Musterstrasse 45» e «8000 Musterstadt».':
            'Für die QR-Rechnung muss deine Adresse in Teilen lesbar sein: Strasse und '
            'Nummer auf der ersten Zeile, PLZ und Ort auf der zweiten. Jetzt steht dort '
            '«{r1}» und «{r2}»: schreibe zum Beispiel «Musterstrasse 45» und '
            '«8000 Musterstadt».',
        'lo stesso versamento è anche in {file}: non te lo richiedo':
            'dieselbe Zahlung steht auch in {file}: ich frage dich nicht nochmals',
        'Annulla': 'Rückgängig',
        "Il pallino verde comparirà quando le fatture usciranno come QR-fattura con riferimento: da lì in poi l'accostamento non è più un'ipotesi.":
            'Der grüne Punkt erscheint, sobald die Rechnungen als QR-Rechnung mit Referenz hinausgehen: ab dann ist die Zuordnung keine Vermutung mehr.',
        'Questa cartella non esiste.': 'Diesen Ordner gibt es nicht.',
        'Non ho riconosciuto le colonne: manca una intestazione con data e importo.':
            'Ich habe die Spalten nicht erkannt: es fehlt eine Kopfzeile mit Datum und Betrag.',
        'Per leggere i PDF serve la libreria pypdf.':
            'Zum Lesen von PDFs wird die Bibliothek pypdf gebraucht.',
        # --- Treuhänder ---
        'Pacchetto per la commercialista': 'Paket für den Treuhänder',
        "Tutto quello che serve a {nome} ({citta}), pronto in un click: Excel col registro fatture, riepilogo PDF e copia di tutte le fatture dell'anno, in un unico zip.":
            'Alles, was {nome} ({citta}) braucht, mit einem Klick bereit: Excel mit dem Rechnungsregister, PDF-Zusammenfassung und eine Kopie aller Rechnungen des Jahres, in einem einzigen Zip.',
        'Fatturato': 'Umsatz',
        'Incassato': 'Eingegangen',
        'Fonte': 'Quelle',
        'Excel storico': 'historisches Excel',
        'Genera pacchetto {anno}': 'Paket {anno} erstellen',
        'Nota: per 2022–2023 il pacchetto contiene i dati disponibili nelle fatture; i totali ufficiali di quegli anni vengono dai riepiloghi Excel dello storico.':
            'Hinweis: für 2022–2023 enthält das Paket die in den Rechnungen verfügbaren Daten; die offiziellen Jahrestotale stammen aus den historischen Excel-Zusammenfassungen.',
        'Pacchetti generati': 'Erstellte Pakete',
        'Scarica zip': 'Zip herunterladen',
        # --- die Meldungen oben nach einer Aktion ---
        'Fattura #{n} creata e verificata ✓ — {tot} (importo confermato identico su Word e PDF).':
            'Rechnung #{n} erstellt und geprüft ✓ — {tot} (Betrag auf Word und PDF bestätigt identisch).',
        ' Il numero #{n} è stato riusato da una fattura nel Cestino.':
            ' Die Nummer #{n} wurde von einer Rechnung im Papierkorb wiederverwendet.',
        ' 🎟️ Crediti invariati: questa fattura non compra un pacchetto di sessioni.':
            ' 🎟️ Guthaben unverändert: diese Rechnung kauft kein Sitzungspaket.',
        'Collegata al pacchetto {pid} di {nome}, che ha ancora {rimasti} crediti.':
            'Mit Paket {pid} von {nome} verknüpft, das noch {rimasti} Guthaben hat.',
        '{nome} ha ancora crediti sul pacchetto {pid}: questa fattura resta in attesa e aprirà il pacchetto successivo alla prima sessione utile.':
            '{nome} hat noch Guthaben auf Paket {pid}: diese Rechnung wartet und öffnet das nächste Paket bei der ersten passenden Sitzung.',
        'Aperto il pacchetto {pid} per {nome}: {crediti} crediti disponibili.':
            'Paket {pid} für {nome} eröffnet: {crediti} Guthaben verfügbar.',
        '⚠️ Crediti NON aggiornati. Questa sembra una fattura-pacchetto per {chi}, ma il totale è {tot} mentre il pacchetto costa {attesi}. Controlla la quantità e il prezzo: per un pacchetto da {crediti} crediti la quantità di solito non è 1. Se invece il prezzo è cambiato davvero, aggiornalo nella scheda del cliente a crediti.':
            '⚠️ Guthaben NICHT aktualisiert. Das sieht nach einer Paketrechnung für {chi} aus, aber das Total ist {tot}, während das Paket {attesi} kostet. Prüf Menge und Preis: bei einem Paket mit {crediti} Guthaben ist die Menge meist nicht 1. Hat sich der Preis wirklich geändert, trag ihn in der Karte des Kunden auf Guthaben nach.',
        'Non sono riuscito ad aggiornare i crediti per questa fattura: controlla la pagina Crediti.':
            'Ich konnte die Guthaben für diese Rechnung nicht aktualisieren: schau auf der Seite Guthaben nach.',
        'La fattura è salvata, ma la copia di sicurezza fuori dal Mac non è riuscita: {guaio} — controlla in Impostazioni.':
            'Die Rechnung ist gespeichert, aber die Sicherungskopie ausserhalb des Macs hat nicht geklappt: {guaio} — schau in den Einstellungen nach.',
        'Fattura #{n} spostata nel Cestino. Nulla è andato perso: puoi ripristinarla dalla pagina Cestino.':
            'Rechnung #{n} in den Papierkorb verschoben. Nichts ist verloren: du kannst sie auf der Seite Papierkorb wiederherstellen.',
        'Fattura #{n} ripristinata ({quanti} file rimessi al loro posto).':
            'Rechnung #{n} wiederhergestellt ({quanti} Dateien zurück an ihrem Platz).',
        'Cliente aggiornato.': 'Kunde aktualisiert.',
        'Cliente «{nome}» aggiunto.': 'Kunde «{nome}» hinzugefügt.',
        'Pacchetto {anno} pronto: Excel + PDF riepilogo + {quante} fatture PDF. Zip: {zip}':
            'Paket {anno} bereit: Excel + PDF-Zusammenfassung + {quante} Rechnungs-PDFs. Zip: {zip}',
        ' — PDF non trovati per: {elenco}': ' — kein PDF gefunden für: {elenco}',
        '{nome} è ora fra i clienti a crediti.': '{nome} gehört jetzt zu den Kunden auf Guthaben.',
        'Modifiche salvate per {nome}.': 'Änderungen für {nome} gespeichert.',
        '{nome} non è più fra i clienti a crediti.':
            '{nome} gehört nicht mehr zu den Kunden auf Guthaben.',
        'Pacchetto {pid} collegato alla fattura #{n} ({cliente}): {quante} sessioni marcate. Il prossimo pacchetto si apre da solo alla prima sessione nuova.':
            'Paket {pid} mit Rechnung #{n} ({cliente}) verknüpft: {quante} Sitzungen markiert. Das nächste Paket öffnet sich bei der ersten neuen Sitzung von selbst.',
        'Corretta la fattura #{n} ({cliente}): {cosa}. La correzione resta anche dopo un Reimporta.':
            'Rechnung #{n} korrigiert ({cliente}): {cosa}. Die Korrektur bleibt auch nach einem neuen Import.',
        'Correzione annullata: il dato è tornato come nel file di origine.':
            'Korrektur rückgängig: der Wert steht wieder so da wie in der Originaldatei.',
        'Anomalia archiviata. La trovi in fondo alla pagina se ti serve rivederla.':
            'Auffälligkeit abgelegt. Du findest sie unten auf der Seite, falls du sie nochmals brauchst.',
        "Anomalia ripristinata: torna nell'elenco dei controlli.":
            'Auffälligkeit zurückgeholt: sie steht wieder in der Liste der Prüfungen.',
        'Reimport completato: {dettaglio}': 'Neuimport fertig: {dettaglio}',
        'Seleziona un cliente.': 'Wähl einen Kunden.',
        'Inserisci almeno una riga con descrizione e importo.':
            'Trag mindestens eine Zeile mit Beschreibung und Betrag ein.',
        'Il totale della fattura è negativo ({tot}): controlla gli sconti.':
            'Der Rechnungstotal ist negativ ({tot}): prüf die Rabatte.',
        'Questa fattura era già stata creata: eccola. Non ne ho fatta una seconda.':
            'Diese Rechnung war schon erstellt: hier ist sie. Ich habe keine zweite gemacht.',
        'Il numero #{n} esiste già. Il prossimo libero è #{libero}.':
            'Die Nummer #{n} gibt es schon. Die nächste freie ist #{libero}.',
        'Esiste già un file «{file}» — per sicurezza non sovrascrivo.':
            'Eine Datei «{file}» gibt es schon — sicherheitshalber überschreibe ich sie nicht.',
        '⚠️ Fattura NON creata: la verifica automatica ha trovato un problema. {guai} Nessun file è stato salvato: controlla i dati e riprova.':
            '⚠️ Rechnung NICHT erstellt: die automatische Prüfung hat ein Problem gefunden. {guai} Es wurde keine Datei gespeichert: prüf die Angaben und versuch es nochmals.',
        '⚠️ Fattura NON creata: un problema ha impedito di prepararla. Nessun file è stato salvato: controlla i dati e riprova.':
            '⚠️ Rechnung NICHT erstellt: ein Problem hat die Vorbereitung verhindert. Es wurde keine Datei gespeichert: prüf die Angaben und versuch es nochmals.',
        'Fattura inviata a {a} il {data} alle {ora}.': 'Rechnung an {a} gesendet am {data} um {ora}.',
        '{quante} fatture inviate a {a} il {data} alle {ora}.':
            '{quante} Rechnungen an {a} gesendet am {data} um {ora}.',
        'Le fatture importate dallo storico non si possono eliminare da qui.':
            'Aus der Historie importierte Rechnungen lassen sich hier nicht löschen.',
        'Nome mancante.': 'Name fehlt.',
        "Manca l'indirizzo iCal del calendario: si incolla in Impostazioni.":
            'Die iCal-Adresse des Kalenders fehlt: sie wird in den Einstellungen eingefügt.',
        'Servono almeno il nome e la parola da cercare nel calendario.':
            'Mindestens der Name und das im Kalender zu suchende Wort werden gebraucht.',
        '«{chi}» non è fra i clienti a crediti: aggiungilo prima.':
            '«{chi}» gehört nicht zu den Kunden auf Guthaben: füg die Person zuerst hinzu.',
        "{nome} ha {quanti} pacchetto nel registro: cancellare la scheda perderebbe quella storia. L'ho archiviata — il nome resta riconosciuto nel calendario, ma non si aprono più pacchetti nuovi.":
            '{nome} hat {quanti} Paket im Register: die Karte zu löschen würde diese Geschichte verlieren. Ich habe sie archiviert — der Name wird im Kalender weiterhin erkannt, aber es öffnen sich keine neuen Pakete mehr.',
        "{nome} ha {quanti} pacchetti nel registro: cancellare la scheda perderebbe quella storia. L'ho archiviata — il nome resta riconosciuto nel calendario, ma non si aprono più pacchetti nuovi.":
            '{nome} hat {quanti} Pakete im Register: die Karte zu löschen würde diese Geschichte verlieren. Ich habe sie archiviert — der Name wird im Kalender weiterhin erkannt, aber es öffnen sich keine neuen Pakete mehr.',
        "Ho collegato da solo {quanti} versamento, quello su cui non c'era niente da decidere: {quali}{extra}. Lo trovi qui sotto marcato «collegato dall'app»: se sbaglio, Annulla.":
            'Ich habe {quanti} Zahlung von selbst verknüpft, die, bei der es nichts zu entscheiden gab: {quali}{extra}. Du findest sie unten mit «von der App verknüpft» markiert: wenn ich falsch liege, Rückgängig.',
        "Ho collegato da solo {quanti} versamenti, quelli su cui non c'era niente da decidere: {quali}{extra}. Li trovi qui sotto marcati «collegato dall'app»: se sbaglio, Annulla.":
            'Ich habe {quanti} Zahlungen von selbst verknüpft, jene, bei denen es nichts zu entscheiden gab: {quali}{extra}. Du findest sie unten mit «von der App verknüpft» markiert: wenn ich falsch liege, Rückgängig.',
        'Quel versamento non è più nei file della cartella.':
            'Diese Zahlung steht nicht mehr in den Dateien des Ordners.',
        'Versamento messo da parte: non è una fattura.':
            'Zahlung beiseitegelegt: sie ist keine Rechnung.',
        'Un calendario non ha risposto: {guaio}': 'Ein Kalender hat nicht geantwortet: {guaio}',
        'Orari trovati: {quanti}.': 'Gefundene Uhrzeiten: {quanti}.',
        'Indica il numero della fattura.': 'Gib die Rechnungsnummer an.',
        'Non esiste una fattura #{n}.': 'Eine Rechnung #{n} gibt es nicht.',
        'Fattura non trovata.': 'Rechnung nicht gefunden.',
        'Non hai inserito nulla da correggere.': 'Du hast nichts zum Korrigieren eingetragen.',
        'Impostazioni salvate.': 'Einstellungen gespeichert.',
        'Logo aggiornato. Lo trovi sulle prossime fatture, in PDF e in Word.':
            'Logo aktualisiert. Du findest es auf den nächsten Rechnungen, in PDF und in Word.',
        'Logo rimosso: al suo posto torna il segnaposto.':
            'Logo entfernt: an seiner Stelle kommt der Platzhalter zurück.',
        "Non c'era nessun logo da rimuovere.": 'Es gab kein Logo zum Entfernen.',
        "Copia creata e verificata: {file} ({kb} KB). Il database dentro l'archivio è integro.":
            'Kopie erstellt und geprüft: {file} ({kb} KB). Die Datenbank im Archiv ist heil.',
        'Copia NON riuscita: {guaio}': 'Kopie hat NICHT geklappt: {guaio}',
        "Storico ({quanti} documenti): invariato dall'ultima copia, non ne serviva una nuova.":
            'Historie ({quanti} Dokumente): unverändert seit der letzten Kopie, eine neue war nicht nötig.',
        'Storico copiato: {file} — {quanti} documenti.':
            'Historie kopiert: {file} — {quanti} Dokumente.',
        'Copia dello storico NON riuscita: {guaio}':
            'Kopie der Historie hat NICHT geklappt: {guaio}',
        'Storico: {nota}': 'Historie: {nota}',
        'Nome del nuovo cliente mancante.': 'Name des neuen Kunden fehlt.',
        'La posta non è ancora collegata: vai in Impostazioni e poi riprova. Intanto il PDF della fattura lo puoi mandare dal tuo programma di posta.':
            'Die Mail ist noch nicht verbunden: geh in die Einstellungen und versuche es dann noch einmal. Das PDF der Rechnung kannst du inzwischen mit deinem eigenen Mailprogramm schicken.',
        'La posta non è ancora collegata, quindi da qui non si può mandare niente.':
            'Die Mail ist noch nicht verbunden, von hier aus kann also nichts verschickt werden.',
        'La colleghi in {impostazioni}. Nel frattempo apri il PDF dalla fattura e mandalo col tuo programma di posta.':
            'Du verbindest sie in den {impostazioni}. Öffne inzwischen das PDF der Rechnung und schick es mit deinem Mailprogramm.',
        'Nella stessa mail vuoi allegare anche un’altra fattura di questo cliente?':
            'Möchtest du in derselben Mail noch eine weitere Rechnung dieses Kunden anhängen?',
        'già spedita, non ancora pagata': 'schon verschickt, noch nicht bezahlt',
        'Fatture di altri clienti (per esempio marito e moglie)':
            'Rechnungen anderer Kunden (zum Beispiel Ehepaar)',
        'Attenzione: chi riceve la mail vedrebbe la fattura di un’altra persona. Spunta solo se è davvero giusto.':
            'Achtung: Wer die Mail erhält, sähe die Rechnung einer anderen Person. Nur ankreuzen, wenn es wirklich stimmt.',
        'Allegare la fattura di {nome} alla mail di {cliente}? Il cliente la vedrebbe.':
            'Die Rechnung von {nome} an die Mail von {cliente} anhängen? Der Kunde würde sie sehen.',
        'Quella copia non c’è più nella cartella: non ho cambiato niente.':
            'Diese Kopie ist nicht mehr im Ordner: ich habe nichts geändert.',
        'Ripristinata la copia del {data}: {fatture} fatture, {file} file rimessi al loro posto. Lo stato di prima è in una copia nella stessa cartella.':
            'Die Kopie vom {data} ist wiederhergestellt: {fatture} Rechnungen, {file} Dateien zurückgelegt. Der Stand von vorher liegt als Kopie im selben Ordner.',
        'Non ho ripristinato niente: {guaio}':
            'Ich habe nichts wiederhergestellt: {guaio}',
        'Tornare a com’era il {data}? Le fatture fatte dopo non ci saranno più, ma prima faccio una copia di come è adesso, e la ritrovi in questa lista.':
            'Zurück zum Stand vom {data}? Rechnungen, die danach gemacht wurden, sind dann weg, aber vorher lege ich eine Kopie vom jetzigen Stand an, die du in dieser Liste wiederfindest.',
        'Non la ripristino: il numero #{n} è già usato da un’altra fattura. Se serve, buttala nel Cestino e poi ripristina questa.':
            'Ich stelle sie nicht wieder her: die Nummer #{n} wird bereits von einer anderen Rechnung verwendet. Falls nötig, lege jene in den Papierkorb und stelle dann diese wieder her.',
        'La fattura #{numero} prende il posto della #{vecchia} (nel Cestino): il pacchetto {pid} di {nome} resta com’è, senza altre sedute.':
            'Rechnung #{numero} ersetzt die #{vecchia} (im Papierkorb): das Paket {pid} von {nome} bleibt, wie es ist, ohne zusätzliche Einheiten.',
        'Non ho cambiato niente: quel pacchetto o quel mese è già chiuso.':
            'Ich habe nichts geändert: dieses Paket oder dieser Monat ist bereits abgeschlossen.',
        'Esiste già un cliente di nome «{nome}»: sceglilo dall’elenco, oppure aggiungi qualcosa al nome per distinguerli.':
            'Es gibt schon einen Kunden namens «{nome}»: wähle ihn aus der Liste, oder ergänze den Namen, damit man sie unterscheiden kann.',
        'Non hai scelto nessun file.': 'Du hast keine Datei gewählt.',
        'Immagine troppo pesante ({kb} KB): il massimo è 5 MB.':
            'Bild zu schwer ({kb} KB): das Maximum sind 5 MB.',
        "Non riesco a leggere questo file: dev'essere un'immagine (PNG, JPG).":
            'Ich kann diese Datei nicht lesen: es muss ein Bild sein (PNG, JPG).',
        ' e altri {n}': ' und {n} weitere',
        'Riga {n}: importo non riconosciuto («{cosa}»).':
            'Zeile {n}: Betrag nicht erkannt («{cosa}»).',
        "Non mando niente finché c'è un problema aperto: {guai}":
            'Ich schicke nichts, solange ein Problem offen ist: {guai}',
        'Non è partita: {guaio}': 'Sie ist nicht hinausgegangen: {guaio}',
        'La mail è partita, ma non sono riuscito a metterne una copia in Inviata: {guaio}':
            'Die Mail ist hinausgegangen, aber ich konnte keine Kopie davon in Gesendet ablegen: {guaio}',
        "Prova inviata a {a}{dove}. Guarda com'è arrivata prima di mandarla al cliente.":
            'Testmail an {a} gesendet{dove}. Schau, wie sie angekommen ist, bevor du sie dem Kunden schickst.',
        ' e ne trovi la copia in «{cartella}»': ' und die Kopie findest du in «{cartella}»',
        "Il calendario non risponde: {guaio} — i crediti qui sotto sono quelli dell'ultima lettura riuscita.":
            'Der Kalender antwortet nicht: {guaio} — die Guthaben unten stammen aus der letzten gelungenen Abfrage.',
        'I crediti devono essere un numero.': 'Die Guthaben müssen eine Zahl sein.',
        'Collegamento annullato. Il versamento torna fra quelli da decidere.':
            'Verknüpfung rückgängig. Die Zahlung geht zurück zu denen, die zu entscheiden sind.',
        'Fattura {quali} segnata pagata il {data}.':
            'Rechnung {quali} als bezahlt am {data} markiert.',
        'Fatture {quali} segnate pagate il {data}.':
            'Rechnungen {quali} als bezahlt am {data} markiert.',
        'Nessun orario nuovo: il calendario non sa altro di quei giorni.':
            'Keine neuen Uhrzeiten: der Kalender weiss nichts weiter über diese Tage.',
        'Pacchetto inesistente.': 'Dieses Paket gibt es nicht.',
        'Importo «{cosa}» non riconosciuto. Scrivilo come 1’800.- oppure 1800.00 e riprova.':
            'Betrag «{cosa}» nicht erkannt. Schreib ihn als 1’800.- oder 1800.00 und versuch es nochmals.',
        'Riga {n}: {qty} × {unit} = {calc}, ma il totale riga indicato è {tot}.{suggerimento} Correggi una delle cifre, oppure lascia vuoto il totale e lo calcolo io.':
            'Zeile {n}: {qty} × {unit} = {calc}, aber als Zeilentotal steht {tot}.{suggerimento} Korrigier eine der Zahlen, oder lass das Total leer und ich rechne es aus.',
        ' La descrizione parla di {quante} sessioni: forse la quantità è {quante}?':
            ' In der Beschreibung stehen {quante} Sitzungen: vielleicht ist die Menge {quante}?',
        'Sessioni nuove registrate: {dettaglio}': 'Neue Sitzungen erfasst: {dettaglio}',
        'Calendario letto: nessuna sessione nuova.': 'Kalender gelesen: keine neuen Sitzungen.',
        'Data non valida.': 'Datum ungültig.',
        'Attenzione: {quali} fa {somma} ma il versamento è di {importo} ({differenza}). Non ho collegato niente. Se è giusto lo stesso, rimetti i numeri e spunta la casella.':
            'Achtung: {quali} ergibt {somma}, die Zahlung beträgt aber {importo} ({differenza}). Ich habe nichts verknüpft. Stimmt es trotzdem, trag die Nummern nochmals ein und setz das Häkchen.',
        'La fattura numero {n} non esiste.': 'Die Rechnung Nummer {n} gibt es nicht.',
        'Il numero {n} è su più di una fattura e dalla causale non capisco quale: {elenco}. Rinumerane una e riprova.':
            'Die Nummer {n} steht auf mehr als einer Rechnung, und aus dem Verwendungszweck geht nicht hervor, welche: {elenco}. Nummerier eine davon um und versuch es nochmals.',
        ' È il {n}° rifiuto: non provo più per {minuti} minuti, altrimenti il server blocca il tuo indirizzo IP. Correggi la password in Impostazioni — salvarla toglie la pausa.':
            ' Das ist die {n}. Ablehnung: ich versuche es {minuti} Minuten lang nicht mehr, sonst sperrt der Server deine IP-Adresse. Korrigier das Passwort in den Einstellungen — das Speichern hebt die Pause auf.',
        # --- die Monate, für die Grafik ---
        'Gen': 'Jan',
        'Feb': 'Feb',
        'Mar': 'Mär',
        'Apr': 'Apr',
        'Mag': 'Mai',
        'Giu': 'Jun',
        'Lug': 'Jul',
        'Ago': 'Aug',
        'Set': 'Sep',
        'Ott': 'Okt',
        'Nov': 'Nov',
        'Dic': 'Dez',
        # --- die Wochentage, für die Sitzungen ---
        'lun': 'Mo',
        'mar': 'Di',
        'mer': 'Mi',
        'gio': 'Do',
        'ven': 'Fr',
        'sab': 'Sa',
        'dom': 'So',
        # --- Erste Schritte ---
        'Benvenuto': 'Willkommen',
        'Questa è la tua app per le fatture. Gira sul tuo computer e basta: niente account, niente abbonamento, nessun dato che esce di qui. Scrive le fatture in Word e in PDF, tiene il conto di chi ha pagato e prepara il pacchetto per il commercialista.':
            'Das ist deine App für die Rechnungen. Sie läuft auf deinem Computer und sonst nirgends: kein Konto, kein Abo, keine Daten, die hier weggehen. Sie schreibt Rechnungen in Word und PDF, behält im Auge, wer bezahlt hat, und stellt das Paket für den Treuhänder zusammen.',
        '{fatti} di {totali} fatti.': '{fatti} von {totali} erledigt.',
        'Manca ancora qualcosa di essenziale: senza, le fatture escono incomplete.':
            'Es fehlt noch etwas Wesentliches: ohne das kommen die Rechnungen unvollständig heraus.',
        "L'essenziale c'è. Il resto è comodità, quando ti va.":
            'Das Wesentliche ist da. Der Rest ist Bequemlichkeit, wann immer du magst.',
        'serve davvero': 'wirklich nötig',
        'rivedi': 'ansehen',
        'Vai alla Dashboard': 'Zur Übersicht',
        "Finché mancano i tuoi dati e l'IBAN, l'app si apre qui. Appena li scrivi, si apre sulla Dashboard.":
            'Solange deine Angaben und die IBAN fehlen, öffnet sich die App hier. Sobald du sie einträgst, öffnet sie sich auf der Übersicht.',
        # --- die Schritte, einer nach dem anderen ---
        'Chi emette le fatture': 'Wer die Rechnungen stellt',
        'Nome, indirizzo e numero IVA/IDI vanno in cima a ogni fattura.':
            'Name, Adresse und MWST-/UID-Nummer stehen zuoberst auf jeder Rechnung.',
        'Scrivi i tuoi dati': 'Deine Angaben eintragen',
        'Dove ti pagano': 'Wohin du bezahlt wirst',
        "Senza IBAN la fattura esce senza il conto su cui incassare: è la cosa che si dimentica più facilmente e che costa di più.":
            'Ohne IBAN geht die Rechnung ohne Konto hinaus, auf das bezahlt werden kann: das wird am leichtesten vergessen und kostet am meisten.',
        "Scrivi l'IBAN": 'IBAN eintragen',
        'Il tuo logo': 'Dein Logo',
        'Va sulle fatture e qui in alto a sinistra. Finché manca, sulla fattura quello spazio resta vuoto.':
            'Es kommt auf die Rechnungen und hier oben links. Solange es fehlt, bleibt dieser Platz auf der Rechnung leer.',
        'Carica il logo': 'Logo hochladen',
        'I tuoi clienti': 'Deine Kunden',
        'Li puoi anche aggiungere al volo mentre fai la prima fattura.':
            'Du kannst sie auch nebenbei erfassen, während du die erste Rechnung machst.',
        'Aggiungi un cliente': 'Kunde hinzufügen',
        'La prima fattura': 'Die erste Rechnung',
        "L'app la scrive in Word e in PDF, controlla che i due documenti dicano lo stesso importo, e la mette in archivio.":
            'Die App schreibt sie in Word und in PDF, prüft, dass beide Dokumente denselben Betrag nennen, und legt sie ab.',
        'Fai la prima fattura': 'Erste Rechnung machen',
        'Come si chiamano i tuoi servizi': 'Wie deine Dienstleistungen heissen',
        "Serve a due cose: la Dashboard raggruppa il fatturato per servizio, e l'email nomina il servizio giusto. Finché è vuoto l'app non prova a indovinare: mette tutto in «Altro» e nell'email non lo nomina.":
            'Gut für zwei Dinge: die Übersicht gruppiert den Umsatz nach Dienstleistung, und die E-Mail nennt die richtige. Solange es leer ist, rät die App nicht: sie legt alles unter «Anderes» und nennt es in der E-Mail nicht.',
        'Scrivi i tuoi servizi': 'Deine Dienstleistungen eintragen',
        'La posta': 'Die E-Mail',
        "Serve solo se vuoi spedire le fatture dall'app invece di allegarle a mano.":
            'Nur nötig, wenn du die Rechnungen aus der App verschicken willst, statt sie von Hand anzuhängen.',
        'Collega la casella': 'Postfach verbinden',
        'I pacchetti di sessioni': 'Die Sitzungspakete',
        "Se vendi pacchetti prepagati, l'app tiene il conto delle sessioni leggendole dal tuo calendario.":
            'Wenn du vorausbezahlte Pakete verkaufst, zählt die App die Sitzungen, indem sie sie aus deinem Kalender liest.',
        # --- Einstellungen ---
        'Questi dati finiscono sulle fatture e negli esporti. Cambiali solo se cambia qualcosa davvero.':
            'Diese Angaben landen auf den Rechnungen und in den Exporten. Ändere sie nur, wenn sich wirklich etwas ändert.',
        'Nome attività': 'Name des Betriebs',
        'UID / IDI': 'UID / MWST-Nr.',
        'Indirizzo — riga 1': 'Adresse — Zeile 1',
        'Indirizzo — riga 2': 'Adresse — Zeile 2',
        'Telefono': 'Telefon',
        'Sito': 'Website',
        'IBAN': 'IBAN',
        'Termini di pagamento': 'Zahlungsfrist',
        'Città commercialista': 'Ort des Treuhänders',
        'Servizi proposti sulla nuova fattura': 'Dienstleistungen auf der neuen Rechnung',
        'uno per riga, per esempio:': 'eine pro Zeile, zum Beispiel:',
        'Pacchetto 10 sedute': '10er-Paket',
        'Abbonamento mensile': 'Monatsabo',
        "Diventano i pulsanti sopra le righe della fattura. Se lasci vuoto, l'app propone le descrizioni che hai già usato di più. Per gli abbonamenti non scrivere le date: quando scegli il servizio, l'app riprende l'ultima fattura di quel cliente e sposta il periodo avanti di un mese.":
            'Daraus werden die Knöpfe über den Rechnungszeilen. Lässt du das leer, schlägt die App die Beschreibungen vor, die du am häufigsten verwendet hast. Bei Abos keine Daten hinschreiben: wenn du die Dienstleistung wählst, nimmt die App die letzte Rechnung dieses Kunden und schiebt den Zeitraum einen Monat weiter.',
        "Servizi che l'app deve riconoscere": 'Dienstleistungen, die die App erkennen soll',
        "A cosa servono: la Dashboard raggruppa il fatturato per servizio, e l'email nomina il servizio e sceglie il testo giusto. Una riga per servizio, così: {esempio} — le parole sono quelle che compaiono nelle righe delle tue fatture. Senza {uguale}, il nome fa anche da parola. Vince la prima riga che riconosce, e gli abbonamenti si provano per primi. {vuoto}, l'app non prova a indovinare: l'email non nomina il servizio e la Dashboard mette tutto in «Altro».":
            'Wozu sie da sind: die Übersicht gruppiert den Umsatz nach Dienstleistung, und die E-Mail nennt die Dienstleistung und wählt den passenden Text. Eine Zeile pro Dienstleistung, so: {esempio} — die Wörter sind jene, die in den Zeilen deiner Rechnungen vorkommen. Ohne {uguale} dient der Name zugleich als Wort. Die erste passende Zeile gewinnt, und Abos werden zuerst geprüft. {vuoto}, rät die App nicht: die E-Mail nennt die Dienstleistung nicht und die Übersicht legt alles unter «Anderes».',
        'Nome del servizio = parola, parola': 'Name der Dienstleistung = Wort, Wort',
        'Se lasci vuoto': 'Wenn du das leer lässt',
        'In abbonamento — si rinnova ogni mese': 'Im Abo — erneuert sich jeden Monat',
        'per esempio:': 'zum Beispiel:',
        'Fisioterapia = fisioterapia, seduta': 'Physiotherapie = physiotherapie, sitzung',
        'Coaching = coaching': 'Coaching = coaching',
        'A pacchetto — si compra una volta e si consuma':
            'Als Paket — einmal gekauft und aufgebraucht',
        'Pacchetto sedute = pacchetto, sedute, session': 'Sitzungspaket = paket, sitzungen, session',
        'Cartella storico (solo lettura)': 'Ordner der Historie (nur lesen)',
        'vuoto: nessuno storico da importare': 'leer: keine Historie zu importieren',
        'Cartella della copia di sicurezza (fuori dal Mac)':
            'Ordner der Sicherungskopie (ausserhalb des Macs)',
        'Logo': 'Logo',
        "Va sulle fatture — in PDF e in Word — e qui nell'app, in alto a sinistra. Meglio un PNG con lo sfondo trasparente. Se è di un'altra forma non viene stirato: lo centriamo nello spazio che c'è.":
            'Es kommt auf die Rechnungen — in PDF und in Word — und hier in der App, oben links. Am besten ein PNG mit durchsichtigem Hintergrund. Hat es eine andere Form, wird es nicht verzerrt: wir zentrieren es im vorhandenen Platz.',
        'Questo è il tuo logo.': 'Das ist dein Logo.',
        'Non hai ancora caricato un logo: sulle fatture compare questo segnaposto.':
            'Du hast noch kein Logo hochgeladen: auf den Rechnungen erscheint dieser Platzhalter.',
        'Carica': 'Hochladen',
        'Togli': 'Entfernen',
        'Tolgo il logo? Sulle fatture torna il segnaposto.':
            'Logo entfernen? Auf den Rechnungen kommt der Platzhalter zurück.',
        'Calendario — sessioni automatiche': 'Kalender — automatische Sitzungen',
        'Su Google Calendar: il calendario delle sessioni → Impostazioni del calendario → {voce}. Copia quell’indirizzo e incollalo qui. L’app leggerà le sessioni da sola ogni volta che apri la pagina Crediti. Un eventuale calendario storico {mai}: raddoppierebbe i crediti.':
            'In Google Kalender: der Sitzungskalender → Einstellungen für den Kalender → {voce}. Kopier diese Adresse und füg sie hier ein. Die App liest die Sitzungen von selbst, jedes Mal wenn du die Seite Guthaben öffnest. Ein allfälliger alter Kalender {mai}: das würde die Guthaben verdoppeln.',
        'Indirizzo segreto in formato iCal': 'Geheime Adresse im iCal-Format',
        'non va mai messo qui sotto': 'darf nie ins Feld unten',
        'Indirizzo iCal segreto del calendario delle sessioni':
            'Geheime iCal-Adresse des Sitzungskalenders',
        'Ultima lettura riuscita: {data} alle {ora}.': 'Zuletzt erfolgreich gelesen: {data} um {ora}.',
        'Non ancora collegato.': 'Noch nicht verbunden.',
        'Chi ha questo indirizzo può leggere il calendario: trattalo come una password.':
            'Wer diese Adresse hat, kann den Kalender lesen: behandle sie wie ein Passwort.',
        'Indirizzo iCal del calendario storico — facoltativo':
            'iCal-Adresse des alten Kalenders — freiwillig',
        'Serve {solo}, per sapere a che ora sono state fatte le sedute vecchie: da qui i crediti non passano mai, quindi non c’è modo che vengano contati due volte. Senza questo indirizzo l’Agenda funziona lo stesso, ma delle sessioni più vecchie mostra il giorno e non l’ora.':
            'Sie wird {solo} gebraucht, um zu wissen, um welche Uhrzeit die alten Sitzungen stattfanden: Guthaben kommen hier nie durch, also können sie auch nicht doppelt gezählt werden. Ohne diese Adresse funktionieren die Sitzungen gleich gut, bei den älteren steht dann aber nur der Tag und nicht die Uhrzeit.',
        "solo all'Agenda": 'nur für die Sitzungen',
        'Posta — invio delle fatture': 'Post — Versand der Rechnungen',
        'Le mail partono dal tuo server, non da Gmail: se il tuo dominio autorizza solo il proprio server a spedire a suo nome (SPF {spf}), quelle mandate da Gmail finiscono in spam. Attenzione al nome del server: spesso il certificato copre {dominio} ma non {sotto}, e allora va scritto il primo.':
            'Die Mails gehen von deinem eigenen Server hinaus, nicht von Gmail: wenn deine Domain nur dem eigenen Server erlaubt, in ihrem Namen zu senden (SPF {spf}), landen die von Gmail verschickten im Spam. Achte auf den Servernamen: oft deckt das Zertifikat {dominio} ab, aber nicht {sotto}, und dann muss der erste hin.',
        'tuodominio.ch': 'deinedomain.ch',
        'mail.tuodominio.ch': 'mail.deinedomain.ch',
        'Server SMTP': 'SMTP-Server',
        'Porta': 'Port',
        'Casella': 'Postfach',
        'Password della casella': 'Passwort des Postfachs',
        '•••••••• (già salvata) — lascia vuoto per non cambiarla':
            '•••••••• (bereits gespeichert) — leer lassen, um es zu behalten',
        'non ancora inserita': 'noch nicht eingetragen',
        'salvata: {n} caratteri': 'gespeichert: {n} Zeichen',
        'Mittente': 'Absender',
        'Indirizzo per le prove': 'Adresse für Testmails',
        'Server IMAP (per la copia in Inviata)': 'IMAP-Server (für die Kopie in Gesendet)',
        'Cartella Inviata': 'Ordner Gesendet',
        'vuoto = la cerca da sola sul server': 'leer = sie wird auf dem Server selbst gesucht',
        'Mandane una copia nascosta anche a me (arriva nella posta in arrivo, il cliente non la vede)':
            'Auch mir eine Blindkopie schicken (sie landet im Posteingang, der Kunde sieht sie nicht)',
        'I due oggetti': 'Die zwei Betreffzeilen',
        'Uno per modello, scelto insieme al testo. Nell’abbonamento {mese} diventa il mese coperto dall’abbonamento ({a} se il periodo sta a cavallo di due mesi, {b} se no): l’app lo legge dal periodo scritto sulla fattura, e se manca riparte dall’ultima mail mandata a quella persona avanzando di un mese.':
            'Eine pro Vorlage, zusammen mit dem Text gewählt. Beim Abo wird {mese} zum Monat, den das Abo deckt ({a}, wenn der Zeitraum über zwei Monate geht, sonst {b}): die App liest ihn aus dem Zeitraum auf der Rechnung, und fehlt der, geht sie von der letzten Mail an diese Person aus und einen Monat weiter.',
        'Abbonamento': 'Abo',
        'Pacchetto di sedute': 'Sitzungspaket',
        'I due modelli della frase centrale': 'Die zwei Vorlagen für den mittleren Satz',
        "L'app sceglie da sola quale usare guardando le righe della fattura, e nell'anteprima puoi passare all'altro con un click. Il resto della mail (apertura, frase sull'ordine permanente, firma) resta automatico.":
            'Die App wählt selbst, welche sie nimmt, indem sie die Rechnungszeilen anschaut, und in der Vorschau wechselst du mit einem Klick zur anderen. Der Rest der Mail (Anrede, Satz zum Dauerauftrag, Grussformel) bleibt automatisch.',
        'Abbonamento — si rinnova ogni mese': 'Abo — erneuert sich jeden Monat',
        'Pacchetto di sedute — si compra una volta': 'Sitzungspaket — einmal gekauft',
        'Come chiudi la mail': 'Wie du die Mail abschliesst',
        'Due versioni: nella scheda di ogni cliente scegli quale usare. Vanno al posto di {saluto} nel modello qui sotto. Gli a capo contano.':
            'Zwei Fassungen: in der Karte jedes Kunden wählst du, welche gilt. Sie kommen anstelle von {saluto} in die Vorlage unten. Zeilenumbrüche zählen.',
        'Con chi ci si dà del tu': 'Bei wem man sich duzt',
        'Con tutti gli altri': 'Bei allen anderen',
        'Modello del testo': 'Vorlage des Textes',
        'Sotto {saluto} va la tua firma: scrivila qui com’è in fondo alle mail che mandi davvero.':
            'Unter {saluto} kommt deine Unterschrift: schreib sie hier genau so hin, wie sie am Ende deiner echten Mails steht.',
        'Segnaposti:': 'Platzhalter:',
        'Banca — collegamento automatico': 'Bank — automatische Verknüpfung',
        'Quando metti un estratto nuovo nella cartella {cartella}, l’app può collegare da sola i versamenti su cui non c’è niente da decidere: importo esatto, un solo candidato, e il nome (o la data della fattura) nella causale. Tutto il resto continua a chiederlo a te.':
            'Wenn du einen neuen Auszug in den Ordner {cartella} legst, kann die App jene Zahlungen von selbst verknüpfen, bei denen es nichts zu entscheiden gibt: genauer Betrag, ein einziger Kandidat, und der Name (oder das Rechnungsdatum) im Verwendungszweck. Alles andere fragt sie weiterhin dich.',
        'Estratti conto': 'Kontoauszüge',
        'Collega da solo i versamenti senza dubbi': 'Zweifelsfreie Zahlungen von selbst verknüpfen',
        'Nel dubbio non decide: se i candidati sono due, o se il nome non compare, la riga resta a te. Ogni riga decisa dall’app resta marcata «dall’app» nella pagina Banca e si annulla con un click.':
            'Im Zweifel entscheidet sie nicht: gibt es zwei Kandidaten, oder fehlt der Name, bleibt die Zeile bei dir. Jede von der App entschiedene Zeile bleibt auf der Seite Bank mit «von der App» markiert und lässt sich mit einem Klick rückgängig machen.',
        'Copia di sicurezza fuori dal Mac': 'Sicherungskopie ausserhalb des Macs',
        'Uno zip con database, registro delle sessioni e tutti i PDF delle fatture. Viene creato all’avvio (una volta al giorno) e dopo ogni fattura nuova. Appena scritto viene riaperto e controllato: se il database dentro non è integro, l’archivio viene buttato e qui lo vedi scritto.':
            'Ein Zip mit der Datenbank, dem Sitzungsregister und allen Rechnungs-PDFs. Es entsteht beim Start (einmal am Tag) und nach jeder neuen Rechnung. Kaum geschrieben, wird es wieder geöffnet und geprüft: ist die Datenbank darin nicht heil, wird das Archiv weggeworfen, und hier steht es dann.',
        'Ultima copia: {data} alle {ora} — {kb} KB': 'Letzte Kopie: {data} um {ora} — {kb} KB',
        'Nessuna copia ancora presente in questa cartella.':
            'In diesem Ordner liegt noch keine Kopie.',
        'Fai una copia adesso': 'Jetzt eine Kopie machen',
        'Apri la cartella': 'Ordner öffnen',
        'Quando': 'Wann',
        'Dimensione': 'Grösse',
        'Mi fermo qui. Il server ha già rifiutato la password due volte e al terzo tentativo blocca il tuo indirizzo IP per un pezzo. Riprova fra {restano} minuti, oppure correggi prima la password in Impostazioni: salvarla azzera questa pausa.':
            'Ich höre hier auf. Der Server hat das Passwort schon zweimal abgelehnt, und beim dritten Versuch sperrt er deine IP-Adresse für eine ganze Weile. Versuch es in {restano} Minuten nochmals, oder korrigier zuerst das Passwort in den Einstellungen: das Speichern hebt diese Pause auf.',

        # --- Cestino, Controlli, Manda la fattura, Email, Verifica, Ops ---
        'Cestino e backup': 'Papierkorb und Backups',
        'Niente viene mai distrutto davvero. Le fatture eliminate restano qui e si ripristinano con un click; il database viene copiato in automatico prima di ogni operazione rischiosa.':
            'Nichts wird je wirklich zerstört. Gelöschte Rechnungen bleiben hier und kommen mit einem Klick zurück; die Datenbank wird vor jedem riskanten Schritt automatisch kopiert.',
        'Fatture nel Cestino': 'Rechnungen im Papierkorb',
        'Il file non è più nella cartella dello storico': 'Die Datei ist nicht mehr im Archivordner',
        'Eliminata il': 'Gelöscht am',
        'Motivo': 'Grund',
        'Ripristina': 'Wiederherstellen',
        'Il numero di una fattura nel Cestino resta <strong>riservato</strong>: non può essere riassegnato a un’altra fattura per sbaglio.':
            'Die Nummer einer Rechnung im Papierkorb bleibt <strong>reserviert</strong>: sie kann nicht versehentlich einer anderen Rechnung gegeben werden.',
        'Il Cestino è vuoto: nessuna fattura eliminata.':
            'Der Papierkorb ist leer: keine Rechnung gelöscht.',
        'Backup automatici del database': 'Automatische Backups der Datenbank',
        '{n} salvati': '{n} gespeichert',
        'Una copia viene creata da sola a ogni avvio dell’app e <strong>prima</strong> di ogni eliminazione o reimport. Vengono conservate le ultime 40.':
            'Eine Kopie entsteht bei jedem Start der App von selbst und <strong>vor</strong> jedem Löschen oder Neuimport. Die letzten 40 werden aufbewahrt.',
        'Nessun backup ancora: ne verrà creato uno al prossimo avvio.':
            'Noch kein Backup: beim nächsten Start entsteht eines.',
        'Apri la cartella Cestino nel Finder': 'Den Papierkorb-Ordner im Finder öffnen',
        'Verifiche su numerazione e dati delle fatture. Il controllo viene rifatto da zero ogni volta che apri o ricarichi questa pagina.':
            'Prüfungen zu Nummerierung und Rechnungsdaten. Die Prüfung läuft jedes Mal neu, wenn du diese Seite öffnest oder neu lädst.',
        'Un’anomalia da sistemare.': 'Eine Auffälligkeit zu klären.',
        '{n} anomalie da sistemare.': '{n} Auffälligkeiten zu klären.',
        'Correggi i dati mancanti, oppure archivia con “So già” quelle che sono fatti storici.':
            'Trag nach, was fehlt, oder leg mit „Weiss ich“ die ab, die einfach Geschichte sind.',
        'numero doppio': 'doppelte Nummer',
        'numero saltato': 'übersprungene Nummer',
        'dato mancante': 'fehlender Wert',
        'Correggi': 'Korrigieren',
        'So già': 'Weiss ich',
        'Importo della fattura': 'Rechnungsbetrag',
        'es. 110.- oppure 1’800.00': 'z. B. 110.- oder 1’800.00',
        'Data della fattura': 'Rechnungsdatum',
        'Nota (facoltativa)': 'Notiz (optional)',
        'es. importo preso dal PDF cartaceo': 'z. B. Betrag aus dem Papier-PDF',
        'Salva correzione': 'Korrektur speichern',
        'La correzione viene salvata a parte e <strong>resta anche se premi “Reimporta”</strong>. Il file originale nella cartella storica non viene toccato.':
            'Die Korrektur wird separat gespeichert und <strong>überlebt „Neu importieren“</strong>. Die Originaldatei im Archivordner wird nie angerührt.',
        'Perché va bene così? (facoltativo)': 'Warum ist das so in Ordnung? (optional)',
        'es. fattura mai emessa / numero saltato per errore nel 2025':
            'z. B. Rechnung nie gestellt / Nummer 2025 versehentlich übersprungen',
        'Archivia anomalia': 'Auffälligkeit ablegen',
        'Nessun problema: numerazione e dati delle fatture sono in ordine.':
            'Keine Probleme: Nummerierung und Rechnungsdaten sind in Ordnung.',
        'Correzioni manuali attive ({n})': 'Aktive manuelle Korrekturen ({n})',
        'Dati che hai inserito tu. Vengono ri-applicati automaticamente dopo ogni Reimporta.':
            'Werte, die du selbst eingetragen hast. Sie werden nach jedem Neuimport automatisch wieder angewendet.',
        'numero → #{n}': 'Nummer → #{n}',
        'Annullare questa correzione? Il dato tornerà come nel file originale.':
            'Diese Korrektur rückgängig machen? Der Wert kehrt zu dem zurück, was in der Originaldatei steht.',
        'Anomalie archiviate ({n})': 'Abgelegte Auffälligkeiten ({n})',
        'Le hai marcate come “so già”. Non compaiono più nei controlli.':
            'Die hast du als „weiss ich“ markiert. Sie tauchen in den Kontrollen nicht mehr auf.',
        'Le reti di sicurezza': 'Die Sicherheitsnetze',
        'tutto a posto': 'alles in Ordnung',
        'da guardare': 'anschauen',
        'problema': 'Problem',
        'Copie di sicurezza, calendario, verifica dei calcoli, estratto conto, posta: lavorano da sole e non si fanno notare. Vanno guardate proprio per questo — il giorno che smettono, senza un posto dove guardare non se ne accorge nessuno.':
            'Backups, Kalender, Rechenprüfung, Kontoauszug, Post: sie arbeiten von selbst und machen nie auf sich aufmerksam. Genau darum brauchen sie einen Ort zum Nachschauen — an dem Tag, an dem eines aufhört, merkt es sonst niemand.',
        'a posto': 'in Ordnung',
        'da tenere d’occhio': 'im Auge behalten',
        'da sistemare': 'zu klären',
        'Occupato: database {db} KB · fatture {fat} MB · copie locali {cop} MB · testo delle email {mail} KB.':
            'Belegt: Datenbank {db} KB · Rechnungen {fat} MB · lokale Kopien {cop} MB · E-Mail-Texte {mail} KB.',
        'Reimporta lo storico': 'Archiv neu importieren',
        'Rilegge la cartella dello storico (solo lettura) e aggiorna i dati importati. Le fatture create con l’app e le tue correzioni manuali non vengono toccate.':
            'Liest den Archivordner erneut (nur lesend) und frischt die importierten Daten auf. Mit der App erstellte Rechnungen und deine manuellen Korrekturen bleiben unangetastet.',
        'Reimporta adesso': 'Jetzt neu importieren',
        'Email fattura #{n}': 'E-Mail zu Rechnung #{n}',
        'Manda la fattura #{n}': 'Rechnung #{n} senden',
        'Gli indirizzi si aggiungono dalla {pagina}.':
            'Adressen trägst du auf der {pagina} ein.',
        'pagina Clienti': 'Kunden-Seite',
        'Questa fattura risulta <strong>già inviata</strong> il {data}{ora}.':
            'Diese Rechnung gilt als <strong>bereits gesendet</strong> am {data}{ora}.',
        ' alle {ora}': ' um {ora}',
        'Puoi rimandarla, ma controlla di non fare un doppione.':
            'Du kannst sie nochmals senden, aber prüf, dass kein Duplikat entsteht.',
        'A': 'An',
        'Da': 'Von',
        'Oggetto': 'Betreff',
        'Mese <strong>{mese}</strong>, dedotto dalla fattura.':
            'Monat <strong>{mese}</strong>, aus der Rechnung hergeleitet.',
        'Il mese non l’ho dedotto: sulla fattura non c’è scritto il periodo e non c’è una mail precedente da cui ripartire. Scrivilo tu al posto di {segnaposto} — la prossima volta lo saprò da solo.':
            'Den Monat konnte ich nicht herleiten: auf der Rechnung steht kein Zeitraum und es gibt keine frühere E-Mail als Ausgangspunkt. Schreib ihn selbst anstelle von {segnaposto} — beim nächsten Mal weiss ich ihn von allein.',
        'Modello': 'Vorlage',
        'Riscrivi con questo modello': 'Mit dieser Vorlage neu schreiben',
        'Scelto da solo dalle righe della fattura. Cambiando servizio <strong>l’oggetto cambia subito</strong>; il testo invece resta finché non premi «Riscrivi», che perde le modifiche fatte qui sotto. Oggetti e testi si cambiano in {impostazioni}.':
            'Von selbst aus den Rechnungszeilen gewählt. Ein anderer Dienst <strong>ändert den Betreff sofort</strong>; der Text dagegen bleibt, bis du «Neu schreiben» drückst — das verwirft die Änderungen unten. Betreffzeilen und Texte änderst du in {impostazioni}.',
        'Testo — quello che il cliente leggerà, riscrivilo pure':
            'Text — das, was der Kunde liest; schreib ihn ruhig um',
        'Ne arriva una copia anche a te, in <strong>{dove}</strong>, in copia nascosta: il cliente non la vede. Si disattiva in Impostazioni.':
            'Eine Kopie geht auch an dich, an <strong>{dove}</strong>, als Blindkopie: der Kunde sieht sie nicht. Abschalten kannst du das in den Einstellungen.',
        'Allegati:': 'Anhänge:',
        'Formattazione': 'Formatierung',
        'Grassetto': 'Fett',
        'Corsivo': 'Kursiv',
        'Sottolineato': 'Unterstrichen',
        'Elenco puntato': 'Aufzählung',
        'Elenco numerato': 'Nummerierte Liste',
        'Togli formattazione': 'Formatierung entfernen',
        'Seleziona una parola e premi un pulsante. Il testo incollato da altri programmi arriva senza formattazione. Chi legge la posta senza formattazione riceve lo stesso testo, semplice.':
            'Markiere ein Wort und drück einen Knopf. Aus anderen Programmen eingefügter Text kommt ohne Formatierung. Wer E-Mails ohne Formatierung liest, bekommt denselben Text, schlicht.',
        'nessuno': 'keine',
        'Nella stessa mail vuoi allegare anche un’altra fattura recente?':
            'Willst du derselben E-Mail noch eine andere aktuelle Rechnung anhängen?',
        'Aggiorna allegati e riscrivi il testo': 'Anhänge aktualisieren und Text neu schreiben',
        'Attenzione: <em>Aggiorna</em> ricostruisce il testo da capo e perde le modifiche che hai fatto qui sopra. Prima gli allegati, poi il testo.':
            'Achtung: <em>Aktualisieren</em> baut den Text von vorne auf und verwirft deine Änderungen von oben. Zuerst die Anhänge, dann der Text.',
        'Prova su di me ({dove})': 'Test an mich ({dove})',
        'Mandare davvero a {a}?': 'Wirklich an {a} senden?',
        'Invia a {chi}': 'An {chi} senden',
        'Torna alla fattura': 'Zurück zur Rechnung',
        'Tutto quello che è partito dall’app: le fatture ai clienti, le prove su di te e anche i tentativi andati storti.':
            'Alles, was aus der App gegangen ist: Rechnungen an Kunden, Tests an dich selbst und auch die Versuche, die schiefgingen.',
        'Tutte ({n})': 'Alle ({n})',
        'Ai clienti ({n})': 'An Kunden ({n})',
        'Prove ({n})': 'Tests ({n})',
        'Non partite ({n})': 'Nicht rausgegangen ({n})',
        'Allegati': 'Anhänge',
        'Esito': 'Ergebnis',
        'prova': 'Test',
        'apri': 'öffnen',
        'partita': 'gesendet',
        'non partita': 'nicht gesendet',
        'copia in «{dove}»': 'Kopie in «{dove}»',
        'leggi': 'lesen',
        'Nessuna email con questo filtro.': 'Keine E-Mail mit diesem Filter.',
        'Ancora nessuna email partita dall’app. Le trovi qui appena ne mandi una.':
            'Noch keine E-Mail ist aus der App gegangen. Sobald du eine sendest, steht sie hier.',
        'Questo elenco è il diario dell’app. Le mail vere restano dove sono sempre state: una copia in «Inviata» sul server e una copia nascosta nella tua posta in arrivo.':
            'Diese Liste ist das Tagebuch der App. Die echten E-Mails bleiben, wo sie immer waren: eine Kopie in «Gesendet» auf dem Server und eine Blindkopie in deinem Posteingang.',
        'Email del {data}': 'E-Mail vom {data}',
        'La mail come è partita': 'Die E-Mail, so wie sie rausging',
        '{data} alle {ora}': '{data} um {ora}',
        'prova su di te': 'Test an dich selbst',
        '<strong>non è partita</strong>': '<strong>sie ist nicht rausgegangen</strong>',
        'Ccn': 'Bcc',
        'la copia nascosta a te, il cliente non l’ha vista':
            'die Blindkopie an dich; der Kunde hat sie nicht gesehen',
        'Copia in': 'Kopie in',
        '«{dove}» sul server': '«{dove}» auf dem Server',
        'Testo': 'Text',
        'Di questa mail il testo non è stato registrato: è stata spedita prima che l’app cominciasse a tenerne copia.':
            'Der Text dieser E-Mail wurde nicht festgehalten: sie ging raus, bevor die App Kopien aufbewahrte.',
        'Tutte le email': 'Alle E-Mails',
        'Apri il PDF allegato': 'Angehängtes PDF öffnen',
        'Ops — Fatture': 'Hoppla — Rechnungen',
        'Ops, qualcosa è andato storto': 'Hoppla, etwas ist schiefgegangen',
        'L’app è viva, ma questa pagina ha avuto un problema. Non hai perso nulla: i tuoi dati e le fatture sono al sicuro.':
            'Die App lebt, aber diese Seite hatte ein Problem. Du hast nichts verloren: deine Daten und deine Rechnungen sind sicher.',
        'Cosa puoi fare adesso:': 'Was du jetzt tun kannst:',
        'Torna alla {dashboard} o alle {fatture}.':
            'Geh zurück zum {dashboard} oder zu den {fatture}.',
        'Dettaglio tecnico (utile se me lo mostri)':
            'Technisches Detail (nützlich, wenn du es mir zeigst)',
        'Pagina:': 'Seite:',
        'Il dettaglio completo è salvato in:': 'Das vollständige Detail liegt in:',
        'Torna alla Dashboard': 'Zurück zur Übersicht',
        'Verifica': 'Prüfung',
        'Verifica calcoli': 'Rechenprüfung',
        'Controllo completo del motore matematico e riconciliazione di tutte le fatture create con l’app.':
            'Eine vollständige Prüfung des Rechenwerks und ein Abgleich jeder mit der App erstellten Rechnung.',
        '<strong>Tutto corretto.</strong> {ok}/{tot} test di calcolo superati e {ric} fatture riconciliate senza anomalie.':
            '<strong>Alles korrekt.</strong> {ok}/{tot} Rechenprüfungen bestanden und {ric} Rechnungen ohne Auffälligkeiten abgeglichen.',
        '<strong>Attenzione:</strong> ci sono controlli non superati. Guarda i dettagli qui sotto in rosso.':
            '<strong>Achtung:</strong> einige Prüfungen sind nicht bestanden. Schau dir die roten Details unten an.',
        'Test del motore di calcolo': 'Prüfungen des Rechenwerks',
        '{ok} su {tot} superati — moltiplicazioni, arrotondamenti, formati importi, andata e ritorno.':
            '{ok} von {tot} bestanden — Multiplikationen, Rundungen, Betragsformate, hin und zurück.',
        'Riconciliazione fatture': 'Rechnungsabgleich',
        'Per ogni fattura creata con l’app: <em>somma delle righe = totale salvato = importo sul PDF</em>.':
            'Für jede mit der App erstellte Rechnung: <em>Summe der Zeilen = gespeicherte Summe = Betrag auf dem PDF</em>.',
        'Nota: la lettura del PDF non è disponibile; verifico comunque righe e totale salvato.':
            'Hinweis: das PDF lässt sich nicht lesen; Zeilen und gespeicherte Summe prüfe ich trotzdem.',
        '<strong>Fattura #{n}</strong> ({chi}):': '<strong>Rechnung #{n}</strong> ({chi}):',
        '{n} fatture controllate, tutti gli importi coincidono al centesimo.':
            '{n} Rechnungen geprüft, jeder Betrag stimmt auf den Rappen.',
        'Cosa garantisce tutto questo': 'Was das alles garantiert',
        'I calcoli usano <strong>centesimi interi</strong>: niente errori di arrotondamento.':
            'Gerechnet wird in <strong>ganzen Rappen</strong>: keine Rundungsfehler.',
        'Ogni fattura, appena creata, viene <strong>riletta dal file vero</strong> e confermata al centesimo prima di essere salvata.':
            'Jede Rechnung wird gleich nach dem Erstellen <strong>aus der echten Datei zurückgelesen</strong> und auf den Rappen genau bestätigt, bevor sie gespeichert wird.',
        'Se un importo non coincidesse, la fattura <strong>non verrebbe salvata</strong> e ti verrebbe detto perché.':
            'Stimmt ein Betrag nicht, <strong>wird die Rechnung nicht gespeichert</strong> und du erfährst, warum.',
        'Rilancia la verifica': 'Prüfung erneut starten',

        # --- le reti di sicurezza e il tempo passato ---
        'Copia fuori dal Mac': 'Kopie ausserhalb des Macs',
        'Nessuna copia fuori dal Mac: se il disco si rompe, le fatture se ne vanno con lui.':
            'Keine Kopie ausserhalb des Macs: Geht die Festplatte kaputt, gehen die Rechnungen mit.',
        "l'ultima è di {giorni} giorni fa": 'die letzte ist {giorni} Tage alt',
        'non ancora': 'noch nicht',
        'Se ne fa una da sola appena emetti la prima fattura.':
            'Eine entsteht von selbst, sobald du die erste Rechnung stellst.',
        'mai fatta': 'nie gemacht',
        'Nessuno zip nella cartella di destinazione.': 'Kein Zip im Zielordner.',
        '{nome} · {kb} KB · verificata alla creazione':
            '{nome} · {kb} KB · beim Erstellen geprüft',
        'Copie conservate': 'Aufbewahrte Kopien',
        'Le ultime 30, più la prima di ogni mese che non si cancella mai.':
            'Die letzten 30, dazu die erste jedes Monats, die nie gelöscht wird.',
        'Calendario': 'Kalender',
        'non collegato': 'nicht verbunden',
        'Le sessioni vanno registrate a mano finché manca l’indirizzo iCal.':
            'Sitzungen musst du von Hand erfassen, solange die iCal-Adresse fehlt.',
        'mai letto': 'nie gelesen',
        'Collegato, ma non ancora interrogato.': 'Verbunden, aber noch nicht abgefragt.',
        'Si rilegge da solo aprendo la pagina Crediti.':
            'Er liest sich neu ein, wenn du die Guthaben-Seite öffnest.',
        'Verifica dei calcoli': 'Rechenprüfung',
        'mai eseguita': 'nie ausgeführt',
        'Si lancia dalla pagina Verifica calcoli.':
            'Du startest sie auf der Seite Rechenprüfung.',
        '{esito} controlli': '{esito} Prüfungen',
        'Ultima {eta}.': 'Letzte {eta}.',
        'Estratto conto': 'Kontoauszug',
        'Scarica i movimenti dall’e-banking e mettili in «{cartella}».':
            'Lade die Bewegungen aus dem E-Banking und leg sie in «{cartella}» ab.',
        'fino al {data}': 'bis {data}',
        'Da lì in poi l’app non sa chi ti ha pagato: scaricane uno nuovo.':
            'Ab dann weiss die App nicht, wer dich bezahlt hat: lad einen neuen herunter.',
        'I versamenti fino a quella data sono stati esaminati.':
            'Die Zahlungen bis zu diesem Datum sind geprüft.',
        'Posta': 'E-Mail',
        'senza password': 'ohne Passwort',
        'Le fatture non possono partire finché manca in Impostazioni.':
            'Rechnungen können nicht rausgehen, solange es in den Einstellungen fehlt.',
        'configurata': 'eingerichtet',
        'Ultima mail partita {eta}. ': 'Letzte E-Mail ging {eta} raus. ',
        '{n} tentativi falliti in archivio.': '{n} fehlgeschlagene Versuche im Archiv.',
        'Nessun invio fallito.': 'Keine fehlgeschlagenen Sendungen.',
        'pochi minuti fa': 'vor ein paar Minuten',
        'un’ora fa': 'vor einer Stunde',
        '{n} ore fa': 'vor {n} Stunden',
        'ieri': 'gestern',
        '{n} giorni fa': 'vor {n} Tagen',
        'riga ricostruita dalla data segnata sulla fattura: destinatario e oggetto non erano stati registrati':
            'Zeile aus dem Datum auf der Rechnung rekonstruiert: Empfänger und Betreff waren nicht erfasst',

        # --- le famiglie di collaudi, sulla pagina Verifica ---
        'Lettura importi': 'Beträge lesen',
        'Quantità × prezzo': 'Menge × Preis',
        'Arrotondamento': 'Rundung',
        'Formato CHF': 'CHF-Format',
        'Formato fattura': 'Rechnungsformat',
        'Andata e ritorno': 'Hin und zurück',
        'Somma righe': 'Summe der Zeilen',
        'Coerenza interna': 'Innere Stimmigkeit',
        'Batteria dei collaudi': 'Prüfreihe',
        'Collaudi interrotti': 'Abgebrochene Prüfungen',
        'Registro d’avvio': 'Startprotokoll',
        "La seduta di {giorno} di {cliente} non è più sul calendario. L'hai disdetta?":
            'Die Einheit am {giorno} mit {cliente} steht nicht mehr im Kalender. Hast du sie abgesagt?',
        "La seduta di {giorno} di {cliente} sul calendario ora si chiama «{titolo}». L'hai disdetta, o era di qualcun altro?":
            'Die Einheit am {giorno} mit {cliente} heisst im Kalender jetzt «{titolo}». Hast du sie abgesagt, oder war sie von jemand anderem?',
        '{testo}: una seduta ha cambiato titolo sul calendario, da confermare in Crediti.':
            '{testo}: eine Einheit hat im Kalender den Titel geändert, in Guthaben zu bestätigen.',
        'Sono sparite {quante} sedute di {cliente}: le hai disdette tutte?':
            '{quante} Einheiten mit {cliente} fehlen im Kalender: hast du alle abgesagt?',
        "Non l'ho fatta": 'Hat nicht stattgefunden',
        'Tienila': 'Behalten',
        'Credito restituito: {quante} seduta/e.': 'Guthaben zurückgegeben: {quante} Einheit(en).',
        'Seduta confermata.': 'Einheit bestätigt.',
        'non fatta': 'nicht stattgefunden',
        'non fatte (credito restituito):': 'nicht stattgefunden (Guthaben zurück):',
        'Per un abbonamento servono il cliente e un servizio «ogni mese».':
            'Für ein Abo braucht es eine Kundin oder einen Kunden und eine Leistung «jeden Monat».',
        'Un abbonamento parte da un servizio «ogni mese»: il nome e il prezzo li prende da lì.':
            'Ein Abo beruht auf einer Leistung «jeden Monat»: Name und Preis kommen von dort.',
        'Rinnovo il': 'Verlängert sich am',
        'Primo mese': 'Erster Monat',
        'Periodo scritto come': 'Zeitraum geschrieben als',
        'con le date': 'mit Daten',
        'con il nome del mese': 'mit dem Monatsnamen',
        'La riga è il nome del servizio seguito dal periodo, nella lingua del cliente. L’importo è quello dell’ultima fattura di quel servizio a quel cliente, o il prezzo del servizio.':
            'Die Zeile ist der Name der Leistung mit dem Zeitraum, in der Sprache der Kundschaft. Der Betrag ist der der letzten Rechnung dieser Leistung an diese Person, sonst der Preis der Leistung.',
        'Sedute': 'Sitzungen',
        'Nel calendario si chiama': 'Name im Kalender',
        'Come compare nei titoli del tuo calendario. Più nomi separati da virgola, se divide le sedute con un’altra persona.':
            'Wie die Person in den Titeln deines Kalenders erscheint. Mehrere Namen mit Komma getrennt, wenn sie Sitzungen mit jemand anderem teilt.',
        'Si allena insieme a': 'Trainiert zusammen mit',
        '— nessuno —': '— niemand —',
        'Le sue sedute contano solo se c’è anche l’altra persona; se viene da sola, si scalano dalle sedute dell’altra.':
            'Die eigenen Sitzungen zählen nur, wenn die andere Person auch da ist; kommt sie allein, wird die Sitzung von den Sitzungen der anderen abgezogen.',
        'Paga con ordine permanente': 'Zahlt per Dauerauftrag',
        'ordine permanente': 'Dauerauftrag',
        'Cliente aggiornato, ma la parte «Sedute» è rimasta com’era: nel calendario avrebbe lo stesso nome di {altro}. Scrivi un nome che li distingua, per esempio «{proposta}».':
            'Kunde aktualisiert, aber der Teil «Sitzungen» ist unverändert: Im Kalender hätte die Person denselben Namen wie {altro}. Schreib einen Namen, der sie unterscheidet, zum Beispiel «{proposta}».',
        'Cliente aggiornato, ma la parte «Sedute» è rimasta com’era: nel calendario avrebbe lo stesso nome di {altro}. Scrivi un nome che li distingua.':
            'Kunde aktualisiert, aber der Teil «Sitzungen» ist unverändert: Im Kalender hätte die Person denselben Namen wie {altro}. Schreib einen Namen, der sie unterscheidet.',
        'I tuoi servizi': 'Deine Leistungen',
        'Nome, prezzo e sedute di quello che vendi. Diventano i pulsanti della nuova fattura, e da lì l’app conta le sedute e raggruppa il fatturato.':
            'Name, Preis und Sitzungen von dem, was du verkaufst. Sie werden zu den Schaltflächen der neuen Rechnung, und von dort zählt die App die Sitzungen und gruppiert den Umsatz.',
        'Aggiungi un servizio': 'Leistung hinzufügen',
        'Nessuna seduta da contare': 'Keine Sitzungen zu zählen',
        'Le sedute arrivano quando fatturi un servizio che le comprende.':
            'Sitzungen entstehen, wenn du eine Leistung verrechnest, die sie enthält.',
        'Vai ai servizi': 'Zu den Leistungen',
        '{usate} di {disponibili} usate': '{usate} von {disponibili} genutzt',
        '{nuove} del mese + {riportate} dal mese prima': '{nuove} diesen Monat + {riportate} vom Vormonat',
        '{n} in più': '{n} zusätzlich',
        'mese senza fattura': 'Monat ohne Rechnung',
        'scade il {data}': 'läuft ab am {data}',
        'scaduto il {data}, {n} non usate': 'abgelaufen am {data}, {n} nicht genutzt',
        'Mese di sedute {id}': 'Sitzungsmonat {id}',
        'in più': 'zusätzlich',
        'Sedute in più': 'Zusätzliche Sitzungen',
        'seduta': 'Sitzung',
        'sedute': 'Sitzungen',
        '{chi} — oltre quelle del mese': '{chi} — über die Sitzungen des Monats hinaus',
        'nel Cestino': 'im Papierkorb',
        'Buttata per rifarla? Rifai la fattura a questo cliente con lo stesso pacchetto: la nuova prende il suo posto e le sedute già fatte restano.':
            'Zum Neumachen gelöscht? Erstelle die Rechnung für diesen Kunden mit demselben Paket neu: Die neue tritt an ihre Stelle und die bereits gemachten Sitzungen bleiben.',
        'Il pacchetto {pid} di questa fattura era stato tolto e non torna da solo: le sedute già fatte sono state spostate. Controlla i crediti di {cliente} nella pagina Crediti.':
            'Das Paket {pid} dieser Rechnung wurde entfernt und kommt nicht von selbst zurück: Die bereits gemachten Sitzungen wurden verschoben. Prüfe die Guthaben von {cliente} auf der Seite Guthaben.',
        'Togliere il pacchetto {pid}? Smette di contare crediti. Le sedute già fatte restano registrate. Se vuoi rifare la fattura, non toglierlo: rifalla e basta.':
            'Paket {pid} entfernen? Es zählt keine Guthaben mehr. Bereits gemachte Sitzungen bleiben erfasst. Wenn du die Rechnung neu machen willst, entferne es nicht: Mach sie einfach neu.',
        'Non è un pacchetto':
            'Kein Paket',
        'Usalo se questa fattura pagava sedute già fatte e non un pacchetto nuovo.':
            'Verwende das, wenn diese Rechnung bereits gemachte Sitzungen bezahlt hat und kein neues Paket.',
        'La fattura #{n} non è un pacchetto nuovo (per esempio sedute in più già fatte)? Chiudendola non aprirà il prossimo pacchetto: quando finisce questo, l’app ti chiederà di fatturarlo. La fattura resta com’è.':
            'Ist die Rechnung #{n} kein neues Paket (zum Beispiel zusätzliche, bereits gemachte Sitzungen)? Geschlossen öffnet sie das nächste Paket nicht: Wenn dieses endet, fragt dich die App nach der Rechnung dafür. Die Rechnung bleibt, wie sie ist.',
        'Fattura in attesa inesistente.':
            'Diese wartende Rechnung gibt es nicht.',
        'Fattura #{n} chiusa: non aprirà un pacchetto. Quando finisce il pacchetto in corso, l’app ti chiederà la fattura del prossimo.':
            'Rechnung #{n} geschlossen: Sie öffnet kein Paket. Wenn das laufende Paket endet, fragt dich die App nach der nächsten Rechnung.',
        'Chiuso':
            'Geschlossen',
        'non si rinnova (dal {data})':
            'wird nicht erneuert (seit {data})',
        'Non rinnovare':
            'Nicht erneuern',
        'Riattiva avviso':
            'Hinweis wieder einschalten',
        'Per un pacchetto finito che non rifarai: smette di chiederti la fattura.':
            'Für ein aufgebrauchtes Paket, das du nicht mehr verkaufst: fragt nicht mehr nach der Rechnung.',
        'Il pacchetto {pid} non verrà rifatto (per esempio era una seduta unica)? L’app smette di chiederti la fattura qui e in Dashboard. Non si cancella niente, e se il cliente torna la seduta nuova ti chiederà la fattura come sempre.':
            'Das Paket {pid} wird nicht erneuert (zum Beispiel war es eine einmalige Einheit)? Die App fragt hier und im Dashboard nicht mehr nach der Rechnung. Es wird nichts gelöscht, und kommt der Kunde wieder, fragt die neue Einheit wie immer nach der Rechnung.',
        'Il pacchetto {pid} ha ancora sedute: si può chiudere solo quando è finito.':
            'Das Paket {pid} hat noch Einheiten: es kann erst geschlossen werden, wenn es aufgebraucht ist.',
        'Pacchetto {pid}: avviso riattivato. Se è finito, l’app ti chiederà di nuovo la fattura.':
            'Paket {pid}: Hinweis wieder eingeschaltet. Ist es aufgebraucht, fragt die App wieder nach der Rechnung.',
        'Pacchetto {pid} chiuso: l’app non ti chiederà più di rifarlo. Se il cliente torna, la seduta nuova ti chiederà la fattura come sempre.':
            'Paket {pid} geschlossen: die App fragt nicht mehr, es neu zu verkaufen. Kommt der Kunde wieder, fragt die neue Einheit wie immer nach der Rechnung.',
        'Togli pacchetto':
            'Paket entfernen',
        'Pacchetto {pid} tolto: non conta più crediti. Sedute già fatte, che restano registrate: {n}.':
            'Paket {pid} entfernt: Es zählt keine Guthaben mehr. Bereits gemachte Sitzungen, die erfasst bleiben: {n}.',
        'Si può togliere solo il pacchetto di una fattura nel Cestino.':
            'Nur das Paket einer Rechnung im Papierkorb kann entfernt werden.',
        'Sedute di {nome} dal {dal} al {al}: {sedute}.': 'Sitzungen von {nome} vom {dal} bis {al}: {sedute}.',
        'Sedute dai servizi': 'Sitzungen aus Leistungen',
        'Sedute non fatte': 'Nicht durchgeführte Sitzungen',
        'Aperto il pacchetto {pid} per {nome}: {crediti} sedute disponibili.':
            'Paket {pid} für {nome} eröffnet: {crediti} Sitzungen verfügbar.',
        'Collegata al pacchetto {pid} di {nome}, che ha ancora {rimasti} sedute.':
            'Mit Paket {pid} von {nome} verknüpft, das noch {rimasti} Sitzungen hat.',
        '{nome} ha ancora sedute sul pacchetto {pid}: questa fattura resta in attesa e aprirà il pacchetto successivo alla prima seduta utile.':
            '{nome} hat noch Sitzungen auf Paket {pid}: diese Rechnung wartet und öffnet das nächste Paket bei der ersten passenden Sitzung.',
        '{nome} ha altre fatture più vecchie in attesa: questa aprirà il pacchetto successivo al suo turno.':
            '{nome} hat noch ältere Rechnungen in Warteschlange: diese eröffnet das nächste Paket, wenn sie an der Reihe ist.',
        'Nel calendario «{nome}» è anche il nome di un altro cliente: scrivi nella scheda del cliente come compare nel calendario, per esempio «{nome} R.».':
            'Im Kalender ist «{nome}» auch der Name einer anderen Person: schreib in der Kundenkarte, wie sie im Kalender heisst, zum Beispiel «{nome} R.».',
        'Non sono riuscito ad aggiornare le sedute per questa fattura: controlla la pagina Crediti.':
            'Ich konnte die Sitzungen für diese Rechnung nicht aktualisieren: schau auf der Seite Guthaben nach.',
        'Collegata al pacchetto {pid} di {nome}: paga {sedute} sedute, e quelle già fatte in più ({extra}) passano al pacchetto {nuovo}.':
            'Mit Paket {pid} von {nome} verknüpft: sie bezahlt {sedute} Sitzungen, und die schon gemachten zusätzlichen Sitzungen ({extra}) gehen in Paket {nuovo}.',
        'Migrazione dei servizi': 'Übernahme der Leistungen',
        'da riprovare': 'wird wiederholt',
        'Aggiornamento dei servizi non riuscito': 'Aktualisierung der Leistungen fehlgeschlagen',
        'L’app riprova da sola al prossimo avvio. Il dettaglio è in data/error.log.':
            'Die App versucht es beim nächsten Start von selbst noch einmal. Die Details stehen in data/error.log.',
        'Righe senza servizio': 'Zeilen ohne Leistung',
        'Righe di fatture vecchie che l’app non ha saputo collegare a un servizio. Scegli una volta: poi Performance le conta al posto giusto. Quelle che lasci su «Scegli…» restano qui per la prossima volta.':
            'Zeilen alter Rechnungen, die die App keiner Leistung zuordnen konnte. Wähle einmal: danach zählt Performance sie am richtigen Ort. Was auf «Auswählen…» bleibt, steht beim nächsten Mal wieder hier.',
        'Testo della riga': 'Zeilentext',
        'Righe': 'Zeilen',
        'Servizio di «{testo}»': 'Leistung für «{testo}»',
        'Scegli…': 'Auswählen…',
        'non lo vendi più': 'nicht mehr im Angebot',
        'Nessun servizio': 'Keine Leistung',
        'Nuovo servizio con questo nome…': 'Neue Leistung mit diesem Namen…',
        'Tutte le righe hanno il loro servizio. Qui non resta niente da fare.':
            'Alle Zeilen haben ihre Leistung. Hier gibt es nichts mehr zu tun.',
        'Fatto': 'Fertig',
        'Un testo di righe vecchie non ha ancora un servizio.': 'Ein Text alter Zeilen hat noch keine Leistung.',
        '{n} testi di righe vecchie non hanno ancora un servizio.': '{n} Texte alter Zeilen haben noch keine Leistung.',
        'Sistemali': 'Ordne sie zu',
        'Righe sistemate: {n}.': 'Zeilen zugeordnet: {n}.',
        '«{nome}» salvato e collegato alle sue righe.': '«{nome}» gespeichert und seinen Zeilen zugeordnet.',
        'Aggiungi i tuoi servizi': 'Leistungen hinzufügen',
        'Quello che vendi. Il nome di un servizio è anche il testo della sua riga in fattura.':
            'Was du verkaufst. Der Name einer Leistung ist auch der Text ihrer Rechnungszeile.',
        'Ancora nessun servizio. Scrivi il primo qui sotto: diventa un pulsante della nuova fattura.':
            'Noch keine Leistungen. Schreib die erste hier unten: Sie wird ein Knopf auf der neuen Rechnung.',
        '+ Nuovo servizio': '+ Neue Leistung',
        'Non lo vendo più': 'Verkaufe ich nicht mehr',
        'Non li vendi più': 'Nicht mehr im Angebot',
        'Lo vendo di nuovo': 'Verkaufe ich wieder',
        'Come si chiama?': 'Wie heisst sie?',
        'Quanto costa?': 'Was kostet sie?',
        'Il prezzo scritto sopra è': 'Der Preis oben gilt',
        'di tutte le sedute insieme': 'für alle Sitzungen zusammen',
        'di ogni seduta': 'für jede Sitzung',
        'Si paga': 'Bezahlt wird',
        'Una volta': 'Einmal',
        'Ogni mese': 'Jeden Monat',
        'Comprende sedute?': 'Mit Sitzungen?',
        'No': 'Nein',
        'Sì': 'Ja',
        'Quante sedute': 'Wie viele Sitzungen',
        'al mese': 'pro Monat',
        'Le sedute scadono?': 'Verfallen die Sitzungen?',
        'Mai': 'Nie',
        'Dopo': 'Nach',
        'Quanti mesi': 'Wie viele Monate',
        'mesi': 'Monaten',
        'Le sedute non usate': 'Nicht genutzte Sitzungen',
        'Si perdono': 'verfallen',
        'Passano al mese dopo': 'gehen in den nächsten Monat über',
        'Al massimo': 'Höchstens',
        'Quante al massimo in un mese': 'Wie viele höchstens in einem Monat',
        'in un mese': 'in einem Monat',
        'Questo servizio è già in qualche fattura: cambiare prezzo o sedute vale per le fatture nuove, non per quelle già fatte.':
            'Diese Leistung steht schon auf Rechnungen: Preis oder Sitzungen zu ändern gilt für neue Rechnungen, nicht für die bereits erstellten.',
        '«{nome}» salvato.': '«{nome}» gespeichert.',
        'Non posso rimetterlo in vendita: un altro servizio in vendita ha già lo stesso nome.':
            'Ich kann sie nicht wieder anbieten: Eine andere angebotene Leistung hat schon denselben Namen.',
        'Di nuovo in vendita: il pulsante torna nella nuova fattura.':
            'Wieder im Angebot: Der Knopf ist zurück auf der neuen Rechnung.',
        'Tolto dai pulsanti della fattura. Le fatture già fatte non cambiano.':
            'Von den Rechnungsknöpfen entfernt. Bereits erstellte Rechnungen ändern sich nicht.',
        'Scrivi come si chiama il servizio.': 'Schreib, wie die Leistung heisst.',
        'C’è già un servizio che si chiama «{nome}».': 'Es gibt schon eine Leistung namens «{nome}».',
        'Scrivi quanto costa il servizio.': 'Schreib, was die Leistung kostet.',
        'Il prezzo «{prezzo}» non si capisce: scrivilo per esempio 110.-':
            'Der Preis «{prezzo}» ist unklar: schreib ihn zum Beispiel als 110.-',
        'Le sedute vanno da 1 a 99.': 'Sitzungen gehen von 1 bis 99.',
        'I mesi di scadenza vanno da 1 a 60.': 'Die Monate bis zum Ablauf gehen von 1 bis 60.',
        'Il massimo non può essere minore delle sedute del mese ({sedute}).':
            'Das Maximum darf nicht kleiner sein als die Sitzungen pro Monat ({sedute}).',
        '1 seduta': '1 Sitzung',
        '{n} sedute': '{n} Sitzungen',
        '1 mese': '1 Monat',
        '{n} mesi': '{n} Monate',
        'manca il prezzo': 'Preis fehlt',
        'Manca il prezzo.': 'Preis fehlt.',
        '{prezzo} al mese': '{prezzo} pro Monat',
        '{prezzo} al mese.': '{prezzo} pro Monat.',
        '{prezzo}, una volta.': '{prezzo}, einmalig.',
        '{prezzo} a seduta.': '{prezzo} pro Sitzung.',
        '{sedute} al mese': '{sedute} pro Monat',
        '{sedute}, da usare entro {mesi}.': '{sedute}, gültig für {mesi}.',
        '{sedute}, senza scadenza.': '{sedute}, ohne Ablaufdatum.',
        'Ogni mese {sedute}; quelle non usate passano al mese dopo, ma in un mese non se ne possono avere più di {massimo}.':
            'Jeden Monat {sedute}; nicht genutzte gehen in den nächsten Monat über, aber mehr als {massimo} kann man in einem Monat nicht haben.',
        'Ogni mese {sedute}; quelle non usate si perdono.': 'Jeden Monat {sedute}; nicht genutzte verfallen.',
        'Oggetto email': 'E-Mail-Betreff',
        'Email formattata': 'Formatierte E-Mail',
        'Intestazione fattura': 'Rechnungskopf',
        'Marchio': 'Logo',
        'Servizi': 'Dienstleistungen',
        'Icone': 'Symbole',
        'Menu': 'Menü',
        'Finestra stretta': 'Schmales Fenster',
        'Cruscotto': 'Übersichtsfelder',
        'Incassi': 'Eingänge',
        'Intestatario': 'Rechnungsempfänger',

        # --- il perche' di una copia di sicurezza ---
        'all’avvio dell’app': 'beim Start der App',
        'chiesta a mano': 'von Hand angefordert',
        'prima di reimportare lo storico': 'vor dem Neuimport des Archivs',
        'prima di ripristinare una fattura': 'vor dem Wiederherstellen einer Rechnung',
        'prima di eliminare la #{n}': 'vor dem Löschen von #{n}',

        # --- la Dashboard rifatta: saluto, mese su mese, attività ---
        'Ciao {nome}': 'Hallo {nome}',
        'Ciao': 'Hallo',
        'Ecco come vanno le cose oggi, {giorno} {n} {mese}.':
            'So stehen die Dinge heute, {giorno}, {n}. {mese}.',
        'Questo mese': 'Diesen Monat',
        'su {mese}': 'gegenüber {mese}',
        'a {mese} non c’era niente con cui confrontarlo':
            'im {mese} gab es nichts zum Vergleichen',
        'Attività recenti': 'Letzte Aktivitäten',
        'Il tuo nome': 'Dein Vorname',
        'Il tuo cognome': 'Dein Nachname',
        'Servono solo perché l’app sappia come chiamarti. Sulle fatture va il nome dell’attività, qui sotto.':
            'Sie sind nur dafür da, dass die App weiss, wie sie dich ansprechen soll. Auf die Rechnungen kommt der Name der Tätigkeit, weiter unten.',
        'La frase sull’ordine permanente la scrive l’app da sé, già tradotta, ai clienti con la spunta «Abbonamento mensile» nella loro scheda: se la riscrivi anche qui, la mail la dirà due volte.':
            'Den Satz zum Dauerauftrag schreibt die App von selbst, bereits übersetzt, bei Kundinnen und Kunden mit dem Häkchen «Monatsabo» in ihrer Karte: schreibst du ihn auch hier, steht er zweimal in der E-Mail.',

        # --- il pacchetto per la commercialista ---
        'Registro fatture':
            'Rechnungsregister',
        'Registro fatture {anno}':
            'Rechnungsregister {anno}',
        'Generato il {data} — importi in CHF':
            'Erstellt am {data} — Beträge in CHF',
        'Importo CHF':
            'Betrag CHF',
        'importo da verificare':
            'Betrag zu prüfen',
        'Controllo (calcolo interno esatto):':
            'Kontrolle (exakte interne Berechnung):',
        'Riepilogo mensile':
            'Monatsübersicht',
        'Riepilogo mensile {anno}':
            'Monatsübersicht {anno}',
        'Mese':
            'Monat',
        'Fatturato CHF':
            'Umsatz CHF',
        'N. fatture':
            'Anz. Rechnungen',
        'Trimestre':
            'Quartal',
        'Per cliente':
            'Nach Kunde',
        'Fatturato per cliente {anno}':
            'Umsatz nach Kunde {anno}',
        'Riepilogo fatture {anno} — per {nome} ({citta})':
            'Rechnungsübersicht {anno} — für {nome} ({citta})',
        'Generato il {data} — UID {uid} — IBAN {iban}':
            'Erstellt am {data} — UID {uid} — IBAN {iban}',

        # --- i modelli della mail, uno per lingua ---
        'I modelli della mail':
            'Die E-Mail-Vorlagen',
        'Per tutti':
            'Für alle',
        'Come ti firmi':
            'Deine Signatur',
        'Il testo delle mail lo scrivi tu, quindi l’app non può tradurlo: sono parole tue. Puoi però scriverne una versione per lingua, e l’app userà quella della lingua del cliente — è lui che la legge. Dove non scrivi niente vale quella «per tutti».':
            'Den Text der E-Mails schreibst du selbst, deshalb kann die App ihn nicht übersetzen: das sind deine Worte. Du kannst aber eine Fassung pro Sprache schreiben, und die App nimmt die Sprache der Kundin oder des Kunden — die lesen sie ja. Wo du nichts schreibst, gilt die Fassung «für alle».',
        'Come è fatta la mail. {firma} è il posto della tua firma, che si scrive una volta sola qui sotto e non cambia mai lingua.':
            'Wie die E-Mail aufgebaut ist. {firma} ist der Platz deiner Signatur: du schreibst sie unten einmal, und sie wechselt nie die Sprache.',
        'Le due righe si alternano da sole: a chi paga con ordine permanente va {riga_abbonamento}, a tutti gli altri la richiesta di pagare col codice QR — ma solo sulle fatture che il codice ce l’hanno davvero.':
            'Die beiden Zeilen wechseln sich von selbst ab: Wer per Dauerauftrag zahlt, '
            'bekommt {riga_abbonamento}, alle anderen die Bitte, mit dem QR-Code zu '
            'zahlen — aber nur auf Rechnungen, die wirklich einen haben.',
        'Nome, titolo, recapiti: va in fondo a ogni mail, al posto di {firma}. Sta fuori dai modelli e non si traduce, così un numero di telefono resta uno solo anche se un giorno scrivi i modelli in tre lingue.':
            'Name, Titel, Kontakte: steht am Ende jeder E-Mail, anstelle von {firma}. Sie liegt ausserhalb der Vorlagen und wird nie übersetzt, damit eine Telefonnummer eine einzige bleibt, auch wenn du die Vorlagen eines Tages in drei Sprachen schreibst.',

        'Lingua del pacchetto':
            'Sprache des Pakets',
        'come l’app':
            'wie die App',
        'Il registro e il riepilogo li legge chi tiene la tua contabilità, non tu: se usi l’app in una lingua e lei ne legge un’altra, scegli la sua. Gli importi non cambiano mai.':
            'Das Register und die Übersicht liest, wer deine Buchhaltung führt, nicht du: Wenn du die App in einer Sprache nutzt und dort eine andere gelesen wird, wähle jene. Die Beträge ändern sich nie.',

        'Altro': 'Sonstiges',
        'Non dettagliato': 'Ohne Aufstellung',

        'prima di aggiornare il programma': 'vor dem Aktualisieren des Programms',


        # report del mese
        'Report del mese':
            'Monatsbericht',
        'Sedute fatte nel mese e crediti che restano oggi. Il report guarda soltanto: non cambia né il calendario né i crediti.':
            'Im Monat absolvierte Sitzungen und heute verbleibendes Guthaben. Der Bericht schaut nur: Er ändert weder den Kalender noch das Guthaben.',
        '← Mese prima':
            '← Vormonat',
        'Mese dopo →':
            'Nächster Monat →',
        'Torna ai Crediti':
            'Zurück zum Guthaben',
        'Da fatturare presto':
            'Bald in Rechnung stellen',
        '{rimasti} crediti rimasti':
            '{rimasti} Guthaben übrig',
        '{cliente}: {rimasti} crediti rimasti':
            '{cliente}: {rimasti} Guthaben übrig',
        'Nessuno: tutti hanno ancora più di 2 crediti.':
            'Niemand: Alle haben noch mehr als 2 Guthaben.',
        'Anomalie':
            'Unstimmigkeiten',
        'Nessuna: tutto torna.':
            'Keine: Alles stimmt.',
        'Tutti i clienti':
            'Alle Kunden',
        'Sedute nel mese':
            'Sitzungen im Monat',
        'Crediti rimasti':
            'Verbleibendes Guthaben',
        'Ultima seduta':
            'Letzte Sitzung',
        'Nessun cliente con un pacchetto.':
            'Kein Kunde mit einem Paket.',
        'Per email':
            'Per E-Mail',
        "Parte la prima volta che apri l'app nel mese nuovo: se il primo è spenta, arriva il giorno in cui la riapri.":
            'Er geht beim ersten Öffnen der App im neuen Monat raus: Ist sie am Ersten geschlossen, kommt er an dem Tag, an dem du sie wieder öffnest.',
        'Mandamelo adesso':
            'Schick ihn mir jetzt',
        'Per ricevere il report per email serve la posta: si configura in Impostazioni.':
            'Um den Bericht per E-Mail zu erhalten, richte die E-Mail in den Einstellungen ein.',
        'Vai alle Impostazioni':
            'Zu den Einstellungen',
        'Report mandato a {indirizzo}.':
            'Bericht an {indirizzo} gesendet.',
        'Report non mandato: {motivo}':
            'Bericht nicht gesendet: {motivo}',
        'la posta non è ancora configurata in Impostazioni.':
            'die E-Mail ist in den Einstellungen noch nicht eingerichtet.',
        'Report crediti: {mese}':
            'Guthaben-Bericht: {mese}',
        '{cliente}: {sedute} sedute nel mese, {rimasti} crediti rimasti, ultima seduta {ultima}':
            '{cliente}: {sedute} Sitzungen im Monat, {rimasti} Guthaben übrig, letzte Sitzung {ultima}',
        "Report fatto dall'app: non ha cambiato niente, né nel calendario né nei crediti.":
            'Bericht von der App erstellt: Sie hat nichts geändert, weder im Kalender noch beim Guthaben.',
        '{testo}: crediti sotto zero ({quanti}). Controlla le sedute del pacchetto.':
            '{testo}: Guthaben unter null ({quanti}). Prüfe die Sitzungen des Pakets.',
        '{testo}: {quanti} seduta/e sparite dal calendario, da confermare in Crediti.':
            '{testo}: {quanti} Sitzung(en) aus dem Kalender verschwunden, im Guthaben bestätigen.',
        '«{testo}»: seduta senza pacchetto né abbonamento, non è stata scalata.':
            '«{testo}»: Sitzung ohne Paket oder Abo, sie wurde nicht abgezogen.',
        '«{testo}»: nessun cliente riconosciuto nel titolo. Correggi il nome nel calendario o nella scheda del cliente.':
            '«{testo}»: Kein Kunde im Titel erkannt. Korrigiere den Namen im Kalender oder in der Kundenkarte.',
        'Il primo di ogni mese preparami il report del mese scorso':
            'Bereite mir am Ersten jedes Monats den Bericht des Vormonats vor',
        'Arriva a {indirizzo}.':
            'Er geht an {indirizzo}.',
        'In una cartella':
            'In einem Ordner',
        'Una nota Markdown al mese, per esempio nel tuo vault di Obsidian. Lascia vuoto per non salvarla.':
            'Eine Markdown-Notiz pro Monat, zum Beispiel in deinem Obsidian-Vault. Leer lassen, um sie nicht zu speichern.',
        'Cartella':
            'Ordner',
        'Salvalo adesso nella cartella':
            'Jetzt im Ordner speichern',
        'Questa cartella non esiste: {cartella}':
            'Dieser Ordner existiert nicht: {cartella}',
        'Ogni mese salvo il report anche in {cartella}.':
            'Jeden Monat speichere ich den Bericht auch in {cartella}.',
        'Il report non si salva più in una cartella.':
            'Der Bericht wird nicht mehr in einem Ordner gespeichert.',
        'Report salvato in {percorso}.':
            'Bericht gespeichert in {percorso}.',
        'Report non salvato: {motivo}':
            'Bericht nicht gespeichert: {motivo}',
        'la cartella {cartella} non esiste più.':
            'der Ordner {cartella} existiert nicht mehr.',
        'Ti preparo il report dei crediti il primo di ogni mese.':
            'Ich bereite dir den Guthaben-Bericht am Ersten jedes Monats vor.',
        'Report mensile spento.':
            'Monatsbericht ausgeschaltet.',
    },
}

# ---------------------------------------------------------------------------
# I DOCUMENTI. Dizionario a parte, non per ordine ma per una differenza vera:
# qui non si parla a chi usa l'app, si parla al suo CLIENTE. Il tedesco della
# fattura da' del Lei; quello dei menu da' del tu. Tenerli insieme vorrebbe
# dire scegliere quale dei due sbagliare.
# ---------------------------------------------------------------------------

DOCUMENTI = {
    'en': {
        # --- la fattura ---
        'QUANTITÀ': 'QUANTITY',
        'DESCRIZIONE': 'DESCRIPTION',
        'PREZZO UNITARIO': 'UNIT PRICE',
        'TOTALE': 'TOTAL',
        'TOTALE DA PAGARE': 'TOTAL DUE',
        'Sconto': 'Discount',
        'Condizioni': 'Terms',
        'Grazie per aver scelto {nome}!': 'Thanks for choosing {nome}!',
        'Pagabile entro 30 giorni netti a:': 'Payable within 30 days net to:',
        # --- il foglio della QR-fattura ---
        'Fattura {n} del {d}': 'Invoice {n} of {d}',
        'Da staccare e usare per il pagamento.':
            'Detach and use for payment.',
        # --- la mail ---
        'In allegato la fattura di questo mese per {servizio}.':
            "Please find attached this month's invoice for {servizio}.",
        'In allegato la Sua fattura per {servizio}.':
            'Please find attached your invoice for {servizio}.',
        'In allegato la fattura di questo mese.':
            "Please find attached this month's invoice.",
        'In allegato la Sua fattura.': 'Please find attached your invoice.',
        'In allegato {quante} fatture.': 'Attached are {quante} invoices.',
        'Se ha già pagato questo mese con l\'ordine permanente, può semplicemente '
        'tenere il documento allegato per i Suoi archivi.\n':
            "If you have already completed this month's payment by standing order, "
            'you can simply keep the attached document for your records.\n',
        'Per il pagamento La preghiamo di usare soltanto il codice QR in fondo '
        'alla fattura: porta con sé il riferimento, così il Suo versamento '
        'viene abbinato subito a questa fattura.\n':
            'For payment, please use only the QR code at the foot of the invoice: '
            'it carries the reference, so your payment is matched to this invoice '
            'straight away.\n',
        'due': 'two', 'tre': 'three', 'quattro': 'four',
        'cinque': 'five', 'sei': 'six',
    },
    'de': {
        'Sconto': 'Rabatt',
        # --- die Rechnung ---
        'QUANTITÀ': 'MENGE',
        'DESCRIZIONE': 'BESCHREIBUNG',
        'PREZZO UNITARIO': 'EINZELPREIS',
        'TOTALE': 'TOTAL',
        'TOTALE DA PAGARE': 'ZU BEZAHLEN',
        'Condizioni': 'Bedingungen',
        'Grazie per aver scelto {nome}!':
            'Vielen Dank, dass Sie sich für {nome} entschieden haben!',
        'Pagabile entro 30 giorni netti a:': 'Zahlbar innert 30 Tagen netto an:',
        # --- das Blatt der QR-Rechnung ---
        'Fattura {n} del {d}': 'Rechnung {n} vom {d}',
        'Da staccare e usare per il pagamento.':
            'Abtrennen und für die Zahlung verwenden.',
        # --- die E-Mail ---
        'In allegato la fattura di questo mese per {servizio}.':
            'Anbei die Rechnung dieses Monats für {servizio}.',
        'In allegato la Sua fattura per {servizio}.':
            'Anbei Ihre Rechnung für {servizio}.',
        'In allegato la fattura di questo mese.': 'Anbei die Rechnung dieses Monats.',
        'In allegato la Sua fattura.': 'Anbei Ihre Rechnung.',
        'In allegato {quante} fatture.': 'Anbei {quante} Rechnungen.',
        'Se ha già pagato questo mese con l\'ordine permanente, può semplicemente '
        'tenere il documento allegato per i Suoi archivi.\n':
            'Falls Sie die Zahlung dieses Monats bereits per Dauerauftrag geleistet '
            'haben, können Sie das beiliegende Dokument einfach für Ihre Unterlagen '
            'behalten.\n',
        'Per il pagamento La preghiamo di usare soltanto il codice QR in fondo '
        'alla fattura: porta con sé il riferimento, così il Suo versamento '
        'viene abbinato subito a questa fattura.\n':
            'Für die Zahlung verwenden Sie bitte ausschliesslich den QR-Code am '
            'Ende der Rechnung: Er enthält die Referenz, so wird Ihre Zahlung '
            'sofort dieser Rechnung zugeordnet.\n',
        'due': 'zwei', 'tre': 'drei', 'quattro': 'vier',
        'cinque': 'fünf', 'sei': 'sechs',
    },
}

# I mesi come li scrive la mail nell'oggetto. Non passano dal dizionario
# perche' qui conta la POSIZIONE (il mese numero 8), non una frase.
MESI_DOC = {
    'it': ('Gennaio', 'Febbraio', 'Marzo', 'Aprile', 'Maggio', 'Giugno', 'Luglio',
           'Agosto', 'Settembre', 'Ottobre', 'Novembre', 'Dicembre'),
    'en': ('January', 'February', 'March', 'April', 'May', 'June', 'July',
           'August', 'September', 'October', 'November', 'December'),
    'de': ('Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli',
           'August', 'September', 'Oktober', 'November', 'Dezember'),
}


# Il ripiego dei DOCUMENTI non e' quello dell'app. Chi non ha mai scelto una
# lingua per un cliente riceve documenti in inglese, che e' come sono sempre
# usciti: un ripiego che cambia le fatture gia' spedite non e' un ripiego.
PREDEFINITA_DOC = 'en'


def normalizza_doc(codice):
    """La lingua di un documento. Se non si sa, inglese."""
    return codice if codice in CODICI else PREDEFINITA_DOC


def t_doc(frase, lingua=None):
    """La frase di un documento nella lingua del CLIENTE, non dell'app."""
    lingua = normalizza_doc(lingua)
    if lingua == PREDEFINITA:
        return frase
    return DOCUMENTI.get(lingua, {}).get(frase, frase)


MESI_APP = {
    'it': tuple(m.lower() for m in MESI_DOC['it']),
    'en': MESI_DOC['en'],
    'de': MESI_DOC['de'],
}


# I giorni per esteso. Quelli corti ('lun', 'mar') stanno gia' nel
# dizionario e servono all'Agenda; qui servono interi, perche' «martedi' 25
# agosto» si legge e «mar 25.08.2026» si decifra.
GIORNI_APP = {
    'it': ('lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica'),
    'en': ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'),
    'de': ('Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'),
}


def in_frase(testo, lingua=None):
    """Un titolo infilato dentro una frase piu' lunga.

    Italiano e inglese vogliono la minuscola («manca ancora: il tuo logo»),
    il tedesco no, perche' li' i nomi la maiuscola ce l'hanno per legge.
    Si abbassa solo la PRIMA lettera: abbassare tutto rovinerebbe le sigle.
    """
    if not testo or normalizza(lingua) == 'de':
        return testo
    if len(testo) > 1 and testo[1].isupper():      # IBAN, UID: sono sigle
        return testo
    return testo[0].lower() + testo[1:]


def giorni_app(lingua=None):
    """I sette giorni per esteso, nella lingua dell'app."""
    return GIORNI_APP[normalizza(lingua)]


def mesi_app(lingua=None):
    """I dodici nomi di mese nella lingua dell'APP, pronti per una frase."""
    return MESI_APP[normalizza(lingua)]


def mesi_doc(lingua=None):
    """I dodici nomi di mese nella lingua del cliente."""
    return MESI_DOC[normalizza_doc(lingua)]


def mesi_elenco(lingua=None):
    """I dodici mesi nella lingua dell'APP, come voci di un elenco.

    Diversi da mesi_app(): quelli vanno dentro una frase e in italiano sono
    minuscoli, questi sono etichette per conto loro e vogliono la maiuscola.
    """
    return MESI_DOC[normalizza(lingua)]


def mancanti_doc(lingua):
    """Le frasi di documento che questa lingua non ha. Serve al collaudo."""
    fatte = set(DOCUMENTI.get(lingua, {}))
    return sorted(f for f in TUTTE_DOC if f not in fatte)


# L'italiano non ha un dizionario: e' lui la chiave. Questo e' l'elenco di
# tutte le frasi note, che serve al collaudo per dire quali mancano altrove.
TUTTE = sorted(set(TESTI['en']) | set(TESTI['de']))

TUTTE_DOC = sorted(set(DOCUMENTI['en']) | set(DOCUMENTI['de']))
