# -*- coding: utf-8 -*-
"""Database SQLite dell'app fatture."""
import os
import sqlite3
import datetime

from . import desktop

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Il database vero. Si può puntare a una COPIA con la variabile FATTURE_DB:
# serve per provare modifiche senza mai toccare i dati reali.


def env(nome, vecchio=None):
    """Una variabile d'ambiente, accettando anche il vecchio nome.

    Le variabili si chiamavano FATTURE_*, come le cartelle si chiamavano in
    italiano. Il vecchio nome continua a funzionare: chi ha uno script di prova
    che lo usa non se lo ritrova rotto da un aggiornamento.
    """
    return os.environ.get(nome) or (os.environ.get(vecchio) if vecchio else None)


DB_PATH = env('INVOICE_DB', 'FATTURE_DB') or os.path.join(APP_DIR, 'data', 'fatture.db')

# --- le quattro cartelle dei dati -------------------------------------------
# Stavano scritte in tre file diversi, ognuno con la sua copia della stringa.
# Adesso stanno qui, una volta sola: chi le rinomina non ne dimentica una.
DIR_FATTURE = env('INVOICE_DIR', 'FATTURE_DIR') or os.path.join(APP_DIR, 'Invoices')
DIR_ESPORTI = os.path.join(APP_DIR, 'Exports')
DIR_CESTINO = os.path.join(APP_DIR, 'Trash')
DIR_ESTRATTI = (env('INVOICE_STATEMENTS', 'FATTURE_ESTRATTI')
                or os.path.join(APP_DIR, 'Bank statements'))

# Come si chiamavano prima. Chi aggiorna da una versione italiana se le ritrova
# rinominate, non ricreate vuote accanto alle sue con i documenti nell'altra.
RINOMINATE = (('Fatture', 'Invoices'), ('Esporti', 'Exports'),
              ('Cestino', 'Trash'), ('Estratti conto', 'Bank statements'))


def migra_cartelle(base=None):
    """Rinomina le cartelle dei dati rimaste col nome vecchio.

    Va chiamata PRIMA che qualcuno crei le nuove, se no la cartella nuova
    esiste gia' vuota e i documenti restano nella vecchia. Se ci sono
    tutt'e due non si tocca niente: unire due cartelle e' una decisione,
    non una migrazione, e la prende chi ha i file davanti.
    """
    base = base or APP_DIR
    fatte = []
    for vecchio, nuovo in RINOMINATE:
        prima, dopo = os.path.join(base, vecchio), os.path.join(base, nuovo)
        if os.path.isdir(prima) and not os.path.exists(dopo):
            os.rename(prima, dopo)
            fatte.append((vecchio, nuovo))
    return fatte

SCHEMA = """
CREATE TABLE IF NOT EXISTS clients(
  id INTEGER PRIMARY KEY,
  key TEXT UNIQUE,
  name TEXT NOT NULL,
  address1 TEXT DEFAULT '',
  address2 TEXT DEFAULT '',
  file_label TEXT DEFAULT '',
  notes TEXT DEFAULT '',
  archived INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS invoices(
  id INTEGER PRIMARY KEY,
  number INTEGER,
  client_id INTEGER REFERENCES clients(id),
  client_name TEXT NOT NULL,
  client_address TEXT DEFAULT '',
  date TEXT,
  year INTEGER,
  total_cents INTEGER,
  status TEXT DEFAULT 'emessa',
  source TEXT DEFAULT 'app',
  source_file TEXT DEFAULT '',
  docx_path TEXT DEFAULT '',
  pdf_path TEXT DEFAULT '',
  notes TEXT DEFAULT '',
  created_at TEXT
);
CREATE TABLE IF NOT EXISTS items(
  id INTEGER PRIMARY KEY,
  invoice_id INTEGER NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
  pos INTEGER DEFAULT 0,
  qty TEXT DEFAULT '1',
  description TEXT DEFAULT '',
  unit_cents INTEGER,
  total_cents INTEGER
);
CREATE TABLE IF NOT EXISTS legacy_year_totals(
  id INTEGER PRIMARY KEY,
  year INTEGER,
  client TEXT,
  invoiced_cents INTEGER,
  paid_cents INTEGER,
  note TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
-- Correzioni manuali fatte dall'utente. Sono indicizzate su una chiave STABILE
-- (il file di origine), cosi' sopravvivono al Reimporta che ricrea le fatture.
-- Versamenti dell'estratto conto gia' decisi: collegati a una fattura oppure
-- messi da parte. Quelli non ancora decisi NON stanno qui: si rileggono dai
-- file ogni volta, cosi' la cartella resta la fonte e il database non
-- accumula copie di dati che non gli appartengono.
CREATE TABLE IF NOT EXISTS movimenti(
  impronta TEXT PRIMARY KEY,
  data TEXT,
  importo_cents INTEGER,
  descrizione TEXT DEFAULT '',
  file TEXT DEFAULT '',
  invoice_id INTEGER,             -- NULL = messo da parte, non e' una fattura
  invoice_ids TEXT DEFAULT '',    -- un bonifico puo' pagare piu' fatture insieme
  stato TEXT DEFAULT 'collegato', -- collegato | ignorato
  stato_prima TEXT DEFAULT '',    -- com'era la fattura: annullare deve annullare davvero
  automatico INTEGER DEFAULT 0,   -- 1 = collegato dall'app, non da te
  deciso_il TEXT
);
-- Registro delle email partite dall'app: una riga per tentativo, riusciti e
-- falliti. Serve a ritrovare cosa e' stato mandato senza dover aprire Mail,
-- e a capire com'e' andata quando qualcosa non parte.
CREATE TABLE IF NOT EXISTS email_log(
  id INTEGER PRIMARY KEY,
  sent_at TEXT NOT NULL,
  destinatario TEXT DEFAULT '',
  oggetto TEXT DEFAULT '',
  fatture TEXT DEFAULT '',        -- numeri, separati da virgola
  invoice_id INTEGER,             -- quella da cui e' partito l'invio
  allegati TEXT DEFAULT '',
  prova INTEGER DEFAULT 0,        -- 1 = "Prova su di me"
  esito TEXT DEFAULT 'ok',        -- ok | errore
  motivo TEXT DEFAULT '',
  cartella TEXT DEFAULT '',       -- dove ne e' finita la copia, se ci e' riuscito
  mittente TEXT DEFAULT '',
  ccn TEXT DEFAULT '',            -- la copia nascosta a se stessi, se c'era
  corpo TEXT DEFAULT ''           -- il testo esatto che ha letto il cliente
);
CREATE INDEX IF NOT EXISTS idx_email_log_data ON email_log(sent_at DESC);
CREATE TABLE IF NOT EXISTS corrections(
  key TEXT PRIMARY KEY,
  total_cents INTEGER,
  date TEXT,
  number INTEGER,
  note TEXT DEFAULT '',
  created_at TEXT
);
-- Anomalie storiche archiviate ("lo so, va bene cosi'").
CREATE TABLE IF NOT EXISTS acknowledged(
  key TEXT PRIMARY KEY,
  kind TEXT,
  msg TEXT,
  note TEXT DEFAULT '',
  created_at TEXT
);
-- Chi lavora a pacchetti di sessioni prepagate. Una riga per persona: da qui
-- l'app sa quali nomi cercare nei titoli del calendario, quanti crediti vale
-- un pacchetto e a quale prezzo lo riconosce sulle fatture. Prima erano scritti
-- nel codice; adesso si aggiungono dalla pagina Crediti.
CREATE TABLE IF NOT EXISTS crediti_clienti(
  chiave TEXT PRIMARY KEY,        -- la parola cercata nei titoli ("anna")
  nome TEXT NOT NULL,             -- come appare nell'app ("Anna")
  crediti INTEGER NOT NULL DEFAULT 10,   -- quante sessioni vale un pacchetto
  prefisso TEXT NOT NULL DEFAULT '',     -- ANN -> ANN-01, ANN-02...
  prezzi TEXT DEFAULT '',         -- centesimi separati da virgola: 180000,150000
  fattura_a TEXT DEFAULT '',      -- se la fattura va intestata a un'altra persona
  compagno TEXT DEFAULT '',       -- chiave di chi deve esserci perche' sia un supplemento
  attivo INTEGER DEFAULT 1,       -- 0 = ex cliente: si riconosce ancora, non si fattura piu'
  pos INTEGER DEFAULT 0
);
-- Gli abbonamenti: le fatture che tornano uguali ogni mese. Qui c'e' la REGOLA
-- (a chi, quanto, che giorno), non le fatture: quelle nascono una per una,
-- quando le confermi tu. Quali mesi siano gia' fatti non si tiene scritto qui,
-- si legge dalle fatture — un secondo elenco potrebbe litigare col primo, e
-- quando due elenchi litigano si sbaglia dalla parte peggiore.
CREATE TABLE IF NOT EXISTS ricorrenti(
  id INTEGER PRIMARY KEY,
  client_id INTEGER NOT NULL,
  descrizione TEXT NOT NULL DEFAULT '',  -- «Personal training – {mese} {anno}»
  importo_cents INTEGER NOT NULL,
  giorno INTEGER DEFAULT 1,       -- il giorno del mese in cui va emessa
  dal TEXT DEFAULT '',            -- primo mese da fatturare, 2026-09
  attiva INTEGER DEFAULT 1,       -- 0 = sospesa: resta scritta, non chiede piu' niente
  creata_il TEXT
);
-- I mesi saltati apposta: il cliente era via, quel mese non si fattura. Senza
-- questa riga il buco tornerebbe da fare per sempre, e una cosa che si chiede
-- ogni giorno per sempre e' una cosa che si smette di leggere.
CREATE TABLE IF NOT EXISTS ricorrenti_saltati(
  ricorrente_id INTEGER NOT NULL,
  periodo TEXT NOT NULL,
  quando TEXT,
  PRIMARY KEY (ricorrente_id, periodo)
);
-- I servizi che vendi: nome, prezzo, e se comprendono sedute. Sono l'unica
-- fonte di queste cose: fattura, sedute, email e abbonamenti guardano qui.
-- Un servizio non si cancella: si smette di venderlo (attivo = 0), e le
-- fatture vecchie continuano a sapere cosa vendevano.
CREATE TABLE IF NOT EXISTS servizi(
  id INTEGER PRIMARY KEY,
  nome TEXT NOT NULL,
  prezzo_cents INTEGER,            -- NULL solo se nato dalla migrazione senza prezzo
  ogni_mese INTEGER DEFAULT 0,     -- 0 = si paga una volta, 1 = ogni mese
  sedute INTEGER DEFAULT 0,        -- 0 = non comprende sedute
  scadenza_mesi INTEGER DEFAULT 0, -- solo «una volta»: 0 = non scadono
  passano INTEGER DEFAULT 0,       -- solo «ogni mese»: le non usate passano al mese dopo
  massimo INTEGER DEFAULT 0,       -- solo se passano: il tetto di sedute in un mese
  attivo INTEGER DEFAULT 1,        -- 0 = non lo vendo più
  pos INTEGER DEFAULT 0,
  creato_il TEXT
);
-- I testi di riga già decisi: «questo testo è quel servizio» (0 = nessuno).
-- Il Reimporta ricrea le righe importate, e una decisione presa una volta
-- non va chiesta di nuovo.
CREATE TABLE IF NOT EXISTS servizi_testi(
  testo TEXT PRIMARY KEY,          -- ripulito: senza date, virgolette, maiuscole
  servizio_id INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_inv_year ON invoices(year);
CREATE INDEX IF NOT EXISTS idx_inv_number ON invoices(number);
"""

DEFAULT_SETTINGS = {
    # Chi emette la fattura: vuoto di proposito. Sono i dati di chi usa l'app,
    # e li scrive lui in Impostazioni la prima volta. Meglio una fattura con
    # dei buchi evidenti che una con sopra il nome e l'IBAN di un altro.
    # Nota: questi valori valgono solo per un database nuovo. Chi ha gia'
    # l'app installata si tiene quello che ha scritto.
    # Chi USA l'app, che non e' la stessa cosa dell'attivita': «Studio Bianchi
    # Fisioterapia» va sulla fattura, «Anna» serve per salutarla. Il nome non
    # si ricava dall'altro: da quella ragione sociale verrebbe «Ciao Studio».
    'owner_first_name': '',
    'owner_last_name': '',
    'business_name': '',
    'business_uid': '',
    'business_addr1': '',
    'business_addr2': '',
    'business_phone': '',
    'business_web': '',
    'business_iban': '',
    'terms': 'Payable within 30 days net to:',
    'accountant_name': '',
    'accountant_city': '',
    # In che lingua esce il pacchetto: chi lo legge e' la commercialista, non
    # tu. Vuoto vuol dire «come l'app», che e' il caso normale; si scrive solo
    # quando i due non coincidono - l'app in inglese e lei che legge italiano.
    'accountant_lingua': '',
    # una cartella di fatture vecchie da leggere all'avvio, se ne hai una.
    # Vuoto = si parte da zero. Viene solo letta, mai modificata.
    'source_folder': '',
    # i servizi proposti sopra le righe della fattura, uno per riga. Vuoto =
    # l'app propone le descrizioni che hai gia' usato di piu'.
    'servizi': '',
    # Quali servizi l'app riconosce nelle righe della fattura, e a quale
    # modello di email appartengono. Una riga per servizio:
    #     Nome del servizio = parola, parola
    # Servono alla dashboard, per raggruppare il fatturato, e all'email, per
    # nominare il servizio e scegliere il testo. Vuoti = l'app non prova a
    # indovinare: meglio non nominare il servizio che nominarne uno sbagliato.
    # la lingua dell'APP (menu, pagine, messaggi). Quella dei DOCUMENTI sta
    # sul singolo cliente: la fattura la legge lui, non chi la scrive.
    'lingua': 'it',
    'servizi_abbonamento': '',
    'servizi_pacchetto': '',
    # copia completa fuori dal disco dell'app (iCloud): database,
    # registro sessioni e PDF delle fatture in un unico zip datato
    # Posta: si spedisce dal proprio server, non da Gmail. Se il tuo dominio
    # dichiara SPF -all, una mail mandata da Gmail a nome del tuo indirizzo
    # finisce nello spam. Attenzione al nome dell'host: spesso il certificato
    # copre 'tuodominio.ch' ma non 'mail.tuodominio.ch'.
    'smtp_host': '',
    'smtp_port': '587',
    'smtp_user': '',
    'smtp_pass': '',
    # copia in «Inviata»: SMTP consegna soltanto, la copia si deposita via IMAP
    'imap_host': '',
    'imap_port': '993',
    'imap_cartella': '',          # vuoto = la cerca da sola sul server
    'email_from': '',
    'email_test_to': '',
    # copia nascosta a se stessi: la fattura spedita arriva anche nella
    # propria posta in arrivo, dove Mail la vede
    'email_copia_a_me': '1',
    # due password sbagliate di fila e il server blocca l'IP per un pezzo:
    # l'app si ferma prima, da sola
    # indirizzo segreto in formato iCal del calendario delle sessioni: si
    # incolla una volta e l'app legge le sessioni da sola
    'calendario_ics': '',
    # secondo calendario, di sola lettura: quello dove stanno le sedute
    # vecchie. Serve solo all'Agenda, per sapere a che ora sono state fatte:
    # i crediti non lo guardano mai.
    'calendario_storico_ics': '',
    # come si chiamano, secondo loro stessi: l'app li legge dal file iCal a
    # ogni sincronizzazione, cosi' le pagine possono nominarli senza che il
    # nome di nessuno finisca scritto nel programma
    'calendario_nome': '',
    'calendario_storico_nome': '',
    'calendario_ultimo': '',
    # banca: l'app collega da sola i versamenti su cui non c'e' nulla da decidere
    'banca_auto': '1',
    'banca_ultimo_estratto': '',   # data del movimento piu' recente letto
    'banca_letto_il': '',
    'smtp_fallimenti': '0',
    'smtp_pausa_fino': '',
    # Due oggetti, uno per modello, come per la frase centrale: l'abbonamento
    # nell'oggetto porta il mese coperto ({mese}, dedotto dal periodo scritto
    # sulla fattura), il pacchetto di sedute si paga in una volta e il mese
    # non c'entra. Restano generici apposta: ognuno ci scrive i suoi.
    'email_oggetto_coaching': 'Invoice \u2013 [{mese}]',
    'email_oggetto_pt': 'Invoice',
    # Il testo della mail. Sotto {saluto} va la firma: scrivila in Impostazioni,
    # com'e' scritta in fondo alle mail che mandi davvero.
    'email_body': (
        "Dear {nome},\n\n"
        "{apertura}\n"
        "{riga_abbonamento}"
        "{riga_qr}"
        "{corpo}\n\n"
        "{saluto}"
        "{firma}"),
    # Come ti firmi: nome, titolo, telefono, siti. Sta fuori dal modello e non
    # si traduce mai, perche' un numero di telefono e' quello in ogni lingua.
    # Se stesse dentro al modello, ogni versione tradotta ne terrebbe una
    # copia, e cambiando numero se ne aggiornerebbe una sola.
    'email_firma': '',
    # Come chiudi la mail. Due versioni, perche' con qualcuno ci si da' del tu
    # e con qualcun altro no: nella scheda del cliente si sceglie quale usare.
    'email_saluto_informale': 'Best,\n',
    'email_saluto_formale': 'Best regards,\n\n',
    # La riga centrale, quella che cambia da persona a persona. Ce ne sono due
    # perche' i due modelli hanno due discorsi diversi: l'abbonamento continua
    # di mese in mese, il pacchetto di sedute si compra una volta e si
    # consuma. L'app sceglie da sola quale usare guardando le
    # righe della fattura; nell'anteprima si cambia con un click e si riscrive.
    'email_corpo_coaching': 'Thank you again for your trust.',
    'email_corpo_pt': 'Thank you again for your trust.',
    'backup_dir': desktop.cartella_backup(),
    # Il bollettino QR e' la cosa che rende svizzera questa app: chi paga
    # inquadra e non digita ne' importo ne' IBAN ne' causale, e il riferimento
    # che porta addosso e' quello che fa riconoscere il versamento da solo
    # nella pagina Banca. Spento non serviva a nessuno: chi comprava l'app non
    # sapeva che ci fosse. Acceso pero' vale SOLO per chi installa da oggi —
    # vedi _migra_qr_gia_installato() qui sotto.
    'qr_fattura': '1',
    # Il numero che alcune banche vogliono in testa al riferimento QR, per chi
    # ha un QR-IBAN. Vuoto per quasi tutti: quasi nessuna banca lo chiede, e
    # sull'IBAN normale non serve mai.
    'qr_prefisso': '',
}

# --- i modelli della mail, uno per lingua -----------------------------------
# Il testo delle mail lo scrive chi usa l'app, quindi l'app non puo' tradurlo:
# sono parole sue. Puo' pero' tenerne una versione per lingua e usare quella
# giusta secondo la lingua del CLIENTE, che e' chi la legge. La chiave senza
# suffisso vale per tutti; «email_corpo_pt_de» vale solo per chi e' in tedesco.
# Vuota vuol dire «non ho scritto niente per questa lingua»: si usa quella per
# tutti, che e' meglio di una mail mezza vuota.
MODELLI_EMAIL_TESTO = ('email_body', 'email_corpo_coaching', 'email_corpo_pt',
                       'email_saluto_informale', 'email_saluto_formale')
MODELLI_EMAIL_RIGA = ('email_oggetto_coaching', 'email_oggetto_pt')
MODELLI_EMAIL = MODELLI_EMAIL_TESTO + MODELLI_EMAIL_RIGA
LINGUE_MODELLI = ('it', 'en', 'de')

for _chiave in MODELLI_EMAIL:
    for _lingua in LINGUE_MODELLI:
        DEFAULT_SETTINGS['%s_%s' % (_chiave, _lingua)] = ''

# Il testo va salvato com'e' scritto: gli a capo in fondo a un saluto sono lo
# spazio prima della firma, e toglierli lo rovina.
TESTI_INTOCCABILI = frozenset(
    MODELLI_EMAIL_TESTO
    + tuple('%s_%s' % (c, l) for c in MODELLI_EMAIL_TESTO for l in LINGUE_MODELLI)
    + ('email_firma', 'servizi', 'servizi_abbonamento', 'servizi_pacchetto'))


def chiave_modello(chiave, lingua=None):
    """Il nome dell'impostazione che tiene quel modello in quella lingua."""
    return '%s_%s' % (chiave, lingua) if lingua in LINGUE_MODELLI else chiave


def modello_email(settings, chiave, lingua=None):
    """Il modello nella lingua del cliente, o quello per tutti se non c'e'."""
    suo = settings.get(chiave_modello(chiave, lingua))
    return suo if (suo or '').strip() else settings.get(chiave, '')


def connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    return con


def _migra_qr_gia_installato(con):
    """Chi ha gia' l'app installata resta com'era, anche se il default cambia.

    init() rifa' l'INSERT OR IGNORE dei default a OGNI avvio, non solo al
    primo. Quindi accendere il bollettino QR nei default lo accenderebbe da
    solo, al riavvio, anche a chi usa l'app da mesi — e i suoi clienti si
    troverebbero in mano un documento diverso senza che nessuno gliel'abbia
    detto. Il bollettino si accende quando lo decide chi fattura, non quando
    lo decide un aggiornamento.

    Qui si scrive quindi il valore che quell'app HA GIA' — spento — cosi' il
    default nuovo non la tocca. A dirglielo ci pensa «Primi passi», dove il
    passo del bollettino QR resta da fare, in chiaro, invece che di nascosto.
    """
    if con.execute("SELECT 1 FROM settings WHERE key='qr_fattura'").fetchone():
        return                      # ha gia' deciso: non si tocca

    # «Gia' in uso» vuol dire una cosa sola: ha gia' emesso fatture. E' quella
    # la gente i cui clienti si accorgerebbero del cambio. Guardare invece se
    # in settings c'e' qualcosa non funziona — una migrazione ci scrive una
    # riga di servizio anche su un database appena nato, e cosi' l'app nuova
    # si sarebbe spenta da sola. (Ci sono cascato: e' il motivo di questa
    # nota.) Chi ha configurato l'app ma non ha ancora fatturato non ha
    # mandato niente a nessuno, quindi puo' partire col bollettino acceso.
    if con.execute('SELECT 1 FROM invoices LIMIT 1').fetchone():
        con.execute("INSERT INTO settings(key, value) VALUES('qr_fattura', '0')")


def init():
    con = connect()
    con.executescript(SCHEMA)
    _migrate(con)
    # prima della semina dei default: decide lei chi era gia' installato
    _migra_qr_gia_installato(con)
    # Si scrive solo cio' che manca. Questa funzione gira a ogni pagina, e un
    # INSERT OR IGNORE chiede il blocco di scrittura anche quando non
    # aggiunge niente: se un'altra connessione aveva una modifica in corso
    # (un cliente appena inserito, la fattura non ancora salvata), la pagina
    # dell'errore restava ferma cinque secondi e poi diceva «database is locked».
    presenti = {r[0] for r in con.execute('SELECT key FROM settings')}
    for k, v in DEFAULT_SETTINGS.items():
        if k not in presenti:
            con.execute('INSERT OR IGNORE INTO settings(key, value) VALUES(?,?)', (k, v))
    con.commit()
    _migra_servizi_una_volta(con)
    return con


# I database su cui questo processo ha gia' tentato la migrazione dei servizi.
# Ogni pagina chiama init(): se la migrazione non riesce, si riprova al
# prossimo avvio, non a ogni pagina (e non si rifa' la copia ogni volta).
_SERVIZI_TENTATI = set()


def _migra_servizi_una_volta(con):
    if DB_PATH in _SERVIZI_TENTATI:
        return
    _SERVIZI_TENTATI.add(DB_PATH)
    from . import migra_servizi          # qui dentro: migra_servizi importa db
    migra_servizi.esegui(con)


def _migrate(con):
    """Aggiunge colonne nuove ai database gia' esistenti."""
    cols = {r['name'] for r in con.execute('PRAGMA table_info(invoices)')}
    if 'deleted_at' not in cols:
        # eliminazione reversibile: la fattura non sparisce, finisce nel Cestino
        con.execute('ALTER TABLE invoices ADD COLUMN deleted_at TEXT')
    if 'deleted_reason' not in cols:
        con.execute('ALTER TABLE invoices ADD COLUMN deleted_reason TEXT DEFAULT ""')
    if 'sent_at' not in cols:
        # quando la fattura e' stata spedita al cliente per email
        con.execute('ALTER TABLE invoices ADD COLUMN sent_at TEXT')
    if 'ricorrente_id' not in cols:
        # da quale abbonamento e' nata questa fattura, e quale mese copre.
        # Sono i fatti su cui si conta: senza il periodo scritto QUI, sapere se
        # settembre e' gia' stato fatturato tornerebbe a essere un'opinione.
        con.execute('ALTER TABLE invoices ADD COLUMN ricorrente_id INTEGER')
        con.execute('ALTER TABLE invoices ADD COLUMN periodo TEXT DEFAULT ""')
    if 'qr_ref' not in cols:
        # il riferimento stampato sulla QR-fattura. Sta qui e non si ricalcola
        # ogni volta perche' e' quello che il CLIENTE ha davanti: se un domani
        # cambiasse il modo di comporlo, i pagamenti in arrivo devono ancora
        # trovare la fattura da cui sono partiti. Vuoto = fattura uscita senza
        # bollettino, e allora nessun pagamento potra' mai citarlo.
        con.execute('ALTER TABLE invoices ADD COLUMN qr_ref TEXT DEFAULT ""')
    if 'invio_saltato' not in cols:
        # «questa non va spedita», e quando l'hai deciso. Non tutte le fatture
        # sono fatte per essere mandate: una emessa perche' il cliente aveva
        # pagato di piu' esiste per la contabilita', e al cliente non serve.
        # Senza questa colonna l'app continuerebbe a ricordarti di spedire una
        # cosa che hai deciso di non spedire — e un promemoria che si sbaglia
        # e' peggio di nessun promemoria: insegna a non guardare i promemoria.
        # E' una data e non un si'/no, come «sent_at» e «paid_at»: cosi' si sa
        # anche QUANDO l'hai deciso, e si torna indietro svuotandola.
        con.execute('ALTER TABLE invoices ADD COLUMN invio_saltato TEXT')
    if 'paid_at' not in cols:
        # quando i soldi sono arrivati davvero in banca. Diverso da status:
        # 'pagata' e' una spunta messa a mano, questa e' una data che viene
        # dall'estratto conto
        con.execute('ALTER TABLE invoices ADD COLUMN paid_at TEXT')
    cli = {r['name'] for r in con.execute('PRAGMA table_info(clients)')}
    if 'email' not in cli:
        con.execute('ALTER TABLE clients ADD COLUMN email TEXT DEFAULT ""')
    if 'tono' not in cli:
        # con chi ci si da' del tu si chiude col saluto confidenziale; con
        # il saluto formale invece del confidenziale
        con.execute("ALTER TABLE clients ADD COLUMN tono TEXT DEFAULT 'informale'")
    if 'intestatario' not in cli:
        # A volte la fattura va intestata a una persona diversa da chi
        # fa le sedute: un genitore, un coniuge, un'azienda.
        # Vuoto = la fattura va intestata al cliente stesso.
        con.execute('ALTER TABLE clients ADD COLUMN intestatario TEXT DEFAULT ""')
    if 'paga_come' not in cli:
        # chi versa i soldi non e' sempre l'intestatario della fattura: sul
        # conto puo' arrivare il nome del marito, della moglie, di un'azienda.
        # Piu' nomi separati da punto e virgola.
        con.execute('ALTER TABLE clients ADD COLUMN paga_come TEXT DEFAULT ""')
    if 'lingua' not in cli:
        # I documenti finora uscivano in inglese per tutti: i clienti che ci
        # sono gia' restano in inglese, cosi' nessuno si ritrova a mandare una
        # fattura in un'altra lingua senza averlo chiesto. I clienti nuovi
        # ereditano la lingua dell'app.
        con.execute("ALTER TABLE clients ADD COLUMN lingua TEXT DEFAULT 'en'")
    if 'abbonamento' not in cli:
        # clienti con ordine permanente: nell'email va la frase sullo standing order
        con.execute('ALTER TABLE clients ADD COLUMN abbonamento INTEGER DEFAULT 0')
    if 'compleanno' not in cli:
        # «03-15» senza l'anno, «1986-03-15» con: l'anno quasi nessuno lo sa, e
        # alla Dashboard bastano giorno e mese. Vuoto per chi non l'ha detto.
        con.execute('ALTER TABLE clients ADD COLUMN compleanno TEXT DEFAULT ""')
    if 'nome_calendario' not in cli:
        # come si chiama nei titoli del calendario; vuoto = il primo nome. Più
        # nomi separati da virgola, per chi divide un pacchetto
        con.execute("ALTER TABLE clients ADD COLUMN nome_calendario TEXT DEFAULT ''")
    if 'chiave_sedute' not in cli:
        # la chiave con cui il registro delle sedute riconosce il cliente: nasce
        # una volta e non cambia più, anche se cambia il nome nel calendario
        con.execute("ALTER TABLE clients ADD COLUMN chiave_sedute TEXT DEFAULT ''")
    if 'compagno_id' not in cli:
        # con chi si allena: le sue sedute contano solo se c'è anche l'altra persona
        con.execute('ALTER TABLE clients ADD COLUMN compagno_id INTEGER')
    if 'sconto_tipo' not in cli:
        # lo sconto del cliente sui pacchetti: '' = nessuno, 'fisso' (valore in
        # centesimi) o 'percento' (valore in centesimi di punto: 10% = 1000).
        # Il nome e' il testo della riga in fattura («Loyalty discount»).
        con.execute("ALTER TABLE clients ADD COLUMN sconto_tipo TEXT DEFAULT ''")
        con.execute('ALTER TABLE clients ADD COLUMN sconto_valore INTEGER DEFAULT 0')
        con.execute("ALTER TABLE clients ADD COLUMN sconto_nome TEXT DEFAULT ''")
    righe = {r['name'] for r in con.execute('PRAGMA table_info(items)')}
    if 'servizio_id' not in righe:
        # NULL = non ancora deciso, 0 = nessun servizio, > 0 = il servizio venduto
        con.execute('ALTER TABLE items ADD COLUMN servizio_id INTEGER')
    rinnovi = {r['name'] for r in con.execute('PRAGMA table_info(ricorrenti)')}
    if 'servizio_id' not in rinnovi:
        con.execute('ALTER TABLE ricorrenti ADD COLUMN servizio_id INTEGER')
    if 'stile' not in rinnovi:
        # come si scrive il periodo sulla riga: 'date', 'mese', '' = il testo di prima
        con.execute("ALTER TABLE ricorrenti ADD COLUMN stile TEXT DEFAULT ''")
    _migra_modelli_email(con)
    _migra_riga_qr(con)
    _migra_oggetti_email(con)
    _migra_registro_email(con)
    _migra_servizi_riconosciuti(con)
    _migra_firma_email(con)
    _migra_percorsi(con)
    _migra_trasloco(con)      # dopo: la rinomina e' piu' precisa
    mov = {r['name'] for r in con.execute('PRAGMA table_info(movimenti)')}
    if 'stato_prima' not in mov:
        con.execute('ALTER TABLE movimenti ADD COLUMN stato_prima TEXT DEFAULT ""')
    if 'invoice_ids' not in mov:
        con.execute('ALTER TABLE movimenti ADD COLUMN invoice_ids TEXT DEFAULT ""')
    if 'automatico' not in mov:
        con.execute('ALTER TABLE movimenti ADD COLUMN automatico INTEGER DEFAULT 0')
    corr = {r['name'] for r in con.execute('PRAGMA table_info(corrections)')}
    if 'number' not in corr:
        # il numero di fattura si legge dal nome del file: per cambiarlo serve
        # una correzione, altrimenti il prossimo Reimporta lo rimette com'era
        con.execute('ALTER TABLE corrections ADD COLUMN number INTEGER')
    log = {r['name'] for r in con.execute('PRAGMA table_info(email_log)')}
    for colonna in ('mittente', 'ccn', 'corpo'):
        if colonna not in log:
            # il testo della mail: si tiene per poterla rileggere dall'app
            con.execute(f'ALTER TABLE email_log ADD COLUMN {colonna} TEXT DEFAULT ""')
    con.commit()


def _migra_percorsi(con):
    """Raddrizza i percorsi rimasti puntati alle cartelle col nome vecchio.

    Le fatture fatte con l'app si portano dietro il percorso del loro PDF e del
    loro Word. Se la cartella cambia nome, quel percorso non trova piu' niente:
    la fattura non si puo' allegare a una mail e sparisce dal pacchetto per la
    commercialista, pur essendo li' sul disco.

    Si tocca un percorso solo quando il file vecchio davvero non c'e' e quello
    nuovo c'e'. Se il vecchio esiste ancora, quel percorso e' giusto e non e'
    affare di questa migrazione.
    """
    cambi = [(os.path.join(APP_DIR, vecchio) + os.sep,
              os.path.join(APP_DIR, nuovo) + os.sep)
             for vecchio, nuovo in RINOMINATE]
    for rid, pdf, docx in con.execute(
            'SELECT id, pdf_path, docx_path FROM invoices').fetchall():
        for colonna, valore in (('pdf_path', pdf), ('docx_path', docx)):
            if not valore or os.path.exists(valore):
                continue
            for prima, dopo in cambi:
                if valore.startswith(prima):
                    rifatto = dopo + valore[len(prima):]
                    if os.path.exists(rifatto):
                        con.execute('UPDATE invoices SET %s=? WHERE id=?' % colonna,
                                    (rifatto, rid))
                    break


def _ricolloca(vecchio):
    """Lo stesso file, letto sotto la cartella di adesso.

    Un percorso registrato dice tre cose: dov'era la cartella dell'app, in
    quale delle sue sottocartelle stava il file, e come si chiama. Se la
    cartella trasloca, la prima parte non vale piu' e le altre due si'. Qui si
    tiene il pezzo da «Invoices» in giu' e gli si rimette davanti la casa
    nuova.

    Si guarda l'ULTIMA volta che il nome compare: una cartella dell'app dentro
    una cartella che si chiama a sua volta «Invoices» non deve mandare fuori
    strada. E si accettano anche i nomi italiani, perche' un database vecchio
    li ha ancora scritti dentro.
    """
    parti = vecchio.replace('\\', '/').split('/')
    for nome, radice in (('Invoices', DIR_FATTURE), ('Fatture', DIR_FATTURE),
                         ('Trash', DIR_CESTINO), ('Cestino', DIR_CESTINO),
                         ('Exports', DIR_ESPORTI), ('Esporti', DIR_ESPORTI)):
        if nome in parti:
            i = len(parti) - 1 - parti[::-1].index(nome)
            return os.path.join(radice, *parti[i + 1:])
    return None


def _migra_trasloco(con):
    """Raddrizza i percorsi dopo che la cartella dell'app e' stata spostata.

    Spostare la cartella e' una cosa che si fa: su macOS e' addirittura
    necessario, perche' dentro Scrivania, Documenti o Download il sistema non
    lascia lavorare l'app. Ma le fatture si portano dietro il percorso ASSOLUTO
    del loro PDF e del loro Word: dopo il trasloco quel percorso non trova piu'
    niente, e la fattura non si puo' allegare a una mail ne' finisce nel
    pacchetto per la commercialista — pur essendo li', sana, due cartelle piu'
    in la'.

    Si tocca un percorso solo se il vecchio NON esiste e il nuovo SI'. Un
    percorso rotto e' un guaio; un percorso che punta al file di un'altra
    persona sarebbe molto peggio, e quella e' gia' costata una fattura
    sbagliata al commercialista.
    """
    for rid, pdf, docx in con.execute(
            'SELECT id, pdf_path, docx_path FROM invoices').fetchall():
        for colonna, valore in (('pdf_path', pdf), ('docx_path', docx)):
            if not valore or os.path.exists(valore):
                continue
            rifatto = _ricolloca(valore)
            if rifatto and os.path.exists(rifatto):
                con.execute('UPDATE invoices SET %s=? WHERE id=?' % colonna,
                            (rifatto, rid))


def _migra_firma_email(con):
    """La firma esce dal modello della mail e diventa un'impostazione sua.

    Prima stava in fondo a «email_body», dopo il segnaposto {saluto}: va
    staccata li'. La mail che ne esce e' identica a prima, perche' il modello
    finisce con {firma} e la firma e' esattamente il pezzo che c'era.

    Se qualcuno ha riscritto il modello e {saluto} non c'e' piu', non si tocca
    niente: meglio una firma non staccata che un modello rotto.
    """
    r = con.execute("SELECT value FROM settings WHERE key='email_body'").fetchone()
    if r is None or '{firma}' in r['value']:
        return
    testo = r['value']
    if '{saluto}' not in testo:
        return
    taglio = testo.index('{saluto}') + len('{saluto}')
    con.execute("INSERT OR IGNORE INTO settings(key, value) VALUES('email_firma', ?)",
                (testo[taglio:],))
    con.execute("UPDATE settings SET value=? WHERE key='email_body'",
                (testo[:taglio] + '{firma}',))


def _migra_servizi_riconosciuti(con):
    """Le regole che riconoscono i servizi escono dal programma ed entrano
    nelle Impostazioni.

    Erano tre servizi scritti nel codice: quelli di chi l'app l'ha scritta per
    se'. Chi ha gia' fatturato se li ritrova scritti come erano, cosi' non
    cambia niente e ora puo' correggerli; chi installa da zero parte con gli
    elenchi vuoti e ci mette i propri, invece di ereditare il mestiere di un
    altro.

    Gira prima che le impostazioni di partenza vengano inserite, quindi scrive
    lei la riga: dopo, l'INSERT OR IGNORE la lascia dov'e'."""
    gia = con.execute(
        "SELECT 1 FROM settings WHERE key IN ('servizi_abbonamento', 'servizi_pacchetto')"
        " AND value <> '' LIMIT 1").fetchone()
    if gia:
        return
    if not con.execute('SELECT 1 FROM invoices LIMIT 1').fetchone():
        return   # installazione nuova: gli elenchi restano vuoti
    for chiave, valore in (
            ('servizi_abbonamento',
             'Running Coaching = running coaching\nOnline Coaching = coaching online'),
            ('servizi_pacchetto',
             'Personal Training = session, personal training, allenament, '
             'add-on, credit, crediti')):
        con.execute('INSERT OR REPLACE INTO settings(key, value) VALUES(?,?)',
                    (chiave, valore))


# Il motivo scritto nel registro quando la riga viene dedotta da una fattura
# vecchia. Sta nel database in italiano; a tradurlo e' la pagina che lo mostra.
MOTIVO_RICOSTRUITO = ('riga ricostruita dalla data segnata sulla fattura: '
                      'destinatario e oggetto non erano stati registrati')


def _migra_modelli_email(con):
    """Dalla frase centrale unica ai due modelli, abbonamento e pacchetto.

    Il testo che era gia' stato scritto a mano non va perso: diventa il punto
    di partenza di tutti e due. La chiave vecchia sparisce solo dopo che il suo
    contenuto e' stato messo al sicuro nelle nuove.
    """
    r = con.execute("SELECT value FROM settings WHERE key='email_corpo'").fetchone()
    if r is None:
        return
    for k in ('email_corpo_coaching', 'email_corpo_pt'):
        con.execute('INSERT OR IGNORE INTO settings(key, value) VALUES(?,?)', (k, r['value']))
    con.execute("DELETE FROM settings WHERE key='email_corpo'")


def _migra_riga_qr(con):
    """Mette {riga_qr} nei modelli di posta che sono gia' stati scritti.

    Il segnaposto e' nuovo: chi ha l'app da prima ha un modello che non lo
    nomina, e senza questo la frase sul codice QR non comparirebbe mai — non
    per un errore, ma perche' nel testo non c'e' posto dove scriverla.

    Si aggiunge SOLO attaccato a {riga_abbonamento}, che e' il punto dove le
    due frasi si alternano. Se qualcuno ha riscritto il modello e quel
    segnaposto non c'e' piu', non si tocca niente: e' testo suo, e indovinare
    dove infilare una riga dentro le parole di un altro non e' un affare
    dell'app. Quel modello resta valido, semplicemente senza la frase.
    """
    for riga in con.execute("SELECT key, value FROM settings "
                            "WHERE key='email_body' OR key LIKE 'email_body\\_%' ESCAPE '\\'").fetchall():
        testo = riga['value'] or ''
        if '{riga_qr}' in testo or '{riga_abbonamento}' not in testo:
            continue
        con.execute('UPDATE settings SET value=? WHERE key=?',
                    (testo.replace('{riga_abbonamento}', '{riga_abbonamento}{riga_qr}'),
                     riga['key']))


def _migra_oggetti_email(con):
    """Da un oggetto solo ai due oggetti per servizio.

    Il vecchio 'email_subject' era uguale per tutti e non diceva niente del
    mese. I due nuovi lo dicono, quindi il vecchio non serve piu': si toglie
    solo dopo che i due nuovi esistono davvero, cosi' un'interruzione a meta'
    non lascia l'app senza oggetto.
    """
    if con.execute("SELECT 1 FROM settings WHERE key='email_subject'").fetchone() is None:
        return
    for k in ('email_oggetto_coaching', 'email_oggetto_pt'):
        con.execute('INSERT OR IGNORE INTO settings(key, value) VALUES(?,?)',
                    (k, DEFAULT_SETTINGS[k]))
    con.execute("DELETE FROM settings WHERE key='email_subject'")


def _migra_registro_email(con):
    """Il registro nasce vuoto, ma delle fatture gia' spedite sappiamo quando.

    Si ricostruisce una riga per ognuna, marcata come ricostruita: meglio una
    riga onesta e incompleta che un elenco che comincia da oggi e sembra dire
    che prima non era stato mandato niente. Gira una volta sola.
    """
    if con.execute('SELECT COUNT(*) c FROM email_log').fetchone()['c']:
        return
    fatto = con.execute("SELECT value FROM settings WHERE key='email_log_ricostruito'").fetchone()
    if fatto:
        return
    righe = con.execute('SELECT id, number, sent_at FROM invoices '
                        'WHERE sent_at IS NOT NULL AND sent_at <> "" '
                        'ORDER BY sent_at').fetchall()
    for r in righe:
        con.execute(
            'INSERT INTO email_log(sent_at, destinatario, oggetto, fatture, invoice_id, '
            'prova, esito, motivo) VALUES(?,?,?,?,?,0,?,?)',
            (r['sent_at'], '', '', str(r['number'] or ''), r['id'], 'ok',
             MOTIVO_RICOSTRUITO))
    con.execute("INSERT OR REPLACE INTO settings(key, value) VALUES('email_log_ricostruito', ?)",
                (str(len(righe)),))


def get_settings(con):
    return {r['key']: r['value'] for r in con.execute('SELECT key, value FROM settings')}


def set_setting(con, key, value):
    con.execute('INSERT INTO settings(key,value) VALUES(?,?) '
                'ON CONFLICT(key) DO UPDATE SET value=excluded.value', (key, value))
    con.commit()


def crediti_clienti(con, solo_attivi=False):
    """I clienti che lavorano a pacchetti di crediti, in ordine di elenco."""
    sql = 'SELECT * FROM crediti_clienti'
    if solo_attivi:
        sql += ' WHERE attivo = 1'
    return con.execute(sql + ' ORDER BY attivo DESC, pos, nome').fetchall()


def clienti_sedute(con):
    """I clienti che il registro delle sedute conosce: quelli con la chiave.

    La chiave nasce una volta (con la migrazione, o alla prima fattura con
    sedute) e poi non cambia: tiene insieme il cliente e i suoi pacchetti anche
    se cambia il nome con cui compare nel calendario."""
    return con.execute(
        'SELECT c.id, c.name, c.nome_calendario, c.chiave_sedute, c.archived, '
        'c.intestatario, k.chiave_sedute AS compagno '
        'FROM clients c LEFT JOIN clients k ON k.id = c.compagno_id '
        "WHERE COALESCE(c.chiave_sedute, '') <> '' ORDER BY c.archived, c.name").fetchall()


def _parola_calendario(testo):
    """«Zoë Müller» -> «zoe»: il primo nome, minuscolo, senza accenti."""
    from .bank import _senza_accenti
    pezzi = (testo or '').split(',')[0].split()
    if not pezzi:
        return ''
    return ''.join(ch for ch in _senza_accenti(pezzi[0]).lower() if ch.isascii() and ch.isalnum())


def assegna_chiave_sedute(con, client_id):
    """La chiave delle sedute di un cliente, creata se non c'e'.

    Ritorna (chiave, doppione): doppione e' True se un altro cliente con le
    sedute ha lo stesso primo nome nel calendario, e allora i titoli da soli
    non bastano a distinguerli. Il commit lo fa chi chiama."""
    c = con.execute('SELECT name, nome_calendario, chiave_sedute FROM clients WHERE id=?',
                    (client_id,)).fetchone()
    if c is None:
        raise KeyError(client_id)
    parola = _parola_calendario(c['nome_calendario'] or c['name'])
    altri = con.execute("SELECT name, nome_calendario, chiave_sedute FROM clients "
                        "WHERE id <> ? AND COALESCE(chiave_sedute, '') <> ''",
                        (client_id,)).fetchall()
    doppione = bool(parola) and any(
        _parola_calendario(a['nome_calendario'] or a['name']) == parola for a in altri)
    if c['chiave_sedute']:
        return c['chiave_sedute'], doppione
    base = parola or 'cliente'
    prese = {a['chiave_sedute'] for a in altri}
    chiave, n = base, 1
    while chiave in prese:
        n += 1
        chiave = f'{base}{n}'
    con.execute('UPDATE clients SET chiave_sedute=? WHERE id=?', (chiave, client_id))
    return chiave, doppione


def compagni_possibili(con):
    """Con chi si puo' allenare un cliente: i clienti attivi con le sedute."""
    return con.execute(
        "SELECT id, name FROM clients WHERE COALESCE(archived, 0) = 0 "
        "AND COALESCE(chiave_sedute, '') <> '' ORDER BY name").fetchall()


def nome_calendario_doppio(con, client_id, nome_calendario, name):
    """Chi, fra gli altri clienti attivi con le sedute, compare nel calendario
    con uno dei nomi di questo cliente.

    Ritorna None se nessuno, altrimenti (nome dell'altro, proposta). Due clienti
    con lo stesso nome nel calendario si scambierebbero le sedute, e la scheda
    deve poter dire come distinguerli. La proposta e' il primo nome con
    l'iniziale del cognome («Anna B.»); '' per chi ha un nome solo."""
    from .sessions import nomi_calendario, normalizza
    miei = {normalizza(n) for n in nomi_calendario(nome_calendario, name)}
    if not miei:
        return None
    for altro in con.execute(
            "SELECT name, nome_calendario FROM clients WHERE id <> ? "
            "AND COALESCE(archived, 0) = 0 AND COALESCE(chiave_sedute, '') <> '' "
            "ORDER BY name", (client_id,)):
        suoi = {normalizza(n) for n in nomi_calendario(altro['nome_calendario'], altro['name'])}
        if miei & suoi:
            pezzi = (name or '').split()
            proposta = '%s %s.' % (pezzi[0], pezzi[-1][:1].upper()) if len(pezzi) > 1 else ''
            return altro['name'], proposta
    return None


# Una fattura nel Cestino che il cliente ha gia' ricevuto o pagato: il suo
# numero resta suo. Riusarlo darebbe al cliente due documenti diversi con lo
# stesso numero e lo stesso riferimento della QR-fattura, e il suo versamento
# finirebbe sulla fattura nuova di un altro.
_GIA_USCITA = ("(COALESCE(sent_at, '') <> '' OR COALESCE(paid_at, '') <> '' "
               "OR status = 'pagata')")


def numero_riusabile(con, n):
    """Vero se il numero n si puo' dare a una fattura nuova.

    No se lo ha una fattura attiva, o una fattura nel Cestino gia' spedita o
    pagata. Si' se lo ha solo una fattura nel Cestino mai uscita: serve a
    rifare una fattura sbagliata senza lasciare buchi."""
    return not con.execute(
        'SELECT 1 FROM invoices WHERE number=? AND (deleted_at IS NULL OR %s)' % _GIA_USCITA,
        (n,)).fetchone()


def next_number(con):
    """Prossimo numero libero.

    Si basa sulle fatture ATTIVE e su quelle nel Cestino gia' spedite o pagate.
    Se l'ultima e' finita nel Cestino senza mai uscire, il suo numero torna
    disponibile (serve per rifare una fattura sbagliata senza lasciare buchi).
    Il riuso non e' mai silenzioso: la conferma di creazione lo dice esplicitamente.
    Una fattura spedita e poi buttata lascia invece un buco: meglio un buco
    spiegato dal Cestino che due fatture con lo stesso numero.
    """
    r = con.execute('SELECT MAX(number) AS m FROM invoices '
                    'WHERE deleted_at IS NULL OR %s' % _GIA_USCITA).fetchone()
    n = (r['m'] or 0) + 1
    # non scavalcare mai un numero gia' preso
    while not numero_riusabile(con, n):
        n += 1
    return n


def now_iso():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
