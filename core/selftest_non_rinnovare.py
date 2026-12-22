# -*- coding: utf-8 -*-
"""
Collaudi di «Non rinnovare»: un pacchetto finito che non verra' rifatto (per
esempio una seduta unica, venduta una volta sola). Senza questo pulsante il
cliente resta rosso per sempre in Crediti, in Dashboard e nel Report del mese,
che chiedono di fare una fattura che non arrivera' mai.

Chiuderlo non deve cancellare niente e non deve spegnere gli avvisi veri:
una seduta nuova senza fattura resta «Senza fattura». Dati inventati.
"""
import datetime
import os
import shutil
import tempfile

from .selftest_revisione_crediti import GIULIA, MARCO, PACK10, _vuoto

D = datetime.date

# una seduta sola, venduta una volta (come un'uscita fuori dal solito)
UNA = dict(PACK10, id=9, sedute=1, prezzo_cents=15000)


def _test_non_rinnovare(r):
    from . import sessions as S
    from .selftest import _check, _senza_scoppiare

    S.configura([GIULIA, MARCO])
    try:
        _registro(r, S, _check, _senza_scoppiare)
    finally:
        S.ricarica()
    _pulsante(r, _check, _senza_scoppiare)


def _finito(S, chiudi_con_fattura=False):
    """Giulia: una seduta unica (fattura #1), gia' fatta."""
    reg = _vuoto()
    S.aggancia_pacchetto(reg, 'giulia', 1, '2026-10-01', 1, UNA)
    S.aggiungi_sessione(reg, 'giulia', '2026-10-05', 'Giulia outdoor', 'ev-1')
    if chiudi_con_fattura:
        S.collega_fattura(reg, 'GIU-01', 1)     # il pacchetto si chiude (fine scritta)
    return reg


def _registro(r, S, _check, _senza_scoppiare):
    from . import report_mese as R
    from . import overview as O
    cat = 'Non rinnovare'

    def vista(reg, oggi=D(2026, 11, 20)):
        righe = _senza_scoppiare(lambda: S.vista_crediti(reg, oggi))
        return next((v for v in righe if v['chiave'] == 'giulia'), {}) \
            if isinstance(righe, list) else righe

    for chiuso in (False, True):
        come = 'chiuso dalla fattura' if chiuso else 'ancora aperto a 0'
        reg = _finito(S, chiuso)
        _check(r, cat, 'prima: seduta unica fatta (%s) = «Crediti terminati»' % come,
               vista(reg).get('stato'), S.STATO_TERMINATI)
        esito = _senza_scoppiare(lambda: S.non_rinnovare(reg, 'GIU-01', oggi='2026-11-20'))
        g = vista(reg)
        _check(r, cat, 'dopo «Non rinnovare» (%s) non è più rosso: è «Chiuso»' % come,
               (g.get('stato'), g.get('terminati'), g.get('chiuso')), (S.STATO_CHIUSO, False, True))
        _check(r, cat, 'niente si cancella (%s): pacchetto, seduta e fattura restano' % come,
               [(p['id'], p.get('fattura_numero'), len(p.get('sessioni', [])), bool(p.get('fine')),
                 p.get('non_rinnovare')) for p in reg['pacchetti']],
               [('GIU-01', 1, 1, True, '2026-11-20')])
        _check(r, cat, 'la funzione dice quale pacchetto ha chiuso (%s)' % come,
               getattr(esito, 'get', lambda k: None)('id'), 'GIU-01')

    reg = _finito(S)
    S.non_rinnovare(reg, 'GIU-01', oggi='2026-11-20')
    _check(r, cat, 'la Dashboard non lo conta più fra i crediti finiti',
           _senza_scoppiare(lambda: O._crediti_finiti(reg)), [])
    rep = _senza_scoppiare(lambda: R.costruisci(reg, '2026-10', oggi=D(2026, 11, 1)))
    righe_rep = rep.get('righe', []) if isinstance(rep, dict) else rep
    _check(r, cat, 'il Report del mese non lo mette fra quelli da fatturare',
           [x.get('da_fatturare') for x in righe_rep if x.get('pacchetto') == 'GIU-01'], [False])

    # --- poi la cliente torna: la seduta nuova non e' pagata, l'avviso resta vero ---
    S.aggiungi_sessione(reg, 'giulia', '2026-12-01', 'Giulia outdoor', 'ev-2')
    g = vista(reg, D(2026, 12, 2))
    _check(r, cat, 'una seduta nuova dopo la chiusura è «Senza fattura»: non si perde',
           (g.get('pacchetto'), g.get('stato')), ('GIU-02', S.STATO_SENZA_FATTURA))

    # --- oppure arriva una fattura nuova: tutto torna normale ---
    reg = _finito(S, True)
    S.non_rinnovare(reg, 'GIU-01', oggi='2026-11-20')
    S.aggancia_pacchetto(reg, 'giulia', 5, '2026-12-01', 1, UNA)
    g = vista(reg, D(2026, 12, 2))
    _check(r, cat, 'con una fattura nuova il cliente torna normale',
           (g.get('pacchetto'), g.get('fattura_numero'), g.get('chiuso')), ('GIU-02', 5, False))

    # --- un pacchetto con sedute ancora da fare non si chiude ---
    reg = _vuoto()
    S.aggancia_pacchetto(reg, 'giulia', 1, '2026-10-01', 1, UNA)
    esito = _senza_scoppiare(lambda: S.non_rinnovare(reg, 'GIU-01', oggi='2026-11-20'))
    _check(r, cat, 'un pacchetto con sedute rimaste non si chiude e non cambia',
           (str(esito).startswith('ValueError'), reg['pacchetti'][0].get('non_rinnovare'),
            reg['pacchetti'][0].get('fine')), (True, None, None))

    # --- ci si ripensa: l'avviso torna ---
    reg = _finito(S)
    S.non_rinnovare(reg, 'GIU-01', oggi='2026-11-20')
    _senza_scoppiare(lambda: S.non_rinnovare(reg, 'GIU-01', annulla=True))
    _check(r, cat, 'annullando, torna «Crediti terminati»',
           (vista(reg).get('stato'), 'non_rinnovare' in reg['pacchetti'][0]), (S.STATO_TERMINATI, False))


def _pulsante(r, _check, _senza_scoppiare):
    """Il pulsante nella pagina Crediti, su un registro in una cartella vuota."""
    import json
    from . import db as Db, sessions as S
    import app as APP
    cat = 'Non rinnovare'
    vero_db, vero_registro = Db.DB_PATH, S.REGISTRY
    tmp = tempfile.mkdtemp(prefix='prova-non-rinnovare-')
    try:
        Db.DB_PATH = os.path.join(tmp, 'fatture.db')
        S.REGISTRY = os.path.join(tmp, 'sessions.json')
        con = Db.init()
        con.execute("INSERT INTO clients(id, key, name, chiave_sedute) VALUES(1, 'giulia', 'Giulia Ferrari', 'giulia')")
        con.commit()
        con.close()
        S.ricarica()
        S.salva(_finito(S))
        cliente = APP.app.test_client()

        pagina = _senza_scoppiare(lambda: cliente.get('/crediti').get_data(as_text=True))
        _check(r, cat, 'la pagina Crediti offre «Non rinnovare» sul pacchetto finito',
               'Non rinnovare' in pagina, True)

        def premi(dati):
            risposta = cliente.post('/crediti/non-rinnovare', data=dati)
            with open(S.REGISTRY, encoding='utf-8') as f:
                dopo = json.load(f)
            return risposta.status_code, bool(dopo['pacchetti'][0].get('non_rinnovare'))

        _check(r, cat, 'premuto, il pacchetto è chiuso nel registro',
               _senza_scoppiare(premi, {'pacchetto': 'GIU-01'}), (302, True))
        pagina = _senza_scoppiare(lambda: cliente.get('/crediti').get_data(as_text=True))
        _check(r, cat, 'e la pagina non mostra più il riquadro rosso, ma offre di riattivare',
               ('Crediti terminati per' in pagina, 'Riattiva avviso' in pagina), (False, True))
        _check(r, cat, '«Riattiva avviso» rimette tutto com’era',
               _senza_scoppiare(premi, {'pacchetto': 'GIU-01', 'annulla': '1'}), (302, False))
        _check(r, cat, 'un pacchetto inesistente non fa danni',
               _senza_scoppiare(premi, {'pacchetto': 'XXX-99'}), (302, False))
    finally:
        Db.DB_PATH, S.REGISTRY = vero_db, vero_registro
        S.ricarica()
        shutil.rmtree(tmp, ignore_errors=True)
