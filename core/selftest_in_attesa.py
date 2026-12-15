# -*- coding: utf-8 -*-
"""
Collaudi delle fatture «in attesa»: il cliente compra un pacchetto nuovo
mentre quello di prima ha ancora sedute. La fattura nuova non apre subito un
pacchetto: aspetta che il primo finisca. Intanto le sue sedute sono gia'
pagate, e la pagina Crediti, la Dashboard e il Report del mese non devono
chiedere di fatturare di nuovo (il cliente pagherebbe due volte), ne'
nascondere la fattura. Dati inventati, nessun registro vero.
"""
import datetime

from .selftest_revisione_crediti import GIULIA, MARCO, PACK10, _vuoto

D = datetime.date


def _test_in_attesa(r):
    from . import sessions as S
    from .selftest import _check, _senza_scoppiare

    S.configura([GIULIA, MARCO])
    try:
        _vista_e_report(r, S, _check, _senza_scoppiare)
        _senza_fattura(r, S, _check, _senza_scoppiare)
        _chiudi_in_attesa(r, S, _check, _senza_scoppiare)
    finally:
        S.ricarica()


def _registro(S, fatte, attese=(10,)):
    """Giulia: pacchetto da 10 (fattura #1) con `fatte` sedute, poi una
    fattura per ogni numero in `attese`, salvate mentre il primo era aperto."""
    reg = _vuoto()
    S.aggancia_pacchetto(reg, 'giulia', 1, '2026-10-01', 10, PACK10)
    for i in range(fatte):
        S.aggiungi_sessione(reg, 'giulia', (D(2026, 10, 2) + datetime.timedelta(days=i)).isoformat(),
                            'Giulia pt', 'ev-%d' % i)
    for n, sedute in enumerate(attese, 2):
        esito, _frase = S.aggancia_pacchetto(reg, 'giulia', n, '2026-11-01', sedute, PACK10)
        assert esito == 'in_attesa', esito
    return reg


def _vista_e_report(r, S, _check, _senza_scoppiare):
    from . import report_mese as R
    from . import overview as O
    cat = 'Fatture in attesa'

    def vista(reg):
        righe = _senza_scoppiare(lambda: S.vista_crediti(reg, D(2026, 11, 20)))
        return next((v for v in righe if v['chiave'] == 'giulia'), {}) \
            if isinstance(righe, list) else righe

    # --- 8 sedute fatte su 10, e una fattura da 10 gia' pagata che aspetta ---
    reg = _registro(S, 8)
    g = vista(reg)
    _check(r, cat, 'con 2 sedute rimaste e 10 già pagate in attesa, il cliente NON è «in esaurimento»',
           (g.get('rimasti'), g.get('stato'), g.get('in_esaurimento'), g.get('terminati')),
           (2, S.STATO_CORSO, False, False))
    _check(r, cat, 'la pagina Crediti sa quale fattura aspetta e quante sedute porta',
           g.get('in_attesa'), [{'numero': 2, 'sedute': 10}])
    rep = _senza_scoppiare(lambda: R.costruisci(reg, '2026-10', oggi=D(2026, 11, 20)))
    _check(r, cat, 'il Report del mese non lo mette fra «da fatturare»',
           [x['cliente'] for x in rep['da_fatturare']] if isinstance(rep, dict) else rep, [])

    # --- poi le ultime 2 sedute: il pacchetto e' pieno, la fattura dopo e' pagata
    #     e aspetta la prossima seduta per aprire il pacchetto nuovo ---
    reg = _registro(S, 8)
    for i in (8, 9):
        S.aggiungi_sessione(reg, 'giulia', '2026-11-%02d' % (i + 2), 'Giulia pt', 'ev-%d' % i)
    g = vista(reg)
    _check(r, cat, 'pacchetto finito ma fattura dopo già pagata: non «Crediti terminati»',
           (g.get('stato'), g.get('terminati')), (S.STATO_CORSO, False))
    _check(r, cat, 'e la Dashboard non lo chiede da rifatturare',
           _senza_scoppiare(lambda: O._crediti_finiti(reg)), [])

    # --- in attesa c'e' poco: 1 seduta pagata + 1 rimasta = ancora in esaurimento ---
    reg = _registro(S, 9, attese=(1,))
    g = vista(reg)
    _check(r, cat, 'se rimasti + in attesa sono ancora pochi, resta «in esaurimento»',
           (g.get('stato'), g.get('in_attesa')), (S.STATO_ESAURIMENTO, [{'numero': 2, 'sedute': 1}]))

    # --- due fatture in attesa: tutte e due, in ordine ---
    reg = _registro(S, 3, attese=(10, 5))
    _check(r, cat, 'due fatture in attesa si vedono tutte e due, la più vecchia prima',
           vista(reg).get('in_attesa'), [{'numero': 2, 'sedute': 10}, {'numero': 3, 'sedute': 5}])

    # --- la forma vecchia del registro: solo il numero, senza sedute ---
    reg = _registro(S, 9, attese=())
    reg['prepagate'] = {'giulia': 7}
    g = vista(reg)
    _check(r, cat, 'registro vecchio (solo il numero): la fattura si vede e non si chiede di rifatturare',
           (g.get('in_attesa'), g.get('in_esaurimento')), ([{'numero': 7, 'sedute': None}], False))

    # --- senza attese non cambia niente ---
    reg = _registro(S, 9, attese=())
    g = vista(reg)
    _check(r, cat, 'senza fatture in attesa tutto come prima',
           (g.get('stato'), g.get('in_attesa')), (S.STATO_ESAURIMENTO, []))


def _senza_fattura(r, S, _check, _senza_scoppiare):
    """Il pacchetto finisce, la cliente continua a venire e la fattura nuova
    non c'e': alla prima seduta in piu' l'app apre da sola il pacchetto dopo,
    della stessa misura, senza fattura. Le sedute fatte li' non sono pagate:
    va detto in rosso, non mostrato in verde come un pacchetto pagato."""
    from . import report_mese as R
    from . import overview as O
    cat = 'Pacchetti senza fattura'
    reg = _vuoto()
    S.aggancia_pacchetto(reg, 'giulia', 1, '2026-10-01', 10, PACK10)
    S.aggancia_pacchetto(reg, 'marco', 2, '2026-10-01', 10, PACK10)
    for i in range(12):            # 10 pagate + 2 sul pacchetto aperto da solo
        S.aggiungi_sessione(reg, 'giulia', (D(2026, 10, 2) + datetime.timedelta(days=i)).isoformat(),
                            'Giulia pt', 'ev-%d' % i)
    S.aggiungi_sessione(reg, 'marco', '2026-10-05', 'Marco pt', 'ev-m')
    righe = _senza_scoppiare(lambda: S.vista_crediti(reg, D(2026, 10, 20)))
    vista = {v['chiave']: v for v in righe} if isinstance(righe, list) else {}
    g, m = vista.get('giulia', {}), vista.get('marco', {})
    _check(r, cat, 'il pacchetto aperto dal calendario senza fattura si vede come tale',
           (g.get('pacchetto'), g.get('usati'), g.get('rimasti'), g.get('fattura_numero'),
            g.get('stato'), g.get('senza_fattura')),
           ('GIU-02', 2, 8, None, S.STATO_SENZA_FATTURA, True))
    _check(r, cat, 'un pacchetto pagato resta com’era',
           (m.get('stato'), m.get('senza_fattura')), (S.STATO_CORSO, False))
    _check(r, cat, 'in Crediti i senza fattura vengono per primi',
           [v['chiave'] for v in righe][:1] if isinstance(righe, list) else righe, ['giulia'])
    rep = _senza_scoppiare(lambda: R.costruisci(reg, '2026-10', oggi=D(2026, 10, 20)))
    _check(r, cat, 'il Report del mese lo mette fra «da fatturare»',
           [x['cliente'] for x in rep['da_fatturare']] if isinstance(rep, dict) else rep, ['Giulia'])
    _check(r, cat, 'la Dashboard lo dice',
           _senza_scoppiare(lambda: O._senza_fattura(reg)), ['Giulia'])

    # la fattura nuova lo paga: niente piu' avviso
    S.aggancia_pacchetto(reg, 'giulia', 3, '2026-10-20', 10, PACK10)
    g = next((v for v in S.vista_crediti(reg, D(2026, 10, 20)) if v['chiave'] == 'giulia'), {})
    _check(r, cat, 'fatta la fattura, si collega al pacchetto e l’avviso sparisce',
           (g.get('pacchetto'), g.get('fattura_numero'), g.get('senza_fattura'), g.get('stato')),
           ('GIU-02', 3, False, S.STATO_CORSO))
    _check(r, cat, 'e la Dashboard non lo dice più', _senza_scoppiare(lambda: O._senza_fattura(reg)), [])

    # registro vecchio: «no - pagato contanti» e' pagato, non senza fattura
    reg = _vuoto()
    S.aggancia_pacchetto(reg, 'giulia', 1, '2026-10-01', 10, PACK10)
    p = reg['pacchetti'][0]
    p.pop('fattura_numero'); p['fatturato'] = 'no - pagato contanti'
    g = next((v for v in S.vista_crediti(reg, D(2026, 10, 20)) if v['chiave'] == 'giulia'), {})
    _check(r, cat, '«pagato contanti» scritto a mano non è un pacchetto senza fattura',
           g.get('senza_fattura'), False)


def _chiudi_in_attesa(r, S, _check, _senza_scoppiare):
    """Una fattura in attesa che non e' un pacchetto: per esempio due sedute in
    piu' gia' fatte e pagate a parte. Se resta in coda, quando il pacchetto
    finisce apre lei il pacchetto dopo e lo segna come pagato — nella forma
    vecchia del registro con la misura dell'ultimo pacchetto intero, cosi'
    l'app non chiederebbe piu' di fatturare un pacchetto vero.
    Chiuderla la toglie dalla coda e la mette da parte, senza cancellare niente."""
    cat = 'Chiudere una fattura in attesa'

    def vista(reg):
        righe = _senza_scoppiare(lambda: S.vista_crediti(reg, D(2026, 11, 20)))
        return next((v for v in righe if v['chiave'] == 'giulia'), {}) \
            if isinstance(righe, list) else righe

    def chiudi(reg, numero):
        return _senza_scoppiare(lambda: S.chiudi_in_attesa(reg, 'giulia', numero, oggi='2026-11-20'))

    # --- forma vecchia (solo il numero): il caso visto in Crediti ---
    reg = _registro(S, 9, attese=())
    reg['prepagate'] = {'giulia': 7}
    chiudi(reg, 7)
    g = vista(reg)
    _check(r, cat, 'chiusa, la fattura non è più in attesa e lo stato torna vero (1 seduta rimasta)',
           (g.get('in_attesa'), g.get('stato')), ([], S.STATO_ESAURIMENTO))
    _check(r, cat, 'la fattura chiusa resta registrata da parte, con il giorno',
           [(c.get('chiave'), c.get('numero'), c.get('chiusa_il'))
            for c in reg.get('prepagate_chiuse') or []],
           [('giulia', 7, '2026-11-20')])
    for i, giorno in enumerate(('2026-11-21', '2026-11-22')):
        S.aggiungi_sessione(reg, 'giulia', giorno, 'Giulia pt', 'ev-dopo-%d' % i)
    g = vista(reg)
    _check(r, cat, 'finito il pacchetto, quello dopo NON risulta pagato dalla fattura chiusa',
           (g.get('pacchetto'), g.get('fattura_numero'), g.get('senza_fattura')),
           ('GIU-02', None, True))

    # --- forma nuova, due in attesa: si chiude solo quella scelta ---
    reg = _registro(S, 3, attese=(10, 2))
    chiudi(reg, 3)
    _check(r, cat, 'con due fatture in attesa si chiude solo quella scelta',
           vista(reg).get('in_attesa'), [{'numero': 2, 'sedute': 10}])
    _check(r, cat, 'e da parte restano anche le sue sedute',
           [(c.get('numero'), c.get('sedute')) for c in reg.get('prepagate_chiuse') or []],
           [(3, 2)])

    # --- un numero che non e' in attesa: niente cambia ---
    reg = _registro(S, 3, attese=(10,))
    esito = chiudi(reg, 99)
    _check(r, cat, 'una fattura che non è in attesa non si chiude e la coda resta com’era',
           (str(esito).startswith('KeyError'), vista(reg).get('in_attesa'),
            reg.get('prepagate_chiuse')),
           (True, [{'numero': 2, 'sedute': 10}], None))
