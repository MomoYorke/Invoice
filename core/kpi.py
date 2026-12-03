# -*- coding: utf-8 -*-
"""I numeri chiave: pochi, e ognuno risponde a una domanda.

La pagina Performance sapeva gia' dire quanto si e' fatturato e quanto si e'
lavorato. Non sapeva dire se l'attivita' sta bene: se i clienti restano, se
rinnovano, se i soldi arrivano, quanto vale davvero un'ora. Sono le domande
della ricerca del 1 dicembre 2026 (notes/ricerca-metriche-personal-trainer).

Tutti i numeri guardano gli ultimi dodici mesi (o le ultime otto settimane) a
partire da oggi, non l'anno del calendario: a gennaio un anno nuovo vuoto
farebbe sembrare tutto crollato.

Dove non c'e' niente da dire si dice None, mai zero: «0 giorni per incassare»
o «0% di rinnovo» su un'app appena installata sarebbero bugie con l'aria di
dati veri.

Non scrive niente: ne' nel registro, ne' nel database.
"""
import datetime
import re
from decimal import Decimal, ROUND_HALF_UP
from statistics import median_low

from . import lavoro
from .overview import GIORNI_PAZIENZA

# Dopo quanti giorni senza sedute e senza fatture un cliente conta come perso.
GIORNI_PERSO = 60
# Entro quanti giorni dalla fine di un pacchetto deve cominciare il prossimo
# perche' conti come rinnovo. Chi torna dopo due mesi e' tornato, non ha rinnovato.
GIORNI_RINNOVO = 30
# Le finestre di tempo: nuovi e persi negli ultimi 90 giorni, il resto su 12 mesi.
GIORNI_RECENTI = 90
SETTIMANE = 8
# Le fatture senza incasso piu' vecchie di cosi' sono storico, non ritardi:
# la stessa data da cui parte la Panoramica.
RITARDI_DAL = '2025-01-01'


def _iso(d):
    return d.isoformat()


def _un_anno_prima(oggi):
    return oggi - datetime.timedelta(days=365)


def _pct(parte, tutto):
    """Percentuale intera arrotondata a meta' in su; None se non c'e' un tutto."""
    if not tutto:
        return None
    return int((Decimal(parte) * 100 / Decimal(tutto)).quantize(Decimal('1'), ROUND_HALF_UP))


def _gruppi(reg):
    """Pacchetti e abbonamenti con le sedute, con il valore di una seduta."""
    reg = reg or {}
    return list(reg.get('pacchetti') or []) + list(reg.get('mensili') or [])


def _fatte(gruppo):
    """Le sedute che hanno consumato un credito: le non fatte no, le cancellate si'."""
    return [s for s in gruppo.get('sessioni') or [] if not s.get('non_fatta') and s.get('data')]


def _prima_seduta(reg):
    date = [s['data'] for g in _gruppi(reg) for s in _fatte(g)]
    return min(date) if date else None


# ------------------------------------------------------------------ 1. sedute a settimana
def sedute_settimana(reg, oggi=None):
    """Media delle sedute fatte a settimana nelle ultime 8 settimane complete,
    e nelle stesse settimane dell'anno prima.

    Le cancellate all'ultimo non sono lavoro fatto (si contano nel credito, non
    qui). Se il registro e' piu' giovane di 8 settimane si divide per le
    settimane che ci sono; l'anno prima c'e' solo se il registro lo copre tutto.
    """
    oggi = oggi or datetime.date.today()
    inizio_reg = _prima_seduta(reg)
    if not inizio_reg:
        return None
    date = [s['data'] for g in _gruppi(reg) for s in _fatte(g) if not s.get('cancellata')]

    def media(dal, al, settimane):
        n = sum(1 for d in date if _iso(dal) <= d < _iso(al))
        return (Decimal(n) / settimane).quantize(Decimal('0.1'), ROUND_HALF_UP), n

    dal = oggi - datetime.timedelta(weeks=SETTIMANE)
    settimane = SETTIMANE
    nato = datetime.date.fromisoformat(inizio_reg[:10])
    if nato > dal:
        settimane = (oggi - nato).days // 7
        if settimane < 1:
            return None
        dal = oggi - datetime.timedelta(weeks=settimane)
    m, n = media(dal, oggi, settimane)

    prima = None
    dal_p = dal - datetime.timedelta(weeks=52)
    if nato <= dal_p:
        prima = media(dal_p, oggi - datetime.timedelta(weeks=52), settimane)[0]
    return {'media': m, 'sedute': n, 'settimane': settimane, 'prima': prima}


# ------------------------------------------------------------------ 2. clienti
def _nomi_del_pacchetto(nome):
    """«Nina Blu + Pierre Blu» sono due persone che si allenano insieme."""
    return [x.strip().lower() for x in re.split(r'\s[+&]\s', nome or '') if x.strip()]


def clienti(con, reg, oggi=None):
    """Attivi, nuovi e persi.

    Un cliente e' quello della scheda (non il nome sulla fattura, che puo'
    essere di un'altra persona). L'ultima volta che si e' visto e' la fattura
    piu' recente o la seduta piu' recente, quale venga dopo.
      attivi — visti negli ultimi 60 giorni
      nuovi  — prima fattura in assoluto negli ultimi 90 giorni
      persi  — non si vedono da 60 giorni, e sono diventati persi negli ultimi 90
    """
    oggi = oggi or datetime.date.today()
    prima, ultima, nome_di = {}, {}, {}
    for r in con.execute(
            'SELECT COALESCE(c.name, i.client_name) nome, i.date, i.year FROM invoices i '
            'LEFT JOIN clients c ON c.id = i.client_id WHERE i.deleted_at IS NULL'):
        data = r['date'] or (f"{r['year']}-01-01" if r['year'] else None)
        if not data or not r['nome']:
            continue
        k = r['nome'].strip().lower()
        nome_di[k] = r['nome'].strip()
        prima[k] = min(prima.get(k, data), data)
        ultima[k] = max(ultima.get(k, data), data)
    # le sedute tengono attivo chi ha gia' una fattura: chi paga a pacchetti
    # riceve una fattura ogni tre mesi, ma si allena ogni settimana
    for g in _gruppi(reg):
        date = [s['data'] for s in _fatte(g)]
        if not date:
            continue
        for k in _nomi_del_pacchetto(g.get('cliente')):
            if k in ultima:
                ultima[k] = max(ultima[k], max(date))
    soglia_attivo = _iso(oggi - datetime.timedelta(days=GIORNI_PERSO))
    soglia_recenti = _iso(oggi - datetime.timedelta(days=GIORNI_RECENTI))
    soglia_persi = _iso(oggi - datetime.timedelta(days=GIORNI_PERSO + GIORNI_RECENTI))
    attivi = [k for k, d in ultima.items() if d >= soglia_attivo]
    nuovi = [k for k, d in prima.items() if d >= soglia_recenti]
    persi = sorted(nome_di[k] for k, d in ultima.items() if soglia_persi <= d < soglia_attivo)
    return {'attivi': len(attivi), 'nuovi': len(nuovi), 'persi': len(persi), 'persi_nomi': persi}


# ------------------------------------------------------------------ 3. rinnovo
def _chi(p):
    return tuple(sorted(p.get('chiavi') or [])) or (p.get('cliente') or '',)


def rinnovo(reg, oggi=None):
    """Quanti pacchetti finiti negli ultimi 12 mesi sono stati seguiti da un altro
    dello stesso cliente entro 30 giorni.

    Si guarda il registro, non le fatture: il pacchetto dopo si apre da solo
    alla prima seduta, anche prima che arrivi la fattura. Quindi «rinnovato»
    vuol dire «ha continuato ad allenarsi», che e' la cosa che conta. Un
    pacchetto scaduto conta come finito. Quelli finiti da meno di 30 giorni
    non si giudicano ancora: si dicono a parte.
    """
    oggi = oggi or datetime.date.today()
    pacchetti = list((reg or {}).get('pacchetti') or [])
    da = _iso(_un_anno_prima(oggi))
    giudicabili_fino = _iso(oggi - datetime.timedelta(days=GIORNI_RINNOVO))
    finiti = rinnovati = in_attesa = 0
    for p in pacchetti:
        fine = p.get('fine')
        if not fine or fine < da:
            continue
        if fine > giudicabili_fino:
            in_attesa += 1
            continue
        limite = _iso(datetime.date.fromisoformat(fine[:10])
                      + datetime.timedelta(days=GIORNI_RINNOVO))
        dopo = any(q is not p and _chi(q) == _chi(p) and q.get('inizio')
                   and (p.get('inizio') or '') < q['inizio'] <= limite
                   for q in pacchetti)
        finiti += 1
        rinnovati += 1 if dopo else 0
    return {'finiti': finiti, 'rinnovati': rinnovati, 'in_attesa': in_attesa,
            'pct': _pct(rinnovati, finiti)}


# ------------------------------------------------------------------ 4. ricavo per seduta
SCONTI = re.compile(r'discount|sconto|riduzione|rabatt', re.I)


def _numero_fattura(gruppo):
    """Il numero della fattura che ha pagato un pacchetto o un mese, o None.

    I pacchetti vecchi hanno solo il testo «si - #12»."""
    n = gruppo.get('fattura_numero')
    if n in (None, ''):
        trovato = re.match(r'\s*si\s*-\s*#\s*(\d+)', str(gruppo.get('fatturato') or ''), re.I)
        n = trovato.group(1) if trovato else None
    try:
        return int(n) if n not in (None, '') else None
    except (TypeError, ValueError):
        return None


def _ricavo_sedute_per_fattura(con, numeri):
    """Per ogni numero di fattura (fuori dal Cestino), i soldi delle righe dei
    servizi con sedute, meno lo sconto della stessa fattura (che si scala dal
    servizio piu' grosso, come nel fatturato per servizio).

    Le righe dei servizi senza sedute (un abbonamento coaching, un programma)
    non c'entrano mai; nemmeno quelle che l'app non ha collegato a un servizio:
    non si sa cosa siano, e indovinare qui vorrebbe dire inventare un prezzo."""
    if not numeri:
        return {}
    righe_per_fattura = {}
    segnaposti = ','.join('?' * len(numeri))
    for r in con.execute(
            'SELECT f.number n, i.description d, COALESCE(i.total_cents, 0) t, '
            '       COALESCE(s.sedute, 0) sedute, i.servizio_id FROM items i '
            'JOIN invoices f ON f.id = i.invoice_id '
            'LEFT JOIN servizi s ON s.id = i.servizio_id '
            'WHERE f.deleted_at IS NULL AND f.number IN (%s)' % segnaposti, sorted(numeri)):
        righe_per_fattura.setdefault(r['n'], []).append(r)
    ricavi = {}
    for numero, righe in righe_per_fattura.items():
        voci, sconto = {}, 0
        for r in righe:
            if SCONTI.search(r['d'] or ''):
                sconto += abs(r['t'])
                continue
            k = (r['servizio_id'], r['sedute'] > 0)
            voci[k] = voci.get(k, 0) + r['t']
        if sconto and voci:
            principale = max(voci.items(), key=lambda kv: kv[1])[0]
            voci[principale] -= sconto
        ricavo = sum(v for (sid, con_sedute), v in voci.items() if con_sedute)
        if ricavo > 0:
            ricavi[numero] = ricavo
    return ricavi


def ricavo_seduta(con, reg, listino, oggi=None):
    """Quanto si incassa davvero per una seduta, accanto al prezzo di listino.

    Le sedute sono quelle che hanno consumato un credito negli ultimi 12 mesi,
    cancellate comprese. Ognuna vale quanto e' stata pagata nella SUA fattura:
    i soldi dei servizi con sedute di quella fattura (sconto tolto) diviso le
    sedute che quella fattura ha comprato. Le sedute in piu' di un abbonamento
    valgono zero. Per questo il numero puo' stare sotto il listino: le sedute
    regalate e gli sconti si vedono qui, ed e' quello che deve far vedere.

    Non si sommano piu' le fatture di un periodo per dividerle per le sedute
    dello stesso periodo: un pacchetto pagato tredici mesi fa e fatto adesso
    portava sedute senza soldi, uno pagato ieri e ancora da fare soldi senza
    sedute, e il numero andava su e giu' senza nessuno sconto.

    Restano fuori, da tutte e due le parti, le sedute di pacchetti non ancora
    fatturati, pagati senza fattura, con la fattura nel Cestino, o con una
    fattura in cui nessuna riga e' collegata a un servizio con sedute.

    Il periodo parte dal registro, se e' piu' giovane di un anno.
    """
    oggi = oggi or datetime.date.today()
    inizio_reg = _prima_seduta(reg)
    if not inizio_reg:
        return None
    dal = max(_iso(_un_anno_prima(oggi)), inizio_reg[:10])
    al = _iso(oggi)

    gruppi = [(p, lavoro.valore_del_pacchetto(p, listino), p.get('crediti'))
              for p in (reg or {}).get('pacchetti') or []]
    gruppi += [(m, m.get('prezzo_seduta_cents'), m.get('sedute'))
               for m in (reg or {}).get('mensili') or []]
    nel_periodo = []
    for g, unitario, comprate in gruppi:
        fatte = [s for s in _fatte(g) if dal <= s['data'][:10] <= al]
        if fatte:
            nel_periodo.append((g, unitario, comprate, fatte))

    # quante sedute ha comprato ogni fattura: una fattura puo' pagarne piu' d'uno
    comprate_per_fattura = {}
    for g, unitario, comprate, fatte in nel_periodo:
        numero = _numero_fattura(g)
        if numero is not None:
            comprate_per_fattura[numero] = 0
    for g, unitario, comprate in gruppi:
        numero = _numero_fattura(g)
        if numero in comprate_per_fattura:
            try:
                comprate_per_fattura[numero] += max(0, int(comprate or 0))
            except (TypeError, ValueError):
                pass
    ricavi = _ricavo_sedute_per_fattura(con, set(comprate_per_fattura))

    sedute = ricavo = 0
    listino_tot = listino_n = 0
    for g, unitario, comprate, fatte in nel_periodo:
        numero = _numero_fattura(g)
        if numero not in ricavi or not comprate_per_fattura.get(numero):
            continue
        a_seduta = Decimal(ricavi[numero]) / comprate_per_fattura[numero]
        for s in fatte:
            sedute += 1
            if s.get('in_piu'):
                continue              # lavorata e non pagata: conta, e abbassa
            ricavo += a_seduta
            if unitario:
                listino_tot += unitario
                listino_n += 1
    if not sedute or not ricavo:
        return None
    return {'cents': int((ricavo / sedute).quantize(Decimal('1'), ROUND_HALF_UP)),
            'sedute': sedute, 'dal': dal,
            'listino_cents': listino_tot // listino_n if listino_n else None}


# ------------------------------------------------------------------ 5. incassi
def incassi(con, oggi=None):
    """Quanti giorni passano dalla fattura al pagamento, e quanto e' fermo.

    I giorni si contano solo sulle fatture con la data del pagamento (quelle
    collegate a un versamento della banca), pagate negli ultimi 12 mesi. Si
    prende la fattura a meta' (mediana), non la media: un cliente che paga
    dopo tre mesi non deve far sembrare lenti tutti gli altri.
    In ritardo: senza incasso da oltre 45 giorni, come nella Panoramica.
    """
    oggi = oggi or datetime.date.today()
    giorni = []
    for r in con.execute(
            'SELECT date, paid_at FROM invoices WHERE deleted_at IS NULL '
            'AND date IS NOT NULL AND paid_at IS NOT NULL AND paid_at != "" '
            'AND paid_at >= ? AND paid_at <= ?', (_iso(_un_anno_prima(oggi)), _iso(oggi))):
        try:
            g = (datetime.date.fromisoformat(r['paid_at'][:10])
                 - datetime.date.fromisoformat(r['date'][:10])).days
        except ValueError:
            continue
        if g >= 0:
            giorni.append(g)
    limite = _iso(oggi - datetime.timedelta(days=GIORNI_PAZIENZA))
    r = con.execute(
        "SELECT COUNT(*) n, SUM(COALESCE(total_cents, 0)) t FROM invoices "
        "WHERE deleted_at IS NULL AND (paid_at IS NULL OR paid_at = '') "
        "AND status != 'pagata' AND date >= ? AND date <= ?", (RITARDI_DAL, limite)).fetchone()
    return {'giorni': median_low(giorni) if giorni else None, 'pagate': len(giorni),
            'in_ritardo': r['n'] or 0, 'in_ritardo_cents': r['t'] or 0}


# ------------------------------------------------------------------ 6. sedute pagate da fare
def _e_pagato(p):
    from .sessions import e_saldato
    return e_saldato(p)


def da_fare(reg, listino, oggi=None):
    """Sedute gia' pagate e non ancora fatte, in numero e in franchi; a parte,
    le sedute perse perche' il pacchetto e' scaduto negli ultimi 12 mesi.

    Sono soldi incassati per lavoro ancora da fare: non sono guadagno libero.
    Contano i pacchetti aperti e pagati, e le fatture gia' emesse che aspettano
    di aprire il pacchetto dopo. Un pacchetto aperto ma non ancora pagato no.
    """
    oggi = oggi or datetime.date.today()
    reg = reg or {}
    sedute = cents = senza_prezzo = 0
    scadute = scadute_cents = 0
    da = _iso(_un_anno_prima(oggi))
    for p in reg.get('pacchetti') or []:
        rimasti = max(0, int(p.get('crediti') or 0) - len(_fatte(p)))
        unitario = lavoro.valore_del_pacchetto(p, listino)
        if p.get('scaduto'):
            if (p.get('fine') or '') >= da and rimasti:
                scadute += rimasti
                scadute_cents += rimasti * (unitario or 0)
            continue
        if p.get('fine') or not rimasti or not _e_pagato(p):
            continue
        sedute += rimasti
        if unitario:
            cents += rimasti * unitario
        else:
            senza_prezzo += rimasti
    for attese in (reg.get('prepagate') or {}).values():
        for a in attese if isinstance(attese, list) else [attese]:
            if not isinstance(a, dict) or not a.get('sedute'):
                continue
            n = int(a['sedute'])
            sedute += n
            if a.get('prezzo_seduta_cents'):
                cents += n * int(a['prezzo_seduta_cents'])
            else:
                senza_prezzo += n
    return {'sedute': sedute, 'cents': cents, 'senza_prezzo': senza_prezzo,
            'scadute': scadute, 'scadute_cents': scadute_cents}


# ------------------------------------------------------------------ 7. primi 3 clienti
def concentrazione(con, oggi=None):
    """Quanta parte del fatturato degli ultimi 12 mesi viene dai 3 clienti piu' grandi."""
    oggi = oggi or datetime.date.today()
    righe = con.execute(
        'SELECT COALESCE(c.name, i.client_name) nome, SUM(COALESCE(i.total_cents, 0)) t '
        'FROM invoices i LEFT JOIN clients c ON c.id = i.client_id '
        'WHERE i.deleted_at IS NULL AND i.date > ? AND i.date <= ? '
        'GROUP BY COALESCE(c.id, i.client_name) ORDER BY t DESC',
        (_iso(_un_anno_prima(oggi)), _iso(oggi))).fetchall()
    totale = sum(r['t'] for r in righe if r['t'] > 0)
    if totale <= 0:
        return None
    primi = [r for r in righe if r['t'] > 0][:3]
    return {'pct': _pct(sum(r['t'] for r in primi), totale), 'nomi': [r['nome'] for r in primi]}


# ------------------------------------------------------------------ tutti insieme
def tutti(con, reg, listino, oggi=None):
    oggi = oggi or datetime.date.today()
    return {
        'sedute': sedute_settimana(reg, oggi),
        'clienti': clienti(con, reg, oggi),
        'rinnovo': rinnovo(reg, oggi),
        'ricavo': ricavo_seduta(con, reg, listino, oggi),
        'incassi': incassi(con, oggi),
        'da_fare': da_fare(reg, listino, oggi),
        'concentrazione': concentrazione(con, oggi),
    }
