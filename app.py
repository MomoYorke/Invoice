# -*- coding: utf-8 -*-
"""
Fatture — app locale per la fatturazione di un personal trainer.
Flask + SQLite. Avvio: doppio click su Invoice (Mac) o "Start Invoice.bat" (Windows).
Il nome dell'attività, l'indirizzo, l'IBAN e il logo si mettono nelle
Impostazioni: nel programma non c'è niente di personale.
La cartella dello storico, se ne indichi una, viene letta ma MAI modificata.
"""
import os
import re
import sys
import glob
import shutil
import secrets
import sqlite3
import collections
import datetime
import logging
import threading
import traceback
from urllib.parse import urlsplit

from flask import (Flask, render_template, request, redirect, url_for,
                   send_file, send_from_directory, jsonify, flash, abort, g, has_app_context)
from dateutil.relativedelta import relativedelta

from core import db, stats, importer, exports, verify, selftest, corrections, backup, mailer
from core import calendar_feed
from core import schedule as ag
from core import overview
from core import bank
from core import launcher
from core import qrbill
from core import recurring as ric
from core import sessions as sess
from core import lavoro
from core import kpi
from core import mensili
from core import conferme
from core import report_mese
from core.money import parse_amount, fmt_chf, fmt_dash, parse_qty, line_total
from core import docgen, pdfgen
from core import branding
from core import desktop
from core import services as srv
from core import sconti
from core import righe_servizio
from core import welcome as ben
from core import icons
from core import menu
from core import language as lng
from core import updater

APP_DIR = os.path.dirname(os.path.abspath(__file__))
# La cartella delle fatture si puo' deviare con INVOICE_DIR: serve per provare
# modifiche senza scrivere documenti nella cartella vera.
INVOICE_DIR = db.DIR_FATTURE
TRASH_DIR = db.DIR_CESTINO

from core import birthdays   # i compleanni dei clienti, per la Dashboard

app = Flask(__name__)
app.secret_key = 'em-fatture-locale'
app.jinja_env.filters['chf'] = fmt_chf
app.jinja_env.filters['dash'] = fmt_dash
app.jinja_env.globals['icona'] = icons.icona
app.jinja_env.globals['pallino'] = icons.pallino

# --- log persistente dei SOLI errori: data/error.log ---
ERROR_LOG = os.path.join(APP_DIR, 'data', 'error.log')
# e quello dell'avvio, per quando l'app parte senza finestra (vedi __main__)
START_LOG = os.path.join(APP_DIR, 'data', 'start.log')
os.makedirs(os.path.dirname(ERROR_LOG), exist_ok=True)
err_logger = logging.getLogger('fatture.errori')
err_logger.setLevel(logging.ERROR)
err_logger.propagate = False
_h = logging.FileHandler(ERROR_LOG, encoding='utf-8')
_h.setFormatter(logging.Formatter('%(asctime)s %(levelname)s: %(message)s'))
err_logger.addHandler(_h)


def _errore_fatale(tipo, valore, traccia):
    """Un guasto che spegne l'app finisce scritto, sempre.

    error.log qui sopra raccoglie i guai che capitano dentro una pagina:
    quelli hanno una pagina che li mostra. Un guasto all'AVVIO non ce l'ha, e
    finora si vedeva solo perche' qualcuno stava guardando la finestra nera.
    Adesso quella finestra non c'e' quasi mai: su Windows l'app parte con
    pythonw, che non ha console, e sul Mac dentro Invoice.app non c'e'
    terminale. Senza questo, l'app non partirebbe e nessuno saprebbe perche' —
    che e' il modo peggiore di rompersi.
    """
    if not issubclass(tipo, KeyboardInterrupt):          # Ctrl+C non e' un guasto
        err_logger.error('Avvio non riuscito', exc_info=(tipo, valore, traccia))
    sys.__excepthook__(tipo, valore, traccia)


sys.excepthook = _errore_fatale


@app.route('/logo.png')
def logo():
    """Il logo dell'attività. Non sta fra i file del programma ma nei dati
    dell'utente, così chi riceve l'app non si porta dietro il marchio altrui."""
    r = send_file(branding.percorso(), mimetype='image/png')
    # il browser puo' tenerselo un'ora; quando cambia, cambia anche il ?v=
    r.headers['Cache-Control'] = 'private, max-age=3600'
    return r


# L'app ascolta solo su questo computer, ma un sito aperto nello stesso browser
# puo' comunque mandarle richieste (cambiare l'IBAN, mettere fatture nel
# Cestino, spegnerla). Il browser dice sempre da dove arriva una richiesta che
# modifica qualcosa: se non e' da qui, non si esegue. E si risponde solo a chi
# si presenta col nome di questo computer, contro i siti che si fanno passare
# per lui (DNS rebinding).
_NOMI_DI_QUESTO_COMPUTER = ('localhost', '127.0.0.1', '::1')


@app.before_request
def _solo_richieste_di_questa_app():
    if (urlsplit('//' + request.host).hostname or '') not in _NOMI_DI_QUESTO_COMPUTER:
        abort(403)
    if request.method not in ('GET', 'HEAD', 'OPTIONS'):
        provenienza = request.headers.get('Origin') or request.headers.get('Referer')
        if provenienza and urlsplit(provenienza).netloc != request.host:
            abort(403)


@app.route('/health')
def health():
    """Usato dal launcher per capire se l'app è viva e sana."""
    try:
        con = get_con()
        con.execute('SELECT 1 FROM invoices LIMIT 1')
        con.close()
        return 'ok', 200
    except Exception as e:
        return f'db-error: {e}', 500


@app.errorhandler(Exception)
def handle_any_error(e):
    """Niente più muro grigio: pagina chiara + traccia salvata in data/error.log."""
    from werkzeug.exceptions import HTTPException
    if isinstance(e, HTTPException) and e.code != 500:
        return e  # 404 ecc. gestiti normalmente
    tb = traceback.format_exc()
    err_logger.error('Errore su %s\n%s', request.path if request else '?', tb)
    try:
        return render_template('error.html', error=str(e), path=request.path,
                               log_path=ERROR_LOG), 500
    except Exception:
        return (f'<h2>Si è verificato un errore</h2><p>{e}</p>'
                f'<pre>{tb}</pre>'), 500

MESI_S = ['Gen', 'Feb', 'Mar', 'Apr', 'Mag', 'Giu',
          'Lug', 'Ago', 'Set', 'Ott', 'Nov', 'Dic']

def get_con():
    """Una connessione al database, chiusa da sola a fine richiesta.

    Prima ogni pagina chiudeva la sua a mano, e le uscite anticipate (un
    messaggio d'errore, un redirect) la lasciavano aperta con una scrittura a
    meta': la pagina dopo trovava «database is locked». Adesso, qualunque strada
    prenda la richiesta, quello che non e' stato salvato si annulla e il blocco
    sparisce. Chiudere a mano resta permesso: chiudere due volte non fa niente."""
    con = db.init()
    if has_app_context():
        g.setdefault('connessioni', []).append(con)
    return con


@app.teardown_appcontext
def _chiudi_connessioni(_errore):
    for con in g.pop('connessioni', []):
        try:
            con.close()
        except sqlite3.Error:
            pass


def fmt_date_it(iso):
    if not iso:
        return '—'
    try:
        return datetime.date.fromisoformat(iso).strftime('%d.%m.%Y')
    except ValueError:
        return iso


GIORNI = ('lun', 'mar', 'mer', 'gio', 'ven', 'sab', 'dom')


def fmt_giorno_settimana(iso):
    try:
        return GIORNI[datetime.date.fromisoformat(iso).weekday()]
    except (ValueError, TypeError):
        return ''


app.jinja_env.filters['dateit'] = fmt_date_it
app.jinja_env.filters['giorno_settimana'] = fmt_giorno_settimana
app.jinja_env.filters['compleanno'] = birthdays.da_mostrare
app.jinja_env.filters['sconto_valore'] = sconti.da_mostrare


@app.context_processor
def inject_globals():
    con = get_con()
    years = [r['year'] for r in con.execute(
        'SELECT DISTINCT year FROM invoices WHERE year IS NOT NULL AND deleted_at IS NULL ORDER BY year DESC')]
    impostazioni = db.get_settings(con)
    nome = impostazioni.get('business_name', '')
    # il menu mostra «Primi passi» solo finché resta qualcosa da fare: e' l'unico
    # modo per tornarci dopo aver chiuso il promemoria della Dashboard
    try:
        restano = len(ben.da_fare(ben.passi(con, impostazioni)))
    except Exception:                                   # pragma: no cover
        restano = 0
    # «Controlli» compare in barra solo se ha qualcosa da dire. Il conto si fa
    # sul database e basta — niente file, niente rete — perche' questa riga
    # gira a ogni pagina che si apre. Se dovesse inciampare, il menu resta
    # quello di sempre: una barra non deve poter spegnere l'app.
    try:
        da_sistemare = len(stats.health(con))
    except Exception:                                   # pragma: no cover
        da_sistemare = 0
    con.close()
    riga1, riga2 = branding.due_righe(nome)
    # «_» traduce nella lingua dell'app. Le pagine scrivono _('Fatture') e
    # ottengono l'italiano, l'inglese o il tedesco senza sapere quale sia.
    codice = lng.normalizza(impostazioni.get('lingua'))
    return {'all_years': years, 'current_year': datetime.date.today().year,
            'attivita': nome or 'La tua attività',
            'marchio_riga1': riga1, 'marchio_riga2': riga2,
            'logo_versione': branding.versione(),
            '_': lambda frase: lng.t(frase, codice),
            'lingua': codice, 'lingue': lng.LINGUE,
            'menu_gruppi': menu.gruppi(da_sistemare),
            'primi_passi_restano': restano,
            'versione_nuova': (_AGGIORNAMENTO or {}).get('stato') in ('nuova', 'riallinea'),
            'calendario_nome': impostazioni.get('calendario_nome') or 'il calendario delle sessioni',
            'calendario_storico_nome': (impostazioni.get('calendario_storico_nome')
                                        or 'il calendario storico')}


@app.route('/lingua/<codice>')
def cambia_lingua(codice):
    """Cambia la lingua dell'app e torna dov'eri.

    Solo la lingua dell'APP: quella dei documenti sta sul cliente, perche' la
    fattura la legge lui. Un codice che non conosciamo torna all'italiano
    invece di rompere la pagina.
    """
    con = get_con()
    db.set_setting(con, 'lingua', lng.normalizza(codice))
    con.commit()
    con.close()
    # si torna alla pagina di prima, ma solo se e' una pagina di questa app:
    # un indirizzo esterno nel referrer non deve poterci mandare altrove
    dove = request.referrer or ''
    if not dove.startswith(request.host_url):
        dove = url_for('dashboard')
    return redirect(dove)


# ---------------------------------------------------------------- dashboard
@app.route('/')
def dashboard():
    con = get_con()
    # app appena installata: la Dashboard di un archivio vuoto non dice niente
    # a nessuno. Meglio mostrare da dove si comincia, una volta sola.
    passi = ben.passi(con, db.get_settings(con))
    if ben.manca_l_essenziale(passi):
        con.close()
        return redirect(url_for('benvenuto'))
    if report_mese.da_mandare(db.get_settings(con), datetime.date.today()):
        _report_automatico_dietro()
    year = request.args.get('anno', type=int) or datetime.date.today().year
    k = stats.kpis(con, year)
    months = stats.monthly(con, year)
    settings = db.get_settings(con)
    try:
        registro = sess.carica()
    except Exception as e:                      # il registro non deve poter
        err_logger.error('Registro non letto: %s', e)       # spegnere la Dashboard
        registro = None
    cose = overview.da_fare(con, settings, registro, _cartella_backup())
    try:
        novita = overview.attivita(con, registro if registro is not None else {},
                                    lingua=settings.get('lingua'))
    except Exception as e:
        err_logger.error('Attività non costruita: %s', e)
        novita = []
    oggi = datetime.date.today()
    # il confronto col mese prima ha senso solo sull'anno in corso: se guardi
    # il 2024 il «questo mese» non esiste, e fingere che esista sarebbe peggio
    mese = stats.mese_su_mese(con, year, oggi.month) if year == oggi.year else None
    restano = ben.da_fare(passi)
    # chi compie gli anni da oggi a una settimana: il riquadro compare solo
    # quando c'e' qualcuno, e sparisce da solo il giorno dopo la festa
    compleanni = birthdays.in_arrivo(
        con.execute('SELECT id, name, compleanno, archived FROM clients').fetchall(), oggi)
    con.close()
    return render_template('dashboard.html', k=k, year=year, months=months,
                           cose=cose, novita=novita, restano=restano, compleanni=compleanni,
                           elenco_restano=', '.join(
                               lng.in_frase(lng.t(p['titolo'], _lingua_app()), _lingua_app())
                               for p in restano),
                           mese=mese, mesi_nome=lng.mesi_app(_lingua_app()),
                           saluto=settings.get('owner_first_name', '').strip(),
                           oggi_giorno=lng.giorni_app(_lingua_app())[oggi.weekday()],
                           oggi_numero=oggi.day,
                           oggi_mese=lng.mesi_app(_lingua_app())[oggi.month - 1])


@app.route('/performance')
def performance():
    """Come sta andando: i numeri che si guardano, non quelli su cui si agisce.

    Stavano tutti sulla Dashboard, e la Dashboard non riusciva piu' a dire
    quale fosse la cosa da fare. Qui hanno lo spazio per essere grafici veri.
    """
    con = get_con()
    year = request.args.get('anno', type=int) or datetime.date.today().year
    k = stats.kpis(con, year)
    months = stats.monthly(con, year)
    months_prev = stats.monthly(con, year - 1)
    yearly = stats.revenue_by_year(con)
    clients = stats.by_client(con, year)[:8]
    services = stats.by_service(con, year)
    stato = overview.stato_fatture(con, year)
    listino = db.crediti_clienti(con)
    max_month = max(months + months_prev + [1])
    max_year_v = max([v['invoiced'] for v in yearly.values()] + [1])
    max_client = max([c[1] for c in clients] + [1])
    max_service = max([s[1] for s in services] + [1])
    righe_da_decidere = righe_servizio.quante(con)

    # Quanto si e' LAVORATO, che non e' quanto si e' fatturato: un pacchetto si
    # fattura in un giorno e si consuma in tre mesi. Il registro puo' non
    # esserci ancora — chi non lavora a pacchetti non ne ha uno — e in quel
    # caso il pannello non compare, senza che nessuno se ne accorga.
    reg = sess.carica() if os.path.exists(sess.REGISTRY) else None

    # I numeri chiave guardano gli ultimi 12 mesi da oggi, non l'anno scelto:
    # sfogliando un anno vecchio non avrebbero senso, e non compaiono.
    chiave = kpi.tutti(con, reg, listino) if year == datetime.date.today().year else None
    con.close()
    lav = lav_prec = lav_tot = None
    lav_primo_anno = max_sedute = max_lav = 0
    if reg:
        lav = lavoro.per_mese(reg, listino, year)
        lav_prec = lavoro.per_mese(reg, listino, year - 1)
        lav_tot = lavoro.totali(lav)
        lav_primo_anno = lavoro.primo_anno(reg)
        max_sedute = max([m['sedute'] + m['esclusi'] for m in lav + lav_prec] + [1])
        max_lav = max([m['cents'] for m in lav + lav_prec] + [1])

    return render_template('performance.html', k=k, year=year, months=months,
                           months_prev=months_prev, mesi=MESI_S, yearly=yearly,
                           clients=clients, services=services, stato=stato,
                           max_month=max_month, max_year_v=max_year_v,
                           max_client=max_client, max_service=max_service,
                           legacy_years=stats.LEGACY_YEARS,
                           lav=lav, lav_prec=lav_prec, lav_tot=lav_tot,
                           lav_primo_anno=lav_primo_anno,
                           max_sedute=max_sedute, max_lav=max_lav,
                           righe_da_decidere=righe_da_decidere, chiave=chiave,
                           giorni_pazienza=overview.GIORNI_PAZIENZA)


@app.route('/benvenuto')
def benvenuto():
    """I primi passi. Ci si arriva da soli la prima volta, e ci si torna dal
    promemoria sulla Dashboard finché resta qualcosa da fare."""
    con = get_con()
    settings = db.get_settings(con)
    passi = ben.passi(con, settings)
    con.close()
    fatti, totali = ben.avanzamento(passi)
    return render_template('welcome.html', passi=passi, fatti=fatti, totali=totali,
                           essenziale_manca=ben.manca_l_essenziale(passi),
                           primo_avvio=fatti == 0)


# ---------------------------------------------------------------- nuova fattura
# Una fattura alla volta. Il numero si sceglie, poi si scrivono i file, poi la
# riga nel database: se due richieste facessero la strada insieme, troverebbero
# lo stesso numero libero e uscirebbero due fatture #7 con lo stesso file.
_BLOCCO_FATTURE = threading.Lock()

# Ogni modulo «Nuova fattura» nasce con un gettone suo. Premere Crea due volte,
# o tornare indietro e premerlo ancora, rimanda lo stesso gettone: la fattura
# esiste gia' e si va a quella, invece di farne una seconda uguale. Il
# gettone si ricorda solo finche' l'app e' accesa, ed e' abbastanza: serve a
# chi preme due volte nello stesso minuto, non a chi torna domani.
_GETTONI_USATI = collections.OrderedDict()
_GETTONI_TENUTI = 200


def _ricorda_gettone(gettone, inv_id):
    if not gettone:
        return
    _GETTONI_USATI[gettone] = inv_id
    while len(_GETTONI_USATI) > _GETTONI_TENUTI:
        _GETTONI_USATI.popitem(last=False)


@app.route('/nuova', methods=['GET', 'POST'])
def nuova():
    con = get_con()
    if request.method == 'POST':
        with _BLOCCO_FATTURE:
            return _crea_fattura(con)
    clients = con.execute('SELECT * FROM clients WHERE archived=0 ORDER BY name').fetchall()
    nxt = db.next_number(con)
    today = datetime.date.today()
    cestinata = con.execute('SELECT client_name FROM invoices WHERE number=? '
                            'AND deleted_at IS NOT NULL', (nxt,)).fetchone()
    elenco_servizi = srv.tutti(con, solo_attivi=True)
    pre = _precompila_abbonamento(con, request.args.get('abbonamento', type=int),
                                  request.args.get('mese', ''))
    con.close()
    return render_template('new_invoice.html', clients=clients, next_number=nxt,
                           gettone=secrets.token_hex(8),
                           today=today.isoformat(), servizi=elenco_servizi,
                           precompilato=pre,
                           cestinata=cestinata['client_name'] if cestinata else None)


def _precompila_abbonamento(con, ric_id, mese):
    """Il modulo già scritto per un mese di abbonamento, o None.

    Ritorna None anche quando quel mese NON è più da fare: un collegamento
    vecchio, o due schede aperte, non devono poter far nascere due volte la
    fattura dello stesso mese. Il controllo si rifà qui, sui fatti, e non ci si
    fida di quello che c'è scritto nell'indirizzo.
    """
    if not ric_id or not ric.valido(mese):
        return None
    reg = con.execute('SELECT r.*, c.name AS cliente, c.lingua AS lingua_cliente '
                      'FROM ricorrenti r JOIN clients c ON c.id=r.client_id '
                      'WHERE r.id=?', (ric_id,)).fetchone()
    if not reg:
        return None
    if mese in ric.periodi_coperti(con, ric_id):
        return None
    nomi = lng.MESI_DOC.get(reg['lingua_cliente'] or 'en', lng.MESI_DOC['en'])
    mesi_app = lng.MESI_DOC.get(_lingua_app(), lng.MESI_DOC['it'])
    descrizione, importo, servizio_id = ric.riga_per(con, reg, mese, nomi)
    return {'ricorrente_id': reg['id'], 'client_id': reg['client_id'],
            'cliente': reg['cliente'], 'mese': mese,
            'mese_scritto': '%s %s' % (mesi_app[int(mese[5:7]) - 1], mese[:4]),
            'descrizione': descrizione, 'importo': fmt_dash(importo),
            'servizio_id': servizio_id}


def _servizio_scelto(con, servizio_id):
    """Il servizio di quell'id, o None se non esiste — anche quando l'id e'
    troppo grande per una colonna sqlite: un id manomesso puo' superare
    2**63-1, e sqlite3 solleva OverflowError invece di dire semplicemente che
    non lo trova (stessa guardia di services.servizio_della_riga)."""
    if not servizio_id or servizio_id > 2**63 - 1:
        return None
    return srv.uno(con, servizio_id)


def _salva_fattura_e_sedute(con, number, client, intestatario, addr_lines, date_iso, year,
                            total, items, docx_path, pdf_path, qr_ref, ric_id, periodo):
    """Scrive la fattura (invoice + items) e prepara le sedute, in una sola
    transazione: se un guasto capita qui — righe_con_sedute, assegna_chiave_sedute
    o la lettura di `ricorrenti` possono fallire quanto le INSERT — la
    transazione si annulla E i file .docx/.pdf gia' scritti si tolgono. Senza
    questo, un guasto qui lascerebbe i file sul disco e il prossimo tentativo
    troverebbe la guardia dei file gia' scritti (l'exists() prima di questa
    funzione) a bloccare la strada, senza che la fattura sia mai stata salvata.

    Ritorna (inv_id, righe_sedute, chiave_sedute, doppione, giorno_rinnovo)."""
    try:
        cur = con.execute(
            'INSERT INTO invoices(number, client_id, client_name, client_address, date, year, '
            "total_cents, status, source, docx_path, pdf_path, created_at, qr_ref, "
            'ricorrente_id, periodo) '
            "VALUES(?,?,?,?,?,?,?, 'emessa', 'app', ?, ?, ?, ?, ?, ?)",
            (number, client['id'], intestatario, '\n'.join(addr_lines), date_iso, year,
             total, docx_path, pdf_path, db.now_iso(), qr_ref, ric_id, periodo))
        inv_id = cur.lastrowid
        for pos, it in enumerate(items):
            con.execute('INSERT INTO items(invoice_id,pos,qty,description,unit_cents,'
                        'total_cents,servizio_id) VALUES(?,?,?,?,?,?,?)',
                        (inv_id, pos, str(it['qty']), it['description'],
                         it['unit_cents'], it['total_cents'], it['servizio_id']))
            if it['ricorda']:
                srv.ricorda(con, it['description'], it['servizio_id'])
        # le sedute vanno al cliente della fattura: la sua chiave nasce qui, insieme
        # alla fattura, la prima volta che compra un servizio con sedute
        righe_sedute = srv.righe_con_sedute(con, items)
        chiave_sedute, doppione = (db.assegna_chiave_sedute(con, client['id'])
                                   if righe_sedute else (None, False))
        giorno_rinnovo = None
        if ric_id:
            regola = con.execute('SELECT giorno FROM ricorrenti WHERE id=?', (ric_id,)).fetchone()
            giorno_rinnovo = regola['giorno'] if regola else None
    except Exception:
        con.rollback()
        for p in (docx_path, pdf_path):
            if os.path.exists(p):
                os.remove(p)
        raise
    con.commit()
    return inv_id, righe_sedute, chiave_sedute, doppione, giorno_rinnovo


def _chiave_libera(con, name):
    """La chiave di un cliente nuovo: ricavata dal nome, mai gia' usata.

    Nomi diversi possono dare la stessa chiave («Jürg» e «Jörg», «Zoë» e «Zoé»:
    le lettere con l'accento spariscono). Prima il secondo riscriveva il primo,
    e la fattura partiva col nome nuovo all'indirizzo vecchio."""
    base = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-') or 'cliente'
    chiave, n = base, 1
    while con.execute('SELECT 1 FROM clients WHERE key=?', (chiave,)).fetchone():
        n += 1
        chiave = f'{base}-{n}'
    return chiave


def _cliente_omonimo(con, name):
    """Il cliente che ha gia' esattamente questo nome, se c'e'."""
    voluto = name.strip().casefold()
    for r in con.execute('SELECT id, name FROM clients'):
        if (r['name'] or '').strip().casefold() == voluto:
            return r
    return None


def _crea_fattura(con):
    f = request.form
    # --- lo stesso modulo premuto due volte ---
    gettone = (f.get('gettone') or '').strip()[:64]
    if gettone and gettone in _GETTONI_USATI:
        gia = _GETTONI_USATI[gettone]
        con.close()
        avvisa('Questa fattura era già stata creata: eccola. Non ne ho fatta una seconda.',
               'ok')
        return redirect(url_for('fattura', inv_id=gia))
    # --- cliente ---
    client_id = f.get('client_id', type=int)
    if f.get('nuovo_cliente') == '1':
        name = f.get('nc_nome', '').strip()
        a1 = f.get('nc_indirizzo1', '').strip()
        a2 = f.get('nc_indirizzo2', '').strip()
        if not name:
            avvisa('Nome del nuovo cliente mancante.', 'error')
            return redirect(url_for('nuova'))
        if _cliente_omonimo(con, name):
            con.close()
            avvisa('Esiste già un cliente di nome «{nome}»: sceglilo dall’elenco, '
                   'oppure aggiungi qualcosa al nome per distinguerli.', 'error', nome=name)
            return redirect(url_for('nuova'))
        cur = con.execute(
            'INSERT INTO clients(key, name, address1, address2, file_label, lingua) '
            'VALUES(?,?,?,?,?,?) RETURNING id',
            (_chiave_libera(con, name), name, a1, a2, name,
             lng.normalizza_doc(db.get_settings(con).get('lingua'))))
        client_id = cur.fetchone()['id']
    client = con.execute('SELECT * FROM clients WHERE id=?', (client_id,)).fetchone()
    if not client:
        avvisa('Seleziona un cliente.', 'error')
        return redirect(url_for('nuova'))
    addr_lines = [l for l in ([client['address1']] + (client['address2'] or '').split('\n')) if l]
    # Chi fa le sedute e chi riceve la fattura possono essere due persone
    # diverse (viene una persona, la fattura è intestata a un'altra).
    # Il nome sul documento e nel registro è l'intestatario; il nome del file
    # resta quello del cliente, così i documenti restano in fila con i vecchi.
    intestatario = (client['intestatario'] or '').strip() or client['name']

    # --- righe ---
    listino = con.execute('SELECT id, nome, attivo FROM servizi').fetchall()
    items = []
    total = 0
    # Il modulo numera le righe senza riutilizzare i numeri: chi aggiunge e
    # toglie righe si ritrova con la 9a, la 10a. Si leggono tutte quelle che
    # arrivano, in ordine, e nessuna puo' perdersi per strada.
    indici = sorted({int(m.group(1)) for chiave in f
                     for m in [re.fullmatch(r'(?:desc|qty|unit|tot)_(\d+)', chiave)] if m})
    for n_riga, i in enumerate(indici, 1):
        desc = f.get(f'desc_{i}', '').strip()
        qty_raw = f.get(f'qty_{i}', '').strip()
        unit_raw = f.get(f'unit_{i}', '').strip()
        tot_raw = f.get(f'tot_{i}', '').strip()
        if not desc and not tot_raw:
            continue
        qty = parse_qty(qty_raw or '1')
        unit_c = parse_amount(unit_raw)
        tot_c = parse_amount(tot_raw)
        if tot_c is None and unit_c is not None:
            tot_c = line_total(qty, unit_c)
        if tot_c is None:
            avvisa('Riga {n}: importo non riconosciuto («{cosa}»).', 'error',
                   n=n_riga, cosa=tot_raw or unit_raw)
            return redirect(url_for('nuova'))
        # Coerenza qty x unit = totale. Con quantita' 1 NON si blocca: e' il formato
        # che usi spesso sulle fatture-pacchetto (1 | "12 Sessions Pack" | 150.- | 1'800.-),
        # dove il prezzo unitario e' la tariffa a sessione e il totale e' il pacchetto.
        # Con quantita' maggiore di 1 una discrepanza e' invece un errore vero.
        if unit_c is not None and qty != 1:
            calc = line_total(qty, unit_c)
            if calc != tot_c:
                suggerimento = ''
                m = re.search(r'(\d+)\s*(?:x|×)?\s*(?:sessions?|credits?|crediti|sessioni)',
                              desc, re.I)
                if m and int(m.group(1)) != qty:
                    suggerimento = lng.t(' La descrizione parla di {quante} sessioni: '
                                         'forse la quantità è {quante}?',
                                         _lingua_app()).format(quante=m.group(1))
                avvisa('Riga {n}: {qty} × {unit} = {calc}, ma il totale riga indicato è '
                       '{tot}.{suggerimento} Correggi una delle cifre, oppure lascia '
                       'vuoto il totale e lo calcolo io.', 'error',
                       n=n_riga, qty=qty, unit=fmt_chf(unit_c), calc=fmt_chf(calc),
                       tot=fmt_chf(tot_c), suggerimento=suggerimento)
                return redirect(url_for('nuova'))
        servizio_id, ricorda = srv.servizio_della_riga(con, f.get(f'servizio_{i}'), desc, listino)
        items.append({'qty': qty, 'description': desc, 'unit_cents': unit_c,
                      'total_cents': tot_c, 'servizio_id': servizio_id, 'ricorda': ricorda})
        total += tot_c
    if not items:
        avvisa('Inserisci almeno una riga con descrizione e importo.', 'error')
        return redirect(url_for('nuova'))
    # gli sconti tolgono, ma una fattura non puo' andare sotto zero: la
    # QR-fattura non lo ammette, e quasi sempre e' un meno di troppo
    if total < 0:
        avvisa('Il totale della fattura è negativo ({tot}): controlla gli sconti.', 'error',
               tot=fmt_chf(total))
        return redirect(url_for('nuova'))

    # --- numero e data ---
    number = f.get('numero', type=int) or db.next_number(con)
    dup = con.execute('SELECT id FROM invoices WHERE number=? AND deleted_at IS NULL',
                      (number,)).fetchone()
    if dup:
        avvisa('Il numero #{n} esiste già. Il prossimo libero è #{libero}.', 'error',
               n=number, libero=db.next_number(con))
        return redirect(url_for('nuova'))
    # nel Cestino, ma il cliente l'ha gia' ricevuta o pagata: il numero resta suo
    if not db.numero_riusabile(con, number):
        avvisa('Il numero #{n} è di una fattura nel Cestino già spedita o pagata: '
               'non si può riusare. Il prossimo libero è #{libero}.', 'error',
               n=number, libero=db.next_number(con))
        return redirect(url_for('nuova'))
    # se quel numero appartiene solo a una fattura nel Cestino, si puo' riusare:
    # serve per rifare una fattura sbagliata senza lasciare buchi
    nel_cestino = con.execute('SELECT number FROM invoices WHERE number=? AND deleted_at IS NOT NULL',
                              (number,)).fetchone()
    date_iso = f.get('data') or datetime.date.today().isoformat()
    d = datetime.date.fromisoformat(date_iso)
    date_str = d.strftime('%d-%m-%y')
    year = d.year

    # --- genera file ---
    settings = db.get_settings(con)
    label = desktop.nome_file_sicuro(
        (client['file_label'] or client['name']).strip())
    fname = f'{label} #{number}'
    out_dir = os.path.join(INVOICE_DIR, str(year))
    docx_path = os.path.join(out_dir, fname + '.docx')
    pdf_path = os.path.join(out_dir, fname + '.pdf')
    if os.path.exists(docx_path) or os.path.exists(pdf_path):
        avvisa('Esiste già un file «{file}» — per sicurezza non sovrascrivo.', 'error',
               file=fname)
        return redirect(url_for('nuova'))
    # Da quale abbonamento nasce, e quale mese copre. Il mese si accetta solo
    # se e' ancora da fare: due schede aperte sulla stessa proposta non devono
    # poter produrre due fatture per settembre. La verifica si rifa' qui, un
    # attimo prima di scrivere, e non ci si fida di cio' che arriva dal modulo.
    ric_id = f.get('ricorrente_id', type=int)
    periodo = (f.get('periodo') or '').strip()
    if not ric_id:
        ric_id, periodo = None, ''
    elif not ric.valido(periodo) or periodo in ric.periodi_coperti(con, ric_id):
        con.close()
        avvisa('Quel mese risulta già fatturato: non ne faccio una seconda. '
               'Se la prima non va bene, buttala nel Cestino e il mese torna da fare.',
               'error')
        return redirect(url_for('abbonamenti'))

    # la lingua della fattura e' quella del CLIENTE: e' lui che la legge
    lingua_cliente = lng.normalizza_doc(
        client['lingua'] if 'lingua' in client.keys() else None)
    try:
        docgen.build_docx(docx_path, number, date_str, intestatario, addr_lines, items,
                          total, settings, lingua_cliente)
        # il riferimento della QR-fattura si decide QUI, una volta, e finisce sia
        # sul foglio che nel database: e' il filo che riportera' il versamento a
        # questa fattura, e i due capi devono essere lo stesso filo
        qr_ref = qrbill.riferimento_della_fattura(number, settings)
        pdfgen.build_pdf(pdf_path, number, date_str, intestatario, addr_lines, items,
                         total, settings, lingua_cliente, qr_ref)
    except Exception:
        # un file a meta' bloccherebbe la fattura dopo: «Esiste già un file»
        for p in (docx_path, pdf_path):
            if os.path.exists(p):
                os.remove(p)
        raise

    # --- VERIFICA AUTOMATICA: rileggo i file veri e controllo gli importi al centesimo.
    #     Se qualcosa non torna, NON salvo la fattura e rimuovo i file generati. ---
    problems = verify.verify_generated(docx_path, pdf_path, total, items)
    if problems:
        for p in (docx_path, pdf_path):
            if os.path.exists(p):
                os.remove(p)
        con.close()
        avvisa('⚠️ Fattura NON creata: la verifica automatica ha trovato un problema. '
               '{guai} Nessun file è stato salvato: controlla i dati e riprova.', 'error',
               guai=' '.join(problems))
        return redirect(url_for('nuova'))

    try:
        inv_id, righe_sedute, chiave_sedute, doppione, giorno_rinnovo = _salva_fattura_e_sedute(
            con, number, client, intestatario, addr_lines, date_iso, year, total, items,
            docx_path, pdf_path, qr_ref, ric_id, periodo)
        _ricorda_gettone(gettone, inv_id)
        # le fatture dello stesso cliente buttate nel Cestino: questa puo' essere
        # la versione rifatta di una di loro, e allora non da' sedute due volte
        cestinate = [x['number'] for x in con.execute(
            'SELECT number FROM invoices WHERE client_id=? AND deleted_at IS NOT NULL',
            (client['id'],))]
    except Exception as e:
        con.close()
        err_logger.error('Fattura #%s NON salvata: %s', number, e)
        avvisa('⚠️ Fattura NON creata: un problema ha impedito di prepararla. '
               'Nessun file è stato salvato: controlla i dati e riprova.', 'error')
        return redirect(url_for('nuova'))
    con.close()
    lg = _lingua_app()
    msg = lng.t('Fattura #{n} creata e verificata ✓ — {tot} (importo confermato '
                'identico su Word e PDF).', lg).format(n=number, tot=fmt_chf(total))
    if nel_cestino:
        msg += lng.t(' Il numero #{n} è stato riusato da una fattura nel Cestino.',
                     lg).format(n=number)
    # --- sedute: le porta la riga del servizio venduto ---
    avviso = None
    if righe_sedute:
        try:
            sess.ricarica()             # la chiave del cliente puo' essere appena nata
            with sess.modifica() as reg:
                frasi = sess.sedute_dalla_fattura(reg, chiave_sedute, number, date_iso,
                                                  righe_sedute, periodo, giorno_rinnovo,
                                                  sostituisce=cestinate)
            for frase, valori in frasi:
                msg += ' ' + lng.t(frase, lg).format(**valori)
            if doppione:
                avviso = lng.t('Nel calendario «{nome}» è anche il nome di un altro cliente: '
                               'scrivi nella scheda del cliente come compare nel calendario, '
                               'per esempio «{nome} R.».', lg).format(
                                   nome=sess.nome_cliente(chiave_sedute))
        except Exception as e:
            err_logger.error('Sedute non aggiornate per #%s: %s', number, e)
            avviso = lng.t('Non sono riuscito ad aggiornare le sedute per questa '
                           'fattura: controlla la pagina Crediti.', lg)
    # --- copia fuori dal Mac: una fattura appena fatta non deve stare in un
    # posto solo nemmeno per un minuto ---
    esito = backup.archivia_fuori(_cartella_backup(), motivo=f'fattura-{number}')
    if not esito['ok']:
        err_logger.error('Backup esterno fallito dopo #%s: %s', number, esito['errore'])
        avvisa('La fattura è salvata, ma la copia di sicurezza fuori dal Mac non è '
               'riuscita: {guaio} — controlla in Impostazioni.', 'error',
               guaio=esito['errore'])
    flash(msg, 'ok')
    if avviso:
        flash(avviso, 'error')
    return redirect(url_for('fattura', inv_id=inv_id))


# ---------------------------------------------------------------- elenco/dettaglio
@app.route('/fatture')
def fatture():
    con = get_con()
    # entrando si guarda l'anno in corso: e' quello che serve nove volte su
    # dieci. «Tutti gli anni» arriva come anno= vuoto, ed e' una scelta esplicita
    # che va rispettata; se nell'anno in corso non c'e' ancora niente si ripiega
    # sull'ultimo anno che ha fatture, per non aprire su una pagina vuota.
    if 'anno' in request.args:
        year = request.args.get('anno', type=int)
    else:
        anni = [r['year'] for r in con.execute(
            'SELECT DISTINCT year FROM invoices WHERE year IS NOT NULL '
            'AND deleted_at IS NULL ORDER BY year DESC')]
        oggi = datetime.date.today().year
        year = oggi if oggi in anni else (anni[0] if anni else None)
    q = request.args.get('q', '').strip()
    stato = request.args.get('stato', '')
    sql = 'SELECT * FROM invoices WHERE deleted_at IS NULL'
    args = []
    if year:
        sql += ' AND year=?'
        args.append(year)
    if q:
        sql += ' AND (client_name LIKE ? OR CAST(number AS TEXT) LIKE ?)'
        args += [f'%{q}%', f'%{q}%']
    if stato == 'ritardo':
        # non e' uno stato scritto sulla fattura: e' una cosa che si sa solo
        # incrociandola con l'estratto conto. Si filtra dopo, sui fatti.
        pass
    elif stato:
        sql += ' AND status=?'
        args.append(stato)
    invio = request.args.get('invio', '')
    if invio == 'inviate':
        sql += ' AND sent_at IS NOT NULL'
    elif invio == 'da-mandare':
        sql += (" AND sent_at IS NULL AND source='app'"
                ' AND (invio_saltato IS NULL OR invio_saltato = "")')
    sql += ' ORDER BY COALESCE(number, 0) DESC, date DESC'
    rows = con.execute(sql, args).fetchall()

    # Chi non ti ha ancora pagato, e da quanto. Il conto NON si rifa' qui: e'
    # lo stesso della Dashboard, che sa una cosa che il calendario da solo non
    # sa — una fattura non e' in ritardo finche' l'app non ha letto un estratto
    # conto abbastanza recente da poterlo dire. Due definizioni di «in ritardo»
    # nella stessa app litigherebbero, e chi guarda crederebbe a quella
    # sbagliata.
    impostazioni = db.get_settings(con)
    mancanti = overview.incassi_mancanti(con, impostazioni.get('banca_ultimo_estratto'))
    in_ritardo = {r['id'] for r in mancanti['in_ritardo']}
    ferme = overview.ferme_da(rows, in_ritardo)
    if stato == 'ritardo':
        rows = [r for r in rows if r['id'] in in_ritardo]
    tot = sum(r['total_cents'] or 0 for r in rows)
    con.close()
    return render_template('invoices.html', rows=rows, year=year, q=q, stato=stato,
                           invio=invio, tot=tot, ferme=ferme)


@app.route('/fattura/<int:inv_id>')
def fattura(inv_id):
    con = get_con()
    inv = con.execute('SELECT * FROM invoices WHERE id=?', (inv_id,)).fetchone()
    if not inv:
        abort(404)
    items = con.execute('SELECT * FROM items WHERE invoice_id=? ORDER BY pos', (inv_id,)).fetchall()
    settings = db.get_settings(con)
    src_root = settings['source_folder']
    con.close()
    has_src = bool(inv['source_file']) and os.path.exists(os.path.join(src_root, inv['source_file']))
    return render_template('invoice.html', inv=inv, items=items, has_src=has_src)


@app.route('/fattura/<int:inv_id>/invio-saltato', methods=['POST'])
def fattura_invio_saltato(inv_id):
    """«Questa non va spedita», e il ripensamento.

    Non cambia niente della fattura: cambia solo se l'app deve continuare a
    ricordartela. Reversibile, come «Questo mese no» degli abbonamenti — una
    decisione che non si puo' disfare non e' una decisione, e' una trappola.
    """
    con = get_con()
    inv = con.execute('SELECT number, invio_saltato FROM invoices WHERE id=?',
                      (inv_id,)).fetchone()
    if not inv:
        con.close()
        abort(404)
    saltata = bool((inv['invio_saltato'] or '').strip())
    con.execute('UPDATE invoices SET invio_saltato=? WHERE id=?',
                (None if saltata else db.now_iso(), inv_id))
    con.commit()
    con.close()
    if saltata:
        avvisa('Torna fra quelle da spedire.', 'ok')
    else:
        avvisa('Non te la ricordo più: la #{n} resta qui, ma non è più fra le cose '
               'da fare. Puoi ripensarci quando vuoi.', 'ok', n=inv['number'])
    return redirect(request.referrer or url_for('fattura', inv_id=inv_id))


@app.route('/fattura/<int:inv_id>/stato', methods=['POST'])
def toggle_stato(inv_id):
    con = get_con()
    inv = con.execute('SELECT status FROM invoices WHERE id=?', (inv_id,)).fetchone()
    if inv:
        new = 'pagata' if inv['status'] != 'pagata' else 'emessa'
        con.execute('UPDATE invoices SET status=? WHERE id=?', (new, inv_id))
        con.commit()
    con.close()
    return redirect(request.referrer or url_for('fatture'))


@app.route('/fattura/<int:inv_id>/file/<kind>')
def fattura_file(inv_id, kind):
    con = get_con()
    inv = con.execute('SELECT * FROM invoices WHERE id=?', (inv_id,)).fetchone()
    settings = db.get_settings(con)
    con.close()
    if not inv:
        abort(404)
    path = None
    if kind == 'pdf' and inv['pdf_path'] and os.path.exists(inv['pdf_path']):
        path = inv['pdf_path']
    elif kind == 'docx' and inv['docx_path'] and os.path.exists(inv['docx_path']):
        path = inv['docx_path']
    elif kind == 'src' and inv['source_file']:
        cand = os.path.join(settings['source_folder'], inv['source_file'])
        if os.path.exists(cand):
            path = cand
    if not path:
        abort(404)
    return send_file(path)


def _fatture_allegabili(con, inv):
    """Le altre fatture che potrebbero andare nella stessa mail.

    Due casi veri:
    - a una persona si manda la sua fattura piu' quella del coniuge, fatte lo
      stesso giorno: qui NON si filtra per cliente ma per tempo, cioe' le
      fatture recenti non ancora spedite;
    - allo stesso cliente si rimanda una fattura gia' spedita ma non ancora
      pagata («quella di settembre risulta ancora aperta, te la riallego»):
      questa vale solo per lo stesso cliente, e senza limite di tempo, perche'
      piu' e' vecchia piu' serve ricordarla.
    Solo fatture fatte con l'app: sono le uniche che hanno un PDF.
    """
    limite = (datetime.date.today() - datetime.timedelta(days=90)).isoformat()
    recenti = con.execute(
        "SELECT * FROM invoices WHERE deleted_at IS NULL AND id != ? "
        "AND sent_at IS NULL AND source = 'app' AND date >= ? "
        "ORDER BY COALESCE(number, 0) DESC LIMIT 8", (inv['id'], limite)).fetchall()
    if inv['client_id']:
        stesso, chi = 'client_id = ?', inv['client_id']
    else:
        stesso, chi = 'client_name = ?', inv['client_name']
    aperte = con.execute(
        "SELECT * FROM invoices WHERE deleted_at IS NULL AND id != ? "
        "AND sent_at IS NOT NULL AND COALESCE(status, '') != 'pagata' "
        "AND source = 'app' AND " + stesso + " "
        "ORDER BY COALESCE(number, 0) DESC LIMIT 8", (inv['id'], chi)).fetchall()
    return [r for r in list(recenti) + list(aperte)
            if r['pdf_path'] and os.path.exists(r['pdf_path'])]


def _oggetti_email(con, inv, cli):
    """Gli oggetti delle mail gia' partite: tutti, e quelli di questa persona.

    Servono a due cose diverse. Da tutti si impara come abbrevia i mesi (se una
    volta ha scritto «Sept», l'app continua a scrivere «Sept»); da quelli di
    questa persona si riparte quando sulla fattura non c'e' scritto il periodo.
    Ordine dal piu' vecchio al piu' recente: l'ultima parola e' quella buona.
    """
    email = ((cli['email'] if cli and 'email' in cli.keys() else '') or '').strip()
    righe = con.execute(
        "SELECT e.oggetto, e.destinatario, i.client_name "
        "FROM email_log e LEFT JOIN invoices i ON i.id = e.invoice_id "
        "WHERE e.esito = 'ok' AND COALESCE(e.prova, 0) = 0 AND COALESCE(e.oggetto, '') != '' "
        "ORDER BY e.id").fetchall()
    tutti = [r['oggetto'] for r in righe]
    suoi = [r['oggetto'] for r in righe
            if (email and (r['destinatario'] or '').strip().lower() == email.lower())
            or (r['client_name'] and r['client_name'] == inv['client_name'])]
    return tutti, suoi


def _percorsi_extra(con, ids, settings):
    """Da id di fattura a PDF da allegare. Ritorna anche cosa non si e' trovato."""
    out, mancanti = [], []
    for i in ids:
        r = con.execute('SELECT * FROM invoices WHERE id=? AND deleted_at IS NULL', (i,)).fetchone()
        if not r:
            continue
        p = mailer.allegato_di(r, settings)
        if p:
            out.append(p)
        else:
            mancanti.append(f"#{r['number']}")
    return out, mancanti


PAUSA_MINUTI = 20


def _lingua_app():
    """La lingua scelta, letta una volta sola per ogni richiesta."""
    if not hasattr(g, 'lingua_app'):
        con = get_con()
        g.lingua_app = lng.normalizza(db.get_settings(con).get('lingua'))
        con.close()
    return g.lingua_app


def avvisa(frase, categoria='ok', **valori):
    """Un messaggio in cima alla pagina, nella lingua dell'app.

    La frase italiana e' la chiave del dizionario, e i pezzi che cambiano
    (numeri, nomi, importi) arrivano a parte invece che gia' incollati
    dentro: una frase composta a pezzi non si potrebbe tradurre, perche'
    ogni lingua mette le parole in un ordine suo.
    """
    testo = lng.t(frase, _lingua_app())
    flash(testo.format(**valori) if valori else testo, categoria)


def _pausa_smtp(settings):
    """Dopo due password sbagliate l'app smette di provare per un po'.

    Non e' pignoleria: il server blocca l'indirizzo IP dopo pochi tentativi
    falliti, e da quel momento non funziona nemmeno la password giusta.
    """
    fino = settings.get('smtp_pausa_fino') or ''
    if not fino:
        return ''
    try:
        quando = datetime.datetime.fromisoformat(fino)
    except ValueError:
        return ''
    if datetime.datetime.now() >= quando:
        return ''
    restano = int((quando - datetime.datetime.now()).total_seconds() // 60) + 1
    return lng.t('Mi fermo qui. Il server ha già rifiutato la password due volte e al '
                 'terzo tentativo blocca il tuo indirizzo IP per un pezzo. Riprova fra '
                 '{restano} minuti, oppure correggi prima la password in Impostazioni: '
                 'salvarla azzera questa pausa.',
                 lng.normalizza(settings.get('lingua'))).format(restano=restano)


def _conta_fallimento(con, codice, errore):
    """Tiene il conto delle password rifiutate e mette in pausa al secondo no."""
    if codice != 'auth':
        return errore
    n = int(db.get_settings(con).get('smtp_fallimenti') or 0) + 1
    db.set_setting(con, 'smtp_fallimenti', str(n))
    if n >= 2:
        fino = datetime.datetime.now() + datetime.timedelta(minutes=PAUSA_MINUTI)
        db.set_setting(con, 'smtp_pausa_fino', fino.isoformat(timespec='seconds'))
        return errore + lng.t(
            ' È il {n}° rifiuto: non provo più per {minuti} minuti, altrimenti il '
            'server blocca il tuo indirizzo IP. Correggi la password in Impostazioni '
            '— salvarla toglie la pausa.',
            _lingua_app()).format(n=n, minuti=PAUSA_MINUTI)
    return errore


def _numeri_fatture(con, ids):
    """I numeri delle fatture allegate, nell'ordine in cui sono stati scelti."""
    fuori = []
    for i in ids:
        r = con.execute('SELECT number FROM invoices WHERE id=?', (i,)).fetchone()
        if r and r['number']:
            fuori.append(str(r['number']))
    return ', '.join(fuori)


def _intestazioni(msg, settings, destinatario=None):
    """Mittente, copia nascosta e testo, come sono partiti davvero."""
    copia = (settings.get('email_copia_a_me') == '1') and not destinatario
    return {
        'mittente': settings.get('email_from') or settings.get('smtp_user', ''),
        'ccn': settings.get('smtp_user', '') if copia else '',
        'corpo': msg.get('body') or '',
    }


def _registra_email(con, **campi):
    """Una riga nel registro delle email. Non deve mai far fallire un invio:
    la mail e' gia' partita, perdere la riga di diario e' meno grave."""
    campi.setdefault('sent_at', datetime.datetime.now().isoformat(timespec='seconds'))
    colonne = ('sent_at', 'destinatario', 'oggetto', 'fatture', 'invoice_id',
               'allegati', 'prova', 'esito', 'motivo', 'cartella',
               'mittente', 'ccn', 'corpo')
    try:
        con.execute(
            f"INSERT INTO email_log({','.join(colonne)}) "
            f"VALUES({','.join('?' * len(colonne))})",
            [campi.get(c, '') if c not in ('invoice_id', 'prova') else campi.get(c)
             for c in colonne])
        con.commit()
    except Exception as e:                       # pragma: no cover
        err_logger.error('Registro email non scritto: %s', e)


@app.route('/fattura/<int:inv_id>/email', methods=['GET', 'POST'])
def fattura_email(inv_id):
    """Anteprima e invio. Niente parte finche' non si preme un pulsante."""
    con = get_con()
    inv = con.execute('SELECT * FROM invoices WHERE id=?', (inv_id,)).fetchone()
    if inv is None:
        con.close()
        abort(404)
    cli = None
    if inv['client_id']:
        cli = con.execute('SELECT * FROM clients WHERE id=?', (inv['client_id'],)).fetchone()
    if cli is None:
        cli = con.execute('SELECT * FROM clients WHERE name=?', (inv['client_name'],)).fetchone()
    desc = [r['description'] for r in
            con.execute('SELECT description FROM items WHERE invoice_id=? ORDER BY pos', (inv_id,))]
    settings = db.get_settings(con)
    altre = _fatture_allegabili(con, inv)
    # le fatture dello stesso cliente stanno a vista; quelle di altri clienti in un
    # riquadro a parte: un clic sbagliato lì manderebbe a uno i dati di un altro
    altre_stesse = [a for a in altre if (a['client_id'] == inv['client_id'] if inv['client_id']
                                         else a['client_name'] == inv['client_name'])]
    altre_altri = [a for a in altre if a not in altre_stesse]
    posta_pronta = mailer.configurata(settings)

    f = request.form
    scelte = [int(x) for x in f.getlist('allega') if x.isdigit()]
    azione = f.get('azione', '')
    corpo = f.get('corpo') if 'corpo' in f else None
    # il modello scelto a mano vince sulla deduzione automatica; se non e' stato
    # scelto niente decide componi() guardando le righe della fattura
    modello = f.get('modello') or None
    extra, senza_pdf = _percorsi_extra(con, scelte, settings)
    tutti_oggetti, suoi_oggetti = _oggetti_email(con, inv, cli)
    mese = mailer.mese_oggetto(desc, suoi_oggetti, tutti_oggetti)
    servizio = srv.primo_della_fattura(con, inv_id)
    msg = mailer.componi(inv, cli, settings, desc, corpo, extra, modello, mese, servizio)
    # l'oggetto dell'altro modello serve gia' pronto: cosi' cambiando servizio
    # cambia subito, senza dover riscrivere anche il testo
    oggetti = {}
    for chiave, _nome in mailer.MODELLI:
        altro = mailer.componi(inv, cli, settings, desc, corpo, extra, chiave, mese, servizio)
        oggetti[chiave] = {'subject': altro['subject'], 'usa_mese': altro['usa_mese']}
    if senza_pdf:
        msg['problemi'].append('Di ' + ', '.join(senza_pdf) + " non esiste il PDF "
                               '(sono fatture vecchie salvate solo in Word): non posso allegarle.')

    # il testo mostrato: quello ricalcolato, oppure quello che sta ritoccando
    if azione in ('prova', 'invia') and (f.get('body') or f.get('body_html')):
        msg['subject'] = f.get('subject', msg['subject'])
        if f.get('body_html'):
            # il testo formattato arriva dal browser: si pulisce sempre, e il
            # solo testo di riserva si ricava da quello, cosi' le due versioni
            # dicono la stessa cosa. Senza formattazione parte solo testo.
            pulito = mailer.pulisci_html(f['body_html'])
            msg['body'] = mailer.testo_da_html(pulito)
            msg['html'] = pulito if mailer.ha_formato(pulito) else ''
        else:
            msg['body'] = f['body']

    def pagina():
        return render_template('email.html', inv=inv, cli=cli, msg=msg, settings=settings,
                               altre_stesse=altre_stesse, altre_altri=altre_altri,
                               posta_pronta=posta_pronta,
                               scelte=scelte, modelli=mailer.MODELLI,
                               oggetti=oggetti, segnaposto_mese=mailer.SEGNAPOSTO_MESE,
                               testo_html=msg.get('html') or mailer.html_da_testo(msg['body']),
                               corpo=corpo if corpo is not None
                               else mailer.testo_modello(settings, msg['modello'],
                                                         msg['lingua']))

    if azione in ('prova', 'invia'):
        pausa = _pausa_smtp(settings)
        if pausa:
            flash(pausa, 'error')
            con.close()
            return pagina()
        if not posta_pronta:
            avvisa('La posta non è ancora collegata: vai in Impostazioni e poi riprova. '
                   'Intanto il PDF della fattura lo puoi mandare dal tuo programma di posta.',
                   'error')
            con.close()
            return pagina()
        if msg['problemi']:
            avvisa("Non mando niente finché c'è un problema aperto: {guai}", 'error',
                   guai=' '.join(msg['problemi']))
            con.close()
            return pagina()
        destinatario = (settings.get('email_test_to') or settings.get('smtp_user')) \
            if azione == 'prova' else None
        numeri = _numeri_fatture(con, [inv_id] + scelte)
        allegati = ', '.join(os.path.basename(x) for x in msg.get('allegati') or [])
        ok, errore, codice = mailer.spedisci(msg, settings, destinatario)
        if not ok:
            err_logger.error('Invio email fallito per #%s: %s', inv['number'], errore)
            _registra_email(con, destinatario=destinatario or msg['to'],
                            oggetto=msg['subject'], fatture=numeri, invoice_id=inv_id,
                            allegati=allegati, prova=1 if azione == 'prova' else 0,
                            esito='errore', motivo=mailer._nascondi(errore, settings),
                            **_intestazioni(msg, settings, destinatario))
            avvisa('Non è partita: {guaio}', 'error',
                   guaio=_conta_fallimento(con, codice, errore))
            con.close()
            return pagina()
        db.set_setting(con, 'smtp_fallimenti', '0')
        db.set_setting(con, 'smtp_pausa_fino', '')
        # copia in «Inviata», cosi' la mail si ritrova da Mail e dal telefono come
        # tutte le altre. Vale anche per la prova: una prova che non prova il
        # deposito non proverebbe la cosa che interessa.
        copiata, perche, cartella = mailer.archivia_in_inviata(msg['_inviato'], settings)
        if copiata:
            if cartella and cartella != settings.get('imap_cartella'):
                db.set_setting(con, 'imap_cartella', cartella)
        else:
            err_logger.error('Copia in Inviata fallita per #%s: %s', inv['number'], perche)
            avvisa('La mail è partita, ma non sono riuscito a metterne una copia in '
                   'Inviata: {guaio}', 'error', guaio=perche)
        _registra_email(con, destinatario=destinatario or msg['to'],
                        oggetto=msg['subject'], fatture=numeri, invoice_id=inv_id,
                        allegati=allegati, prova=1 if azione == 'prova' else 0,
                        esito='ok', cartella=cartella if copiata else '',
                        motivo='' if copiata else 'copia in Inviata non riuscita: ' + perche,
                        **_intestazioni(msg, settings, destinatario))
        if azione == 'prova':
            dove = (lng.t(' e ne trovi la copia in «{cartella}»',
                          _lingua_app()).format(cartella=cartella) if copiata else '')
            avvisa("Prova inviata a {a}{dove}. Guarda com'è arrivata prima di mandarla "
                   'al cliente.', 'ok', a=destinatario, dove=dove)
            con.close()
            return pagina()
        adesso = datetime.datetime.now().isoformat(timespec='seconds')
        for i in [inv_id] + scelte:
            con.execute('UPDATE invoices SET sent_at=? WHERE id=?', (adesso, i))
        con.commit()
        con.close()
        quante = 1 + len(scelte)
        adesso_it = datetime.datetime.now()
        avvisa('Fattura inviata a {a} il {data} alle {ora}.' if quante == 1
               else '{quante} fatture inviate a {a} il {data} alle {ora}.', 'ok',
               quante=quante, a=msg['to'], data=adesso_it.strftime('%d.%m.%Y'),
               ora=adesso_it.strftime('%H:%M'))
        return redirect(url_for('fattura', inv_id=inv_id))

    con.close()
    return pagina()


@app.route('/fattura/<int:inv_id>/elimina', methods=['POST'])
def elimina(inv_id):
    con = get_con()
    inv = con.execute('SELECT * FROM invoices WHERE id=?', (inv_id,)).fetchone()
    if not inv:
        abort(404)
    if inv['source'] != 'app':
        avvisa('Le fatture importate dallo storico non si possono eliminare da qui.', 'error')
        con.close()
        return redirect(url_for('fattura', inv_id=inv_id))
    # backup del database PRIMA di toccare qualsiasi cosa
    backup.make_backup(f"prima-eliminazione-{inv['number']}")
    # eliminazione REVERSIBILE: la fattura non viene cancellata, va nel Cestino.
    # I file vengono spostati (mai eliminati) e tornano al loro posto se ripristini.
    os.makedirs(TRASH_DIR, exist_ok=True)
    for p in (inv['docx_path'], inv['pdf_path']):
        if p and os.path.exists(p):
            dest = os.path.join(TRASH_DIR, os.path.basename(p))
            if os.path.exists(dest):
                dest = os.path.join(TRASH_DIR, f"{inv['id']}-{os.path.basename(p)}")
            shutil.move(p, dest)
    con.execute('UPDATE invoices SET deleted_at=?, deleted_reason=? WHERE id=?',
                (db.now_iso(), (request.form.get('motivo') or '').strip(), inv_id))
    con.commit()
    con.close()
    avvisa('Fattura #{n} spostata nel Cestino. Nulla è andato perso: puoi '
           'ripristinarla dalla pagina Cestino.', 'ok', n=inv['number'])
    return redirect(url_for('fatture'))


@app.route('/cestino')
def cestino():
    con = get_con()
    rows = con.execute('SELECT * FROM invoices WHERE deleted_at IS NOT NULL '
                       'ORDER BY deleted_at DESC').fetchall()
    backups = backup.list_backups()
    con.close()
    lg = _lingua_app()
    for b in backups[:12]:
        b['motivo'] = backup.motivo_in_parole(b.get('reason') or '', lg)
    return render_template('trash.html', rows=rows, backups=backups[:12],
                           n_backups=len(backups), trash_dir=TRASH_DIR)


@app.route('/cestino/<int:inv_id>/ripristina', methods=['POST'])
def cestino_ripristina(inv_id):
    con = get_con()
    inv = con.execute('SELECT * FROM invoices WHERE id=?', (inv_id,)).fetchone()
    if not inv or not inv['deleted_at']:
        con.close()
        abort(404)
    # Il numero di una fattura buttata si puo' riusare, e a quel punto un'altra
    # fattura attiva lo porta: riportarla indietro darebbe due fatture con lo
    # stesso numero (e gli stessi file). Si rifiuta, e non si cambia niente.
    altra = con.execute('SELECT id FROM invoices WHERE number=? AND deleted_at IS NULL AND id<>?',
                        (inv['number'], inv_id)).fetchone()
    if altra:
        con.close()
        avvisa('Non la ripristino: il numero #{n} è già usato da un’altra fattura. '
               'Se serve, buttala nel Cestino e poi ripristina questa.', 'error',
               n=inv['number'])
        return redirect(url_for('cestino'))
    # rimetto i file al loro posto
    restored = 0
    for p in (inv['docx_path'], inv['pdf_path']):
        if not p:
            continue
        base = os.path.basename(p)
        for cand in (os.path.join(TRASH_DIR, base),
                     os.path.join(TRASH_DIR, f"{inv['id']}-{base}")):
            if os.path.exists(cand) and not os.path.exists(p):
                os.makedirs(os.path.dirname(p), exist_ok=True)
                shutil.move(cand, p)
                restored += 1
                break
    con.execute('UPDATE invoices SET deleted_at=NULL, deleted_reason="" WHERE id=?', (inv_id,))
    con.commit()
    con.close()
    avvisa('Fattura #{n} ripristinata ({quanti} file rimessi al loro posto).', 'ok',
           n=inv['number'], quanti=restored)
    # il pacchetto di questa fattura, se era stato tolto, non torna da solo:
    # le sedute fatte sono gia' andate altrove e rimetterle conterebbe doppio
    for p in sess.carica().get('pacchetti_tolti') or []:
        if p.get('fattura_numero') == inv['number']:
            avvisa('Il pacchetto {pid} di questa fattura era stato tolto e non torna da solo: le sedute già fatte sono state spostate. Controlla i crediti di {cliente} nella pagina Crediti.', 'error', pid=p['id'], cliente=p.get('cliente', ''))
    return redirect(url_for('fattura', inv_id=inv_id))


# ------------------------------------------------------------ abbonamenti
@app.route('/abbonamenti')
def abbonamenti():
    """Le fatture che tornano uguali ogni mese: la regola, e cosa è da fare."""
    con = get_con()
    lg = _lingua_app()
    coda = ric.da_fare(con, mesi_per_lingua=lng.MESI_DOC)
    regole = ric.regole(con)
    questo_mese = ric.mese_di(datetime.date.today())
    saltati, anteprima, pagamenti = {}, {}, {}
    for reg in regole:
        righe = con.execute('SELECT periodo FROM ricorrenti_saltati WHERE ricorrente_id=? '
                            'ORDER BY periodo DESC LIMIT 6', (reg['id'],)).fetchall()
        if righe:
            saltati[reg['id']] = [x['periodo'] for x in righe]
        # la riga come la scriverebbe oggi: il servizio puo' aver cambiato nome
        nomi = lng.MESI_DOC.get(reg['lingua_cliente'] or 'en', lng.MESI_DOC['en'])
        anteprima[reg['id']] = ric.riga_per(con, reg, questo_mese, nomi)
        # quando paga, rispetto al periodo coperto: lo dicono gli estratti conto
        pagamenti[reg['id']] = ric.quando_paga(con, reg)
    clienti = con.execute('SELECT id, name FROM clients WHERE archived=0 '
                          'ORDER BY name').fetchall()
    servizi_mese = [s for s in srv.tutti(con, solo_attivi=True) if s['ogni_mese']]
    con.close()
    mesi = lng.MESI_DOC.get(lg, lng.MESI_DOC['it'])
    prossimo = ric.mese_succ(questo_mese)
    return render_template('subscriptions.html', coda=coda, regole=regole,
                           clienti=clienti, saltati=saltati, mesi=mesi,
                           anteprima=anteprima, servizi_mese=servizi_mese,
                           pagamenti=pagamenti,
                           esempio_date=ric.descrizione_per('{dal} – {al}', prossimo, mesi, 1),
                           esempio_mese=mesi[int(prossimo[5:7]) - 1],
                           mese_corrente=questo_mese)


@app.route('/abbonamenti/nuovo', methods=['POST'])
def abbonamenti_nuovo():
    f = request.form
    client_id = f.get('client_id', type=int)
    servizio_id = f.get('servizio_id', type=int)
    stile = f.get('stile') if f.get('stile') in ric.STILI else 'date'
    giorno = min(max(f.get('giorno', type=int) or 1, 1), 31)
    dal = (f.get('dal') or '').strip()
    con = get_con()
    servizio = _servizio_scelto(con, servizio_id)
    if not client_id or servizio is None or not servizio['attivo'] or not servizio['ogni_mese']:
        con.close()
        avvisa('Per un abbonamento servono il cliente e un servizio «ogni mese».', 'error')
        return redirect(url_for('abbonamenti'))
    if not ric.valido(dal):
        dal = ric.mese_di(datetime.date.today())
    # testo e importo restano vuoti: li danno il servizio e l'ultima fattura,
    # ogni volta che la fattura si prepara
    con.execute('INSERT INTO ricorrenti(client_id, descrizione, importo_cents, giorno, dal, '
                "attiva, creata_il, servizio_id, stile) VALUES(?, '', 0, ?, ?, 1, ?, ?, ?)",
                (client_id, giorno, dal, db.now_iso(), servizio_id, stile))
    con.commit()
    con.close()
    avvisa('Abbonamento salvato. Da qui in avanti te lo ricordo io: '
           "l'app prepara la fattura, la crei tu.", 'ok')
    return redirect(url_for('abbonamenti'))


@app.route('/abbonamenti/stato', methods=['POST'])
def abbonamenti_stato():
    """Sospende, riattiva o cancella una regola. Le fatture fatte non si toccano."""
    ric_id = request.form.get('id', type=int)
    azione = request.form.get('azione', '')
    con = get_con()
    if azione == 'cancella':
        con.execute('DELETE FROM ricorrenti WHERE id=?', (ric_id,))
        con.execute('DELETE FROM ricorrenti_saltati WHERE ricorrente_id=?', (ric_id,))
        # le fatture gia' nate restano, e restano legate al loro mese: cosa e'
        # stato fatturato e' un fatto, e non cambia perche' cambi idea adesso
    else:
        con.execute('UPDATE ricorrenti SET attiva=? WHERE id=?',
                    (0 if azione == 'sospendi' else 1, ric_id))
    con.commit()
    con.close()
    # il messaggio solo dopo il commit: per la lingua apre una connessione sua,
    # e con la modifica ancora in corso troverebbe il database bloccato
    if azione == 'cancella':
        avvisa('Abbonamento cancellato. Le fatture già fatte restano dove sono.', 'ok')
    else:
        avvisa('Abbonamento sospeso: non te lo ricordo più finché non lo riattivi.'
               if azione == 'sospendi' else 'Abbonamento riattivato.', 'ok')
    return redirect(url_for('abbonamenti'))


@app.route('/abbonamenti/salta', methods=['POST'])
def abbonamenti_salta():
    """«Questo mese no». Il buco resta visibile, ma smette di essere una domanda."""
    ric_id = request.form.get('id', type=int)
    periodo = (request.form.get('periodo') or '').strip()
    con = get_con()
    if request.form.get('azione') == 'riprendi':
        ric.riprendi(con, ric_id, periodo)
        avvisa('Rimesso fra i mesi da fatturare.', 'ok')
    elif ric.salta(con, ric_id, periodo):
        avvisa('Mese saltato: non te lo chiedo più. Se cambi idea lo rimetti '
               "da qui, in fondo alla riga dell'abbonamento.", 'ok')
    con.close()
    return redirect(url_for('abbonamenti'))


# ---------------------------------------------------------------- clienti
@app.route('/clienti')
def clienti():
    con = get_con()
    rows = con.execute('SELECT * FROM clients ORDER BY archived, name').fetchall()
    stats_c = {}
    for r in con.execute('SELECT client_id, COUNT(*) n, SUM(total_cents) t, MAX(date) last '
                         'FROM invoices WHERE client_id IS NOT NULL AND deleted_at IS NULL GROUP BY client_id'):
        stats_c[r['client_id']] = r
    st = db.get_settings(con)
    compagni = db.compagni_possibili(con)
    con.close()
    # come si chiudono le mail: si mostra il testo vero, non un esempio
    codice = lng.normalizza(st.get('lingua'))
    saluti = {lg: {t: (mailer.saluto_di(st, t, lg)
                       or lng.t('(non ancora scritto)', codice)).strip()
                   for t in ('informale', 'formale')}
              for lg in db.LINGUE_MODELLI}
    return render_template('clients.html', rows=rows, stats_c=stats_c, saluti=saluti,
                           compagni=compagni, compagni_id={x['id'] for x in compagni},
                           nomi={x['id']: x['name'] for x in rows})


@app.route('/cliente/<int:cid>', methods=['POST'])
def cliente_salva(cid):
    f = request.form
    con = get_con()
    # Un compleanno che non si capisce non si salva, ma non si butta il resto
    # della scheda: si tiene quello di prima e lo si dice. E se il modulo quel
    # campo non ce l'ha proprio, il compleanno non si tocca.
    vecchio = con.execute('SELECT compleanno, nome_calendario, compagno_id, chiave_sedute '
                          'FROM clients WHERE id=?', (cid,)).fetchone()
    compleanno = (vecchio['compleanno'] or '') if vecchio else ''
    perche = ''
    if 'compleanno' in f:
        letto, perche = birthdays.leggi_compleanno(f.get('compleanno'))
        if letto is not None:
            compleanno = letto
    # La parte «Sedute» segue la stessa regola. Un nome che nel calendario e'
    # gia' di un altro cliente farebbe scalare le sedute dell'uno all'altro:
    # quello non si salva, e la parte resta com'era.
    nome_cal = (vecchio['nome_calendario'] or '') if vecchio else ''
    compagno_id = vecchio['compagno_id'] if vecchio else None
    doppio = None
    if 'nome_calendario' in f:
        nuovo_cal = f.get('nome_calendario', '').strip()
        nuovo_compagno = f.get('compagno_id', type=int)
        ammessi = {x['id'] for x in db.compagni_possibili(con)} - {cid}
        if nuovo_compagno not in ammessi and nuovo_compagno != compagno_id:
            nuovo_compagno = None
        con_sedute = bool(vecchio and vecchio['chiave_sedute']) or bool(nuovo_compagno)
        if con_sedute and not f.get('archived'):
            doppio = db.nome_calendario_doppio(con, cid, nuovo_cal, f.get('name', '').strip())
        if doppio is None:
            nome_cal, compagno_id = nuovo_cal, nuovo_compagno
    # 'tono' c'era nel modulo ma non qui: il menu «come ti firmi» si poteva
    # cambiare e non veniva mai salvato
    con.execute('UPDATE clients SET name=?, address1=?, address2=?, file_label=?, notes=?, '
                'email=?, tono=?, lingua=?, paga_come=?, intestatario=?, abbonamento=?, '
                'archived=?, compleanno=?, nome_calendario=?, compagno_id=? WHERE id=?',
                (f.get('name', '').strip(), f.get('address1', '').strip(),
                 f.get('address2', '').strip(), f.get('file_label', '').strip(),
                 f.get('notes', '').strip(), f.get('email', '').strip(),
                 'formale' if f.get('tono') == 'formale' else 'informale',
                 lng.normalizza_doc(f.get('lingua')),
                 f.get('paga_come', '').strip(),
                 f.get('intestatario', '').strip(),
                 1 if f.get('abbonamento') else 0,
                 1 if f.get('archived') else 0, compleanno, nome_cal, compagno_id, cid))
    # Lo sconto: uno che non si capisce non si salva, resta quello di prima.
    # Se il modulo il campo non ce l'ha, lo sconto non si tocca.
    perche_sconto = ''
    if 'sconto_tipo' in f:
        tipo, valore, perche_sconto = sconti.leggi(f.get('sconto_tipo'),
                                                    f.get('sconto_valore', ''))
        if not perche_sconto:
            con.execute('UPDATE clients SET sconto_tipo=?, sconto_valore=?, sconto_nome=? '
                        'WHERE id=?', (tipo, valore, f.get('sconto_nome', '').strip(), cid))
    if vecchio is not None and compagno_id and not vecchio['chiave_sedute']:
        # chi si allena con un altro entra nel conto delle sedute anche senza
        # fatture sue: il pacchetto lo paga l'altro
        db.assegna_chiave_sedute(con, cid)
    con.commit()
    con.close()
    sess.ricarica()             # il calendario si rilegge con i nomi nuovi
    if perche:
        avvisa('Cliente aggiornato, ma il compleanno è rimasto quello di prima. {motivo}',
               'error', motivo=lng.t(perche, _lingua_app()))
    if doppio and doppio[1]:
        avvisa('Cliente aggiornato, ma la parte «Sedute» è rimasta com’era: nel calendario '
               'avrebbe lo stesso nome di {altro}. Scrivi un nome che li distingua, per '
               'esempio «{proposta}».', 'error', altro=doppio[0], proposta=doppio[1])
    elif doppio:
        avvisa('Cliente aggiornato, ma la parte «Sedute» è rimasta com’era: nel calendario '
               'avrebbe lo stesso nome di {altro}. Scrivi un nome che li distingua.',
               'error', altro=doppio[0])
    if perche_sconto:
        avvisa('Cliente aggiornato, ma lo sconto è rimasto quello di prima. {motivo}',
               'error', motivo=lng.t(perche_sconto, _lingua_app()))
    if not perche and not doppio and not perche_sconto:
        avvisa('Cliente aggiornato.', 'ok')
    return redirect(url_for('clienti'))


@app.route('/cliente/nuovo', methods=['POST'])
def cliente_nuovo():
    f = request.form
    name = f.get('name', '').strip()
    if not name:
        avvisa('Nome mancante.', 'error')
        return redirect(url_for('clienti'))
    con = get_con()
    if _cliente_omonimo(con, name):
        con.close()
        avvisa('Esiste già un cliente di nome «{nome}»: sceglilo dall’elenco, '
               'oppure aggiungi qualcosa al nome per distinguerli.', 'error', nome=name)
        return redirect(url_for('clienti'))
    compleanno, perche = birthdays.leggi_compleanno(f.get('compleanno'))
    # i documenti del cliente nuovo escono nella lingua dell'app, non per forza in
    # inglese: chi compra l'app in italiano non vuole fatture inglesi senza averlo chiesto
    con.execute('INSERT INTO clients(key,name,address1,address2,file_label,email,'
                'compleanno,lingua) VALUES(?,?,?,?,?,?,?,?)',
                (_chiave_libera(con, name), name, f.get('address1', '').strip(),
                 f.get('address2', '').strip(),
                 f.get('file_label', '').strip() or name, f.get('email', '').strip(),
                 compleanno or '', lng.normalizza_doc(db.get_settings(con).get('lingua'))))
    con.commit()
    con.close()
    if perche:
        # il cliente c'e', il compleanno no: un messaggio solo, che dice tutte e due
        avvisa('Cliente «{nome}» aggiunto, ma senza compleanno. {motivo}', 'error',
               nome=name, motivo=lng.t(perche, _lingua_app()))
    else:
        avvisa('Cliente «{nome}» aggiunto.', 'ok', nome=name)
    return redirect(url_for('clienti'))


# ---------------------------------------------------------------- servizi
def _pagina_servizi(con, bozza=None, bozza_id=None):
    """L'elenco dei servizi. Con una bozza, la sua scheda resta aperta con
    quello che era stato scritto: una scheda che si svuota dopo un errore fa
    riscrivere tutto, e al secondo tentativo uno lascia perdere."""
    servizi_pagina = srv.per_la_pagina(con, _lingua_app())
    return render_template('services.html',
                           attivi=[s for s in servizi_pagina if s['attivo']],
                           vecchi=[s for s in servizi_pagina if not s['attivo']],
                           bozza=bozza, bozza_id=bozza_id,
                           righe_da_decidere=righe_servizio.quante(con))


@app.route('/servizi')
def servizi():
    """Quello che vendi: nome, prezzo, e se comprende sedute."""
    con = get_con()
    try:
        bozza = None
        da_riga = request.args.get('da_riga')
        if da_riga:
            # «Nuovo servizio con questo nome…» dalla pagina delle righe
            elemento = next((e for e in righe_servizio.da_decidere(con)
                             if e['chiave'] == da_riga), None)
            if elemento:
                registro = sess.carica() if os.path.exists(sess.REGISTRY) else None
                bozza = righe_servizio.per_nuovo_servizio(elemento, registro)
        return _pagina_servizi(con, bozza=bozza)
    finally:
        con.close()


@app.route('/servizi/salva', methods=['POST'])
def servizi_salva():
    sid = request.form.get('id', type=int)
    dati = srv.dal_modulo(request.form)
    dati['da_riga'] = request.form.get('da_riga', '')
    con = get_con()
    try:
        errori = srv.controlla(con, dati, sid)
        if errori:
            for frase, valori in errori:
                avvisa(frase, 'error', **valori)
            if sid:
                dati['id'] = sid
            return _pagina_servizi(con, bozza=dati, bozza_id=sid)
        nuovo_id = srv.salva(con, dati, sid)
        if dati['da_riga']:
            righe_servizio.decidi(con, dati['da_riga'], nuovo_id)
            con.commit()
    finally:
        con.close()
    if dati['da_riga']:
        avvisa('«{nome}» salvato e collegato alle sue righe.', 'ok', nome=dati['nome'])
        return redirect(url_for('servizi_righe'))
    avvisa('«{nome}» salvato.', 'ok', nome=dati['nome'])
    return redirect(url_for('servizi'))


@app.route('/servizi/<int:sid>/vendita', methods=['POST'])
def servizi_vendita(sid):
    """«Non lo vendo più», e il ripensamento. Un servizio non si cancella."""
    riprendi = request.form.get('azione') == 'riprendi'
    con = get_con()
    fatto = srv.archivia(con, sid, attivo=1 if riprendi else 0)
    con.close()
    if not fatto:
        avvisa('Non posso rimetterlo in vendita: un altro servizio in vendita ha già lo '
               'stesso nome.', 'error')
    elif riprendi:
        avvisa('Di nuovo in vendita: il pulsante torna nella nuova fattura.', 'ok')
    else:
        avvisa('Tolto dai pulsanti della fattura. Le fatture già fatte non cambiano.', 'ok')
    return redirect(url_for('servizi'))


@app.route('/servizi/righe', methods=['GET', 'POST'])
def servizi_righe():
    """Le righe vecchie che l'app non ha saputo collegare a un servizio."""
    con = get_con()
    if request.method == 'POST':
        decise, nuovo, n = 0, None, 0
        # si decide per testo, non per posizione: se l'elenco e' cambiato nel
        # frattempo, una posizione sbagliata darebbe il servizio alle righe altrui
        while f'chiave_{n}' in request.form and n < 1000:
            chiave = request.form[f'chiave_{n}']
            scelta = request.form.get(f'scelta_{n}', '')
            if scelta == 'nuovo':
                nuovo = nuovo or chiave
            elif scelta.isdigit():
                decise += righe_servizio.decidi(con, chiave, int(scelta))
            n += 1
        con.commit()
        con.close()
        if nuovo:
            return redirect(url_for('servizi', da_riga=nuovo))
        avvisa('Righe sistemate: {n}.', 'ok', n=decise)
        return redirect(url_for('servizi_righe'))
    elementi = righe_servizio.da_decidere(con)
    listino = srv.tutti(con)
    for el in elementi:
        el['ipotesi'] = righe_servizio.ipotesi(el, listino)
    con.close()
    return render_template('service_lines.html', elementi=elementi, servizi=listino)


# ---------------------------------------------------------------- commercialista
@app.route('/commercialista')
def commercialista():
    con = get_con()
    yearly = stats.revenue_by_year(con)
    settings = db.get_settings(con)
    con.close()
    pkgs = sorted(glob.glob(os.path.join(exports.EXPORT_DIR, '*.zip')), reverse=True)
    return render_template('accountant.html', yearly=yearly, settings=settings,
                           pkgs=[os.path.basename(p) for p in pkgs],
                           legacy_years=stats.LEGACY_YEARS)


@app.route('/commercialista/genera', methods=['POST'])
def commercialista_genera():
    year = request.form.get('anno', type=int)
    con = get_con()
    settings = db.get_settings(con)
    res = exports.build_package(con, year, settings, settings['source_folder'],
                                exports.lingua_pacchetto(settings, _lingua_app()))
    con.close()
    lg = _lingua_app()
    msg = lng.t('Pacchetto {anno} pronto: Excel + PDF riepilogo + {quante} fatture '
                'PDF. Zip: {zip}', lg).format(anno=year, quante=res['copied'],
                                              zip=os.path.basename(res['zip']))
    if res['missing']:
        msg += lng.t(' — PDF non trovati per: {elenco}', lg).format(
            elenco=', '.join(res['missing'][:6]))
    flash(msg, 'ok')
    desktop.apri(res['folder'])
    return redirect(url_for('commercialista'))


@app.route('/esporti/<path:fname>')
def esporti_file(fname):
    # send_from_directory non esce mai dalla cartella: «..» e percorsi assoluti
    # danno 404, invece di consegnare il database o il codice dell'app
    return send_from_directory(exports.EXPORT_DIR, fname, as_attachment=True)


# ---------------------------------------------------------------- crediti
MINUTI_FRA_SINCRONIZZAZIONI = 15


def _sincronizza_calendario(forzata=False):
    """Legge il calendario delle sessioni e aggiorna i crediti.

    Ritorna (esito, messaggio). Non solleva mai: se il calendario non risponde
    si continua a mostrare l'ultima situazione conosciuta, che e' molto meglio
    di una pagina di errore al posto dei propri dati.
    """
    import sync_sessions
    con = get_con()
    s = db.get_settings(con)
    con.close()
    url = (s.get('calendario_ics') or '').strip()
    if not url:
        return 'spento', ''
    ultimo = s.get('calendario_ultimo') or ''
    if not forzata and ultimo:
        try:
            quando = datetime.datetime.fromisoformat(ultimo)
            if (datetime.datetime.now() - quando).total_seconds() < MINUTI_FRA_SINCRONIZZAZIONI * 60:
                return 'recente', ''
        except ValueError:
            pass
    reg = sess.carica()
    da, a = sync_sessions.finestra(reg)
    if da > a:
        return 'niente', ''
    # il confronto guarda anche indietro: il file iCal si scarica una volta
    # sola e si legge sull'intervallo piu' largo dei due
    indietro, oggi_ = conferme.finestra(datetime.date.today())
    da_leggere = min(da, indietro)
    try:
        testo = calendar_feed.scarica(url)
        eventi = calendar_feed.leggi(testo, da_leggere, a, e_testo=True)
    except Exception as e:
        err_logger.error('Lettura calendario fallita: %s', e)
        return 'errore', f'{type(e).__name__}: {e}'
    try:
        # Il registro si rilegge DOPO lo scarico, sotto blocco: in quei secondi
        # una fattura puo' aver aperto un pacchetto, e la copia letta prima non
        # lo conosce. Riscriverla lo cancellava.
        # Prima il confronto (una seduta spostata e' la stessa, non una nuova),
        # poi le sedute nuove; se il confronto cade, la lettura vale lo stesso.
        with sess.modifica() as reg:
            rap, mosse, domande = sync_sessions.aggiorna_dal_calendario(reg, eventi)
        if rap.get('errore_confronto'):
            err_logger.error('Confronto con il calendario fallito: %s', rap['errore_confronto'])
    except Exception as e:
        err_logger.error('Sincronizzazione crediti fallita: %s', e)
        return 'errore', f'{type(e).__name__}: {e}'
    con = get_con()
    db.set_setting(con, 'calendario_ultimo',
                   datetime.datetime.now().isoformat(timespec='seconds'))
    # come si chiama, l'ha detto lui: cosi' le pagine lo nominano per nome
    # senza che il nome di nessuno stia scritto nel programma
    come_si_chiama = calendar_feed.nome(testo)
    if come_si_chiama:
        db.set_setting(con, 'calendario_nome', come_si_chiama)
    con.close()
    nuove = [f"{x['data']} {x['cliente']}" for x in rap['aggiunte']]
    return 'fatto', ' · '.join(nuove)


@app.route('/crediti/sincronizza', methods=['POST'])
def crediti_sincronizza():
    esito, dettaglio = _sincronizza_calendario(forzata=True)
    if esito == 'spento':
        avvisa("Manca l'indirizzo iCal del calendario: si incolla in Impostazioni.", 'error')
    elif esito == 'errore':
        avvisa('Il calendario non risponde: {guaio} — i crediti qui sotto sono quelli '
               "dell'ultima lettura riuscita.", 'error', guaio=dettaglio)
    elif dettaglio:
        avvisa('Sessioni nuove registrate: {dettaglio}', 'ok', dettaglio=dettaglio)
    else:
        avvisa('Calendario letto: nessuna sessione nuova.', 'ok')
    return redirect(url_for('crediti'))


def _risposta_sulle_sedute(come, messaggio):
    """Le due risposte alle domande del calendario: cambia solo il segno."""
    ids = request.form.getlist('event_id')
    with sess.modifica() as reg:
        quante = conferme.segna(reg, ids, come, datetime.date.today())
    if quante:
        avvisa(messaggio, 'ok', quante=quante)
    elif ids:
        # un mese o un pacchetto chiuso non si tocca: dirlo, invece di tacere
        avvisa('Non ho cambiato niente: quel pacchetto o quel mese è già chiuso.', 'error')
    # si torna da dove si e' premuto: la domanda sta su Crediti, il pulsante
    # anche in Agenda
    return redirect(request.referrer or url_for('crediti'))


@app.route('/crediti/seduta/non-fatta', methods=['POST'])
def seduta_non_fatta():
    return _risposta_sulle_sedute('non_fatta', 'Credito restituito: {quante} seduta/e.')


@app.route('/crediti/seduta/tienila', methods=['POST'])
def seduta_tienila():
    return _risposta_sulle_sedute('confermata', 'Seduta confermata.')


def _stati_delle_fatture(con):
    """{numero: stato} per la pagina Crediti.

    Una fattura nel Cestino e' «cestinata»: le sedute che ha dato restano, e
    chi guarda il pacchetto deve saperlo. Se il suo numero e' stato riusato da
    una fattura nuova, vale quella."""
    stati = {}
    for r in con.execute('SELECT number, status, deleted_at FROM invoices '
                         'WHERE number IS NOT NULL ORDER BY deleted_at IS NULL, id'):
        stati[r['number']] = 'cestinata' if r['deleted_at'] else r['status']
    return stati


@app.route('/crediti')
def crediti():
    """Vista crediti per cliente (SPEC-crediti.md 6.2)."""
    esito_sync, dettaglio_sync = _sincronizza_calendario()
    reg = sess.carica()
    righe = sess.vista_crediti(reg)
    domande = conferme.in_attesa(reg)
    da, a = None, datetime.date.today()
    try:
        import sync_sessions
        da, a = sync_sessions.finestra(reg)
    except Exception:
        pass
    con = get_con()
    # fatture recenti per il collegamento pacchetto -> fattura (6.3)
    recenti = con.execute(
        'SELECT number, client_name, date, total_cents FROM invoices '
        'WHERE deleted_at IS NULL AND number IS NOT NULL '
        'ORDER BY number DESC LIMIT 25').fetchall()
    # il registro sa solo QUALE fattura copre il pacchetto, non se e' stata
    # incassata: lo stato di pagamento sta nel database e si legge ogni volta.
    stati = _stati_delle_fatture(con)
    con.close()
    for r in righe:
        r['fattura_stato'] = stati.get(r.get('fattura_numero'))
    pacchetti = {p['id']: p for p in reg['pacchetti']}
    con2 = get_con()
    impostazioni_cal = db.get_settings(con2)
    con2.close()
    return render_template('credits.html', righe=righe, pacchetti=pacchetti,
                           recenti=recenti, finestra=(da, a), domande=domande,
                           aggiornato=reg.get('generato'),
                           sync_esito=esito_sync, sync_dettaglio=dettaglio_sync,
                           sync_quando=impostazioni_cal.get('calendario_ultimo'),
                           sync_attivo=bool((impostazioni_cal.get('calendario_ics') or '').strip()))


def _eventi_del_mese(settings, mese):
    """Gli eventi del calendario nel mese, solo per trovare le anomalie.

    Se il calendario non c'e' o non risponde il report si fa lo stesso, senza
    quella parte: i conteggi vengono dal registro, non da qui."""
    url = (settings.get('calendario_ics') or '').strip()
    if not url:
        return []
    anno, m = (int(x) for x in mese.split('-'))
    da = datetime.date(anno, m, 1)
    a = da + relativedelta(months=1) - datetime.timedelta(days=1)
    try:
        return calendar_feed.leggi(calendar_feed.scarica(url), da, a, e_testo=True)
    except Exception as e:
        err_logger.error('Report del mese: calendario non letto: %s', e)
        return []


def _mese_chiesto(testo, oggi):
    """'2026-09' se e' un mese vero, altrimenti il mese scorso."""
    try:
        datetime.date.fromisoformat((testo or '') + '-01')
        return testo
    except ValueError:
        return report_mese.mese_scorso(oggi)


def _destinatario_report(settings):
    """Il report va a chi usa l'app, all'indirizzo da cui manda le fatture."""
    return (settings.get('email_from') or settings.get('smtp_user') or '').strip()


@app.route('/crediti/report')
def crediti_report():
    """Il report del mese: solo lettura, si puo' guardare quando si vuole."""
    oggi = datetime.date.today()
    mese = _mese_chiesto(request.args.get('mese'), oggi)
    _sincronizza_calendario()
    con = get_con()
    settings = db.get_settings(con)
    con.close()
    rep = report_mese.costruisci(sess.carica(), mese, _eventi_del_mese(settings, mese), oggi)
    anno, m = (int(x) for x in mese.split('-'))
    prima = datetime.date(anno, m, 1) - datetime.timedelta(days=1)
    dopo = datetime.date(anno, m, 28) + datetime.timedelta(days=4)
    return render_template('report_mese.html', rep=rep,
                           titolo_mese=report_mese.nome_mese(mese, _lingua_app()),
                           anomalie=[report_mese.frase_anomalia(a, _lingua_app())
                                     for a in rep['anomalie']],
                           date_anomalie=[a['data'] for a in rep['anomalie']],
                           mese_prima=prima.strftime('%Y-%m'),
                           mese_dopo=dopo.strftime('%Y-%m') if dopo <= oggi else None,
                           automatico=settings.get('report_mese_auto') == '1',
                           cartella=settings.get('report_cartella') or '',
                           destinatario=_destinatario_report(settings),
                           posta_pronta=mailer.configurata(settings))


@app.route('/crediti/report/automatico', methods=['POST'])
def crediti_report_automatico():
    con = get_con()
    acceso = '1' if request.form.get('report_mese_auto') else '0'
    db.set_setting(con, 'report_mese_auto', acceso)
    if acceso == '1' and not db.get_settings(con).get('report_mese_ultimo'):
        # da qui in avanti: chi lo accende oggi non riceve subito il mese scorso
        db.set_setting(con, 'report_mese_ultimo',
                       report_mese.mese_scorso(datetime.date.today()))
    con.close()
    avvisa('Ti preparo il report dei crediti il primo di ogni mese.' if acceso == '1'
           else 'Report mensile spento.', 'ok')
    return redirect(url_for('crediti_report'))


@app.route('/crediti/report/manda', methods=['POST'])
def crediti_report_manda():
    oggi = datetime.date.today()
    mese = _mese_chiesto(request.form.get('mese'), oggi)
    esito, motivo = _manda_report(mese, oggi)
    if esito == 'fatto':
        avvisa('Report mandato a {indirizzo}.', 'ok', indirizzo=motivo)
    else:
        avvisa('Report non mandato: {motivo}', 'error', motivo=motivo)
    return redirect(url_for('crediti_report', mese=mese))


@app.route('/crediti/report/cartella', methods=['POST'])
def crediti_report_cartella():
    """Dove salvare anche la nota del mese: per esempio il proprio vault di
    Obsidian. Vuota = da nessuna parte."""
    testo = report_mese.percorso_pulito(request.form.get('report_cartella'))
    if testo and not os.path.isdir(os.path.expanduser(testo)):
        avvisa('Questa cartella non esiste: {cartella}', 'error', cartella=testo)
        return redirect(url_for('crediti_report'))
    con = get_con()
    db.set_setting(con, 'report_cartella', testo)
    con.close()
    avvisa('Ogni mese salvo il report anche in {cartella}.' if testo
           else 'Il report non si salva più in una cartella.', 'ok', cartella=testo)
    return redirect(url_for('crediti_report'))


@app.route('/crediti/report/salva', methods=['POST'])
def crediti_report_salva():
    oggi = datetime.date.today()
    mese = _mese_chiesto(request.form.get('mese'), oggi)
    con = get_con()
    settings = db.get_settings(con)
    con.close()
    esito, dettaglio = _salva_report(mese, oggi, settings)
    if esito == 'fatto':
        avvisa('Report salvato in {percorso}.', 'ok', percorso=dettaglio)
    else:
        avvisa('Report non salvato: {motivo}', 'error', motivo=dettaglio)
    return redirect(url_for('crediti_report', mese=mese))


_BLOCCO_REPORT = threading.Lock()


def _manda_report(mese, oggi, manda=None):
    """Compone e manda il report di `mese` a chi usa l'app. Ritorna (esito, dettaglio)."""
    con = get_con()
    settings = db.get_settings(con)
    con.close()
    if not mailer.configurata(settings) or not _destinatario_report(settings):
        return 'posta', lng.t('la posta non è ancora configurata in Impostazioni.',
                              lng.normalizza(settings.get('lingua')))
    pausa = _pausa_smtp(settings)
    if pausa:
        return 'errore', pausa
    rep = report_mese.costruisci(sess.carica(), mese, _eventi_del_mese(settings, mese), oggi)
    msg = report_mese.componi(rep, _destinatario_report(settings),
                              lng.normalizza(settings.get('lingua')))
    ok, motivo, codice = (manda or mailer.spedisci)(msg, settings, msg['to'])
    con = get_con()
    _registra_email(con, destinatario=msg['to'], oggetto=msg['subject'],
                    esito='ok' if ok else 'errore', motivo=motivo, corpo=msg['body'])
    if not ok:
        motivo = _conta_fallimento(con, codice, motivo)
    con.close()
    return ('fatto', msg['to']) if ok else ('errore', motivo)


def _salva_report(mese, oggi, settings):
    """La nota del mese nella cartella scelta. Ritorna (esito, dettaglio)."""
    cartella = os.path.expanduser(report_mese.percorso_pulito(settings.get('report_cartella')))
    if not os.path.isdir(cartella):
        return 'errore', lng.t('la cartella {cartella} non esiste più.',
                               lng.normalizza(settings.get('lingua'))).format(cartella=cartella)
    rep = report_mese.costruisci(sess.carica(), mese, _eventi_del_mese(settings, mese), oggi)
    perc = os.path.join(cartella, report_mese.nome_file(mese))
    try:
        with open(perc, 'w', encoding='utf-8') as f:
            f.write(report_mese.markdown(rep, lng.normalizza(settings.get('lingua'))))
    except OSError as e:
        return 'errore', '%s: %s' % (type(e).__name__, e)
    return 'fatto', perc


def _report_automatico(oggi=None, manda=None):
    """Il primo giorno in cui l'app e' aperta nel mese nuovo, manda il report
    del mese scorso per email e lo salva nella cartella, se ce n'e' una.
    Ritorna 'niente', 'posta', 'errore' o 'fatto'."""
    oggi = oggi or datetime.date.today()
    if not _BLOCCO_REPORT.acquire(blocking=False):
        return 'niente'              # ci sta gia' pensando un'altra pagina
    try:
        con = get_con()
        settings = db.get_settings(con)
        con.close()
        mese = report_mese.da_mandare(settings, oggi)
        if not mese:
            return 'niente'
        posta = mailer.configurata(settings)
        cartella = bool((settings.get('report_cartella') or '').strip())
        if not posta and not cartella:
            return 'posta'
        con = get_con()
        db.set_setting(con, 'report_mese_tentato', oggi.isoformat())
        con.close()
        esiti = []
        if cartella:
            esiti.append(_salva_report(mese, oggi, settings))
        if posta:
            esiti.append(_manda_report(mese, oggi, manda))
        guasti = [motivo for esito, motivo in esiti if esito != 'fatto']
        if guasti:
            err_logger.error('Report del mese non completo: %s', ' · '.join(guasti))
            return 'errore'
        con = get_con()
        db.set_setting(con, 'report_mese_ultimo', mese)
        con.close()
        return 'fatto'
    finally:
        _BLOCCO_REPORT.release()


def _report_automatico_dietro():
    """Senza far aspettare la pagina: l'invio puo' metterci qualche secondo."""
    def lavora():
        with app.app_context():
            try:
                _report_automatico()
            except Exception as e:                       # pragma: no cover
                err_logger.error('Report del mese: %s', e)
    threading.Thread(target=lavora, daemon=True).start()


@app.route('/crediti/clienti')
def crediti_clienti():
    """Chi fa le sedute si scrive ora nella scheda del cliente. Il vecchio
    indirizzo, rimasto in un segnalibro, porta li'."""
    return redirect(url_for('clienti'))


# La finestra da cui si vanno a cercare gli orari mancanti. Un anno indietro
# copre tutto lo storico e non fa scaricare mezzo calendario a ogni click.
MESI_ORARI = 14


def _url_calendari():
    con = get_con()
    s = db.get_settings(con)
    con.close()
    return [s.get('calendario_ics', ''), s.get('calendario_storico_ics', '')]


def _leggi_banca(con, automatico=True):
    """Legge la cartella degli estratti e, se acceso, collega le certezze.

    Ritorna (movimenti, problemi, collegati_da_solo). Non solleva mai: se i file
    sono illeggibili si continua con quello che c'e'.
    """
    try:
        movimenti, problemi = bank.leggi_cartella()
    except Exception as e:                                   # pragma: no cover
        err_logger.error('Lettura estratti fallita: %s', e)
        return [], [f'{type(e).__name__}: {e}'], []
    if movimenti:
        db.set_setting(con, 'banca_ultimo_estratto', max(m['data'] for m in movimenti))
        db.set_setting(con, 'banca_letto_il',
                       datetime.datetime.now().isoformat(timespec='seconds'))
    fatti = []
    if automatico and db.get_settings(con).get('banca_auto') == '1':
        try:
            fatti = bank.collega_automatico(con, movimenti)
        except Exception as e:                               # pragma: no cover
            err_logger.error('Collegamento automatico fallito: %s', e)
    return movimenti, problemi, fatti


@app.route('/banca')
def banca_pagina():
    """Gli accrediti dell'estratto conto, accostati alle fatture."""
    con = get_con()
    movimenti, problemi, fatti = _leggi_banca(con)
    if fatti:
        quali = ' · '.join(f"#{x['numero']} {x['cliente'].split()[0]}" for x in fatti[:6])
        extra = (lng.t(' e altri {n}', _lingua_app()).format(n=len(fatti) - 6)
                 if len(fatti) > 6 else '')
        avvisa(("Ho collegato da solo {quanti} versamento, quello su cui non c'era "
                'niente da decidere: {quali}{extra}. Lo trovi qui sotto marcato '
                "«collegato dall'app»: se sbaglio, Annulla.") if len(fatti) == 1
               else ("Ho collegato da solo {quanti} versamenti, quelli su cui non c'era "
                     'niente da decidere: {quali}{extra}. Li trovi qui sotto marcati '
                     "«collegato dall'app»: se sbaglio, Annulla."),
               'ok', quanti=len(fatti), quali=quali, extra=extra)
    prop = bank.proposte(con, movimenti)
    auto = db.get_settings(con).get('banca_auto') == '1'
    con.close()
    da_decidere = [p for p in prop if not p['deciso']]
    return render_template('bank.html', prop=prop, problemi=problemi, auto=auto,
                           cartella=bank.CARTELLA,
                           da_decidere=da_decidere,
                           decisi=[p for p in prop if p['deciso']],
                           chiare=sum(1 for p in da_decidere if p['chiaro']))


@app.route('/banca/collega', methods=['POST'])
def banca_collega():
    """Conferma: questo versamento è quella fattura. Solo su tua richiesta."""
    impronta = request.form.get('impronta', '')
    inv_id = request.form.get('invoice_id', type=int)
    azione = request.form.get('azione', 'collega')
    con = get_con()
    m = next((x for x in bank.leggi_cartella()[0] if x['impronta'] == impronta), None)
    if m is None:
        avvisa('Quel versamento non è più nei file della cartella.', 'error')
        con.close()
        return redirect(url_for('banca_pagina'))

    adesso = datetime.datetime.now().isoformat(timespec='seconds')
    if azione == 'ignora':
        con.execute('INSERT OR REPLACE INTO movimenti(impronta, data, importo_cents, '
                    'descrizione, file, invoice_id, stato, stato_prima, deciso_il) '
                    'VALUES(?,?,?,?,?,NULL,?,"",?)',
                    (impronta, m['data'], m['importo_cents'], m['descrizione'],
                     m['file'], 'ignorato', adesso))
        con.commit()
        avvisa('Versamento messo da parte: non è una fattura.', 'ok')
    elif azione == 'annulla':
        r = con.execute('SELECT invoice_id, invoice_ids, stato_prima FROM movimenti '
                        'WHERE impronta=?', (impronta,)).fetchone()
        if r:
            ids = [int(x) for x in (r['invoice_ids'] or '').split(',') if x.isdigit()] \
                or ([r['invoice_id']] if r['invoice_id'] else [])
            prima = (r['stato_prima'] or '').split(',')
            # annullare deve annullare davvero: ogni fattura torna com'era prima
            # del collegamento, data e stato compresi
            for n_, i in enumerate(ids):
                con.execute('UPDATE invoices SET paid_at=NULL, status=? WHERE id=?',
                            (prima[n_] if n_ < len(prima) and prima[n_] else 'emessa', i))
        con.execute('DELETE FROM movimenti WHERE impronta=?', (impronta,))
        con.commit()
        avvisa('Collegamento annullato. Il versamento torna fra quelli da decidere.', 'ok')
    else:
        # un bonifico puo' pagare piu' fatture insieme
        ids = [int(x) for x in (request.form.get('invoice_ids') or '').split(',')
               if x.strip().isdigit()] or ([inv_id] if inv_id else [])
        fatture = [con.execute('SELECT * FROM invoices WHERE id=?', (i,)).fetchone()
                   for i in ids]
        fatture = [f for f in fatture if f is not None]

        # collegamento a mano: si indicano i NUMERI di fattura, anche più di uno.
        # Serve per i casi che l'app non può proporre da sola — un pagamento
        # arrivato mesi dopo, o di un importo che non combacia.
        numeri = re.findall(r'\d+', request.form.get('numeri') or '')
        if numeri and not fatture:
            for n_ in numeri:
                trovate = con.execute(
                    'SELECT * FROM invoices WHERE number=? AND deleted_at IS NULL',
                    (int(n_),)).fetchall()
                if len(trovate) > 1:
                    # numero usato due volte (succede: #58 sta su due fatture).
                    # Si scioglie col nome di chi ha versato, che è nella causale.
                    suoi = [t for t in trovate
                            if bank.somiglianza_nome(m['descrizione'], t['client_name']) >= 0.5]
                    if len(suoi) != 1:
                        elenco = ' · '.join(
                            f"{t['client_name']} del {t['date']} ({t['total_cents'] / 100:.2f})"
                            for t in trovate)
                        avvisa('Il numero {n} è su più di una fattura e dalla causale '
                               'non capisco quale: {elenco}. Rinumerane una e riprova.',
                               'error', n=n_, elenco=elenco)
                        con.close()
                        return redirect(url_for('banca_pagina'))
                    trovate = suoi
                if not trovate:
                    avvisa('La fattura numero {n} non esiste.', 'error', n=n_)
                    con.close()
                    return redirect(url_for('banca_pagina'))
                fatture.append(trovate[0])

        if not fatture:
            avvisa('Fattura non trovata.', 'error')
            con.close()
            return redirect(url_for('banca_pagina'))

        totale = sum(f['total_cents'] for f in fatture)
        if totale != m['importo_cents'] and not request.form.get('accetta_differenza'):
            differenza = (m['importo_cents'] - totale) / 100
            quali = ', '.join(f"#{f['number']}" for f in fatture)
            avvisa('Attenzione: {quali} fa {somma} ma il versamento è di {importo} '
                   '({differenza}). Non ho collegato niente. Se è giusto lo stesso, '
                   'rimetti i numeri e spunta la casella.', 'error',
                   quali=quali, somma=f'{totale / 100:.2f}',
                   importo=f"{m['importo_cents'] / 100:.2f}",
                   differenza=f'{differenza:+.2f}')
            con.close()
            return redirect(url_for('banca_pagina'))
        for f in fatture:
            con.execute('UPDATE invoices SET paid_at=?, status=? WHERE id=?',
                        (m['data'], 'pagata', f['id']))
        con.execute('INSERT OR REPLACE INTO movimenti(impronta, data, importo_cents, '
                    'descrizione, file, invoice_id, invoice_ids, stato, stato_prima, '
                    'deciso_il) VALUES(?,?,?,?,?,?,?,?,?,?)',
                    (impronta, m['data'], m['importo_cents'], m['descrizione'],
                     m['file'], fatture[0]['id'],
                     ','.join(str(f['id']) for f in fatture), 'collegato',
                     ','.join(f['status'] for f in fatture), adesso))
        con.commit()
        quali = ', '.join(f"#{f['number']}" for f in fatture)
        quando = datetime.date.fromisoformat(m['data']).strftime('%d.%m.%Y')
        avvisa('Fattura {quali} segnata pagata il {data}.' if len(fatture) == 1
               else 'Fatture {quali} segnate pagate il {data}.', 'ok',
               quali=quali, data=quando)
    con.close()
    return redirect(url_for('banca_pagina'))


@app.route('/email')
def email_inviate():
    """Il diario di tutto quello che l'app ha spedito."""
    con = get_con()
    solo = request.args.get('solo', '')
    sql = 'SELECT * FROM email_log'
    dove = []
    if solo == 'clienti':
        dove.append('prova=0')
    elif solo == 'prove':
        dove.append('prova=1')
    elif solo == 'errori':
        dove.append("esito='errore'")
    if dove:
        sql += ' WHERE ' + ' AND '.join(dove)
    sql += ' ORDER BY sent_at DESC, id DESC LIMIT 300'
    righe = con.execute(sql).fetchall()
    conteggi = {
        'tutte': con.execute('SELECT COUNT(*) c FROM email_log').fetchone()['c'],
        'clienti': con.execute('SELECT COUNT(*) c FROM email_log WHERE prova=0').fetchone()['c'],
        'prove': con.execute('SELECT COUNT(*) c FROM email_log WHERE prova=1').fetchone()['c'],
        'errori': con.execute("SELECT COUNT(*) c FROM email_log WHERE esito='errore'")
                     .fetchone()['c'],
    }
    con.close()
    return render_template('email_sent.html', righe=righe, solo=solo, conteggi=conteggi)


@app.route('/email/<int:log_id>')
def email_letta(log_id):
    """La mail com'era: si rilegge senza aprire nient'altro."""
    con = get_con()
    e = con.execute('SELECT * FROM email_log WHERE id=?', (log_id,)).fetchone()
    if e is None:
        con.close()
        abort(404)
    inv = None
    if e['invoice_id']:
        inv = con.execute('SELECT * FROM invoices WHERE id=?', (e['invoice_id'],)).fetchone()
    con.close()
    return render_template('email_read.html', e=e, inv=inv)


@app.route('/agenda')
def agenda():
    reg = sess.carica()
    cliente = request.args.get('cliente', '').strip()
    anno = request.args.get('anno', '').strip()
    righe = ag.elenco(reg, cliente=cliente or None, anno=anno or None)
    clienti = ag.clienti(reg)
    return render_template('sessions.html', righe=righe, r=ag.riepilogo(righe),
                           clienti=clienti, anni=ag.anni(reg),
                           cliente=cliente, anno=anno,
                           senza_ora=sum(1 for x in righe if not x['ora']))


@app.route('/agenda/orari', methods=['POST'])
def agenda_orari():
    """Riempie gli orari mancanti leggendo i calendari configurati."""
    oggi = datetime.date.today()
    da = oggi - datetime.timedelta(days=31 * MESI_ORARI)
    principale, storico = _url_calendari()
    nuovi, errori, nomi = ag.aggiorna_da_calendario([principale, storico], da, oggi)
    con = get_con()
    for url, chiave in ((principale, 'calendario_nome'), (storico, 'calendario_storico_nome')):
        if nomi.get(url):
            db.set_setting(con, chiave, nomi[url])
    con.close()
    if errori:
        for e in errori:
            err_logger.error('Lettura orari fallita: %s', e)
        avvisa('Un calendario non ha risposto: {guaio}', 'error',
               guaio=' · '.join(errori))
    if nuovi:
        avvisa('Orari trovati: {quanti}.', 'ok', quanti=nuovi)
    elif not errori:
        avvisa('Nessun orario nuovo: il calendario non sa altro di quei giorni.', 'ok')
    return redirect(url_for('agenda', **request.args.to_dict()))


@app.route('/crediti/pacchetto/<pid>')
def crediti_pacchetto(pid):
    reg = sess.carica()
    p = next((q for q in reg['pacchetti'] if q['id'] == pid), None)
    mese = None
    if not p:
        mese = next((m for m in reg.get('mensili') or [] if m['id'] == pid), None)
        if not mese:
            abort(404)
        mensili.ricalcola(reg, mese)       # usate e disponibili di oggi, non dell'ultimo salvataggio
        # un mese di abbonamento si mostra con la stessa pagina del pacchetto
        p = dict(mese, crediti=mese.get('disponibili', 0), inizio=mese['dal'], fine=mese['al'],
                 fatturato=('si - #%s' % mese['fattura_numero']) if mese.get('fattura_numero') else 'no')
    stato = None
    if p.get('fattura_numero'):
        con = get_con()
        row = con.execute('SELECT status FROM invoices WHERE number=? AND deleted_at IS NULL',
                          (p['fattura_numero'],)).fetchone()
        con.close()
        stato = row['status'] if row else None
    return render_template('pack.html', p=p, fattura_stato=stato, mese=bool(mese))


@app.route('/crediti/collega', methods=['POST'])
def crediti_collega():
    """Marca le sessioni del pacchetto col numero fattura e lo chiude (6.3)."""
    pid = request.form.get('pacchetto', '')
    numero = request.form.get('numero', type=int)
    if not numero:
        avvisa('Indica il numero della fattura.', 'error')
        return redirect(url_for('crediti'))
    con = get_con()
    inv = con.execute('SELECT * FROM invoices WHERE number=? AND deleted_at IS NULL',
                      (numero,)).fetchone()
    con.close()
    if not inv:
        avvisa('Non esiste una fattura #{n}.', 'error', n=numero)
        return redirect(url_for('crediti'))
    try:
        with sess.modifica() as reg:
            p, _ = sess.collega_fattura(reg, pid, numero)
    except KeyError:
        avvisa('Pacchetto inesistente.', 'error')
        return redirect(url_for('crediti'))
    avvisa('Pacchetto {pid} collegato alla fattura #{n} ({cliente}): {quante} sessioni '
           'marcate. Il prossimo pacchetto si apre da solo alla prima sessione nuova.',
           'ok', pid=pid, n=numero, cliente=inv['client_name'],
           quante=len(p.get('sessioni', [])))
    return redirect(url_for('crediti'))


@app.route('/crediti/togli', methods=['POST'])
def crediti_togli():
    """Toglie il pacchetto di una fattura nel Cestino che non verra' rifatta.

    Solo se la fattura e' nel Cestino: un pacchetto pagato non si toglie con
    un click. Il pacchetto resta nel registro, da parte (sessions.togli_pacchetto)."""
    pid = request.form.get('pacchetto', '')
    reg = sess.carica()
    p = next((q for q in reg['pacchetti'] if q['id'] == pid), None)
    if p is None:
        avvisa('Pacchetto inesistente.', 'error')
        return redirect(url_for('crediti'))
    con = get_con()
    stato = _stati_delle_fatture(con).get(p.get('fattura_numero'))
    con.close()
    if stato != 'cestinata':
        avvisa('Si può togliere solo il pacchetto di una fattura nel Cestino.', 'error')
        return redirect(url_for('crediti'))
    with sess.modifica() as reg:            # riletto sotto blocco: e' quello che si salva
        _, quante = sess.togli_pacchetto(reg, pid)
    avvisa('Pacchetto {pid} tolto: non conta più crediti. Sedute già fatte, che restano registrate: {n}.', 'ok', pid=pid, n=quante)
    return redirect(url_for('crediti'))


@app.route('/crediti/non-rinnovare', methods=['POST'])
def crediti_non_rinnovare():
    """«Non rinnovare»: un pacchetto finito che non verra' rifatto smette di
    chiedere la fattura. Con `annulla` l'avviso torna. Non si cancella niente
    (sessions.non_rinnovare)."""
    pid = request.form.get('pacchetto', '')
    annulla = bool(request.form.get('annulla'))
    try:
        with sess.modifica() as reg:
            sess.non_rinnovare(reg, pid, annulla=annulla)
    except KeyError:
        avvisa('Pacchetto inesistente.', 'error')
        return redirect(url_for('crediti'))
    except ValueError:
        avvisa('Il pacchetto {pid} ha ancora sedute: si può chiudere solo quando è finito.', 'error', pid=pid)
        return redirect(url_for('crediti'))
    if annulla:
        avvisa('Pacchetto {pid}: avviso riattivato. Se è finito, l’app ti chiederà di nuovo la fattura.', 'ok', pid=pid)
    else:
        avvisa('Pacchetto {pid} chiuso: l’app non ti chiederà più di rifarlo. Se il cliente torna, la seduta nuova ti chiederà la fattura come sempre.', 'ok', pid=pid)
    return redirect(url_for('crediti'))


@app.route('/crediti/chiudi-attesa', methods=['POST'])
def crediti_chiudi_attesa():
    """Toglie dalla coda una fattura in attesa che non e' un pacchetto (per
    esempio sedute in piu' gia' fatte). La fattura resta com'e': cambia solo
    il registro dei crediti (sessions.chiudi_in_attesa)."""
    chiave = request.form.get('chiave', '')
    try:
        numero = int(request.form.get('numero', ''))
    except ValueError:
        avvisa('Fattura in attesa inesistente.', 'error')
        return redirect(url_for('crediti'))
    try:
        with sess.modifica() as reg:
            sess.chiudi_in_attesa(reg, chiave, numero)
    except KeyError:
        avvisa('Fattura in attesa inesistente.', 'error')
        return redirect(url_for('crediti'))
    avvisa('Fattura #{n} chiusa: non aprirà un pacchetto. Quando finisce il pacchetto in corso, '
           'l’app ti chiederà la fattura del prossimo.', 'ok', n=numero)
    return redirect(url_for('crediti'))


# ---------------------------------------------------------------- controlli / impostazioni
@app.route('/controlli')
def controlli():
    con = get_con()
    issues = stats.health(con)
    archived = corrections.acknowledged_list(con)
    corr = corrections.corrections_map(con)
    # le reti di sicurezza: stavano in Dashboard, ma non sono cose da guardare
    # ogni mattina — sono cose da controllare quando si controlla
    salute = overview.salute(con, db.get_settings(con), _cartella_backup(),
                              _lingua_app())
    con.close()
    return render_template('checks.html', issues=issues, archived=archived,
                           corr=corr, n_corr=len(corr), salute=salute)


@app.route('/controlli/correggi', methods=['POST'])
def controlli_correggi():
    """Salva importo/data inseriti a mano. La correzione sopravvive al Reimporta."""
    inv_id = request.form.get('inv_id', type=int)
    con = get_con()
    inv = con.execute('SELECT * FROM invoices WHERE id=?', (inv_id,)).fetchone()
    if not inv:
        con.close()
        avvisa('Fattura non trovata.', 'error')
        return redirect(url_for('controlli'))

    importo_raw = (request.form.get('importo') or '').strip()
    data_raw = (request.form.get('data') or '').strip()
    total_cents = None
    if importo_raw:
        total_cents = parse_amount(importo_raw)
        if total_cents is None or total_cents < 0:
            con.close()
            avvisa('Importo «{cosa}» non riconosciuto. Scrivilo come 1’800.- oppure '
                   '1800.00 e riprova.', 'error', cosa=importo_raw)
            return redirect(url_for('controlli'))
    date_iso = None
    if data_raw:
        try:
            date_iso = datetime.date.fromisoformat(data_raw).isoformat()
        except ValueError:
            con.close()
            avvisa('Data non valida.', 'error')
            return redirect(url_for('controlli'))

    if total_cents is None and date_iso is None:
        con.close()
        avvisa('Non hai inserito nulla da correggere.', 'error')
        return redirect(url_for('controlli'))

    corrections.save_correction(con, inv, total_cents, date_iso,
                                note=(request.form.get('nota') or '').strip())
    con.close()
    parts = []
    if total_cents is not None:
        parts.append(f'importo {fmt_chf(total_cents)}')
    if date_iso:
        parts.append(f'data {fmt_date_it(date_iso)}')
    avvisa('Corretta la fattura #{n} ({cliente}): {cosa}. La correzione resta anche '
           'dopo un Reimporta.', 'ok', n=inv['number'] or '—',
           cliente=inv['client_name'], cosa=', '.join(parts))
    return redirect(url_for('controlli'))


@app.route('/controlli/annulla-correzione', methods=['POST'])
def controlli_annulla_correzione():
    key = request.form.get('key', '')
    con = get_con()
    corrections.remove_correction(con, key)
    # rileggo lo storico per riportare il dato com'era nel file di origine
    settings = db.get_settings(con)
    if os.path.isdir(settings['source_folder']):
        importer.import_all(con, settings['source_folder'])
    con.close()
    avvisa('Correzione annullata: il dato è tornato come nel file di origine.', 'ok')
    return redirect(url_for('controlli'))


@app.route('/controlli/archivia', methods=['POST'])
def controlli_archivia():
    """'Lo so, va bene così': l'anomalia storica smette di comparire."""
    con = get_con()
    corrections.acknowledge(con, request.form.get('key', ''),
                            request.form.get('kind', ''),
                            request.form.get('msg', ''),
                            (request.form.get('nota') or '').strip())
    con.close()
    avvisa('Anomalia archiviata. La trovi in fondo alla pagina se ti serve rivederla.', 'ok')
    return redirect(url_for('controlli'))


@app.route('/controlli/ripristina', methods=['POST'])
def controlli_ripristina():
    con = get_con()
    corrections.unacknowledge(con, request.form.get('key', ''))
    con.close()
    avvisa('Anomalia ripristinata: torna nell\'elenco dei controlli.', 'ok')
    return redirect(url_for('controlli'))


@app.route('/verifica')
def verifica():
    con = get_con()
    all_ok, results = selftest.run_all()
    # raggruppa i test per categoria
    by_cat = {}
    for cat, desc, ok, detail in results:
        by_cat.setdefault(cat, []).append((desc, ok, detail))
    n_total = len(results)
    n_ok = sum(1 for x in results if x[2])
    # l'autotest costa un quarto di secondo: si esegue qui e il risultato resta
    # scritto, cosi' la Dashboard lo mostra senza rifarlo a ogni apertura
    db.set_setting(con, 'autotest_esito', f'{n_ok}/{n_total}')
    db.set_setting(con, 'autotest_quando', datetime.datetime.now().isoformat(timespec='seconds'))
    rec = verify.reconcile_all(con)
    con.close()
    # test della logica crediti contro lo storico congelato (SPEC-crediti.md sez. 7)
    try:
        from core import selftest_credits
        cred_ok, cred_res = selftest_credits.run_all()
        for cat, desc, ok, detail in cred_res:
            by_cat.setdefault('Crediti — ' + cat, []).append((desc, ok, detail))
        n_total += len(cred_res)
        n_ok += sum(1 for x in cred_res if x[2])
        all_ok = all_ok and cred_ok
    except Exception as e:
        by_cat.setdefault('Crediti', []).append((f'test non eseguiti: {e}', False, str(e)))
        all_ok = False
    return render_template('calculation_check.html', all_ok=all_ok, by_cat=by_cat,
                           n_total=n_total, n_ok=n_ok, rec=rec)


@app.route('/reimporta', methods=['POST'])
def reimporta():
    con = get_con()
    backup.make_backup('prima-reimport')
    settings = db.get_settings(con)
    msgs = importer.import_all(con, settings['source_folder'])
    con.close()
    avvisa('Reimport completato: {dettaglio}', 'ok', dettaglio=' • '.join(msgs))
    return redirect(url_for('controlli'))


def _cartella_backup():
    """Dove va la copia esterna. Impostabile; se manca, iCloud.

    INVOICE_BACKUP passa davanti a tutto, anche all'impostazione salvata:
    un'app di prova parte spesso da una copia del database vero, e senza
    questo si metterebbe a scrivere le sue copie in mezzo a quelle buone."""
    if db.env('INVOICE_BACKUP', 'FATTURE_BACKUP'):
        return db.env('INVOICE_BACKUP', 'FATTURE_BACKUP')
    try:
        con = get_con()
        d = db.get_settings(con).get('backup_dir') or backup.DEST_DEFAULT
        con.close()
        return d
    except Exception:
        return backup.DEST_DEFAULT


# Le pagine dove «Salva» puo' riportarti. Un elenco chiuso e non un indirizzo
# preso dal modulo: un campo nascosto arriva da fuori, e un indirizzo che
# arriva da fuori non deve poter decidere dove mandare chi ha appena premuto
# un bottone di quest'app.
RITORNI = {'benvenuto', 'impostazioni', 'dashboard', 'controlli'}


@app.route('/i-tuoi-dati', methods=['GET'])
def primi_dati():
    """L'essenziale, e basta: le righe che finiscono in cima alla fattura.

    Esiste perche' il primo passo mandava dritti in Impostazioni: 61 campi,
    sei schermate, cinque bottoni Salva. Chi apre l'app il primo giorno non ha
    ancora nessun motivo per sapere cosa sia un marcatore della banca — e
    doveva trovare da solo, in mezzo a quelli, i sette che servono davvero.
    Qui i sette ci sono tutti e non c'e' nient'altro. Il resto resta dov'era,
    per il giorno in cui servira'.
    """
    con = get_con()
    settings = db.get_settings(con)
    con.close()
    return render_template('first_setup.html', settings=settings)


@app.route('/impostazioni', methods=['GET', 'POST'])
def impostazioni():
    con = get_con()
    if request.method == 'POST':
        torna = (request.form.get('torna') or '').strip()
        # una casella non spuntata non compare nel modulo: va spenta a mano
        if 'email_oggetto_coaching' in request.form:   # siamo nel riquadro della posta
            db.set_setting(con, 'email_copia_a_me',
                           '1' if request.form.get('email_copia_a_me') else '0')
        if 'banca_marcatore' in request.form:    # riquadro della banca
            db.set_setting(con, 'banca_auto',
                           '1' if request.form.get('banca_auto') else '0')
        if 'qr_marcatore' in request.form:       # riquadro della QR-fattura
            acceso = '1' if request.form.get('qr_fattura') else '0'
            db.set_setting(con, 'qr_fattura', acceso)
            # accenderla e scoprire solo fra un mese che i dati non bastavano
            # sarebbe la peggiore delle sorprese: si controlla subito e si dice
            _mio, _motivo = qrbill.da_impostazioni(db.get_settings(con))
            if acceso == '1' and _motivo:
                avvisa('⚠️ QR-fattura accesa, ma non riesco ancora a farla. {motivo}',
                       'error', motivo=_motivo)
        rifiutato = False
        for k in db.DEFAULT_SETTINGS:
            if k not in request.form:
                continue
            valore = request.form[k]
            if k == 'smtp_pass':
                # il campo arriva vuoto quando non lo si tocca: non cancellare
                # la password gia' salvata
                if not valore.strip():
                    continue
                # spazi e a capo incollati per sbaglio: il server li conta e
                # rifiuta la password
                valore = valore.strip()
                # password nuova: si riparte da zero, pausa compresa
                db.set_setting(con, 'smtp_fallimenti', '0')
                db.set_setting(con, 'smtp_pausa_fino', '')
            elif k == 'qr_prefisso':
                # un riferimento sbagliato la banca lo rifiuta: meglio dirlo
                # adesso che scoprirlo dal primo versamento che non arriva
                valore, _perche = qrbill.prefisso_qrr(valore)
                if valore is None:
                    avvisa(_perche, 'error')
                    rifiutato = True
                    continue
            elif k in db.TESTI_INTOCCABILI:
                # il testo va tenuto com'e': negli a capo in fondo a un saluto
                # c'e' lo spazio prima della firma, e toglierli lo rovina
                valore = valore.replace('\r\n', '\n')
            else:
                valore = valore.strip()
            db.set_setting(con, k, valore)
        # Un campo rifiutato non si copre con un «salvato» in verde subito
        # sotto: due messaggi opposti in fila, e non si capisce quale vale.
        # Si torna dov'e' il campo, con l'errore e basta.
        if rifiutato:
            con.close()
            return redirect(url_for('impostazioni', _anchor='qr'))
        # Chi arriva dai primi passi torna ai primi passi: rispedirlo in
        # Impostazioni vorrebbe dire fargli cercare da solo la strada indietro,
        # che e' proprio la cosa da cui era stato tolto.
        if torna in RITORNI:
            # La domanda e' «puo' gia' fare una fattura?», non «ha finito
            # tutti e otto i passi?». Fra gli otto ce n'e' uno che si chiama
            # «La prima fattura»: contandolo, il messaggio che dice «sei
            # pronto» non poteva comparire proprio quando serve.
            manca = ben.manca_l_essenziale(ben.passi(con, db.get_settings(con)))
            avvisa('Salvato.' if manca else
                   'Salvato: adesso l’app ha tutto quello che le serve per fare una fattura.',
                   'ok')
            con.close()
            return redirect(url_for(torna))
        avvisa('Impostazioni salvate.', 'ok')
        con.close()
        return redirect(url_for('impostazioni'))
    settings = db.get_settings(con)
    con.close()
    dest = _cartella_backup()
    qr_mio, qr_motivo = qrbill.da_impostazioni(settings)
    return render_template('settings.html', settings=settings,
                           cartella_estratti=os.path.basename(db.DIR_ESTRATTI),
                           percorso_estratti=db.DIR_ESTRATTI,
                           copie=backup.elenco_esterni(dest)[:10],
                           ultimo=backup.ultimo_esterno(dest),
                           pausa=_pausa_smtp(settings),
                           qr_mio=qr_mio, qr_motivo=qr_motivo,
                           qr_iban_qr=qrbill.e_qr_iban(settings.get('business_iban')),
                           logo_suo=branding.personalizzato())


@app.route('/impostazioni/anteprima-email', methods=['POST'])
def impostazioni_anteprima_email():
    """La mail intera come la vedrebbe un cliente inventato, coi modelli
    scritti nel modulo e non ancora salvati. Non salva niente."""
    con = get_con()
    settings = dict(db.get_settings(con))
    con.close()
    chiavi = [c for c in db.DEFAULT_SETTINGS
              if c == 'email_firma' or c.startswith(db.MODELLI_EMAIL)]
    for k in chiavi:
        if k in request.form:
            settings[k] = request.form[k].replace('\r\n', '\n')
    f = request.form
    lingua = f.get('anteprima_lingua') or None
    fuori = mailer.anteprima(settings, f.get('anteprima_modello', 'pt'), lingua,
                             f.get('anteprima_tono', 'informale'),
                             abbonato=f.get('anteprima_abbonato') == '1',
                             con_qr=True)
    codice = _lingua_app()
    if fuori['sconosciuti']:
        fuori['avviso'] = lng.t('L’app non conosce questi segnaposti: {elenco}. Usa i pulsanti qui sotto per inserirne uno giusto.',
                                codice).format(elenco=', '.join('{%s}' % s for s in fuori['sconosciuti']))
    elif fuori['rotto']:
        fuori['avviso'] = lng.t('Nel modello c’è una graffa { o } senza la sua compagna: così la mail non si può montare.',
                                codice)
    return jsonify(fuori)


@app.route('/impostazioni/logo', methods=['POST'])
def impostazioni_logo():
    file = request.files.get('logo')
    errore = branding.salva(file.read() if file else b'')
    if errore:
        avvisa(errore[0], 'error', **errore[1])
    else:
        avvisa('Logo aggiornato. Lo trovi sulle prossime fatture, in PDF e in Word.', 'ok')
    return redirect(url_for('impostazioni'))


@app.route('/impostazioni/logo/rimuovi', methods=['POST'])
def impostazioni_logo_rimuovi():
    if branding.rimuovi():
        avvisa('Logo rimosso: al suo posto torna il segnaposto.', 'ok')
    else:
        avvisa('Non c\'era nessun logo da rimuovere.', 'error')
    return redirect(url_for('impostazioni'))


@app.route('/impostazioni/ripristina', methods=['POST'])
def backup_ripristina():
    """Torna com'era in una copia di sicurezza. Il nome si sceglie fra quelle
    che ci sono: un percorso scritto a mano non si apre."""
    dest = _cartella_backup()
    scelta = request.form.get('copia', '')
    copia = next((x for x in backup.elenco_esterni(dest) if x['name'] == scelta), None)
    if copia is None:
        avvisa('Quella copia non c’è più nella cartella: non ho cambiato niente.', 'error')
        return redirect(url_for('impostazioni'))
    esito = backup.ripristina(copia['path'], dest)
    if esito['ok']:
        sess.ricarica()
        avvisa('Ripristinata la copia del {data}: {fatture} fatture, {file} file rimessi al loro '
               'posto. Lo stato di prima è in una copia nella stessa cartella.', 'ok',
               data=copia['when'].strftime('%d.%m.%Y %H:%M'), fatture=esito['fatture'],
               file=esito['file_rimessi'])
    else:
        avvisa('Non ho ripristinato niente: {guaio}', 'error', guaio=esito['errore'])
    return redirect(url_for('impostazioni'))


@app.route('/impostazioni/backup-ora', methods=['POST'])
def backup_ora():
    dest = _cartella_backup()
    esito = backup.archivia_fuori(dest, motivo='a-richiesta')
    if esito['ok']:
        avvisa('Copia creata e verificata: {file} ({kb} KB). Il database dentro '
               "l'archivio è integro.", 'ok',
               file=os.path.basename(esito['path']), kb=esito['bytes'] // 1024)
    else:
        avvisa('Copia NON riuscita: {guaio}', 'error', guaio=esito['errore'])
    con = get_con()
    sorgente = db.get_settings(con)['source_folder']
    con.close()
    st = backup.archivia_storico(sorgente, dest)
    if st.get('niente'):
        pass                       # nessuno storico da copiare: niente da dire
    elif st['ok'] and st['saltato']:
        avvisa("Storico ({quanti} documenti): invariato dall'ultima copia, non ne "
               'serviva una nuova.', 'ok', quanti=st['file'])
    elif st['ok']:
        avvisa('Storico copiato: {file} — {quanti} documenti.', 'ok',
               file=os.path.basename(st['path']), quanti=st['file'])
    else:
        avvisa('Copia dello storico NON riuscita: {guaio}', 'error', guaio=st['errore'])
    if st.get('nota'):
        avvisa('Storico: {nota}', 'warn', nota=st['nota'])
    # si torna da dove si e' premuto: il bottone sta anche nei Controlli
    torna = request.form.get('torna', '')
    return redirect(url_for(torna if torna in RITORNI else 'impostazioni'))


# ---------------------------------------------------------------- API
@app.route('/api/periodo-successivo')
def api_periodo_successivo():
    """Cosa scrive un pulsante della nuova fattura: vedi services.proposta.

    Si cerca per cliente e servizio, non per nome: due clienti che si chiamano
    allo stesso modo non si scambiano piu' il prezzo."""
    client_id = request.args.get('client_id', type=int)
    servizio_id = request.args.get('servizio_id', type=int)
    con = get_con()
    servizio = _servizio_scelto(con, servizio_id)
    fuori = srv.proposta(con, client_id, servizio) if servizio else {'found': False}
    # lo sconto del cliente, sotto il pacchetto, come riga a parte
    cliente = (con.execute('SELECT * FROM clients WHERE id=?', (client_id,)).fetchone()
               if client_id and servizio else None)
    if cliente is not None:
        sconto = sconti.riga(cliente, servizio, parse_amount(fuori.get('unit')))
        if sconto:
            fuori['sconto'] = sconto
    con.close()
    return jsonify(fuori)


@app.route('/api/client/<int:cid>')
def api_client(cid):
    con = get_con()
    c = con.execute('SELECT * FROM clients WHERE id=?', (cid,)).fetchone()
    con.close()
    if not c:
        return jsonify({})
    return jsonify({'name': c['name'], 'address1': c['address1'], 'address2': c['address2'],
                    'intestatario': (c['intestatario'] or '').strip()})


# ------------------------------------------------------------ aggiornamenti
# L'ultima cosa che si sa sulla versione pubblicata: la riempie il controllo
# fatto all'accensione (dietro, senza far aspettare nessuno) e il pulsante
# «Cerca adesso». Serve all'avviso in cima alle pagine.
_AGGIORNAMENTO = None
# Dopo un aggiornamento l'app si spegne e si riaccende da sola: le pagine
# restano in memoria, e senza ripartire si vedrebbe ancora la versione vecchia.
_RIAVVIA = False


def _controlla_aggiornamenti_dietro():
    """All'accensione, dietro: se l'avviatore ha appena chiesto a GitHub
    (meno di un quarto d'ora fa) si usa quello che ha saputo, se no si chiede."""
    global _AGGIORNAMENTO

    def lavoro():
        global _AGGIORNAMENTO
        recente = launcher.controllato_da_poco(
            os.path.join(APP_DIR, updater.MARCATORE), 0.25)
        try:
            _AGGIORNAMENTO = updater.stato(APP_DIR, rete=not recente)
        except Exception:                               # pragma: no cover
            _AGGIORNAMENTO = None
    threading.Thread(target=lavoro, daemon=True).start()


@app.route('/aggiornamenti')
def aggiornamenti():
    return render_template('updates.html', st=_AGGIORNAMENTO,
                           cartella=APP_DIR)


@app.route('/aggiornamenti/cerca', methods=['POST'])
def aggiornamenti_cerca():
    global _AGGIORNAMENTO
    _AGGIORNAMENTO = updater.stato(APP_DIR, rete=True)
    return redirect(url_for('aggiornamenti'))


@app.route('/aggiornamenti/installa', methods=['POST'])
def aggiornamenti_installa():
    global _AGGIORNAMENTO, _RIAVVIA
    esito = updater.installa(APP_DIR, request.form.get('la', ''),
                             fai_copia=lambda: backup.make_backup('prima-aggiornamento'))
    if not esito['ok']:
        motivi = {
            'cambiato': 'Nel frattempo è cambiato qualcosa: ho ricontrollato, guarda di nuovo cosa c’è da installare.',
            'copia': 'Non sono riuscito a fare la copia dei dati, quindi non ho toccato niente.',
            'scrittura': 'Non riesco a scrivere nella cartella dell’app, quindi non ho toccato niente.',
            'git': 'L’aggiornamento non è andato a buon fine: l’app è rimasta com’era.',
        }
        avvisa(motivi.get(esito['motivo'], motivi['git']), 'error')
        _AGGIORNAMENTO = updater.stato(APP_DIR, rete=False)
        return redirect(url_for('aggiornamenti'))
    _AGGIORNAMENTO = {'stato': 'aggiornata', 'cartella': APP_DIR, 'novita': []}
    if esito['librerie']:
        # librerie nuove: le installa l'avviatore alla prossima accensione
        return render_template('updates_done.html', riavvio=False)
    if _SERVER is not None:
        _RIAVVIA = True
        threading.Timer(0.8, _SERVER.shutdown).start()
    return render_template('updates_done.html', riavvio=_SERVER is not None)


def _riavvia():
    """Riaccende l'app dopo un aggiornamento. Il browser non si riapre: la
    pagina gia' aperta aspetta che l'app risponda e si ricarica da sola."""
    os.environ.pop('INVOICE_OPEN_BROWSER', None)
    desktop.riaccendi(os.path.join(APP_DIR, 'app.py'), APP_DIR)


@app.route('/spegni', methods=['POST'])
def spegni():
    """Ferma l'app dal di dentro.

    Serve da quando si puo' partire senza nessuna finestra: prima bastava
    chiudere quella nera, adesso non c'e' piu' niente da chiudere e senza
    questo bottone l'unico modo per fermarla sarebbe andarla a cercare fra i
    processi del computer.

    Non si spegne subito, ed e' voluto: prima si consegna la pagina che dice
    che e' andata, poi — mezzo secondo dopo, da un altro filo — si ferma il
    server. Fermandolo subito, il browser resterebbe con una pagina a meta' e
    sembrerebbe un errore invece di un congedo.
    """
    if _SERVER is not None:
        threading.Timer(0.5, _SERVER.shutdown).start()
    return render_template('spento.html', si_spegne=_SERVER is not None)


@app.route('/apri-cartella', methods=['POST'])
def apri_cartella():
    target = request.form.get('path', INVOICE_DIR)
    # La cartella degli estratti conto e' quella dove l'utente deve appoggiare
    # i file: se non c'e' ancora la si crea vuota, invece di non fare niente.
    if target == db.DIR_ESTRATTI:
        os.makedirs(target, exist_ok=True)
    if os.path.exists(target):
        desktop.apri(target)
    return redirect(request.referrer or url_for('dashboard'))


# Il segnale «da quando sta girando questa copia».
# Serve a chi la avvia: i modelli delle pagine restano in memoria, quindi dopo
# un aggiornamento del programma quella accesa e' ancora la versione vecchia e
# non si vedrebbe niente di nuovo. Confrontando questo file con la data dei
# file del programma, l'avviatore capisce da solo se deve ripartire.
# Il nome porta la porta dentro: una copia di prova su un'altra porta scrive il
# suo file e non fa credere all'avviatore che l'app vera sia gia' aggiornata.
def _segnale_avvio(porta):
    return os.path.join(APP_DIR, 'data', '.started-%s' % porta)


def _segna_avvio(porta):
    try:
        with open(_segnale_avvio(porta), 'w') as f:
            f.write(datetime.datetime.now().isoformat(timespec='seconds'))
    except OSError:                                     # pragma: no cover
        pass


# Il motore acceso, perche' il bottone «Chiudi l'app» possa fermarlo. Resta
# None se l'app e' stata accesa in un altro modo (per esempio dai controlli):
# in quel caso il bottone lo dice, invece di far finta di aver spento.
_SERVER = None


def _avvia(porta):
    """Accende il server lasciando pulita la finestra del Terminale.

    Avviato per la via breve di Flask, il server si presenta con tre righe fra
    cui un WARNING rosso sul «development server», e poi ne stampa una per ogni
    pagina aperta. Sono vere ma non riguardano chi usa l'app: qui gira su
    127.0.0.1, un indirizzo che esiste solo dentro questo Mac, per una persona
    sola. Chi accende l'app vedrebbe scorrere righe d'allarme senza avere modo
    di capire che vanno bene cosi'.

    Gli errori veri non si perdono: la pagina li mostra e finiscono comunque in
    data/error.log. Del server restano visibili gli avvisi veri, non il
    resoconto di ogni click.
    """
    global _SERVER
    from werkzeug.serving import make_server
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    # threaded come fa Flask da sola: senza, una pagina lenta blocca le altre
    server = _SERVER = make_server('127.0.0.1', porta, app, threaded=True)
    # Il browser lo apre l'app, se chi l'ha accesa glielo chiede con
    # INVOICE_OPEN_BROWSER. Sembra un mestiere dell'avviatore, ma questo e'
    # l'unico punto che sa DAVVERO che il server sta in piedi: make_server ha
    # gia' preso la porta, quindi la pagina non puo' arrivare troppo presto.
    # E scritto qui vale su ogni sistema, invece di rifare l'attesa una volta
    # per il Mac e una per Windows.
    if db.env('INVOICE_OPEN_BROWSER'):
        import webbrowser
        webbrowser.open('http://127.0.0.1:%d' % porta)
    try:
        server.serve_forever()
    except KeyboardInterrupt:                           # pragma: no cover
        pass
    # la porta va liberata subito: dopo un aggiornamento l'app si riaccende
    # e deve poterla riprendere
    server.server_close()


if __name__ == '__main__':
    # senza finestra le righe qui sotto vanno in data/start.log: sul Mac ce le
    # manda l'avviatore, su Windows (pythonw) il registro lo apre l'app. Cosi'
    # ogni riga ci arriva quando succede e non si perde se l'app viene fermata
    launcher.registro_avvio(sys, START_LOG)
    PORTA = int(db.env('INVOICE_PORT', 'FATTURE_PORT') or 8471)
    # prima di ogni altra cosa: se le cartelle hanno ancora i nomi vecchi le
    # rinomina. Dopo il makedirs qui sotto sarebbe troppo tardi — la cartella
    # nuova esisterebbe gia' vuota e i documenti resterebbero nella vecchia.
    for _prima, _dopo in db.migra_cartelle():
        print('  Cartella «%s» rinominata «%s».' % (_prima, _dopo))
    os.makedirs(INVOICE_DIR, exist_ok=True)
    _segna_avvio(PORTA)
    con = db.init()
    backup.make_backup('avvio')
    # copia completa fuori dal Mac, una volta al giorno. Anche quando il sistema
    # nega l'elenco della cartella (sul Mac, partendo dall'icona):
    # copia_del_giorno la fa lo stesso e la ritrova dal registro
    _dest = _cartella_backup()
    for _riga in backup.copia_del_giorno(_dest, db.get_settings(con)['source_folder']):
        print('  ' + _riga)
    # estratti conto: legge la cartella e collega da solo le certezze, cosi' la
    # Dashboard e' gia' aggiornata quando apri l'app
    _mov, _prob, _fatti = _leggi_banca(con)
    if _fatti:
        print('  Banca: %d versamenti collegati da solo (%s)'
              % (len(_fatti), ', '.join('#%s' % x['numero'] for x in _fatti[:8])))
    elif _mov:
        print('  Banca: %d accrediti letti, niente di nuovo da collegare' % len(_mov))
    for _dove, _guaio in _prob:
        print('  Banca: %s: %s' % (_dove, _guaio))
    # primo avvio: se il DB e' vuoto, importa lo storico automaticamente
    n = con.execute('SELECT COUNT(*) c FROM invoices').fetchone()['c']
    if n == 0:
        s = db.get_settings(con)
        if os.path.isdir(s['source_folder']):
            importer.import_all(con, s['source_folder'])
    con.close()
    _controlla_aggiornamenti_dietro()
    # la porta si puo' cambiare con INVOICE_PORT: serve per far girare una
    # copia di prova (per esempio un ripristino da backup) accanto all'app vera
    _avvia(PORTA)
    if _RIAVVIA:
        _riavvia()
