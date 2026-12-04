/* Logica pagina "Nuova fattura" */
(function () {
  const form = document.getElementById('invoice-form');
  if (!form) return;

  const itemsBox = document.getElementById('items');
  const totalEl = document.getElementById('total-preview');
  const totalBox = document.getElementById('total-box');
  const clientSel = document.getElementById('client-select');
  const addrBox = document.getElementById('client-addr');
  const sugBox = document.getElementById('running-suggestion');
  const sugTesto = document.getElementById('running-suggestion-testo');
  const newToggle = document.getElementById('new-client-toggle');
  const newFields = document.getElementById('new-client-fields');
  let rowCount = 0;

  // Le frasi che questo file scrive nella pagina. Le manda nuova.html gia'
  // tradotte; l'italiano qui sotto e' la rete di sicurezza, come nel resto
  // dell'app: se una manca si legge in italiano, non si legge il vuoto.
  const T = Object.assign({
    descrizione: 'Descrizione del servizio',
    rimuovi: 'Rimuovi',
    periodo: "Periodo proposto in automatico (mese successivo all'ultima " +
             'fattura: {periodo}). Controlla le date e correggi se serve.',
    intestata: 'La fattura sarà intestata a {chi}, non a {cliente}.'
  }, window.TESTI || {});

  function riempi(frase, valori) {
    return frase.replace(/\{(\w+)\}/g, (tutto, nome) =>
      nome in valori ? valori[nome] : tutto);
  }
  function alSicuro(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  }
  // un valore dentro un attributo: le virgolette lo chiuderebbero a meta'
  // («Abo "Gold"» diventava «Abo »)
  function attr(s) {
    return String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;')
                    .replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  // ---- parsing importi (specchio di money.py; il server ricalcola comunque) ----
  function parseAmount(s) {
    if (!s) return null;
    let t = String(s).toUpperCase().replace(/CHF|FR\./g, '');
    // un meno davanti e' uno sconto; il trattino in fondo («110.-») no
    const negativo = /^[-\u2212–—]/.test(t.trim());
    t = t.replace(/\.\s*[-–—]\s*$/, '');
    t = t.replace(/[–—\u2212'  ]/g, '');
    if (!/\d/.test(t)) return null;
    if (t.includes(',') && t.includes('.')) {
      if (t.lastIndexOf(',') > t.lastIndexOf('.')) t = t.replace(/\./g, '').replace(',', '.');
      else t = t.replace(/,/g, '');
    } else if (t.includes(',')) {
      t = /,\d{1,2}$/.test(t) ? t.replace(',', '.') : t.replace(/,/g, '');
    } else if ((t.match(/\./g) || []).length > 1) {
      const p = t.split('.');
      t = p.slice(0, -1).join('') + '.' + p[p.length - 1];
    }
    if (/^\d{1,3}\.\d{3}$/.test(t)) t = t.replace('.', '');
    t = t.replace(/[^0-9.]/g, '');
    if (!t || t === '.') return null;
    const cents = Math.round(parseFloat(t) * 100);
    return negativo ? -cents : cents;
  }
  function fmtChf(c) {
    const fr = Math.floor(Math.abs(c) / 100), ct = Math.abs(c) % 100;
    return (c < 0 ? '-' : '') + fr.toString().replace(/\B(?=(\d{3})+(?!\d))/g, "'") + '.' + String(ct).padStart(2, '0') + ' CHF';
  }

  function addRow(desc, qty, unit, tot, servizio) {
    const i = rowCount++;
    const div = document.createElement('div');
    div.className = 'item-row';
    div.innerHTML =
      `<input type="text" name="qty_${i}" value="${attr(qty || '1')}">` +
      `<input type="text" name="desc_${i}" value="${attr(desc || '')}" placeholder="${attr(T.descrizione)}">` +
      `<input type="text" name="unit_${i}" value="${attr(unit || '')}" placeholder="110.-">` +
      `<input type="text" name="tot_${i}" value="${attr(tot || '')}" placeholder="auto">` +
      // quale servizio vende la riga: lo mette un pulsante, e resta anche se
      // il testo cambia; svuotare la descrizione lo scioglie
      `<input type="hidden" name="servizio_${i}" value="${attr(servizio || '')}">` +
      `<button type="button" class="remove-row" title="${attr(T.rimuovi)}">✕</button>`;
    div.querySelector('.remove-row').onclick = () => { div.remove(); updateTotal(); };
    div.querySelectorAll('input').forEach(el => el.addEventListener('input', updateTotal));
    const descEl = div.querySelector(`input[name="desc_${i}"]`);
    const servEl = div.querySelector(`input[name="servizio_${i}"]`);
    descEl.addEventListener('input', () => { if (!descEl.value.trim()) servEl.value = ''; });
    itemsBox.appendChild(div);
    updateTotal();
    return div;
  }

  function rowTotal(div) {
    const [qtyEl, , unitEl, totEl] = div.querySelectorAll('input');
    const explicit = parseAmount(totEl.value);
    if (explicit !== null) return explicit;
    const unit = parseAmount(unitEl.value);
    if (unit === null) return null;
    const qty = parseFloat(String(qtyEl.value).replace(',', '.')) || 1;
    return Math.round(qty * unit);
  }

  function updateTotal() {
    let sum = 0;
    itemsBox.querySelectorAll('.item-row').forEach(div => {
      const t = rowTotal(div);
      if (t !== null) sum += t;
    });
    totalEl.textContent = fmtChf(sum);
    // Il totale si mostra quando c'e' un totale. A modulo vuoto era il numero
    // piu' grande della pagina, e diceva zero.
    if (totalBox) totalBox.hidden = (sum === 0);
  }

  // ---- quale riga riempie un pulsante dei servizi ----
  // Quella dove hai cliccato per ultimo, o quella appena aggiunta. Prima era
  // sempre la prima riga: con un abbonamento gia' scritto, il pulsante
  // dell'add-on cancellava la riga dell'abbonamento.
  let rigaScelta = null;
  itemsBox.addEventListener('focusin', e => {
    const riga = e.target.closest('.item-row');
    if (riga) rigaScelta = riga;
  });
  function rigaPerIlPulsante() {
    if (rigaScelta && rigaScelta.isConnected) return rigaScelta;
    // nessuna scelta: la prima riga vuota, o una nuova. Mai sopra una riga
    // gia' scritta senza che tu l'abbia indicata.
    const vuota = [...itemsBox.querySelectorAll('.item-row')]
      .find(div => !div.querySelectorAll('input')[1].value.trim());
    return vuota || addRow();
  }

  document.getElementById('add-row').onclick = () => { rigaScelta = addRow(); };
  // arrivando da un abbonamento la prima riga e' gia' scritta: cliente,
  // servizio e importo. Non si crea niente finche' non si preme Crea.
  const PRE = window.PRECOMPILATO || null;
  if (PRE) {
    if (PRE.client_id) {
      clientSel.value = String(PRE.client_id);
      clientSel.dispatchEvent(new Event('change'));
    }
    addRow(PRE.descrizione, '1', PRE.importo, '', PRE.servizio_id);
  } else {
    addRow(); // prima riga
  }

  // ---- lo sconto del cliente ----
  // Se nella scheda del cliente c'e' uno sconto, il pulsante di un pacchetto
  // aggiunge sotto una riga a parte col meno, senza servizio: toglie soldi,
  // non tocca le sedute. Ripremere il pulsante non la raddoppia. In
  // percentuale si rifa' il conto se cambi il prezzo del pacchetto, finche'
  // non tocchi tu la riga dello sconto.
  function fmtDash(c) {
    const fr = Math.floor(Math.abs(c) / 100), ct = Math.abs(c) % 100;
    return (c < 0 ? '-' : '') + fr.toString().replace(/\B(?=(\d{3})+(?!\d))/g, "'") +
           (ct ? '.' + String(ct).padStart(2, '0') : '.-');
  }
  function ricalcolaSconto(riga) {
    const sc = riga._sconto;
    if (!sc || !sc.isConnected || !sc.dataset.percento || sc.dataset.amano) return;
    const base = rowTotal(riga);
    if (base === null || base <= 0) return;
    const cents = Math.min(Math.floor((base * Number(sc.dataset.percento) + 5000) / 10000), base);
    sc.querySelectorAll('input')[2].value = fmtDash(-cents);
    updateTotal();
  }
  function rigaDelloSconto(riga, sconto) {
    let sc = riga._sconto && riga._sconto.isConnected ? riga._sconto : null;
    if (!sconto) {
      if (sc && !sc.dataset.amano) { sc.remove(); updateTotal(); }
      riga._sconto = null;
      return;
    }
    if (!sc) {
      sc = addRow(sconto.description, sconto.qty, sconto.unit, '', '');
      itemsBox.insertBefore(sc, riga.nextSibling);
      sc.querySelectorAll('input').forEach(el =>
        el.addEventListener('input', () => { sc.dataset.amano = '1'; }));
      riga._sconto = sc;
      if (!riga._ascoltaSconto) {
        riga._ascoltaSconto = true;
        riga.querySelectorAll('input').forEach(el =>
          el.addEventListener('input', () => ricalcolaSconto(riga)));
      }
    } else {
      const inp = sc.querySelectorAll('input');
      inp[0].value = sconto.qty; inp[1].value = sconto.description;
      inp[2].value = sconto.unit; inp[3].value = '';
      delete sc.dataset.amano;
    }
    if (sconto.percento) sc.dataset.percento = String(sconto.percento);
    else delete sc.dataset.percento;
    updateTotal();
  }

  // ---- pulsanti dei servizi ----
  // Il server sa cosa scrivere: l'ultima riga di questo servizio per questo
  // cliente (o il prezzo del servizio), e per un abbonamento gia' fatturato
  // il periodo del mese dopo.
  document.querySelectorAll('.preset').forEach(btn => {
    btn.onclick = async () => {
      const riga = rigaPerIlPulsante();
      rigaScelta = riga;
      const inputs = riga.querySelectorAll('input');
      const r = await fetch('/api/periodo-successivo?servizio_id=' + btn.dataset.id +
                            '&client_id=' + (clientSel.value || '')).then(x => x.json());
      if (!r.servizio_id) return;
      inputs[0].value = r.qty || '1';
      inputs[1].value = r.description;
      inputs[2].value = r.unit || '';
      inputs[3].value = r.total || '';
      inputs[4].value = r.servizio_id;
      rigaDelloSconto(riga, r.sconto || null);
      if (r.advanced) {
        sugBox.style.display = 'block';
        sugTesto.innerHTML = riempi(alSicuro(T.periodo),
                 { periodo: '<em>' + alSicuro(r.previous) + '</em>' });
      } else {
        sugBox.style.display = 'none';
      }
      updateTotal();
      inputs[2].focus();
    };
  });

  // ---- cliente: indirizzo + toggle nuovo ----
  clientSel.addEventListener('change', async () => {
    sugBox.style.display = 'none';
    if (!clientSel.value) { addrBox.textContent = ''; return; }
    const c = await fetch('/api/client/' + clientSel.value).then(r => r.json());
    const indirizzo = [c.address1, (c.address2 || '').replace('\n', ', ')].filter(Boolean).join(', ');
    addrBox.textContent = indirizzo;
    // chi si allena e chi riceve la fattura possono essere persone diverse
    if (c.intestatario) {
      const avviso = document.createElement('div');
      avviso.style.marginTop = '4px';
      avviso.innerHTML = '\u270D\uFE0F ' + riempi(alSicuro(T.intestata), {
        chi: '<strong>' + alSicuro(c.intestatario) + '</strong>',
        cliente: alSicuro(c.name)
      });
      addrBox.appendChild(avviso);
    }
  });
  newToggle.addEventListener('change', () => {
    newFields.style.display = newToggle.checked ? 'block' : 'none';
    clientSel.disabled = newToggle.checked;
  });
})();

/* Tabelle ordinabili: tutte le liste dell'app (fatture, clienti, crediti...).
   La tabella ha class="ordinabile"; ogni <th data-tipo="testo|numero|data">
   diventa un pulsante (le colonne senza data-tipo, come quella dei pulsanti,
   restano ferme). Primo click: crescente; secondo: decrescente.
   Il valore di una cella e' il suo data-o se c'e' (es. la data in AAAA-MM-GG,
   l'importo in centesimi), altrimenti il testo che si vede. Una riga con
   class="segue" (la nota sotto una seduta, il modulo nascosto «Cambia
   fattura») si sposta insieme a quella sopra. Un valore vuoto o «—» resta
   sempre in fondo; a parita' resta l'ordine di partenza. La scelta si ricorda
   su questo computer, pagina per pagina. */
(function () {
  const lingua = document.documentElement.lang || 'it';

  function numero(v) {
    // «1'800.00», «12 KB», «#102», «2/3»: conta il primo numero
    const m = String(v).replace(/['’\s]/g, '').match(/-?\d+(?:[.,]\d+)?/);
    return m ? parseFloat(m[0].replace(',', '.')) : NaN;
  }
  function data(v) {
    // «17.11.2026», «17.11.2026 14:05» oppure gia' «2026-11-17»
    const m = String(v).match(/(\d{1,2})\.(\d{1,2})\.(\d{4})(?:\s+(\d{1,2}):(\d{2}))?/);
    if (!m) return String(v);
    const due = function (x) { return ('0' + (x || '0')).slice(-2); };
    return m[3] + '-' + due(m[2]) + '-' + due(m[1]) + ' ' + due(m[4]) + ':' + due(m[5]);
  }
  function confronta(a, b, tipo) {
    if (tipo === 'numero') return numero(a) - numero(b);
    if (tipo === 'data') { a = data(a); b = data(b); return a < b ? -1 : a > b ? 1 : 0; }
    return a.localeCompare(b, lingua, { numeric: true, sensitivity: 'base' });
  }
  function valore(riga, col) {
    const td = riga.cells[col];
    if (!td) return '';
    const v = (td.dataset.o !== undefined ? td.dataset.o : td.textContent).trim();
    return v === '—' ? '' : v;
  }

  function ricorda(id, v) {
    try { localStorage.setItem('ordine-' + id, JSON.stringify(v)); } catch (e) { /* niente */ }
  }
  function ricordato(id) {
    try { return JSON.parse(localStorage.getItem('ordine-' + id) || 'null'); } catch (e) { return null; }
  }

  document.querySelectorAll('table.ordinabile').forEach(function (tabella, n) {
    const corpo = tabella.tBodies[0];
    if (!corpo) return;
    // gruppi: una riga vera + le righe «segue» sotto di lei
    const gruppi = [];
    Array.from(corpo.rows).forEach(function (r) {
      if (r.classList.contains('segue') && gruppi.length) gruppi[gruppi.length - 1].push(r);
      else gruppi.push([r]);
    });
    if (gruppi.length < 2) return;                 // niente da ordinare
    gruppi.forEach(function (g, i) { g.posto = i; });
    const chiave = tabella.id || (location.pathname + '#' + n);
    const intestazioni = Array.from(tabella.querySelectorAll('thead th[data-tipo]'));

    function ordina(th, verso) {
      const col = th.cellIndex, tipo = th.dataset.tipo;
      gruppi.sort(function (x, y) {
        const a = valore(x[0], col), b = valore(y[0], col);
        if (!a || !b) {
          if (a !== b) return a ? -1 : 1;           // i vuoti in fondo
        } else {
          const c = confronta(a, b, tipo) * (verso === 'giu' ? -1 : 1);
          if (c) return c;
        }
        return x.posto - y.posto;
      });
      gruppi.forEach(function (g) { g.forEach(function (r) { corpo.appendChild(r); }); });
      intestazioni.forEach(function (h) {
        const su = h === th ? (verso === 'giu' ? 'descending' : 'ascending') : 'none';
        h.setAttribute('aria-sort', su);
        h.querySelector('.freccia').textContent =
          su === 'ascending' ? ' ▲' : su === 'descending' ? ' ▼' : '';
      });
      ricorda(chiave, { col: col, verso: verso });
    }

    intestazioni.forEach(function (th) {
      const bottone = document.createElement('button');
      bottone.type = 'button';
      bottone.className = 'ordina';
      bottone.title = document.body.dataset.ordinaTitolo || '';
      while (th.firstChild) bottone.appendChild(th.firstChild);
      const freccia = document.createElement('span');
      freccia.className = 'freccia';
      freccia.setAttribute('aria-hidden', 'true');
      bottone.appendChild(freccia);
      th.appendChild(bottone);
      bottone.addEventListener('click', function () {
        ordina(th, th.getAttribute('aria-sort') === 'ascending' ? 'giu' : 'su');
      });
    });

    const prima = ricordato(chiave);
    if (prima) {
      const th = intestazioni.find(function (h) { return h.cellIndex === prima.col; });
      if (th) ordina(th, prima.verso);
    }
  });
})();
