# -*- coding: utf-8 -*-
"""
Confronta il registro delle sedute con quello che il calendario dice ADESSO.

Perche' esiste: la lettura del calendario e' sempre stata solo in aggiunta.
Se una seduta viene disdetta e l'evento sparisce da Google, il credito resta
consumato. Qui si guarda anche il verso opposto — cosa c'era e non c'e' piu' —
ma senza mai cancellare niente: si chiede.

Perche' solo 14 giorni: quando una serie ripetuta finisce, Google porta via
anche le sue occorrenze passate. Oltre la finestra il calendario non e' una
fonte attendibile sul passato, e credergli vorrebbe dire cancellare sedute
vere (vedi core/schedule.py).

Questo modulo non scrive: decide chi lo chiama.
"""
import datetime

from . import sessions as S

FINESTRA_GIORNI = 14
SOGLIA_GRUPPO = 3          # da qui in su le domande si fanno in blocco


def finestra(oggi, giorni=FINESTRA_GIORNI):
    """L'intervallo in cui il calendario si puo' credere anche sul passato."""
    return (oggi - datetime.timedelta(days=giorni), oggi)


def _uid(event_id):
    return (event_id or '').split('::')[0]


def aperto(gruppo, oggi):
    """Un gruppo ancora in ballo: un pacchetto senza data di fine, oppure un
    mese di abbonamento che comprende oggi.

    Il numero della fattura NON dice mai «conto chiuso»: pacchetti e mesi
    nascono tutti e due dalla fattura che li apre, quindi quel numero ce l'hanno
    dal primo giorno. Cio' che chiude un pacchetto e' `fine`, che
    `collega_fattura` mette solo quando i crediti sono finiti davvero.
    Al collaudo del 16.09.2026 la regola vecchia («senza fine E senza
    fattura_numero») rendeva la funzione inerte: sei pacchetti in corso sui dati
    veri, tutti e sei con la loro fattura, e nessuna domanda sarebbe mai nata.
    """
    if gruppo.get('dal'):
        return gruppo['dal'] <= oggi <= gruppo.get('al', gruppo['dal'])
    return not gruppo.get('fine')


_aperto = aperto          # il nome di prima, per chi lo usa ancora


def _gruppi(reg):
    return list(reg.get('pacchetti') or []) + list(reg.get('mensili') or [])


def candidate(reg, oggi, giorni=FINESTRA_GIORNI):
    """(gruppo, seduta) per le sedute che il confronto puo' guardare."""
    da, a = finestra(oggi, giorni)
    gia_in_lista = {v.get('event_id') for v in reg.get('da_confermare') or []}
    fuori = []
    for gruppo in _gruppi(reg):
        if not aperto(gruppo, oggi.isoformat()):
            continue
        for s in gruppo.get('sessioni') or []:
            if not s.get('event_id') or s.get('non_fatta') or s.get('confermata'):
                continue
            if s['event_id'] in gia_in_lista:
                continue
            if not (da.isoformat() <= (s.get('data') or '') <= a.isoformat()):
                continue
            fuori.append((gruppo, s))
    return fuori


def confronta(reg, voci, oggi, giorni=FINESTRA_GIORNI):
    """Chi e' stata spostata, chi e' sparita e chi ha cambiato titolo (ora
    porta a un altro cliente o a nessuno), senza toccare il registro."""
    # Un'occorrenza annullata resta nel file iCal con STATUS:CANCELLED: e' li'
    # ma non c'e' piu', come una seduta sparita. Se la si credesse presente, la
    # seduta gia' contata resterebbe contata senza che nessuno se ne accorga.
    voci = [v for v in voci or [] if v.get('stato_google') != 'cancelled']
    presenti = {v['id']: v for v in voci}
    per_uid = {}
    for v in voci:
        per_uid.setdefault(_uid(v['id']), []).append(v)
    registrate = {s.get('event_id') for gruppo in _gruppi(reg)
                  for s in gruppo.get('sessioni') or []}

    spostate, sparite, cambiate = [], [], []
    for gruppo, s in candidate(reg, oggi, giorni):
        if s['event_id'] in presenti:
            # c'e' ancora, ma il titolo puo' essere stato corretto dopo la
            # lettura: «Dario» diventato «no Dario», o il nome di un altro.
            # Conta il cliente riconosciuto, non il testo: «Dario» → «Dario pt»
            # non chiede niente.
            titolo = presenti[s['event_id']].get('titolo', '')
            if (titolo != s.get('titolo', '')
                    and S.classifica(titolo)[0] != S.classifica(s.get('titolo', ''))[0]):
                cambiate.append({'gruppo': gruppo, 'seduta': s, 'event_id': s['event_id'],
                                 'titolo_nuovo': titolo})
            continue
        uid = _uid(s['event_id'])
        altrove = [v for v in per_uid.get(uid, []) if v['id'] not in registrate]
        if altrove:
            # la piu' vicina al giorno di prima: se ne ha spostate due, la sua
            # e' quella che si e' mossa di meno
            vicina = min(altrove, key=lambda v: abs(
                (datetime.date.fromisoformat(v['data'])
                 - datetime.date.fromisoformat(s['data'])).days))
            spostate.append({'gruppo': gruppo, 'seduta': s, 'event_id': s['event_id'],
                             'data_nuova': vicina['data'], 'id_nuovo': vicina['id']})
            registrate.add(vicina['id'])
            continue
        sparite.append({'gruppo': gruppo, 'seduta': s, 'event_id': s['event_id']})
    return {'spostate': spostate, 'sparite': sparite, 'cambiate': cambiate}


def _ricalcola(reg, gruppo):
    if gruppo.get('dal'):
        # i mesi si riportano le sedute l'uno all'altro: restituirne una a
        # settembre cambia anche quante ne ha ottobre
        from . import mensili
        mensili.ricalcola_tutti(reg)
    else:
        S.ricalcola(gruppo)


def applica(reg, esiti, oggi):
    """Sposta le spostate, mette le sparite e quelle col titolo cambiato fra le
    domande. Ritorna i conteggi."""
    for x in esiti.get('spostate') or []:
        x['seduta']['data'] = x['data_nuova']
        x['seduta']['event_id'] = x['id_nuovo']
        _ricalcola(reg, x['gruppo'])
    in_lista = {v.get('event_id') for v in reg.get('da_confermare') or []}
    nuove = 0
    for x in list(esiti.get('sparite') or []) + list(esiti.get('cambiate') or []):
        if x['event_id'] in in_lista:
            continue
        domanda = {
            'event_id': x['event_id'],
            'data': x['seduta'].get('data'),
            'titolo': x['seduta'].get('titolo', ''),
            'cliente': x['gruppo'].get('cliente', ''),
            'gruppo': x['gruppo'].get('id'),
            'vista': oggi.isoformat(),
        }
        if 'titolo_nuovo' in x:
            domanda['titolo_nuovo'] = x['titolo_nuovo']
        reg.setdefault('da_confermare', []).append(domanda)
        in_lista.add(x['event_id'])
        nuove += 1
    return len(esiti.get('spostate') or []), nuove


def segna(reg, event_ids, come, oggi):
    """Scrive la risposta sulle sedute e toglie le domande. Ritorna quante segnate.

    Una domanda il cui gruppo nel frattempo non e' piu' aperto si toglie senza
    toccare niente: quel conto e' chiuso.
    """
    voluti = set(event_ids or ())
    titoli_nuovi = {v.get('event_id'): v['titolo_nuovo']
                    for v in reg.get('da_confermare') or [] if 'titolo_nuovo' in v}
    segnate = 0
    for gruppo in _gruppi(reg):
        if not aperto(gruppo, oggi.isoformat()):
            continue
        for s in gruppo.get('sessioni') or []:
            if s.get('event_id') in voluti and not s.get('non_fatta') and not s.get('confermata'):
                s[come] = oggi.isoformat()
                if come == 'non_fatta' and s['event_id'] in titoli_nuovi:
                    # non era di questo cliente: la lettura dopo rilegge
                    # l'evento col titolo di adesso (vedi sync_sessions)
                    s['titolo_cambiato'] = titoli_nuovi[s['event_id']]
                segnate += 1
                _ricalcola(reg, gruppo)
    reg['da_confermare'] = [v for v in reg.get('da_confermare') or []
                            if v.get('event_id') not in voluti]
    return segnate


def in_attesa(reg):
    """Le domande da mostrare. Piu' sedute dello stesso cliente fanno una
    domanda sola: quando si chiude una serie ripetuta ne spariscono tante
    insieme, e cinque domande uguali sono cinque volte la stessa domanda."""
    per_cliente = {}
    for v in reg.get('da_confermare') or []:
        # una seduta col titolo cambiato e' una domanda a se': dice il titolo
        # di adesso, e non si mescola con quelle sparite
        chiave = (v.get('cliente', ''), v.get('event_id') if 'titolo_nuovo' in v else None)
        per_cliente.setdefault(chiave, []).append(v)
    fuori = []
    for (cliente, cambiata), voci in per_cliente.items():
        voci = sorted(voci, key=lambda v: v.get('data') or '')
        fuori.append({
            'cliente': cliente,
            'event_ids': [v['event_id'] for v in voci],
            'date': [v.get('data') for v in voci],
            'quante': len(voci),
            'insieme': len(voci) >= SOGLIA_GRUPPO,
            'titolo': voci[0].get('titolo_nuovo') if cambiata else None,
        })
    return sorted(fuori, key=lambda g: (g['date'][0] or '', g['cliente']))
