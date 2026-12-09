# -*- coding: utf-8 -*-
"""
I tre riquadri della Dashboard che raccontano lo stato delle cose.

- stato_fatture(): quante sono, e soprattutto quante NON sono ancora partite.
- salute():        le reti di sicurezza che lavorano in silenzio. Vanno mostrate
                   proprio perche' funzionano da sole: il giorno che smettono,
                   senza un posto dove guardare non se ne accorge nessuno.
- attivita():      cos'e' successo da quando non guardavi, in un'unica colonna.
"""
import os
import logging
import datetime

from . import backup
from . import schedule
from . import language as L

def _cartella_estratti():
    """Il nome vero della cartella degli estratti, non la sua traduzione.

    E' un nome sul disco: si chiama cosi' anche quando l'app parla italiano.
    Tradurlo manderebbe a cercare una cartella che non esiste.
    """
    from . import db as _db
    return _db.DIR_ESTRATTI


VERDE, GIALLO, ROSSO = 'ok', 'attenzione', 'guai'
GIORNI_BACKUP_VECCHIO = 3        # oltre, il riquadro diventa giallo
ORE_CALENDARIO_VECCHIO = 48


def _quando(iso):
    try:
        return datetime.datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return None


def _eta(iso_o_data, lingua=None):
    """Da quanto tempo, in parole."""
    q = _quando(iso_o_data) if isinstance(iso_o_data, str) else iso_o_data
    if q is None:
        return None, None
    delta = datetime.datetime.now() - q
    ore = delta.total_seconds() / 3600
    if ore < 1:
        return q, L.t('pochi minuti fa', lingua)
    if ore < 24:
        n = int(ore)
        return q, (L.t('un’ora fa', lingua) if n == 1
                   else L.t('{n} ore fa', lingua).format(n=n))
    giorni = int(ore // 24)
    return q, (L.t('ieri', lingua) if giorni == 1
               else L.t('{n} giorni fa', lingua).format(n=giorni))


# ------------------------------------------------------------- stato fatture
def stato_fatture(con, anno):
    """Quattro numeri, ognuno con il filtro che porta all'elenco giusto."""
    def conta(dove, args=()):
        sql = 'SELECT COUNT(*) c FROM invoices WHERE deleted_at IS NULL AND year=?'
        return con.execute(sql + dove, (anno,) + tuple(args)).fetchone()['c']

    return {
        'totali': conta(''),
        'pagate': conta(" AND status='pagata'"),
        'da_incassare': conta(" AND status<>'pagata'"),
        'inviate': conta(' AND sent_at IS NOT NULL'),
        # solo quelle fatte con l'app: le storiche sono documenti Word vecchi,
        # non si spediscono da qui e contarle come "da mandare" sarebbe falso
        # ...e nemmeno quelle che hai deciso di non spedire: il conto delle
        # cose da fare deve poter arrivare a zero, se no smetti di leggerlo
        'da_mandare': conta(" AND sent_at IS NULL AND source='app'"
                            ' AND (invio_saltato IS NULL OR invio_saltato = "")'),
    }


# Quanto tempo si concede a un cliente prima di considerare un incasso «in
# ritardo». I suoi pagano fra i 4 e i 47 giorni dalla fattura, quindi sotto i
# 45 giorni gridare al ritardo sarebbe solo rumore.
GIORNI_PAZIENZA = 45
GIORNI_ESTRATTO_VECCHIO = 40


def incassi_mancanti(con, ultimo_estratto):
    """Le fatture senza incasso, divise fra «non si può ancora sapere» e «manca».

    La distinzione e' tutto: una fattura di ieri non e' in ritardo, e' solo piu'
    recente dell'ultimo estratto scaricato. Senza questa separazione l'elenco
    dei ritardi sarebbe pieno di falsi allarmi e smetteresti di guardarlo.
    """
    righe = con.execute(
        'SELECT id, number, client_name, date, total_cents FROM invoices '
        'WHERE deleted_at IS NULL AND (paid_at IS NULL OR paid_at = "") '
        'AND date >= ? ORDER BY date', ('2025-01-01',)).fetchall()
    if not ultimo_estratto:
        return {'in_ritardo': [], 'da_verificare': [r for r in righe], 'limite': None}
    try:
        limite = (datetime.date.fromisoformat(ultimo_estratto)
                  - datetime.timedelta(days=GIORNI_PAZIENZA)).isoformat()
    except ValueError:
        return {'in_ritardo': [], 'da_verificare': list(righe), 'limite': None}
    ritardo = [r for r in righe if r['date'] <= limite]
    attesa = [r for r in righe if r['date'] > limite]
    return {'in_ritardo': ritardo, 'da_verificare': attesa, 'limite': limite}


def ferme_da(righe, in_ritardo, oggi=None):
    """Da quanti giorni aspetta ognuna delle fatture in ritardo. {id: giorni}.

    Solo quelle in ritardo, e il ritardo lo decide «incassi_mancanti»: qui non
    si aggiunge nessuna regola nuova, si conta e basta. Una data illeggibile
    non entra nel conto invece di far saltare l'elenco — la pagina delle
    fatture deve aprirsi anche il giorno che un dato e' storto.
    """
    oggi = oggi or datetime.date.today()
    fuori = {}
    for r in righe or ():
        rid = r['id'] if 'id' in r.keys() else r.get('id') if hasattr(r, 'get') else None
        if rid is None or rid not in in_ritardo:
            continue
        try:
            fuori[rid] = (oggi - datetime.date.fromisoformat(r['date'])).days
        except (TypeError, ValueError):
            continue
    return fuori


# ------------------------------------------------------------------- salute
def salute(con, settings, cartella_backup=None, lingua=None):
    """Lo stato delle reti di sicurezza. Ogni voce dice anche se e' tranquilla."""
    voci = []
    peggio = VERDE

    def t(frase, **valori):
        """La frase nella lingua dell'app, coi buchi gia' riempiti."""
        testo = L.t(frase, lingua)
        return testo.format(**valori) if valori else testo

    def aggiungi(nome, valore, dettaglio, stato, azione=None):
        """Una riga. «azione» e' il bottone che la sistema, quando esiste.

        Una riga rossa che dice cosa non va e non dice come si rimedia e' un
        vicolo cieco: chi la legge deve indovinare che il rimedio sta in
        Impostazioni, quattro schermate piu' giu'. Chi ha scritto l'app lo sa
        e non se ne accorge mai; chi la apre il primo giorno si blocca li'.
        """
        nonlocal peggio
        voci.append({'nome': nome, 'valore': valore, 'dettaglio': dettaglio,
                     'stato': stato, 'azione': azione})
        if (stato == ROSSO) or (stato == GIALLO and peggio == VERDE):
            peggio = stato

    # su un'app appena installata non c'e' ancora niente da salvare: dire
    # «mai fatta» in rosso spaventa e non serve a niente
    vuota = not con.execute(
        'SELECT COUNT(*) FROM invoices WHERE deleted_at IS NULL').fetchone()[0]
    # il bottone e' lo stesso di Impostazioni: fa la copia e torna qui
    copia_ora = {'endpoint': 'backup_ora', 'etichetta': t('Fai una copia adesso')}
    ultimo = backup.ultimo_esterno(cartella_backup)
    if ultimo is None and vuota:
        aggiungi(t('Copia fuori dal Mac'), t('non ancora'),
                 t('Se ne fa una da sola appena emetti la prima fattura.'), GIALLO)
    elif ultimo is None:
        aggiungi(t('Copia fuori dal Mac'), t('mai fatta'),
                 t('Nessuno zip nella cartella di destinazione.'), ROSSO,
                 copia_ora)
    else:
        _, eta = _eta(ultimo['when'], lingua)
        giorni = (datetime.datetime.now() - ultimo['when']).days
        vecchia = giorni >= GIORNI_BACKUP_VECCHIO
        aggiungi(t('Copia fuori dal Mac'), eta,
                 t('{nome} · {kb} KB · verificata alla creazione',
                   nome=ultimo['name'], kb=ultimo['size'] // 1024),
                 GIALLO if vecchia else VERDE,
                 copia_ora if vecchia else None)

    quante = len(backup.elenco_esterni(cartella_backup))
    aggiungi(t('Copie conservate'), f'{quante}',
             t('Le ultime 30, più la prima di ogni mese che non si cancella mai.'),
             VERDE if quante else (GIALLO if vuota else ROSSO))

    if not (settings.get('calendario_ics') or '').strip():
        aggiungi(t('Calendario'), t('non collegato'),
                 t('Le sessioni vanno registrate a mano finché manca l’indirizzo iCal.'),
                 GIALLO)
    else:
        q, eta = _eta(settings.get('calendario_ultimo'), lingua)
        if q is None:
            aggiungi(t('Calendario'), t('mai letto'),
                     t('Collegato, ma non ancora interrogato.'), GIALLO)
        else:
            ore = (datetime.datetime.now() - q).total_seconds() / 3600
            aggiungi(t('Calendario'), eta,
                     t('Si rilegge da solo aprendo la pagina Crediti.'),
                     VERDE if ore < ORE_CALENDARIO_VECCHIO else GIALLO)

    esito = settings.get('autotest_esito', '')
    q, eta = _eta(settings.get('autotest_quando'), lingua)
    if not esito:
        aggiungi(t('Verifica dei calcoli'), t('mai eseguita'),
                 t('Si lancia dalla pagina Verifica calcoli.'), GIALLO)
    else:
        passati, totali = (esito.split('/') + ['?'])[:2]
        ok = passati == totali
        aggiungi(t('Verifica dei calcoli'), t('{esito} controlli', esito=esito),
                 t('Ultima {eta}.', eta=eta) if eta else '', VERDE if ok else ROSSO)

    ultimo_estratto = settings.get('banca_ultimo_estratto') or ''
    if not ultimo_estratto:
        aggiungi(t('Estratto conto'), t('mai letto'),
                 t('Scarica i movimenti dall’e-banking e mettili in «{cartella}».',
                   cartella=os.path.basename(_cartella_estratti())),
                 VERDE)               # e' un'offerta, non un guaio: la Banca e' facoltativa
    else:
        try:
            giorni = (datetime.date.today()
                      - datetime.date.fromisoformat(ultimo_estratto)).days
        except ValueError:
            giorni = 999
        aggiungi(t('Estratto conto'),
                 t('fino al {data}',
                   data='%s.%s.%s' % (ultimo_estratto[8:10], ultimo_estratto[5:7],
                                      ultimo_estratto[:4])),
                 (t('Da lì in poi l’app non sa chi ti ha pagato: scaricane uno nuovo.')
                  if giorni > GIORNI_ESTRATTO_VECCHIO
                  else t('I versamenti fino a quella data sono stati esaminati.')),
                 VERDE if giorni <= GIORNI_ESTRATTO_VECCHIO else GIALLO)

    if not (settings.get('smtp_pass') or ''):
        aggiungi(t('Posta'), t('senza password'),
                 t('Le fatture non possono partire finché manca in Impostazioni.'),
                 GIALLO)
    else:
        r = con.execute('SELECT COUNT(*) c FROM email_log '
                        "WHERE esito='errore'").fetchone()['c']
        ultima = con.execute("SELECT sent_at FROM email_log WHERE esito='ok' "
                             'ORDER BY sent_at DESC LIMIT 1').fetchone()
        _, eta = _eta(ultima['sent_at'], lingua) if ultima else (None, None)
        aggiungi(t('Posta'), t('configurata'),
                 (t('Ultima mail partita {eta}. ', eta=eta) if eta else '')
                 + (t('{n} tentativi falliti in archivio.', n=r) if r
                    else t('Nessun invio fallito.')),
                 VERDE)

    return {'voci': voci, 'stato': peggio, 'spazio': _spazio(con)}


def _spazio(con):
    """Quanto occupa tutto, in chiaro. Non e' un limite, e' una misura."""
    from . import db as _db
    def peso(percorso):
        if not percorso or not os.path.exists(percorso):
            return 0
        if os.path.isfile(percorso):
            return os.path.getsize(percorso)
        tot = 0
        for radice, _d, files in os.walk(percorso):
            for f in files:
                try:
                    tot += os.path.getsize(os.path.join(radice, f))
                except OSError:
                    pass
        return tot

    dati = os.path.dirname(_db.DB_PATH)
    fatture = _db.DIR_FATTURE
    db_byte = peso(_db.DB_PATH)
    return {
        'database': db_byte,
        'fatture': peso(fatture),
        'backup_locali': peso(os.path.join(dati, 'backups')),
        'email_kb': round((con.execute(
            'SELECT COALESCE(SUM(LENGTH(corpo)), 0) t FROM email_log').fetchone()['t']) / 1024, 1),
    }


# ---------------------------------------------------------------- attivita
def attivita(con, reg, quante=12, lingua=None):
    """Le ultime cose successe, da fonti diverse, in una lista sola."""
    lg = L.normalizza(lingua)
    voci = []

    for r in con.execute('SELECT id, number, client_name, created_at, total_cents '
                         'FROM invoices WHERE deleted_at IS NULL AND created_at IS NOT NULL '
                         'ORDER BY created_at DESC LIMIT ?', (quante,)):
        voci.append({'quando': r['created_at'], 'ora_nota': True, 'tipo': 'fattura',
                     'testo': L.t('Fattura #{n} a {cliente}', lg).format(
                         n=r['number'], cliente=r['client_name']),
                     'link': ('fattura', {'inv_id': r['id']})})

    for r in con.execute('SELECT id, invoice_id, sent_at, destinatario, fatture, esito, prova '
                         'FROM email_log ORDER BY sent_at DESC LIMIT ?', (quante,)):
        if r['prova']:
            testo = L.t('Prova su di te', lg) + (
                L.t(' — non è partita', lg) if r['esito'] != 'ok' else '')
        elif r['esito'] != 'ok':
            testo = L.t('Invio fallito della #{n}', lg).format(n=r['fatture'])
        else:
            testo = (L.t('Fattura #{n} spedita a {a}', lg).format(
                         n=r['fatture'], a=r['destinatario']) if r['destinatario']
                     else L.t('Fattura #{n} spedita', lg).format(n=r['fatture']))
        voci.append({'quando': r['sent_at'], 'ora_nota': True,
                     'tipo': 'errore' if r['esito'] != 'ok' else 'email',
                     'testo': testo, 'link': ('email_letta', {'log_id': r['id']})})

    # le sessioni passano dall'agenda, che sa anche l'ora: qui non se ne inventa
    # nessuna, e quando non si conosce si mostra solo il giorno
    for s in schedule.elenco(reg)[:quante]:
        voci.append({'quando': f"{s['data']}T{s['ora'] or ''}",
                     'ora_nota': bool(s['ora']), 'tipo': 'sessione',
                     'testo': L.t('Sessione di {cliente}', lg).format(cliente=s['cliente'])
                              + (L.t(' (annullata)', lg) if s['cancellata'] else ''),
                     'link': ('agenda', {})})

    for p in reg.get('pacchetti', []):
        if p.get('rimasti') == 0 and p.get('fine'):
            voci.append({'quando': f"{p['fine']}T23:59", 'ora_nota': False, 'tipo': 'crediti',
                         'testo': L.t('Crediti finiti: {pacchetto} ({cliente})', lg).format(
                             pacchetto=p['id'], cliente=p.get('cliente', '')),
                         'link': ('crediti', {})})

    voci.sort(key=lambda v: v['quando'] or '', reverse=True)
    return voci[:quante]


# ------------------------------------------------------------------ da fare
# La Dashboard risponde a una domanda sola: che cosa richiede la mia attenzione
# adesso. Percio' ogni voce qui e' un'AZIONE, non un'informazione: ha un numero,
# un importo quando ha senso, e il posto dove si va a farla. Le informazioni
# belle da guardare stanno in Performance, le reti di sicurezza in Controlli.
#
# Se la lista viene vuota e' un buon risultato, e deve sembrarlo: nessun
# riquadro d'allarme spento, una riga sola che dice che non c'e' niente.

RITARDO, ATTESA, CALMO = 'ritardo', 'attesa', 'calmo'


def da_fare(con, settings, registro=None, cartella_backup=None):
    """Le cose in sospeso, dalla piu' urgente alla meno.

    Non ci mettiamo i versamenti da confermare: per contarli bisognerebbe
    rileggere i file degli estratti a ogni apertura della Dashboard. Al loro
    posto una cosa che costa una lettura sola e dice la stessa cosa, cioe' da
    quanto l'app non sa piu' chi ti ha pagato.
    """
    lg = L.normalizza((settings or {}).get('lingua'))
    voci = []

    # Le fatture ancora aperte secondo il loro stato, non secondo la banca: il
    # numero deve corrispondere a quello che si vede cliccando. Il riscontro
    # bancario serve solo a dire QUALI sono in ritardo.
    aperte = con.execute(
        'SELECT id, total_cents FROM invoices '
        "WHERE deleted_at IS NULL AND status <> 'pagata'").fetchall()
    if aperte:
        mancanti = incassi_mancanti(con, settings.get('banca_ultimo_estratto'))
        in_ritardo = {r['id'] for r in mancanti['in_ritardo']}
        tardi = sum(1 for r in aperte if r['id'] in in_ritardo)
        voci.append({
            'chiave': 'incassare', 'icona': 'soldi',
            'titolo': L.t('Da incassare', lg),
            'quante': len(aperte),
            'unita': L.t('fatture' if len(aperte) != 1 else 'fattura', lg),
            'importo': sum(r['total_cents'] or 0 for r in aperte),
            'dettaglio': (L.t('{tardi} ferme da oltre {giorni} giorni', lg)
                          .format(tardi=tardi, giorni=GIORNI_PAZIENZA) if tardi
                          else L.t('nessuna in ritardo, sono tutte recenti', lg)),
            'urgenza': RITARDO if tardi else ATTESA,
            # se ce n'e' qualcuna in ritardo il riquadro porta dritto a
            # quelle: chi clicca su «ferme da oltre 45 giorni» vuole vedere
            # quelle li', non tutte le fatture aperte.
            'link': ('fatture', {'stato': 'ritardo' if tardi else 'emessa',
                                 'anno': ''}),
        })

    # gli abbonamenti scaduti: fatture che tornano uguali ogni mese e che
    # aspettano solo un tuo clic. Vanno prima delle altre cose perche' sono le
    # uniche in cui il ritardo dipende soltanto dal fatto che nessuno guarda.
    try:
        from . import recurring as _ric
        arretrati = _ric.da_fare(con)
    except Exception as guaio:                             # pragma: no cover
        logging.getLogger('fatture.errori').error('Abbonamenti non letti: %s', guaio)
        arretrati = []
    if arretrati:
        chi = ', '.join(sorted({x['cliente'].split()[0] for x in arretrati})[:4])
        voci.append({
            'chiave': 'abbonamenti', 'icona': 'ricicla',
            'titolo': L.t('Abbonamenti da fatturare', lg),
            'quante': len(arretrati),
            'unita': L.t('fatture' if len(arretrati) != 1 else 'fattura', lg),
            'importo': sum(x['importo_cents'] or 0 for x in arretrati),
            'dettaglio': L.t('{chi} — sono già compilate, basta confermarle',
                             lg).format(chi=chi),
            'urgenza': ATTESA,
            'link': ('abbonamenti', {}),
        })

    stato = stato_fatture(con, datetime.date.today().year)
    if stato['da_mandare']:
        voci.append({
            'chiave': 'spedire', 'icona': 'email',
            'titolo': L.t('Fatte e non ancora spedite', lg),
            'quante': stato['da_mandare'],
            'unita': L.t('fatture' if stato['da_mandare'] != 1 else 'fattura', lg),
            'importo': None,
            'dettaglio': L.t("sono nell'app ma non sono partite per email", lg),
            'urgenza': ATTESA,
            'link': ('fatture', {'invio': 'da-mandare', 'anno': ''}),
        })

    finiti = _crediti_finiti(registro)
    if finiti:
        voci.append({
            'chiave': 'crediti', 'icona': 'crediti',
            'titolo': L.t('Pacchetti finiti', lg),
            'quante': len(finiti),
            'unita': L.t('clienti' if len(finiti) != 1 else 'cliente', lg),
            'importo': None,
            'dettaglio': L.t('{chi} — va emessa la prossima fattura', lg).format(
                chi=', '.join(finiti[:4])
                    + (L.t(' e altri', lg) if len(finiti) > 4 else '')),
            'urgenza': RITARDO,
            'link': ('crediti', {}),
        })

    senza = _senza_fattura(registro)
    if senza:
        voci.append({
            'chiave': 'senza-fattura', 'icona': 'crediti',
            'titolo': L.t('Pacchetti senza fattura', lg),
            'quante': len(senza),
            'unita': L.t('clienti' if len(senza) != 1 else 'cliente', lg),
            'importo': None,
            'dettaglio': L.t('{chi} — fa sedute che nessuna fattura copre', lg).format(
                chi=', '.join(senza[:4])
                    + (L.t(' e altri', lg) if len(senza) > 4 else '')),
            'urgenza': RITARDO,
            'link': ('crediti', {}),
        })

    in_piu = _sedute_in_piu(registro)
    if in_piu:
        quante = sum(n for _chi, n in in_piu)
        nomi = [chi for chi, _n in in_piu]
        voci.append({
            'chiave': 'in_piu', 'icona': 'crediti',
            'titolo': L.t('Sedute in più', lg),
            'quante': quante,
            'unita': L.t('sedute' if quante != 1 else 'seduta', lg),
            'importo': None,
            'dettaglio': L.t('{chi} — oltre quelle del mese', lg).format(
                chi=', '.join(nomi[:4]) + (L.t(' e altri', lg) if len(nomi) > 4 else '')),
            'urgenza': ATTESA,
            'link': ('crediti', {}),
        })

    # La copia fuori dal Mac. Sta qui, e non solo nella pagina dei Controlli,
    # perche' e' l'unica cosa dell'app che chieda davvero attenzione — e i
    # Controlli si aprono quando uno ci pensa, cioe' mai. Una rete di sicurezza
    # che nessuno guarda non e' una rete: e' un'opinione sulla propria fortuna.
    scaduta = _backup_vecchio(con, cartella_backup, lg)
    if scaduta:
        voci.append({
            'chiave': 'backup', 'icona': 'controlli',
            'titolo': L.t('Copia fuori dal Mac', lg),
            'quante': None, 'unita': '', 'importo': None,
            'dettaglio': scaduta,
            'urgenza': ATTESA,
            'link': ('controlli', {}),
        })

    da_incassare = con.execute("SELECT 1 FROM invoices WHERE deleted_at IS NULL "
                               "AND status<>'pagata' LIMIT 1").fetchone() is not None
    vecchio = _estratto_vecchio(settings.get('banca_ultimo_estratto'), lg, da_incassare)
    if vecchio:
        voci.append({
            'chiave': 'estratto', 'icona': 'banca',
            'titolo': L.t('Estratto conto da aggiornare', lg),
            'quante': None, 'unita': '', 'importo': None,
            'dettaglio': vecchio,
            'urgenza': ATTESA,
            'link': ('banca_pagina', {}),
        })

    return voci


def _backup_vecchio(con, cartella_backup, lg=None):
    """Da quanto non esce una copia dal Mac. '' se e' recente o se non serve.

    Su un'app appena installata non c'e' niente da salvare, e dire «mai fatta»
    a chi non ha ancora emesso una fattura e' spaventare per niente.
    """
    # Senza una cartella detta esplicitamente non si va a cercare da nessuna
    # parte: la scorciatoia «se non me la dai la indovino» qui vorrebbe dire
    # frugare in una cartella predefinita che magari non c'entra niente, e
    # dare un allarme su copie che non sono quelle di chi sta guardando.
    if not cartella_backup:
        return ''
    try:
        vuota = not con.execute(
            'SELECT COUNT(*) FROM invoices WHERE deleted_at IS NULL').fetchone()[0]
        if vuota:
            return ''
        ultimo = backup.ultimo_esterno(cartella_backup)
    except Exception:                                      # pragma: no cover
        return ''          # una cartella che non si legge non spegne la pagina
    if ultimo is None:
        return L.t('Nessuna copia fuori dal Mac: se il disco si rompe, le fatture '
                   'se ne vanno con lui.', lg)
    giorni = (datetime.datetime.now() - ultimo['when']).days
    if giorni < GIORNI_BACKUP_VECCHIO:
        return ''
    return L.t("l'ultima è di {giorni} giorni fa", lg).format(giorni=giorni)


def _crediti_finiti(registro):
    """I clienti che hanno consumato il pacchetto: vanno rifatturati."""
    if registro is None:
        return []
    try:
        from . import sessions
        return [r.get('cliente') or r.get('chiave')
                for r in sessions.vista_crediti(registro) if r.get('terminati')]
    except Exception:
        return []          # i crediti non devono poter spegnere la Dashboard


def _senza_fattura(registro):
    """I clienti che fanno sedute su un pacchetto aperto dal calendario, che
    nessuna fattura copre: sono sedute non pagate."""
    if registro is None:
        return []
    try:
        from . import sessions
        return [r.get('cliente') or r.get('chiave')
                for r in sessions.vista_crediti(registro) if r.get('senza_fattura')]
    except Exception:
        return []          # i crediti non devono poter spegnere la Dashboard


def _sedute_in_piu(registro, oggi=None):
    """[(cliente, quante)]: le sedute in piu' del mese in corso o appena chiuso."""
    if registro is None:
        return []
    try:
        from . import mensili
        return [(v['cliente'], v['in_piu']) for v in mensili.in_piu_recenti(registro, oggi)]
    except Exception:
        return []          # i crediti non devono poter spegnere la Dashboard


def _estratto_vecchio(ultimo, lg=None, da_incassare=False):
    """Da quanto l'app non sa piu' chi ti ha pagato. '' se e' aggiornato.

    Se non e' mai stato caricato un estratto, il promemoria ha senso solo se c'e'
    qualcosa da incassare: su un'app appena nata, o per chi non usa la Banca e
    segna i pagamenti a mano, sarebbe una voce che non si puo' mai spuntare, e
    chi impara a ignorarne una ignora anche le altre."""
    if not ultimo:
        if not da_incassare:
            return ''
        return L.t("non ne hai ancora caricato nessuno: l'app non sa chi ti ha pagato", lg)
    try:
        giorni = (datetime.date.today() - datetime.date.fromisoformat(ultimo)).days
    except ValueError:
        return ''
    if giorni <= GIORNI_ESTRATTO_VECCHIO:
        return ''
    return L.t("l'ultimo arriva al {data}, {giorni} giorni fa", lg).format(
        data='%s.%s.%s' % (ultimo[8:10], ultimo[5:7], ultimo[:4]), giorni=giorni)
