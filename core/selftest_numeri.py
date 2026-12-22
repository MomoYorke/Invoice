# -*- coding: utf-8 -*-
"""
Collaudi del numero di fattura: due richieste insieme non devono dare lo stesso
numero, e un doppio click non deve fare due fatture.

Prima il numero si calcolava e poi si scriveva senza nessun blocco in mezzo:
quattro salvataggi contemporanei davano quattro fatture #1, e un doppio click
su «Crea fattura» due fatture uguali con lo stesso file PDF.

Le prove sull'app girano in un processo a parte, con dati di prova.
"""
import json
import os
import threading

MARCA = '@@FATTI@@'


def _scenario_numeri():
    import app as APP
    from core import db as D

    fatti = {}
    con = D.init()
    nomi = ('Anna Rossi', 'Bruno Verdi', 'Carla Neri', 'Dino Bianchi', 'Elisa Gallo')
    for i, nome in enumerate(nomi, 1):
        con.execute('INSERT INTO clients(id, key, name, address1, address2, file_label) '
                    'VALUES(?,?,?,?,?,?)',
                    (i, nome.split()[0].lower(), nome, 'Musterstrasse 1', '8000 Zürich', nome))
    con.execute("INSERT INTO ricorrenti(id, client_id, descrizione, importo_cents, giorno, dal, "
                "attiva) VALUES(1, 5, 'Abbonamento', 10000, 1, '2026-09', 1)")
    con.commit()
    con.close()
    APP.app.config['TESTING'] = True

    def righe():
        k = D.connect()
        out = [tuple(r) for r in k.execute(
            'SELECT id, number, client_id, pdf_path FROM invoices ORDER BY id')]
        k.close()
        return out

    def insieme(lavori):
        """Fa partire tutte le richieste nello stesso istante."""
        via = threading.Barrier(len(lavori))
        esiti = [None] * len(lavori)

        def vai(i, dati):
            c = APP.app.test_client()
            via.wait()
            r = c.post('/nuova', data=dati)
            esiti[i] = [r.status_code, r.headers.get('Location')]

        ts = [threading.Thread(target=vai, args=(i, d)) for i, d in enumerate(lavori)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        return esiti

    def modulo(cliente, **altro):
        return dict({'client_id': str(cliente), 'data': '2026-10-04', 'desc_0': 'Seduta',
                     'tot_0': '100'}, **altro)

    # --- quattro clienti salvano nello stesso istante -----------------------
    insieme([modulo(i) for i in (1, 2, 3, 4)])
    r = righe()
    fatti['numeri'] = sorted(x[1] for x in r)
    fatti['file_diversi'] = len({x[3] for x in r}) == len(r)
    fatti['file_ci_sono'] = all(os.path.exists(x[3]) for x in r)

    # --- doppio click: lo stesso modulo, lo stesso gettone, due volte -------
    prima = len(righe())
    esiti = insieme([modulo(5, gettone='gettone-uno')] * 2)
    dopo = righe()
    nuove = [x for x in dopo if x[2] == 5]
    fatti['doppio_click'] = {
        'fatture_nuove': len(nuove),
        'file_diversi': len({x[3] for x in nuove}) == len(nuove),
        'tutte_a_posto': all(e[0] == 302 for e in esiti),
        'vanno_alla_stessa': (len({e[1] for e in esiti}) == 1),
    }
    fatti['totale_dopo_doppio_click'] = len(dopo) - prima

    # lo stesso gettone un'altra volta (indietro e ripremere Crea): niente di nuovo
    c = APP.app.test_client()
    c.post('/nuova', data=modulo(5, gettone='gettone-uno'))
    fatti['stesso_gettone_ancora'] = len(righe()) - len(dopo)
    # un gettone nuovo e' un'altra fattura, e va fatta
    c.post('/nuova', data=modulo(5, gettone='gettone-due'))
    fatti['gettone_nuovo'] = len(righe()) - len(dopo)

    # --- un mese di abbonamento gia' fatturato non lascia file per strada ---
    cartella = os.path.join(APP.INVOICE_DIR, '2026')
    c.post('/nuova', data=modulo(5, ricorrente_id='1', periodo='2026-09'))
    prima_file = sorted(os.listdir(cartella))
    c.post('/nuova', data=modulo(5, ricorrente_id='1', periodo='2026-09'))
    fatti['file_orfani'] = sorted(set(os.listdir(cartella)) - set(prima_file))

    # --- il PDF non riesce a nascere: il Word gia' scritto non resta ---------
    from core import pdfgen
    vero = pdfgen.build_pdf

    def guasto(*a, **k):
        raise RuntimeError('guasto di prova')
    pdfgen.build_pdf = guasto
    prima_file = sorted(os.listdir(cartella))
    try:
        c.post('/nuova', data=modulo(4, gettone='gettone-tre'))
    except RuntimeError:
        pass
    finally:
        pdfgen.build_pdf = vero
    fatti['pdf_guasto'] = sorted(set(os.listdir(cartella)) - set(prima_file))
    # e dopo il guasto la stessa fattura si puo' rifare, con lo stesso modulo
    n = len(righe())
    c.post('/nuova', data=modulo(4, gettone='gettone-tre'))
    fatti['dopo_il_guasto'] = len(righe()) - n

    print(MARCA + json.dumps(fatti))


def _test_numeri(r):
    from .selftest import _check
    from .selftest_revisione import _fatti
    f = _fatti('selftest_numeri', '_scenario_numeri')
    _check(r, 'Numeri', 'quattro fatture salvate nello stesso istante: #1, #2, #3, #4',
           f['numeri'], [1, 2, 3, 4])
    _check(r, 'Numeri', 'ognuna ha il suo file PDF, e i file ci sono',
           (f['file_diversi'], f['file_ci_sono']), (True, True))
    _check(r, 'Numeri', 'un doppio click fa una fattura sola, e la risposta è la stessa',
           (f['doppio_click']['fatture_nuove'], f['doppio_click']['file_diversi'],
            f['doppio_click']['tutte_a_posto'], f['doppio_click']['vanno_alla_stessa']),
           (1, True, True, True))
    _check(r, 'Numeri', 'rimandare lo stesso modulo non crea una seconda fattura',
           f['stesso_gettone_ancora'], 0)
    _check(r, 'Numeri', 'un modulo nuovo è un’altra fattura e si fa',
           f['gettone_nuovo'], 1)
    _check(r, 'Numeri', 'un mese di abbonamento già fatturato non lascia file orfani',
           f['file_orfani'], [])
    _check(r, 'Numeri', 'se il PDF non nasce il Word già scritto non resta in giro',
           f['pdf_guasto'], [])
    _check(r, 'Numeri', 'dopo il guasto la stessa fattura si rifà con lo stesso modulo',
           f['dopo_il_guasto'], 1)


def _impronta_file(percorso):
    import hashlib
    with open(percorso, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def _test_controlla_copia(r):
    """Lo script di collaudo trova i guai veri e non tocca il database."""
    import shutil
    import sqlite3
    import tempfile
    from . import controlla_copia as CC, db as D
    from .selftest import _check

    tmp = tempfile.mkdtemp(prefix='controlla-copia-')
    vero_db = D.DB_PATH
    try:
        D.DB_PATH = os.path.join(tmp, 'copia.db')
        D.init().close()

        def fattura(con, numero, totale, righe, qr=None, cestino=None):
            cur = con.execute(
                "INSERT INTO invoices(number, client_name, date, year, total_cents, status, "
                "source, qr_ref, deleted_at) VALUES(?, 'x', '2026-10-04', 2026, ?, 'emessa', "
                "'app', ?, ?)", (numero, totale, qr, cestino))
            for cent in righe:
                con.execute('INSERT INTO items(invoice_id, pos, qty, description, total_cents) '
                            "VALUES(?, 0, '1', 'x', ?)", (cur.lastrowid, cent))

        k = sqlite3.connect(D.DB_PATH)
        fattura(k, 1, 10000, [10000], qr='RF1')
        fattura(k, 2, 20000, [15000, 5000], qr='RF2')
        fattura(k, 3, 5000, [5000], qr='RF3', cestino='2026-10-05')
        fattura(k, 3, 7000, [7000], qr='RF4')        # il #3 e' nel Cestino: non e' un doppio
        k.commit()
        k.close()
        problemi, fatti = CC.controlla(D.DB_PATH)
        _check(r, 'Controlla copia', 'dati in ordine: nessun problema, e dice cosa ha guardato',
               (problemi, len(fatti) >= 4), ([], True))

        k = sqlite3.connect(D.DB_PATH)
        fattura(k, 2, 3000, [3000], qr='RF2')        # numero e riferimento gia' presi
        fattura(k, 9, 4000, [1000])                  # il totale non e' la somma
        fattura(k, 10, -500, [-500])                 # totale negativo
        k.commit()
        k.close()
        _impronta_prima = _impronta_file(D.DB_PATH)
        problemi, _ = CC.controlla(D.DB_PATH)
        _impronta_dopo = _impronta_file(D.DB_PATH)
        testo = ' '.join(problemi)
        _check(r, 'Controlla copia', 'trova numero doppio, riferimento QR doppio, totale storto '
               'e totale negativo',
               ('#2' in testo, 'riferimento' in testo, '#9' in testo, '#10' in testo),
               (True, True, True, True))
        # il controllo sul file com'era prima delle aggiunte: stessi byte dopo
        _check(r, 'Controlla copia', 'il controllo non scrive nel database',
               _impronta_prima == _impronta_dopo, True)
        _check(r, 'Controlla copia', 'un percorso sbagliato lo dice, senza scoppiare',
               CC.controlla(D.DB_PATH + 'x')[0] != [], True)
    finally:
        D.DB_PATH = vero_db
        shutil.rmtree(tmp, ignore_errors=True)


def _test_numero_spedito(r):
    """Il numero di una fattura spedita o pagata non torna libero col Cestino.

    Buttare nel Cestino l'ultima fattura liberava il suo numero anche quando il
    cliente l'aveva gia' ricevuta, o pagata: la fattura dopo, per un altro
    cliente, prendeva lo stesso numero e lo stesso riferimento della
    QR-fattura, e il versamento del primo cliente finiva sulla fattura del
    secondo. Una fattura mai uscita, invece, si rifa' con lo stesso numero.
    Nomi e numeri inventati.
    """
    from .selftest import _check, _db_servizi
    from . import db as D

    cat = 'Numero fattura'
    cestino = '2026-12-21 10:00:00'

    def caso(*fatture):
        con = _db_servizi()
        for numero, campi in fatture:
            dati = dict({'number': numero, 'client_name': 'Mara Prova', 'date': '2026-12-20',
                         'year': 2026, 'status': 'emessa'}, **campi)
            con.execute('INSERT INTO invoices(%s) VALUES(%s)' % (
                ', '.join(dati), ', '.join('?' * len(dati))), tuple(dati.values()))
        return con

    attiva = (149, {})
    con = caso(attiva, (150, {'deleted_at': cestino}))
    _check(r, cat, 'una fattura mai spedita nel Cestino: il suo numero si riusa',
           (D.next_number(con), D.numero_riusabile(con, 150)), (150, True))

    con = caso(attiva, (150, {'deleted_at': cestino, 'sent_at': '2026-12-20 18:00:00'}))
    _check(r, cat, 'una fattura spedita nel Cestino: il suo numero non torna libero',
           (D.next_number(con), D.numero_riusabile(con, 150)), (151, False))

    con = caso(attiva, (150, {'deleted_at': cestino, 'status': 'pagata'}))
    _check(r, cat, 'una fattura segnata pagata nel Cestino: il suo numero non torna libero',
           (D.next_number(con), D.numero_riusabile(con, 150)), (151, False))

    con = caso(attiva, (150, {'deleted_at': cestino, 'paid_at': '2026-12-21'}))
    _check(r, cat, 'una fattura pagata in banca nel Cestino: il suo numero non torna libero',
           (D.next_number(con), D.numero_riusabile(con, 150)), (151, False))

    con = caso(attiva, (150, {'deleted_at': cestino, 'sent_at': ''}))
    _check(r, cat, 'una data di invio vuota non conta come spedita',
           D.next_number(con), 150)

    con = caso(attiva, (150, {'deleted_at': cestino, 'sent_at': '2026-12-20 18:00:00'}),
               (151, {'deleted_at': cestino}))
    _check(r, cat, 'dopo una spedita resta libera la fattura mai uscita che la segue',
           (D.next_number(con), D.numero_riusabile(con, 151)), (151, True))

    con = caso(attiva)
    _check(r, cat, 'un numero di una fattura attiva non è riusabile, uno nuovo sì',
           (D.numero_riusabile(con, 149), D.numero_riusabile(con, 150)), (False, True))
