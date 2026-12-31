// Segnale di avviso: calendario, filtri, mappa e scheda. Dati in regate.js (da build.py).
{
  const R = window.REGATE || [], META = window.REGATE_META || {}, M = window.MAPPA, RIS = window.RISULTATI || {}, DOC = window.DOCUMENTI || {};
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const MESI = ["gennaio","febbraio","marzo","aprile","maggio","giugno","luglio","agosto","settembre","ottobre","novembre","dicembre"];
  // n: raggruppamenti del calendario nazionale (Normativa altura FIV-UVAI 2027, pagine 26-27), stessi titoli e stesso ordine
  const TIPI = [
    { k: "continentali", t: "Campionati Continentali in Italia", c: "#0e60c6", n: 1 },
    { k: "italiani", t: "Campionati Italiani d'Altura", c: "#0e60c6", n: 1 },
    { k: "area", t: "Campionati Nazionali d'Area", c: "#0e60c6", n: 1 },
    { k: "area-minialtura", t: "Campionati Nazionali d'Area di Minialtura", c: "#0e60c6", n: 1 },
    { k: "inshore", t: "Altre Regate Nazionali Inshore", c: "#0e60c6", n: 1 },
    { k: "coppa-italia", t: "Coppa Italia UVAI", c: "#0e60c6", n: 1 },
    { k: "italiano-offshore", t: "Campionato Italiano Offshore", c: "#bc0000", n: 1 },
    { k: "offshore", t: "Altre Regate Nazionali Offshore", c: "#bc0000", n: 1 },
    { k: "altre", t: "Altre regate d'altura e open", c: "#5f7482" },
    { k: "club", t: "Regate di club", c: "#2e8b6e" },
    { k: "veleggiata", t: "Veleggiate", c: "#d99a00" },
    { k: "epoca", t: "Vele d'epoca", c: "#8a5a2b" },
  ];
  const tipoDi = k => TIPI.find(t => t.k === k) || TIPI.find(t => t.k === "altre");
  const giorno = iso => { const [y, m, d] = iso.split("-").map(Number); return new Date(y, m - 1, d); };
  const oggi = (() => { const d = new Date(); d.setHours(0, 0, 0, 0); return d; })();

  // "27-29 marzo", "30 maggio - 1 giugno", "10 maggio"
  const intervallo = ([a, b]) => {
    const x = giorno(a), y = giorno(b);
    if (+x === +y) return `${x.getDate()} ${MESI[x.getMonth()]}`;
    if (x.getMonth() === y.getMonth()) return `${x.getDate()}-${y.getDate()} ${MESI[x.getMonth()]}`;
    return `${x.getDate()} ${MESI[x.getMonth()]} - ${y.getDate()} ${MESI[y.getMonth()]}`;
  };
  const testoDate = arr => arr.map(intervallo).join("; ");
  // edizione conclusa = l'ultima giornata e' gia' passata; risultati = il piu' recente raccolto in risultati.json
  const finita = arr => arr.length > 0 && giorno(arr[arr.length - 1][1]) < oggi;
  const risultato = r => (RIS[r.id] || []).slice().sort((a, b) => b.anno - a.anno)[0];
  const barca = s => String(s || "").split(/[(:;]/)[0].trim();
  // documenti e classifiche ufficiali su Racing Rules of Sailing (documenti.json)
  const RRS = "https://www.racingrulesofsailing.org";
  const ufficiale = r => { const d = DOC[r.id]; if (!d) return null;
    if (d.classifica) return { url: `${RRS}/documents/${d.classifica}`, anno: d.anno };
    if (d.classifiche) return { url: `${RRS}/documents/${d.evento}/event`, anno: d.anno };
    return null; };
  // un'edizione puo' avere solo una nota (annullata, rinviata) senza vincitori
  const vinto = x => !!(x && (x.compensato || x.reale || (x.classi || []).length));
  // chi mostrare come vincitore: l'assoluto, oppure i primi due vincitori di classe
  const vincitore = x => barca(x.compensato) || barca(x.reale);
  const diClasse = x => (x.classi || []).slice(0, 2).map(([c, v]) => `${barca(v)} (${c})`).join(", ") + ((x.classi || []).length > 2 ? (x.classi.length === 3 ? " e un altro" : ` e altri ${x.classi.length - 2}`) : "");
  const conRis = r => vinto(risultato(r)) || !!ufficiale(r);
  const breve = arr => {
    const x = giorno(arr[0][0]), y = giorno(arr[0][1]);
    const g = +x === +y ? `${x.getDate()}` : x.getMonth() === y.getMonth() ? `${x.getDate()}-${y.getDate()}` : `${x.getDate()}/${x.getMonth() + 1}-${y.getDate()}/${y.getMonth() + 1}`;
    return { g, m: MESI[x.getMonth()].slice(0, 3) + (arr.length > 1 ? `, ${arr.length} giornate` : "") };
  };

  // ---- filtri
  const stato = { q: "", tipi: new Set(), mare: "", regione: "", dist: "", conf: false, x2: false, ris: false, luogo: "" };
  const chip = t => {
    const n = R.filter(r => r.tipo === t.k).length;
    return `<label class="chip"><input type="checkbox" id="t-${t.k}" value="${t.k}"><span style="--c:${t.c}"><i></i>${esc(t.t)} (${n})</span></label>`;
  };
  $("tipi-naz").innerHTML = TIPI.filter(t => t.n).map(chip).join("");
  $("tipi-altri").innerHTML = TIPI.filter(t => !t.n).map(chip).join("");
  const regioni = [...new Set(R.map(r => r.regione))].sort((a, b) => a.localeCompare(b, "it"));
  $("regione").insertAdjacentHTML("beforeend", regioni.map(g => `<option>${esc(g)}</option>`).join(""));

  const norm = s => String(s).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[\u2018\u2019]/g, "'");
  // sigle dei circoli: "Circolo Velico Ravennate" si trova anche con cv e cvr, la Lega Navale Italiana con lni
  const sigle = testo => new Set(String(testo || "").split(/[,:]/).flatMap(p => [p, ...p.split(/ e /)]).flatMap(p => {
    const s = (p.match(/(?<![\p{L}'])\p{Lu}/gu) || []).join("").toLowerCase(); return [s, s.slice(0, 2), /lega navale/i.test(p) ? "lni" : ""]; }).filter(s => s.length > 1));
  const indice = new Map(R.map(r => [r, { sigle: sigle(r.organizza), organizza: norm(r.organizza || ""),
    testo: norm([r.nome, r.luogo, r.regione, r.mare, r.categoria, r.organizza, tipoDi(r.tipo).t, r.url].join(" ")) }]));
  const trova = r => {
    const q = norm(stato.q).replace(/\s+/g, " "); if (!q) return true;
    const x = indice.get(r);
    // il nome di un circolo scritto per intero si cerca cosi' com'e': "yacht club italiano" non deve prendere ogni yacht club con un campionato italiano
    if (q.includes(" ") && R.some(y => indice.get(y).organizza.includes(q))) return x.testo.includes(q);
    return q.split(" ").every(w => x.testo.includes(w) || x.sigle.has(w));
  };
  const passaFiltri = r => {
    if (stato.tipi.size && !stato.tipi.has(r.tipo)) return false;
    if (stato.mare && r.mare !== stato.mare) return false;
    if (stato.regione && r.regione !== stato.regione) return false;
    if (stato.luogo && r.luogo !== stato.luogo) return false;
    if (stato.conf && !r.confermata) return false;
    if (stato.x2 && !r.x2) return false;
    if (stato.ris && !conRis(r)) return false;
    if (stato.dist) {
      if (r.mn == null) return false;
      if (stato.dist === "b" && r.mn >= 50) return false;
      if (stato.dist === "m" && (r.mn < 50 || r.mn >= 150)) return false;
      if (stato.dist === "l" && r.mn < 150) return false;
    }
    return true;
  };
  const passa = r => trova(r) && passaFiltri(r);

  const leggi = () => {
    stato.q = $("q").value.trim();
    stato.tipi = new Set(TIPI.filter(t => $("t-" + t.k).checked).map(t => t.k));
    stato.mare = document.querySelector('input[name="mare"]:checked')?.value || "";
    stato.regione = $("regione").value;
    stato.dist = $("dist").value;
    stato.conf = $("conf").checked;
    stato.x2 = $("x2").checked;
    stato.ris = $("ris").checked;
    disegna();
    try { localStorage.setItem("regate-filtri", JSON.stringify({ ...stato, tipi: [...stato.tipi], gruppi: 2027, q: "" })); } catch (e) {}
  };

  // ---- lista
  const quanti = n => `${n} ${n === 1 ? "evento" : "eventi"}`;
  let visibili = [];
  const GIORNI = ["dom", "lun", "mar", "mer", "gio", "ven", "sab"];
  const tessera = r => {
    if (r.confermata && finita(r.date)) return `<div class="tessera fatta"><small>2027</small><b>conclusa</b></div>`;
    if (!r.confermata) return `<div class="tessera attesa"><small>2027</small><b>da conf.</b></div>`;
    const x = giorno(r.date[0][0]), y = giorno(r.date[0][1]);
    const stesso = x.getMonth() === y.getMonth();
    const g = +x === +y ? `${x.getDate()}` : stesso ? `${x.getDate()}-${y.getDate()}` : `${x.getDate()}/${y.getDate()}`;
    return `<div class="tessera"><small>${GIORNI[x.getDay()]}</small><b${g.length > 3 ? ' class="lungo"' : ""}>${esc(g)}</b><small>${esc(MESI[x.getMonth()].slice(0, 3))}${stesso ? "" : "-" + esc(MESI[y.getMonth()].slice(0, 3))}</small></div>`;
  };
  const riga = r => {
    const t = tipoDi(r.tipo);
    const quando = r.confermata
      ? (r.date.length > 1 ? `${r.date.length} giornate: ${testoDate(r.date)}` : "")
      : (r.date2026.length ? `Nel 2026: ${testoDate(r.date2026)}` : "");
    const ris = risultato(r), uff = ufficiale(r), annoRis = vinto(ris) ? ris.anno : uff && uff.anno;
    const vince = ris && vincitore(ris);
    const linea = ris && !vinto(ris) && ris.nota ? `<span class="r-ris">Edizione ${ris.anno}: ${esc(ris.nota)}</span>` : ris && !vince ? `<span class="r-ris">Edizione ${ris.anno} conclusa, vincitori di classe: <b>${esc(diClasse(ris))}</b></span>` : ris ? `<span class="r-ris">Edizione ${ris.anno} conclusa: vince <b>${esc(vince)}</b>${ris.reale && barca(ris.reale) !== vince ? `, line honours a <b>${esc(barca(ris.reale))}</b>` : ""}</span>` : "";
    const eq = r.equipaggi || (r.x2 ? ["X2", "Xtutti"] : ["Xtutti"]);
    const tags = `<div class="c-ris">${annoRis ? `<span class="tag ris">Risultati ${annoRis}</span>` : ""}</div>
      <div class="c-eq" aria-label="Equipaggi: ${esc(eq.join(", "))}">${eq.map(e => `<span class="tag">${esc(e)}</span>`).join("")}</div>
      <div class="c-mn">${r.distanza ? `<b>${esc(r.distanza)}</b>` : `<b class="nd">miglia n.d.</b>`}<small>coeff. Classificazza ${String(r.coeff ?? "").replace(".", ",")}</small></div>`;
    return `<li class="r${r.confermata && finita(r.date) ? " fatta" : ""}${annoRis ? " con-ris" : ""}" data-id="${esc(r.id)}">
      ${tessera(r)}
      <div><span class="r-cat" style="--c:${t.c}"><i></i>${esc(t.t)}</span>
        <a class="r-nome" href="regate/${esc(r.id)}.html">${esc(r.nome)}</a>
        <span class="r-luogo"><em>${esc(r.luogo)}</em>, ${esc(r.regione)}, ${esc(r.mare)}${quando ? `. ${esc(quando)}` : ""}</span>${stato.q && r.organizza ? `<span class="r-org">Organizza: ${esc(r.organizza)}</span>` : ""}${linea}</div>
      <div class="r-tag">${tags}</div></li>`;
  };

  const disegna = () => {
    visibili = R.filter(passa);
    const nConf = visibili.filter(r => r.confermata).length, nRis = visibili.filter(conRis).length;
    $("conta").textContent = (visibili.length === R.length
      ? `Tutti i ${R.length} eventi, ${nConf} con data confermata`
      : `${quanti(visibili.length)} su ${R.length}, ${nConf} con data confermata`) + (nRis ? `, ${nRis} con i risultati` : "");
    const la = $("luogo-attivo");
    la.hidden = !stato.luogo;
    if (stato.luogo) la.innerHTML = `Solo da ${esc(stato.luogo)} <button type="button" class="testo" id="via-luogo">Mostra tutti i porti</button>`;
    if (!visibili.length) {
      $("lista").innerHTML = `<p class="vuoto">Nessuna regata con questi filtri. Togli un filtro o <button type="button" class="testo" data-azzera>azzerali tutti</button>.</p>`;
    } else {
      const perMese = MESI.map((nome, i) => ({ nome, rr: visibili.filter(r => r.mese === i + 1) })).filter(g => g.rr.length);
      $("lista").innerHTML = perMese.map(g => {
        const c = g.rr.filter(r => r.confermata).length;
        return `<section class="mese"><h3>${esc(g.nome[0].toUpperCase() + g.nome.slice(1))} <small>${g.rr.length} ${g.rr.length === 1 ? "evento" : "eventi"}${c < g.rr.length ? `, ${c} confermati` : ""}</small></h3>
          <ul class="righe">${g.rr.map(riga).join("")}</ul></section>`;
      }).join("");
    }
    marca();
    anteprima();
  };

  // ---- primi risultati sotto il campo di ricerca: su telefono il calendario e' molte schermate piu' in basso
  const PRIMI = 5;
  const anteprima = () => {
    const box = $("q-esito");
    box.hidden = !stato.q;
    if (!stato.q) { box.innerHTML = ""; return; }
    const n = visibili.length, nascosti = R.filter(trova).length - n;
    box.innerHTML = `<p class="q-quanti">${n ? quanti(n) : "Nessuna regata trovata"}${nascosti ? ` <span>${n ? "e " : ""}${quanti(nascosti)} fuori dai filtri scelti</span> <button type="button" class="testo" data-togli-filtri>Togli i filtri</button>` : ""}</p>` +
      (n ? `<ul>${visibili.slice(0, PRIMI).map(r => `<li><a href="regate/${esc(r.id)}.html" data-id="${esc(r.id)}"><b>${esc(r.nome)}</b><span>${esc(r.confermata ? intervallo(r.date[0]) + (r.date.length > 1 ? ` e altre ${r.date.length - 1} date` : "") : "data da confermare")}, ${esc(r.luogo)}</span></a></li>`).join("")}</ul>
      <button type="button" class="bottone" data-vai>${n > PRIMI ? `Vedi tutti i ${n} eventi` : "Vedi nel calendario"}</button>` : "");
  };
  const aiRisultati = () => {
    const st = document.querySelector(".stato");
    // da 900px i filtri restano in alto e coprirebbero il conteggio: ci si ferma ai filtri
    (matchMedia("(min-width:900px)").matches ? $("filtri") : st).scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    st.focus({ preventScroll: true }); // chiude anche la tastiera del telefono
  };

  // ---- mappa (dati veri in mappa.js: coste e confini), disegno piatto e chiaro come i programmi CAI
  const B = M.bordi;
  const px = lon => (lon - B.lon0) * B.k * B.cos, py = lat => (B.lat1 - lat) * B.k;
  const porti = [...R.reduce((m, r) => {
    const p = m.get(r.luogo) || { luogo: r.luogo, lon: r.lon, lat: r.lat, mare: r.mare, n: 0 };
    p.n++; return m.set(r.luogo, p);
  }, new Map()).values()].filter(p => p.lon >= B.lon0).sort((a, b) => b.n - a.n);
  // etichetta verso il mare: a destra sull'Adriatico, a sinistra sul Tirreno; qualche porto vicino va spostato
  const ETICHETTE = { "Gaeta": [6, -20, "start"], "Sanremo": [-20, -18, "middle"] };
  // alto Adriatico: porti troppo vicini, cerchio con il numero di eventi spostato e linea fino al porto (lon, lat, lato del nome)
  const RICHIAMI = {
    "Chioggia": [12.68, 45.02, "d"], "Venezia": [12.78, 45.38, "d"],
    "Caorle": [12.5, 46.0, "s"], "Lignano Sabbiadoro": [12.95, 46.35, "s"],
    "Monfalcone": [14.25, 46.6, "d"], "Duino": [14.25, 46.28, "d"], "Portopiccolo Sistiana": [14.25, 45.96, "d"], "Trieste": [14.25, 45.64, "d"],
    // Golfo dei Poeti: sei porti in pochi chilometri, richiamati verso l'interno
    "Porto Venere": [9.05, 44.85, "s"], "Le Grazie": [9.22, 45.17, "s"], "La Spezia": [9.39, 45.49, "s"],
    "Lerici": [9.56, 45.81, "s"], "Ameglia": [9.73, 46.13, "s"], "Marina di Carrara": [9.9, 46.45, "s"],
  };
  const svg = $("mappa");
  svg.setAttribute("viewBox", `0 0 ${M.w} ${M.h}`);
  const f1 = v => v.toFixed(1);
  // nomi dei mari; sotto Tirreno e Adriatico il numero di regate (il Ligure conta nel Tirreno)
  const MARI = { "Mar Tirreno": R.filter(r => r.mare === "Tirreno").length, "Mar Adriatico": R.filter(r => r.mare === "Adriatico").length };
  const testo = (cls, m, an = "middle", r = 0, n = 0) => { const x = px(m.lon).toFixed(0), y = py(m.lat).toFixed(0);
    return `<text class="${cls}${n ? " grande" : ""}" x="${x}" y="${y}" text-anchor="${an}"${r ? ` transform="rotate(${r} ${x} ${y})"` : ""}>${esc(m.nome)}${n ? `<tspan class="quante" x="${x}" dy="24">${n} regate</tspan>` : ""}</text>`; };
  // posizione dei cerchi: quelli che si toccano si allontanano un poco, con una molla che li tiene vicini al porto
  porti.forEach(p => {
    p.ax = px(p.lon); p.ay = py(p.lat);
    const q = RICHIAMI[p.luogo];
    p.fisso = !!q; p.r = q ? 15 : 10.5 + Math.sqrt(p.n) * 1.6;
    p.cx = q ? px(q[0]) : p.ax; p.cy = q ? py(q[1]) : p.ay;
  });
  for (let giro = 0; giro < 300; giro++) {
    for (let i = 0; i < porti.length; i++) for (let j = i + 1; j < porti.length; j++) {
      const a = porti[i], b = porti[j];
      let vx = b.cx - a.cx, vy = b.cy - a.cy, d = Math.hypot(vx, vy);
      const min = a.r + b.r + 2;
      if (d >= min) continue;
      if (d < .01) { vx = 0; vy = 1; d = 1; }
      const spinta = (min - d) / d, wa = a.fisso ? 0 : b.fisso ? 1 : .5, wb = 1 - wa;
      if (!a.fisso) { a.cx -= vx * spinta * wa; a.cy -= vy * spinta * wa; }
      if (!b.fisso) { b.cx += vx * spinta * wb; b.cy += vy * spinta * wb; }
    }
    porti.forEach(p => { if (!p.fisso) { p.cx += (p.ax - p.cx) * .03; p.cy += (p.ay - p.cy) * .03; } });
  }
  svg.insertAdjacentHTML("beforeend",
    `<path class="m-est" d="${M.esteri}"/><path class="m-ita" d="${M.italia}"/><path class="m-reg" d="${M.regioni}"/>` +
    M.mari.map(m => testo("m-mare", m, "middle", m.r, MARI[m.nome])).join("") +
    porti.map(p => {
      const x = p.ax, y = p.ay, q = RICHIAMI[p.luogo];
      const intesta = `<g class="m-porto${q ? " richiamo" : ""}" tabindex="0" role="button" data-luogo="${esc(p.luogo)}" aria-label="${esc(p.luogo)}: ${p.n} ${p.n === 1 ? "evento" : "eventi"}"><title>${esc(p.luogo)}: ${p.n} ${p.n === 1 ? "evento" : "eventi"}</title>`;
      if (q) {
        const cx = px(q[0]), cy = py(q[1]), rc = 15, dx = q[2] === "d" ? rc + 7 : -(rc + 7);
        return intesta + `<path class="filo" d="M${f1(x)},${f1(y)}L${f1(cx)},${f1(cy)}"/><circle class="punto" cx="${f1(x)}" cy="${f1(y)}" r="3.5"/>` +
          `<circle cx="${f1(cx)}" cy="${f1(cy)}" r="${rc}"/><text class="num${p.n > 9 ? " due" : ""}" x="${f1(cx)}" y="${f1(cy + 5.5)}" text-anchor="middle">${p.n}</text>` +
          `<text x="${f1(cx + dx)}" y="${f1(cy + 6)}" text-anchor="${q[2] === "d" ? "start" : "end"}">${esc(p.luogo)}</text></g>`;
      }
      const r = p.r, cx = p.cx, cy = p.cy;
      const destra = p.mare === "Adriatico";
      const [dx, dy, an] = ETICHETTE[p.luogo] || [destra ? r + 7 : -(r + 8), 6, destra ? "start" : "end"];
      const lab = p.n >= 3 ? `<text x="${f1(cx + dx)}" y="${f1(cy + dy)}" text-anchor="${an}">${esc(p.luogo)}</text>` : "";
      // se il cerchio e' stato spostato per non coprire un vicino, una linea lo lega al porto
      const filo = Math.hypot(cx - x, cy - y) > r * .6 ? `<path class="filo" d="M${f1(x)},${f1(y)}L${f1(cx)},${f1(cy)}"/><circle class="punto" cx="${f1(x)}" cy="${f1(y)}" r="3"/>` : "";
      return intesta + filo + `<circle cx="${f1(cx)}" cy="${f1(cy)}" r="${f1(r)}"/><text class="num${p.n > 9 ? " due" : ""}" x="${f1(cx)}" y="${f1(cy + 5)}" text-anchor="middle">${p.n}</text>${lab}</g>`;
    }).join(""));
  const marca = () => {
    const vivi = new Set(visibili.map(r => r.luogo));
    svg.querySelectorAll(".m-porto").forEach(g => {
      g.classList.toggle("on", g.dataset.luogo === stato.luogo);
      g.classList.toggle("spento", !vivi.has(g.dataset.luogo));
    });
  };
  const scegliPorto = luogo => {
    stato.luogo = stato.luogo === luogo ? "" : luogo;
    disegna();
    $("calendario").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  };
  svg.addEventListener("click", e => { const g = e.target.closest(".m-porto"); if (g) scegliPorto(g.dataset.luogo); });
  svg.addEventListener("keydown", e => { const g = e.target.closest(".m-porto"); if (g && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); scegliPorto(g.dataset.luogo); } });

  // ---- scheda della regata
  const gcal = (r, [a, b]) => {
    const f = d => d.toISOString().slice(0, 10).replace(/-/g, "");
    const fine = giorno(b); fine.setDate(fine.getDate() + 1);
    const ini = giorno(a);
    const d = `${ini.getFullYear()}${String(ini.getMonth() + 1).padStart(2, "0")}${String(ini.getDate()).padStart(2, "0")}/${fine.getFullYear()}${String(fine.getMonth() + 1).padStart(2, "0")}${String(fine.getDate()).padStart(2, "0")}`;
    const p = new URLSearchParams({ action: "TEMPLATE", text: r.nome, dates: d, location: `${r.luogo}, ${r.regione}`, details: r.url ? `${r.fonte ? "Informazioni" : "Sito ufficiale"}: ${r.url}` : "" });
    return "https://calendar.google.com/calendar/render?" + p;
  };
  const ics = r => {
    const ymd = d => `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, "0")}${String(d.getDate()).padStart(2, "0")}`;
    const t = s => s.replace(/[\\;,]/g, m => "\\" + m);
    const ev = r.date.map(([a, b], i) => { const f = giorno(b); f.setDate(f.getDate() + 1);
      return ["BEGIN:VEVENT", `UID:${r.id}-${i}@regate.michelelonghi.it`, `DTSTAMP:${ymd(new Date())}T000000Z`,
        `DTSTART;VALUE=DATE:${ymd(giorno(a))}`, `DTEND;VALUE=DATE:${ymd(f)}`, `SUMMARY:${t(r.nome)}`,
        `LOCATION:${t(r.luogo + ", " + r.regione)}`, r.url ? `URL:${r.url}` : "", "END:VEVENT"].filter(Boolean).join("\r\n"); });
    return ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Segnale di avviso//IT", ...ev, "END:VCALENDAR"].join("\r\n");
  };
  const apri = id => {
    const r = R.find(x => x.id === id); if (!r) return;
    const t = tipoDi(r.tipo);
    const dom = r.url ? r.url.replace(/^https?:\/\/(www\.)?/, "").replace(/\/$/, "") : "";
    const dl = [
      ["Date 2027", r.confermata ? esc(testoDate(r.date)) : "Non ancora pubblicate dal circolo"],
      ["Edizione 2026", r.date2026.length ? esc(testoDate(r.date2026)) : ""],
      ["Porto", `${esc(r.luogo)}, ${esc(r.regione)}`],
      ["Mare", esc(r.mare)],
      ["Tipo", esc(t.t) + (r.dettaglio ? `<br><small>${esc(r.dettaglio)}</small>` : "")],
      ["Distanza", r.distanza ? esc(r.distanza) : "Non indicata"],
      ["Coeff. Classificazza", String(r.coeff ?? "").replace(".", ",")],
      ["Equipaggio", r.x2 ? "Prevista la classe double handed (X2)" : ""],
      ["Organizza", esc(r.organizza)],
    ].filter(([, v]) => v).map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("");
    const az = [
      r.url ? `<a class="bottone primo" href="${esc(r.url)}" target="_blank" rel="noopener">${r.fonte && dom.startsWith("leganavalelerici.it") ? "Calendario" : "Sito ufficiale"} (${esc(dom)})</a>` : "",
      ...(r.confermata ? r.date.map((d, i) => `<a class="bottone" href="${esc(gcal(r, d))}" target="_blank" rel="noopener">Aggiungi a Google Calendar${r.date.length > 1 ? ` (${i + 1})` : ""}</a>`) : []),
      r.confermata ? `<a class="bottone" href="data:text/calendar;charset=utf-8,${encodeURIComponent(ics(r))}" download="${esc(r.id)}.ics">Scarica .ics</a>` : "",
      `<button type="button" class="bottone" id="copia">Copia il link</button>`,
    ].join("");
    const ris = risultato(r), uff = ufficiale(r), doc = DOC[r.id];
    const blocco = ris || uff ? `<section class="sk-ris"><h3>Edizione ${ris ? ris.anno : uff.anno}${vinto(ris) || uff ? " conclusa: i risultati" : ""}</h3>${ris ? `<dl>${[
        ["Vincitore in tempo compensato", ris.compensato], ["Line honours", ris.reale], ["Nota", ris.nota]].filter(([, v]) => v).map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join("")}</dl>${(ris.classi || []).length ? `<h4>Vincitori di classe</h4><dl class="classi">${ris.classi.map(([c, v]) => `<dt>${esc(c)}</dt><dd>${esc(v)}</dd>`).join("")}</dl>` : ""}` : ""}
        <div class="azioni">${uff ? `<a class="bottone primo" href="${esc(uff.url)}" target="_blank" rel="noopener">Classifica ufficiale (Racing Rules of Sailing)</a>` : ""}${ris ? `<a class="bottone" href="${esc(ris.link)}" target="_blank" rel="noopener">${uff ? "Resoconto" : vinto(ris) ? "Classifica e resoconto" : "Notizia"} (${esc(ris.fonte)})</a>` : ""}</div></section>`
      : finita(r.date2026) ? `<p class="sk-nonris">Edizione 2026 conclusa. I risultati non sono ancora in archivio: li trovi sul sito ufficiale.</p>` : "";
    $("sk").innerHTML = `<div class="sk-testa"><h2 id="sk-nome">${esc(r.nome)}</h2><p>${r.confermata ? esc(testoDate(r.date)) + " 2027" + (finita(r.date) ? ", conclusa" : "") : "Data 2027 da confermare"}</p></div>
      <div class="sk-corpo">${blocco}<dl>${dl}</dl>${doc ? `<section class="sk-doc"><h3>Documenti ufficiali dell'edizione ${doc.anno}</h3><ul>${[
        doc.bando ? `<li><a href="${RRS}/documents/${doc.bando}" target="_blank" rel="noopener">Bando di regata</a></li>` : "",
        doc.istruzioni ? `<li><a href="${RRS}/documents/${doc.istruzioni}" target="_blank" rel="noopener">Istruzioni di regata</a></li>` : "",
        `<li><a href="${RRS}/documents/${doc.evento}/event" target="_blank" rel="noopener">Tutti i documenti e i comunicati</a></li>`].join("")}</ul><small>Su Racing Rules of Sailing, la piattaforma dove il circolo pubblica l'albo ufficiale.</small></section>` : ""}<div class="azioni">${az}</div>
      <p class="avviso">${r.fonte ? `Data presa dal calendario 2027 della ${esc(r.fonte)}, non dal sito dell'organizzatore. Verificala sul bando della regata.` : r.confermata ? "Data presa dal sito ufficiale. Il bando della regata resta il riferimento." : "Appena il circolo pubblica le date 2027 le aggiungiamo qui."}</p></div>`;
    $("copia").addEventListener("click", async e => {
      const url = location.href.split("#")[0] + "#r-" + r.id;
      try { await navigator.clipboard.writeText(url); e.target.textContent = "Link copiato"; }
      catch (err) { e.target.textContent = url; }
    });
    if (!$("scheda").open) $("scheda").showModal();
    if (location.hash !== "#r-" + r.id) history.replaceState(null, "", "#r-" + r.id);
  };
  $("scheda").addEventListener("close", () => { if (location.hash.startsWith("#r-")) history.replaceState(null, "", location.pathname + location.search); });
  $("scheda").addEventListener("click", e => { if (e.target === $("scheda")) $("scheda").close(); });
  $("lista").addEventListener("click", e => {
    if (e.target.closest("[data-azzera]")) return azzera();
    // il nome e' un link alla pagina della regata (per i motori di ricerca): il clic normale apre la scheda
    const a = e.target.closest("a");
    if (a && (!a.matches(".r-nome") || e.ctrlKey || e.metaKey || e.shiftKey)) return;
    if (a) e.preventDefault();
    const li = e.target.closest("[data-id]"); if (li) apri(li.dataset.id);
  });
  const daHash = () => { const h = location.hash.slice(1); if (h.startsWith("r-")) apri(h.slice(2)); };
  addEventListener("hashchange", daHash);

  // ---- eventi
  $("filtri").addEventListener("change", leggi);
  $("gruppi").addEventListener("change", leggi);
  $("filtri").addEventListener("submit", e => e.preventDefault());
  $("q").addEventListener("input", leggi);
  const togliFiltri = () => { $("filtri").reset(); TIPI.forEach(t => { $("t-" + t.k).checked = false; }); stato.luogo = ""; leggi(); };
  const azzera = () => { $("q").value = ""; togliFiltri(); };
  $("f-cerca").addEventListener("submit", e => { e.preventDefault(); leggi(); if (stato.q) aiRisultati(); });
  $("q-esito").addEventListener("click", e => {
    if (e.target.closest("[data-vai]")) return aiRisultati();
    if (e.target.closest("[data-togli-filtri]")) { togliFiltri(); return $("q").focus(); }
    const a = e.target.closest("[data-id]");
    if (a && !(e.ctrlKey || e.metaKey || e.shiftKey)) { e.preventDefault(); apri(a.dataset.id); }
  });
  $("azzera").addEventListener("click", azzera);
  $("luogo-attivo").addEventListener("click", e => { if (e.target.id === "via-luogo") { stato.luogo = ""; disegna(); } });
  // I moduli passano da uno script Google che li manda per email alla redazione
  const MODULI_URL = "https://script.google.com/macros/s/AKfycbwicKLtZicLcQImWFijgC9bRij_nrZWcqKWpWzP-WoPrXXUAKrudj0PGTVhSierNpDzsA/exec";
  const modulo = (f, out, dati, grazie) => {
    const bottone = $(f).querySelector("button[type=submit]");
    $(f).addEventListener("submit", async e => {
      e.preventDefault();
      if (bottone.disabled) return;
      bottone.disabled = true; $(out).textContent = "Invio in corso…";
      try {
        const r = await fetch(MODULI_URL, { method: "POST", body: new URLSearchParams(dati()), signal: AbortSignal.timeout(30000) });
        if (!(await r.json()).ok) throw new Error("rifiutato");
        $(f).reset(); $(out).textContent = grazie;
      } catch {
        $(out).textContent = "Invio non riuscito. Quello che hai scritto è ancora qui: riprova tra qualche minuto.";
      } finally { bottone.disabled = false; }
    });
  };
  const v = id => $(id).value.trim();
  modulo("f-segnala", "s-esito", () => ({ modulo: "regata", nome: v("s-nome"), circolo: v("s-circolo"), porto: v("s-porto"), date: v("s-date"), sito: v("s-sito"), email: v("s-email"), azienda: v("s-azienda") }),
    "Grazie, abbiamo ricevuto la regata.");
  modulo("f-news", "n-esito", () => ({ modulo: "newsletter", nome: v("n-nome"), email: v("n-email"), consenso: $("n-consenso").checked ? "sì" : "", azienda: v("n-azienda") }),
    "Grazie, abbiamo ricevuto la tua richiesta.");

  // torna in cima: senza JavaScript e' un link a "#"; qui lo scorrimento e' morbido e il fuoco torna alla testata
  document.querySelector(".su a").addEventListener("click", e => {
    e.preventDefault();
    scrollTo({ top: 0, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    document.querySelector(".marchio").focus({ preventScroll: true });
  });

  // ---- intestazione
  $("n-tot").textContent = R.length;
  $("n-conf").textContent = R.filter(r => r.confermata).length;
  if (META.controllo) $("controllo").textContent = META.controllo;
  const prossime = R.filter(r => r.confermata).flatMap(r => r.date.slice(0, 1).map(d => ({ r, d })))
    .filter(x => giorno(x.d[1]) >= oggi).sort((a, b) => giorno(a.d[0]) - giorno(b.d[0])).slice(0, 5);
  $("prossime").innerHTML = prossime.map(({ r, d }) =>
    `<li><time datetime="${esc(d[0])}">${esc(intervallo(d))} 2027</time><a href="#r-${esc(r.id)}">${esc(r.nome)}</a></li>`).join("");

  // batimetriche di sfondo: curve di livello di un fondale inventato (rumore + marching squares)
  const fondale = (scura, seme) => {
    const W = 1400, H = 900, S = 10, c = document.createElement("canvas");
    c.width = W; c.height = H;
    const x = c.getContext("2d"); if (!x) return "";
    let a = seme; const rnd = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    const ottave = [[180, 1], [90, .45], [45, .2]].map(([p, amp]) => {
      const gw = Math.ceil(W / p) + 2, gh = Math.ceil(H / p) + 2, g = Array.from({ length: gw * gh }, rnd);
      return { p, amp, gw, g };
    });
    const liscia = t => t * t * (3 - 2 * t);
    const val = (px, py) => ottave.reduce((s, o) => {
      const fx = px / o.p, fy = py / o.p, ix = Math.floor(fx), iy = Math.floor(fy), tx = liscia(fx - ix), ty = liscia(fy - iy);
      const v = (i, j) => o.g[(iy + j) * o.gw + ix + i];
      return s + o.amp * ((v(0, 0) * (1 - tx) + v(1, 0) * tx) * (1 - ty) + (v(0, 1) * (1 - tx) + v(1, 1) * tx) * ty);
    }, 0);
    const cw = W / S + 1, ch = H / S + 1, z = new Float32Array(cw * ch);
    for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) z[j * cw + i] = val(i * S, j * S);
    x.strokeStyle = scura ? "rgba(255,255,255,.07)" : "rgba(19,48,74,.10)";
    x.lineWidth = 1.3; x.lineCap = "round"; x.beginPath();
    for (let L = .3; L < 1.6; L += .065) for (let j = 0; j < ch - 1; j++) for (let i = 0; i < cw - 1; i++) {
      const q = [z[j * cw + i], z[j * cw + i + 1], z[(j + 1) * cw + i + 1], z[(j + 1) * cw + i]];
      const k = (q[0] > L) | (q[1] > L) << 1 | (q[2] > L) << 2 | (q[3] > L) << 3;
      if (k === 0 || k === 15) continue;
      const X = i * S, Y = j * S, f = (u, v) => (L - u) / (v - u);
      const e = [[X + S * f(q[0], q[1]), Y], [X + S, Y + S * f(q[1], q[2])], [X + S * f(q[3], q[2]), Y + S], [X, Y + S * f(q[0], q[3])]];
      const seg = { 1: [[3, 0]], 2: [[0, 1]], 3: [[3, 1]], 4: [[1, 2]], 5: [[3, 0], [1, 2]], 6: [[0, 2]], 7: [[3, 2]], 8: [[2, 3]], 9: [[0, 2]], 10: [[0, 1], [2, 3]], 11: [[1, 2]], 12: [[1, 3]], 13: [[0, 1]], 14: [[0, 3]] }[k];
      for (const [m, n] of seg) { x.moveTo(...e[m]); x.lineTo(...e[n]); }
    }
    x.stroke();
    try { return `url(${c.toDataURL("image/png")})`; } catch (err) { return ""; }
  };
  const sfondi = { scura: fondale(true, 7), chiara: fondale(false, 19) };
  document.querySelectorAll(".batimetria").forEach(el =>
    el.style.setProperty("--bati", sfondi[el.classList.contains("scura") ? "scura" : "chiara"] || "none"));

  // filtri ricordati (solo comodità di chi guarda)
  try {
    const s = JSON.parse(localStorage.getItem("regate-filtri") || "null");
    if (s) {
      (s.gruppi === 2027 ? s.tipi || [] : []).forEach(k => { const el = $("t-" + k); if (el) el.checked = true; });
      const m = document.querySelector(`input[name="mare"][value="${CSS.escape(s.mare || "")}"]`); if (m) m.checked = true;
      if (regioni.includes(s.regione)) $("regione").value = s.regione;
      $("dist").value = s.dist || ""; $("conf").checked = !!s.conf; $("x2").checked = !!s.x2; $("ris").checked = !!s.ris;
    }
  } catch (e) {}
  leggi();
  daHash();

  addEventListener("claude:export", e => e.detail.setRows("#lista", visibili.map(r => ({
    Regata: r.nome, "Date 2027": r.confermata ? testoDate(r.date) : "da confermare", "Edizione 2026": testoDate(r.date2026),
    Porto: r.luogo, Regione: r.regione, Mare: r.mare, Tipo: tipoDi(r.tipo).t, Distanza: r.distanza, X2: r.x2 ? "sì" : "", "Vincitore ultima edizione": risultato(r) ? vincitore(risultato(r)) || diClasse(risultato(r)) : "", "Sito ufficiale": r.url,
  }))));
}
