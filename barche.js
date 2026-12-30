// Ricerca per barca e Classificazza della stagione, dai dati di classifiche.js.
(() => {
  const D = window.CLASSIFICHE;
  if (!D) return;
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const $ = id => document.getElementById(id);
  const norma = s => String(s).toUpperCase().normalize("NFD").replace(/[^A-Z0-9]/g, "");
  const cifre = v => v.replace(/\D/g, "") || norma(v);
  const MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"];
  const data = d => { const [a, m, g] = d.split("-"); return `${+g} ${MESI[m - 1]} ${a}`; };
  const doc = id => `https://www.racingrulesofsailing.org/documents/${id}`;
  const REG = Object.fromEntries(D.regate.map(r => [r.id, r]));

  // tutte le righe, raggruppate per barca
  const barche = new Map();
  for (const r of D.regate) for (const g of r.gruppi) for (const [pos, vel, nome, cl, mod, arm, club, prove, stato, ch] of g.righe) {
    const k = (r.epoca ? "epoca " : "") + ch;
    if (!barche.has(k)) barche.set(k, { nome, vel, mod, arm, club, cerca: "", righe: [] });
    const b = barche.get(k);
    b.cerca += ` ${norma(nome)} ${norma(vel)} ${cifre(vel)}`;
    b.vel ||= vel; b.mod ||= mod; b.arm ||= arm; b.club ||= club;
    b.righe.push({ r, g, pos, n: g.righe.length, cl, prove, stato });
  }
  const tutte = [...barche.values()];

  const posizione = x => x.stato === "DNC" || x.pos == null ? "non partita"
    : x.stato === "DNS" ? "non partita" : x.stato ? "ritirata" : `${x.pos}ª su ${x.n}`;

  const scheda = b => `<article class="barca">
    <header><h4>${esc(b.nome)}</h4><p>${esc([b.vel, b.mod, b.club].filter(Boolean).join(", "))}</p></header>
    <ul>${b.righe.sort((a, c) => a.r.data.localeCompare(c.r.data)).map(x => `<li>
      <time datetime="${x.r.data}">${data(x.r.data)}</time>
      <span class="reg">${esc(x.r.titolo)}<small>${esc(x.g.nome)}${x.prove ? `, prove ${esc(x.prove)}` : ""}${x.g.calcolata ? ", somma delle prove calcolata da noi" : ""}${x.r.provvisoria ? ", classifica provvisoria" : ""}</small></span>
      <b class="${x.stato || x.pos == null ? "fuori" : x.pos === 1 ? "primo" : ""}">${posizione(x)}</b>
      <a href="${doc(x.g.doc || x.r.doc)}" target="_blank" rel="noopener">Classifica ufficiale<span class="nascosto"> di ${esc(x.r.titolo)} (PDF)</span></a>
    </li>`).join("")}</ul></article>`;

  $("barche-vuota").hidden = tutte.length > 0;
  $("barche-cerca").hidden = !tutte.length;
  const campo = $("cerca-barca"), esiti = $("esiti-barca");
  const cerca = () => {
    const q = norma(campo.value);
    if (q.length < 2) { esiti.innerHTML = ""; return; }
    const trovate = tutte.filter(b => b.cerca.includes(q)).sort((a, c) => (norma(a.nome).startsWith(q) ? 0 : 1) - (norma(c.nome).startsWith(q) ? 0 : 1) || a.nome.localeCompare(c.nome));
    esiti.innerHTML = trovate.length
      ? `<p class="conta">${trovate.length === 1 ? "1 barca" : `${trovate.length} barche`}</p>` + trovate.slice(0, 12).map(scheda).join("")
        + (trovate.length > 12 ? `<p class="conta">Ne mostro 12: scrivi qualche lettera in più.</p>` : "")
      : `<p class="conta">Nessuna barca con questo nome nelle ${D.regate.length} regate con la classifica. Prova con il numero velico, senza spazi.</p>`;
  };
  campo.addEventListener("input", cerca);
  const vai = nome => { campo.value = nome; cerca(); campo.scrollIntoView({ block: "start", behavior: "smooth" }); };

  // tre barche per iniziare: quelle con più regate
  $("suggerite").innerHTML = "Per esempio " + [...tutte].sort((a, c) => c.righe.length - a.righe.length).slice(0, 3)
    .map(b => `<button type="button" class="testo" data-barca="${esc(b.nome)}">${esc(b.nome)}</button>`).join(", ");
  $("suggerite").addEventListener("click", e => { const t = e.target.closest("[data-barca]"); if (t) vai(t.dataset.barca); });

  // Classificazza
  const num = n => n.toLocaleString("it-IT", { maximumFractionDigits: 2 });
  const STELLA = `<span class="adesivo"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 0l3 9 9 3-9 3-3 9-3-9-9-3 9-3z"/></svg>Adesivo</span>`;
  let quale = "altura", aperta = false;
  const lista = $("cl-lista"), bottone = $("cl-tutte");
  const vuota = !Object.values(D.classifica).some(c => c.some(b => b.punti > 0));
  $("cl-vuota").hidden = !vuota;
  $("cl-tipo").hidden = vuota;
  const disegna = () => {
    const v = D.classifica[quale].filter(b => b.punti > 0);
    let pos = 0, prec = null;
    lista.innerHTML = v.map((b, i) => {
      pos = b.punti === prec ? pos : i + 1; prec = b.punti;
      if (!aperta && i >= 10) return "";
      const reg = b.regate.map(([id, p, n, pt]) => `${REG[id].titolo.replace(/ \(.*\)/, "")}: ${p ? `${p}ª su ${n}` : "non partita o ritirata"}, ${pt === 1 ? "1 punto" : `${num(pt)} punti`}`).join("; ");
      return `<li><span class="pos">${pos}</span>
        <span class="nome"><button type="button" class="testo" data-barca="${esc(b.barca)}">${esc(b.barca)}</button><small>${esc(b.velico)}${b.velico ? ", " : ""}${b.regate.length === 1 ? "1 regata" : `${b.regate.length} regate`}</small>${b.punti >= D.adesivo ? STELLA : ""}</span>
        <span class="punti" title="${esc(reg)}">${num(b.punti)}<small> ${b.punti === 1 ? "punto" : "punti"}</small></span></li>`;
    }).join("");
    bottone.hidden = v.length <= 10;
    bottone.textContent = aperta ? "Mostra solo le prime 10" : `Mostra tutte (${v.length})`;
  };
  document.querySelectorAll('input[name="cl"]').forEach(i => i.addEventListener("change", () => { quale = i.value; disegna(); }));
  bottone.addEventListener("click", () => { aperta = !aperta; disegna(); });
  lista.addEventListener("click", e => { const t = e.target.closest("[data-barca]"); if (t) vai(t.dataset.barca); });
  disegna();
})();
