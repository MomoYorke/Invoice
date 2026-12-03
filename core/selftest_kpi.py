# -*- coding: utf-8 -*-
"""
Collaudi dei numeri chiave della pagina Performance (core/kpi.py).

Dati inventati, scritti a mano: un database in memoria e un registro fatto
di dizionari. Il giorno di riferimento e' fisso (1 dicembre 2026), cosi' le
prove non cambiano esito col passare del tempo.
"""
import datetime
import sqlite3
from decimal import Decimal

D = datetime.date
OGGI = D(2026, 12, 1)


def _test_kpi(r):
    from .selftest import _check, _senza_scoppiare
    for prova in (_sedute_settimana, _clienti, _rinnovo, _ricavo_seduta,
                  _incassi, _da_fare, _concentrazione, _vuoti):
        prova(r, _check, _senza_scoppiare)


# ------------------------------------------------------------------ attrezzi
def _db():
    from . import db
    con = sqlite3.connect(':memory:')
    con.row_factory = sqlite3.Row
    con.executescript(db.SCHEMA)
    db._migrate(con)
    return con


def _cliente(con, nome):
    cur = con.execute('INSERT INTO clients(name) VALUES(?)', (nome,))
    return cur.lastrowid


def _fattura(con, cliente_id, nome, data, totale, paid_at=None, status='emessa',
             cancellata=False, righe=(), numero=None):
    cur = con.execute(
        'INSERT INTO invoices(number, client_id, client_name, date, year, total_cents, status, '
        'paid_at, deleted_at) VALUES(?,?,?,?,?,?,?,?,?)',
        (numero, cliente_id, nome, data, int(data[:4]), totale, status, paid_at,
         '2026-11-30' if cancellata else None))
    inv = cur.lastrowid
    for pos, (descrizione, cents, servizio_id) in enumerate(righe):
        con.execute('INSERT INTO items(invoice_id, pos, description, total_cents, servizio_id) '
                    'VALUES(?,?,?,?,?)', (inv, pos, descrizione, cents, servizio_id))
    return inv


def _s(data, **extra):
    return dict({'data': data, 'titolo': 'pt'}, **extra)


def _pacchetto(pid, cliente, chiave, crediti, inizio, sessioni, fine=None, **extra):
    p = {'id': pid, 'cliente': cliente, 'chiavi': [chiave], 'crediti': crediti,
         'inizio': inizio, 'fine': fine, 'fatturato': 'no', 'sessioni': sessioni}
    p.update(extra)
    return p


def _reg(pacchetti=(), mensili=(), prepagate=None):
    return {'pacchetti': list(pacchetti), 'mensili': list(mensili), 'esclusi': [],
            'prepagate': prepagate or {}}


# ------------------------------------------------------------------ 1. sedute
def _sedute_settimana(r, _check, _senza_scoppiare):
    from . import kpi
    cat = 'Numeri chiave: sedute a settimana'
    # le ultime 8 settimane sono dal 6 ottobre al 30 novembre compresi
    dentro = ['2026-10-06', '2026-10-13', '2026-10-20', '2026-11-03', '2026-11-17', '2026-11-30']
    sess = [_s(d) for d in dentro]
    sess += [_s('2026-11-10', cancellata=True),      # chi non viene non e' lavoro fatto
             _s('2026-11-11', non_fatta=True),       # segnata non fatta: non conta
             _s('2026-12-01'),                       # oggi: la settimana non e' finita
             _s('2026-10-05')]                       # un giorno prima della finestra
    # quella da cui parte il registro: agosto, quindi niente anno prima
    reg = _reg([_pacchetto('G-01', 'Giulia', 'giulia', 20, '2026-08-25',
                           [_s('2026-08-25')] + sess)])
    v = _senza_scoppiare(kpi.sedute_settimana, reg, OGGI)
    _check(r, cat, '6 sedute in 8 settimane = 0.8 a settimana (cancellate e non fatte escluse)',
           v and v['media'], Decimal('0.8'))
    _check(r, cat, 'registro nato quest\'anno: nessun confronto con l\'anno prima',
           v and v['prima'], None)

    # registro che c'era gia' l'anno prima: 4 sedute nelle stesse 8 settimane del 2025
    # (52 settimane prima: dal 7 ottobre al 1 dicembre 2025, stessi giorni della settimana)
    vecchie = [_s('2025-01-10')] + [_s(d) for d in
                                    ('2025-10-07', '2025-10-20', '2025-11-03', '2025-12-01')]
    reg2 = _reg([_pacchetto('G-00', 'Giulia', 'giulia', 50, '2025-01-10', vecchie + sess)])
    v2 = _senza_scoppiare(kpi.sedute_settimana, reg2, OGGI)
    _check(r, cat, 'stesse 8 settimane dell\'anno prima: 4 sedute = 0.5',
           v2 and v2['prima'], Decimal('0.5'))

    # registro nato da 4 settimane: si divide per 4, non per 8
    reg3 = _reg([_pacchetto('G-01', 'Giulia', 'giulia', 20, '2026-11-03',
                            [_s(d) for d in ('2026-11-03', '2026-11-10', '2026-11-17',
                                             '2026-11-24', '2026-11-25', '2026-11-26')])])
    v3 = _senza_scoppiare(kpi.sedute_settimana, reg3, OGGI)
    _check(r, cat, 'registro di 4 settimane: 6 sedute / 4 = 1.5',
           v3 and (v3['media'], v3['settimane']), (Decimal('1.5'), 4))


# ------------------------------------------------------------------ 2. clienti
def _clienti(r, _check, _senza_scoppiare):
    from . import kpi
    cat = 'Numeri chiave: clienti'
    con = _db()
    anna = _cliente(con, 'Anna Verdi')
    _fattura(con, anna, 'Anna Verdi', '2025-03-01', 100000)
    _fattura(con, anna, 'Anna Verdi', '2026-11-10', 100000)
    bruno = _cliente(con, 'Bruno Galli')
    _fattura(con, bruno, 'Bruno Galli', '2026-10-15', 100000)     # nuovo e attivo
    carla = _cliente(con, 'Carla Rossi')
    _fattura(con, carla, 'Carla Rossi', '2026-08-15', 100000)     # attiva per le sedute
    dario = _cliente(con, 'Dario Conti')
    _fattura(con, dario, 'Dario Conti', '2026-08-20', 100000)     # perso da poco
    elena = _cliente(con, 'Elena Riva')
    _fattura(con, elena, 'Elena Riva', '2026-03-01', 100000)      # persa da tempo
    franco = _cliente(con, 'Franco Sala')
    _fattura(con, franco, 'Franco Sala', '2026-11-01', 100000, cancellata=True)
    nina = _cliente(con, 'Nina Blu')
    _fattura(con, nina, 'Nina Blu', '2026-07-01', 100000)         # attiva: si allena in coppia
    # una fattura intestata a un'altra persona: conta per il cliente, non per il nome
    _fattura(con, carla, 'Studio Rossi Sagl', '2026-05-01', 100000)
    reg = _reg([
        _pacchetto('CAR-01', 'Carla Rossi', 'carla', 10, '2026-08-20',
                   [_s('2026-08-20'), _s('2026-11-20')]),
        _pacchetto('NIN-01', 'Nina Blu + Pierre Blu', 'nina', 10, '2026-08-20',
                   [_s('2026-11-15')]),
    ])
    v = _senza_scoppiare(kpi.clienti, con, reg, OGGI)
    _check(r, cat, 'attivi negli ultimi 60 giorni: Anna, Bruno, Carla, Nina',
           v and v['attivi'], 4)
    _check(r, cat, 'nuovi negli ultimi 90 giorni: solo Bruno', v and v['nuovi'], 1)
    _check(r, cat, 'persi negli ultimi 90 giorni: solo Dario (Elena era già persa, Franco è nel Cestino)',
           v and v['persi_nomi'], ['Dario Conti'])
    con.close()


# ------------------------------------------------------------------ 3. rinnovo
def _rinnovo(r, _check, _senza_scoppiare):
    from . import kpi
    cat = 'Numeri chiave: rinnovo pacchetti'
    reg = _reg([
        # Giulia finisce il 28 settembre e ricomincia il 5 ottobre: rinnovato
        _pacchetto('GIU-01', 'Giulia', 'giulia', 2, '2026-08-25',
                   [_s('2026-08-25'), _s('2026-09-28')], fine='2026-09-28'),
        _pacchetto('GIU-02', 'Giulia', 'giulia', 5, '2026-10-05', [_s('2026-10-05')]),
        # Marco finisce il 10 settembre e non torna: non rinnovato
        _pacchetto('MAR-01', 'Marco', 'marco', 2, '2026-08-26',
                   [_s('2026-08-26'), _s('2026-09-10')], fine='2026-09-10'),
        # Sara lascia scadere il pacchetto e non torna: non rinnovato
        _pacchetto('SAR-01', 'Sara', 'sara', 4, '2026-06-01', [_s('2026-06-03')],
                   fine='2026-10-31', scade='2026-10-31', scaduto=True),
        # Pia ricomincia dopo due mesi: e' tornata, ma non ha rinnovato
        _pacchetto('PIA-01', 'Pia', 'pia', 1, '2026-07-01', [_s('2026-07-01')], fine='2026-07-01'),
        _pacchetto('PIA-02', 'Pia', 'pia', 1, '2026-09-15', [_s('2026-09-15')], fine='2026-09-15'),
        # Lia ha finito sei giorni fa: e' presto per dire
        _pacchetto('LIA-01', 'Lia', 'lia', 1, '2026-11-25', [_s('2026-11-25')], fine='2026-11-25'),
        # Ugo ha finito piu' di un anno fa: fuori dal periodo
        _pacchetto('UGO-01', 'Ugo', 'ugo', 1, '2025-06-01', [_s('2025-06-01')], fine='2025-06-01'),
    ])
    v = _senza_scoppiare(kpi.rinnovo, reg, OGGI)
    _check(r, cat, '1 rinnovato su 5 finiti (Giulia sì; Marco, Sara, Pia due volte no)',
           v and (v['rinnovati'], v['finiti']), (1, 5))
    _check(r, cat, '1 su 5 = 20%', v and v['pct'], 20)
    _check(r, cat, 'finito da meno di 30 giorni: in attesa, non ancora contato',
           v and v['in_attesa'], 1)


# ------------------------------------------------------------------ 4. ricavo per seduta
def _ricavo_seduta(r, _check, _senza_scoppiare):
    from . import kpi
    cat = 'Numeri chiave: ricavo per seduta'
    con = _db()
    con.execute("INSERT INTO servizi(id, nome, prezzo_cents, sedute) VALUES(1, 'Pacchetto 10', 150000, 10)")
    con.execute("INSERT INTO servizi(id, nome, prezzo_cents, sedute) VALUES(2, 'Programma', 5000, 0)")
    g = _cliente(con, 'Giulia Ferrari')
    # 1'500 di pacchetto, 100 di sconto, 50 di programma (senza sedute)
    _fattura(con, g, 'Giulia Ferrari', '2026-09-01', 145000, numero=11, righe=[
        ('Pacchetto 10', 150000, 1), ('Sconto fedeltà', -10000, None), ('Programma', 5000, 2)])
    # nel Cestino: non c'entra
    _fattura(con, g, 'Giulia Ferrari', '2026-10-01', 150000, cancellata=True, numero=12,
             righe=[('Pacchetto 10', 150000, 1)])
    sess = [_s('2026-08-25')] + [_s('2026-09-%02d' % d) for d in range(2, 10)]
    sess += [_s('2026-10-01', cancellata=True),   # il credito se n'e' andato: conta
             _s('2026-10-03', non_fatta=True)]     # non fatta: non conta
    reg = _reg([_pacchetto('GIU-01', 'Giulia Ferrari', 'giulia', 10, '2026-08-25', sess,
                           fattura_numero=11, fatturato='si - #11',
                           prezzo_seduta_cents=15000)])
    v = _senza_scoppiare(kpi.ricavo_seduta, con, reg, [], OGGI)
    _check(r, cat, '1\'400 di pacchetto (sconto tolto, programma escluso) / 10 sedute = 140.-',
           v and v['cents'], 14000)
    _check(r, cat, 'accanto, il listino: 150.- a seduta', v and v['listino_cents'], 15000)
    _check(r, cat, 'si conta dal giorno in cui parte il registro', v and v['dal'], '2026-08-25')
    con.close()

    # Ogni seduta vale quanto e' stata pagata nella SUA fattura, ovunque cada
    # la data della fattura. Prima si sommavano le fatture degli ultimi 12 mesi
    # e si dividevano per le sedute degli ultimi 12 mesi: un pacchetto pagato
    # 13 mesi fa e fatto adesso portava sedute senza soldi, e il numero
    # crollava sotto il listino senza nessuno sconto.
    con = _db()
    con.execute("INSERT INTO servizi(id, nome, prezzo_cents, sedute) VALUES(1, 'Pacchetto 10', 160000, 10)")
    con.execute("INSERT INTO servizi(id, nome, prezzo_cents, sedute, ogni_mese) "
                "VALUES(3, 'Running Coaching', 11000, 0, 1)")
    m = _cliente(con, 'Marco Neri')
    # pagato il 20 novembre 2025, piu' di un anno fa: le sedute sono quest'anno
    _fattura(con, m, 'Marco Neri', '2025-11-20', 160000, numero=1,
             righe=[('Pacchetto 10', 160000, 1)])
    # pagato a ottobre, sedute ancora da fare: questi soldi non sono ancora sedute
    _fattura(con, m, 'Marco Neri', '2026-10-15', 160000, numero=2,
             righe=[('Pacchetto 10', 160000, 1)])
    # l'abbonamento coaching ogni mese, senza sedute: non conta mai, ne' da solo
    # ne' nella stessa fattura di un pacchetto
    for mese in range(1, 12):
        _fattura(con, m, 'Marco Neri', '2026-%02d-01' % mese, 11000, numero=100 + mese,
                 righe=[('Running Coaching', 11000, 3)])
    _fattura(con, m, 'Marco Neri', '2026-12-01', 171000, numero=3,
             righe=[('Pacchetto 10', 160000, 1), ('Running Coaching', 11000, 3)])
    s1 = [_s('2025-11-25'), _s('2025-11-28')] + [_s('2026-01-%02d' % d) for d in range(5, 13)]
    reg = _reg([
        _pacchetto('MAR-01', 'Marco Neri', 'marco', 10, '2025-11-25', s1, fine='2026-01-12',
                   fattura_numero=1, fatturato='si - #1', prezzo_seduta_cents=16000),
        _pacchetto('MAR-02', 'Marco Neri', 'marco', 10, '2026-11-20', [_s('2026-11-20')],
                   fattura_numero=2, fatturato='si - #2', prezzo_seduta_cents=16000),
        # ancora da fatturare: non si sa quanto rendera', resta fuori
        _pacchetto('MAR-03', 'Marco Neri', 'marco', 10, '2026-11-25', [_s('2026-11-25')],
                   prezzo_seduta_cents=16000),
    ])
    v = _senza_scoppiare(kpi.ricavo_seduta, con, reg, [], OGGI)
    _check(r, cat, 'pacchetto pagato prima dei 12 mesi: le sue sedute valgono 160.-, '
           'il coaching non conta', v and v['cents'], 16000)
    _check(r, cat, 'contano 8 + 1 sedute fatturate; quella da fatturare no',
           v and v['sedute'], 9)
    _check(r, cat, 'il listino sulle stesse sedute', v and v['listino_cents'], 16000)
    con.close()

    # Una riga di pacchetto che l'app non ha collegato a nessun servizio non
    # vale zero: la seduta resta fuori, come una da fatturare, invece di
    # tirare giu' la media. E le sedute in piu' dell'abbonamento valgono zero.
    con = _db()
    con.execute("INSERT INTO servizi(id, nome, prezzo_cents, sedute) VALUES(1, 'Pacchetto 10', 150000, 10)")
    con.execute("INSERT INTO servizi(id, nome, prezzo_cents, sedute, ogni_mese) "
                "VALUES(4, 'Abbonamento 4', 48000, 4, 1)")
    s = _cliente(con, 'Anna Rossi')
    _fattura(con, s, 'Anna Rossi', '2026-09-01', 150000, numero=21,
             righe=[('Allenamenti personali', 150000, None)])
    _fattura(con, s, 'Anna Rossi', '2026-10-01', 48000, numero=22,
             righe=[('Abbonamento 4', 48000, 4)])
    mese = {'id': 'SAR-M1', 'cliente': 'Anna Rossi', 'chiavi': ['sara'], 'servizio_id': 4,
            'fattura_numero': 22, 'dal': '2026-10-01', 'al': '2026-10-31', 'sedute': 4,
            'prezzo_seduta_cents': 12000,
            'sessioni': [_s('2026-10-%02d' % d) for d in (2, 9, 16, 23)]
            + [_s('2026-10-30', in_piu=True)]}
    reg = _reg([_pacchetto('SAR-01', 'Anna Rossi', 'sara', 10, '2026-09-02',
                           [_s('2026-09-%02d' % d) for d in range(2, 7)],
                           fattura_numero=21, fatturato='si - #21', prezzo_seduta_cents=15000)],
               [mese])
    v = _senza_scoppiare(kpi.ricavo_seduta, con, reg, [], OGGI)
    _check(r, cat, 'riga senza servizio: fuori; abbonamento 4 × 120.- + 1 in piu\' a 0 = 96.-',
           v and (v['cents'], v['sedute']), (9600, 5))
    con.close()


# ------------------------------------------------------------------ 5. incassi
def _incassi(r, _check, _senza_scoppiare):
    from . import kpi
    cat = 'Numeri chiave: incassi'
    con = _db()
    a = _cliente(con, 'Anna Verdi')
    _fattura(con, a, 'Anna Verdi', '2026-10-01', 10000, paid_at='2026-10-11', status='pagata')  # 10
    _fattura(con, a, 'Anna Verdi', '2026-09-01', 10000, paid_at='2026-10-01', status='pagata')  # 30
    _fattura(con, a, 'Anna Verdi', '2026-06-01', 10000, paid_at='2026-06-05', status='pagata')  # 4
    _fattura(con, a, 'Anna Verdi', '2025-04-01', 10000, paid_at='2025-05-01', status='pagata')  # vecchia
    _fattura(con, a, 'Anna Verdi', '2026-09-15', 100000)                        # 77 giorni: ritardo
    _fattura(con, a, 'Anna Verdi', '2026-11-20', 200000)                        # recente
    _fattura(con, a, 'Anna Verdi', '2026-08-01', 300000, status='pagata')       # pagata in contanti
    _fattura(con, a, 'Anna Verdi', '2026-08-01', 400000, cancellata=True)       # nel Cestino
    _fattura(con, a, 'Anna Verdi', '2024-05-01', 500000)                        # storico vecchio
    v = _senza_scoppiare(kpi.incassi, con, OGGI)
    _check(r, cat, 'giorni per incassare: a metà fra 4, 10 e 30 = 10',
           v and (v['giorni'], v['pagate']), (10, 3))
    _check(r, cat, 'in ritardo (oltre 45 giorni): una fattura da 1\'000.-',
           v and (v['in_ritardo'], v['in_ritardo_cents']), (1, 100000))
    con.close()


# ------------------------------------------------------------------ 6. sedute pagate da fare
def _da_fare(r, _check, _senza_scoppiare):
    from . import kpi
    cat = 'Numeri chiave: sedute pagate da fare'
    reg = _reg([
        # pagato, 5 crediti, 2 fatti (una non fatta non conta): ne restano 3 da 200.-
        _pacchetto('GIU-02', 'Giulia', 'giulia', 5, '2026-10-05',
                   [_s('2026-10-05'), _s('2026-11-20'), _s('2026-11-21', non_fatta=True)],
                   fattura_numero=10, fatturato='si - #10', prezzo_seduta_cents=20000),
        # aperto ma non ancora pagato: non sono soldi in mano
        _pacchetto('MAR-02', 'Marco', 'marco', 4, '2026-11-01', [], prezzo_seduta_cents=15000),
        # scaduto quest'anno: 3 sedute perse da 150.-
        _pacchetto('SAR-01', 'Sara', 'sara', 4, '2026-06-01', [_s('2026-06-03')],
                   fine='2026-10-31', scade='2026-10-31', scaduto=True,
                   fattura_numero=8, prezzo_seduta_cents=15000),
        # scaduto piu' di un anno fa: fuori
        _pacchetto('UGO-01', 'Ugo', 'ugo', 4, '2025-01-01', [], fine='2025-06-01',
                   scade='2025-06-01', scaduto=True, fattura_numero=2, prezzo_seduta_cents=15000),
    ], prepagate={'marco': [{'numero': 12, 'sedute': 10, 'prezzo_seduta_cents': 15000}]})
    v = _senza_scoppiare(kpi.da_fare, reg, [], OGGI)
    _check(r, cat, '3 sedute rimaste + 10 di una fattura in attesa = 13',
           v and v['sedute'], 13)
    _check(r, cat, '3 × 200.- + 10 × 150.- = 2\'100.-', v and v['cents'], 210000)
    _check(r, cat, 'scadute negli ultimi 12 mesi: 3 sedute, 450.-',
           v and (v['scadute'], v['scadute_cents']), (3, 45000))


# ------------------------------------------------------------------ 7. primi 3 clienti
def _concentrazione(r, _check, _senza_scoppiare):
    from . import kpi
    cat = 'Numeri chiave: primi 3 clienti'
    con = _db()
    for nome, cents in (('Anna', 500000), ('Bruno', 300000), ('Carla', 100000), ('Dario', 50000)):
        _fattura(con, _cliente(con, nome), nome, '2026-06-01', cents)
    e = _cliente(con, 'Elena')
    _fattura(con, e, 'Elena', '2025-11-30', 900000)                   # piu' di 12 mesi fa
    _fattura(con, e, 'Elena', '2026-06-01', 900000, cancellata=True)  # nel Cestino
    v = _senza_scoppiare(kpi.concentrazione, con, OGGI)
    _check(r, cat, '9\'000 su 9\'500 = 95%', v and v['pct'], 95)
    _check(r, cat, 'nell\'ordine: Anna, Bruno, Carla', v and v['nomi'], ['Anna', 'Bruno', 'Carla'])
    con.close()


# ------------------------------------------------------------------ app nuova
def _vuoti(r, _check, _senza_scoppiare):
    """Un'app appena installata non ha niente: nessun numero inventato, nessuno zero
    che sembri un dato, nessun errore."""
    from . import kpi
    cat = 'Numeri chiave: app vuota'
    con = _db()
    v = _senza_scoppiare(kpi.tutti, con, None, [], OGGI)
    _check(r, cat, 'senza registro e senza fatture la pagina non si rompe',
           isinstance(v, dict), True)
    if isinstance(v, dict):
        _check(r, cat, 'senza sedute: nessuna media a settimana', v['sedute'], None)
        _check(r, cat, 'senza fatture: nessun ricavo per seduta', v['ricavo'], None)
        _check(r, cat, 'senza fatture pagate: nessun «0 giorni»', v['incassi']['giorni'], None)
        _check(r, cat, 'senza pacchetti finiti: nessun «0%» di rinnovo', v['rinnovo']['pct'], None)
        _check(r, cat, 'senza fatture: nessuna quota dei primi 3', v['concentrazione'], None)
    con.close()
