"""Scrive nell'HTML i dati che il sito carica con JavaScript, per i motori di ricerca e le chat IA.

Uso: python pagine_build.py      (sempre per ultimo, dopo build.py, risultati_build.py e classifiche_build.py)
Legge regate.js, risultati.js e CNAME. Scrive:
  index.html     elenco delle regate, prossime regate e numeri, tra i segni <!-- statico:... -->
                 (nel browser app.js li sostituisce con la versione interattiva)
  regate/*.html  una pagina per regata; quelle di regate tolte dal foglio si cancellano
  domande.html   risposte brevi, con i numeri presi dai dati
  sitemap.xml, robots.txt e gli indirizzi canonici delle pagine scritte a mano
L'indirizzo del sito viene da CNAME: quando cambia il dominio basta rilanciare questo programma.
"""
import json, re
from datetime import date
from html import escape
from pathlib import Path

QUI = Path(__file__).parent
SITO = "https://" + (QUI / "CNAME").read_text(encoding="utf-8").strip()
ANNO = 2027
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]
# gruppi, nomi e colori si leggono da app.js, cosi' restano uguali a quelli del calendario
TIPI = {k: (nome, colore) for k, nome, colore in
        re.findall(r'\{ k: "([^"]+)", t: "([^"]+)", c: "([^"]+)"', (QUI / "app.js").read_text(encoding="utf-8"))}
RRS = "https://www.racingrulesofsailing.org"
A_MANO = ["index.html", "regolamento.html", "privacy.html"]
e = lambda s: escape(str(s or ""), quote=True)


def leggi(file, nome):
    t = (QUI / file).read_text(encoding="utf-8")
    return json.JSONDecoder().raw_decode(t, t.index(f"window.{nome} = ") + len(f"window.{nome} = "))[0]


R, META = leggi("regate.js", "REGATE"), leggi("regate.js", "REGATE_META")
RIS, DOC = leggi("risultati.js", "RISULTATI"), leggi("risultati.js", "DOCUMENTI")
INDICE = (QUI / "index.html").read_text(encoding="utf-8")
VERSIONE = re.search(r"style\.css\?v=(\d+)", INDICE)[1]
CONTATORE = re.search(r"<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->", INDICE, re.S)[0]


def intervallo(d):
    a, b = map(date.fromisoformat, d)
    if a == b:
        return f"{a.day} {MESI[a.month - 1]}"
    if a.month == b.month:
        return f"{a.day}-{b.day} {MESI[a.month - 1]}"
    return f"{a.day} {MESI[a.month - 1]} - {b.day} {MESI[b.month - 1]}"


testo_date = lambda dd: "; ".join(map(intervallo, dd))
dove = lambda r: r["luogo"] if r["regione"] == "Francia" and "Francia" in r["luogo"] else f"{r['luogo']}, {r['regione']}"
# "Barcolana 2027", ma "Campionato del Golfo di Gaeta 2026/27" resta com'e'
con_anno = lambda r: r["nome"] if re.search(r"20\d\d", r["nome"]) else f"{r['nome']} {ANNO}"


def quando(r):
    if r["confermata"]:
        return f"{testo_date(r['date'])} {ANNO}"
    return "data 2027 da confermare" + (f" (nel 2026: {testo_date(r['date2026'])})" if r["date2026"] else "")


def provenienza(r):
    if not r["confermata"]:
        return "La data 2027 non è ancora uscita. Il periodo del 2026 è solo un riferimento." if r["date2026"] else "La data 2027 non è ancora uscita."
    if r["fonte"]:
        return f"Data presa da: {r['fonte']}, non dal sito dell'organizzatore. Verificala sul bando della regata."
    return "Data presa dal sito ufficiale. Il bando della regata resta il riferimento."


def pagina(percorso, titolo, descrizione, corpo, dati=None):
    su = "../" * percorso.count("/")
    ld = f'\n<script type="application/ld+json">{json.dumps(dati, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>' if dati else ""
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titolo)} · Segnale di avviso</title>
<meta name="description" content="{e(descrizione)}">
<link rel="canonical" href="{SITO}/{percorso}">
<meta property="og:site_name" content="Segnale di avviso">
<meta property="og:title" content="{e(titolo)}">
<meta property="og:description" content="{e(descrizione)}">
<meta property="og:url" content="{SITO}/{percorso}">
<link rel="stylesheet" href="{su}fonts.css?v={VERSIONE}">
<link rel="stylesheet" href="{su}style.css?v={VERSIONE}">{ld}
</head>
<body class="pagina-testo">
<!-- Generata da pagine_build.py. Non modificare a mano. -->
<header class="barra fissa">
  <a class="marchio" href="{su}index.html" aria-label="Segnale di avviso, torna alla pagina iniziale">
    <svg viewBox="0 0 30 22" aria-hidden="true"><rect width="30" height="22" fill="#0e60c6"/><rect x="9" y="6" width="12" height="10" fill="#fff"/></svg>
    <span>Segnale di avviso</span>
  </a>
  <nav class="scroll" aria-label="Sezioni">
    <a href="{su}index.html#calendario">Calendario</a>
    <a href="{su}index.html#barche">Cerca una barca</a>
  </nav>
</header>

<main class="informativa">
{corpo}
</main>

<footer class="piede batimetria scura">
  <p class="piede-marchio">Segnale di avviso</p>
  <p>Il calendario delle regate e veleggiate in Italia. Ultimo controllo delle date: {META['controllo']}.</p>
</footer>

<div class="su"><a href="#" aria-label="Torna in cima" title="Torna in cima"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M12 20V5M5 12l7-7 7 7" fill="none" stroke="currentColor" stroke-width="2"/></svg></a></div>

{CONTATORE}
</body>
</html>
"""


def evento(r):
    def uno(d):
        return {"@type": "SportsEvent", "name": con_anno(r), "sport": "Vela", "startDate": d[0], "endDate": d[1],
                "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
                "location": {"@type": "Place", "name": r["luogo"],
                             "address": {"@type": "PostalAddress", "addressLocality": r["luogo"], "addressRegion": r["regione"],
                                         "addressCountry": "FR" if r["regione"] == "Francia" else "IT"},
                             "geo": {"@type": "GeoCoordinates", "latitude": r["lat"], "longitude": r["lon"]}},
                **({"organizer": {"@type": "Organization", "name": r["organizza"]}} if r["organizza"] else {}),
                "url": f"{SITO}/regate/{r['id']}.html", **({"sameAs": r["url"]} if r["url"] else {})}
    if not r["confermata"]:
        return None
    if len(r["date"]) == 1:
        return {"@context": "https://schema.org", **uno(r["date"][0])}
    return {"@context": "https://schema.org", **uno([r["date"][0][0], r["date"][-1][1]]), "subEvent": [uno(d) for d in r["date"]]}


def scheda(r):
    voci = [(f"Date {ANNO}", testo_date(r["date"]) if r["confermata"] else "Da confermare"),
            ("Edizione 2026", testo_date(r["date2026"])), ("Porto", dove(r)), ("Mare", r["mare"]),
            ("Tipo", TIPI[r["tipo"]][0] + (f" ({r['dettaglio']})" if r.get("dettaglio") else "")),
            ("Distanza", r["distanza"] or "Non indicata"),
            ("Coeff. Classificazza", str(r["coeff"]).removesuffix(".0").replace(".", ",")),
            ("Equipaggio", "Prevista la classe double handed (X2)" if r["x2"] else ""), ("Organizza", r["organizza"])]
    tab = "".join(f'<tr><th scope="row">{k}</th><td>{e(v)}</td></tr>' for k, v in voci if v)
    corpo = [f"  <h1>{e(con_anno(r))}</h1>",
             f"  <p><strong>{e(quando(r)[0].upper() + quando(r)[1:])}</strong>, {e(dove(r))}.</p>",
             f"  <table class=\"voci\"><tbody>{tab}</tbody></table>", f"  <p>{e(provenienza(r))}</p>"]
    link = [f'<li><a href="../index.html#r-{r["id"]}">Apri la scheda nel calendario</a>, con i link per aggiungerla alla tua agenda</li>']
    if r["url"]:
        link.insert(0, f'<li><a href="{e(r["url"])}" rel="noopener">{"Calendario" if "leganavalelerici.it" in r["url"] and r["fonte"] else "Sito ufficiale"}</a></li>')
    corpo.append(f"  <ul>{''.join(link)}</ul>")
    ris = max(RIS.get(r["id"], []), key=lambda x: x["anno"], default=None)
    if ris:
        righe = [(k, ris.get(c)) for k, c in (("Vincitore in tempo compensato", "compensato"), ("Line honours", "reale"), ("Nota", "nota"))]
        righe += [(f"Primo in {c}", v) for c, v in ris.get("classi") or []]
        corpo.append(f"  <h2>Risultati {ris['anno']}</h2>\n  <table class=\"voci\"><tbody>" +
                     "".join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k, v in righe if v) +
                     f"</tbody></table>\n  <p>Fonte: <a href=\"{e(ris['link'])}\" rel=\"noopener\">{e(ris['fonte'])}</a></p>")
    d = DOC.get(r["id"])
    if d:
        v = [(f"{RRS}/documents/{d[k]}", t) for k, t in (("bando", "Bando di regata"), ("istruzioni", "Istruzioni di regata"), ("classifica", "Classifica ufficiale")) if d.get(k)]
        v.append((f"{RRS}/documents/{d['evento']}/event", "Tutti i documenti e i comunicati"))
        corpo.append(f"  <h2>Documenti ufficiali {d['anno']}</h2>\n  <ul>" + "".join(f'<li><a href="{u}" rel="noopener">{t}</a></li>' for u, t in v) + "</ul>")
    i = R.index(r)
    vicine = sorted((x for x in R if x["regione"] == r["regione"] and x is not r), key=lambda x: abs(R.index(x) - i))[:6]
    if vicine:
        corpo.append(f"  <h2>Altre regate: {e(r['regione'])}</h2>\n  <ul>" + "".join(
            f'<li><a href="{x["id"]}.html">{e(x["nome"])}</a>, {e(x["luogo"])}, {e(quando(x))}</li>' for x in sorted(vicine, key=R.index)) + "</ul>")
    corpo.append('  <p class="torna"><a href="../index.html#calendario">Tutte le regate del calendario</a></p>')
    descr = f"{con_anno(r)}: {quando(r)}, {dove(r)}. " + (f"Distanza: {r['distanza']}. " if r["distanza"] else "") + \
            ("Con i risultati 2026 e i link ufficiali." if ris and (ris.get("compensato") or ris.get("reale") or ris.get("classi")) else "Dettagli e link ufficiali.")
    return pagina(f"regate/{r['id']}.html", f"{con_anno(r)}: date e informazioni", descr, "\n".join(corpo), evento(r))


def riga(r):
    nome, colore = TIPI[r["tipo"]]
    return (f'<li class="r"><div class="tessera{"" if r["confermata"] else " attesa"}"><small>{ANNO}</small></div>'
            f'<div><span class="r-cat" style="--c:{colore}"><i></i>{e(nome)}</span> '
            f'<a class="r-nome" href="regate/{r["id"]}.html">{e(r["nome"])}</a> '
            f'<span class="r-luogo"><em>{e(r["luogo"])}</em>, {e(r["regione"])}, {e(r["mare"])}. {e(quando(r)[0].upper() + quando(r)[1:])}</span></div>'
            f'<div class="r-tag">{e(r["distanza"])}</div></li>')


def elenco():
    out = []
    for i, m in enumerate(MESI):
        rr = [r for r in R if r["mese"] == i + 1]
        if rr:
            out.append(f'<section class="mese"><h3>{m.capitalize()} <small>{len(rr)} {"evento" if len(rr) == 1 else "eventi"}</small></h3>\n<ul class="righe">\n' +
                       "\n".join(map(riga, rr)) + "\n</ul></section>")
    return "\n".join(out)


def domande():
    conf = [r for r in R if r["confermata"]]
    lega = lambda r: f'<a href="regate/{r["id"]}.html">{e(r["nome"])}</a>'
    lista = lambda rr: "<ul>" + "".join(f"<li>{lega(r)}, {e(dove(r))}: {e(quando(r))}" + (f", {e(r['distanza'])}" if r["distanza"] else "") + "</li>" for r in rr) + "</ul>"
    per_regione = sorted({r["regione"] for r in R} - {"Francia"}, key=lambda g: -sum(r["regione"] == g for r in R))
    lunghe = sorted((r for r in R if (r["mn"] or 0) >= 150), key=lambda r: -r["mn"])
    noti = [r for r in R if r["id"] in ("barcolana", "151-miglia-cetilar", "loro-piana-giraglia")]
    assert len(noti) == 3, "id cambiati per Barcolana, 151 Miglia o Giraglia: correggi domande()"
    n = lambda k: sum(r["tipo"] == k for r in R)
    qa = [(f"Quante regate ci sono nel calendario {ANNO}?", f"<p>{len(R)} eventi tra regate e veleggiate. Per {len(conf)} la data {ANNO} è già uscita, per gli altri {len(R) - len(conf)} è da confermare.</p>"),
          (f"Quando si corrono Barcolana, Giraglia e 151 Miglia nel {ANNO}?", lista(noti) + "".join(f"<p>{lega(r)}: {e(provenienza(r)[0].lower() + provenienza(r)[1:])}</p>" for r in noti if r["fonte"])),
          ("Quali sono le regate più lunghe?", f"<p>Quelle di almeno 150 miglia, dalla più lunga:</p>{lista(lunghe)}"),
          ("Quali regate si possono fare in due (X2)?", f"<p>Nel calendario {sum(r['x2'] for r in R)} eventi prevedono la classe double handed, cioè due persone a bordo. Nel calendario c'è un filtro apposta.</p>"),
          ("Quante veleggiate ci sono?", f"<p>{n('veleggiata')}. Tutti gli eventi, per tipo:</p><ul>" + "".join(f"<li>{e(nome)}: {n(k)}</li>" for k, (nome, _) in TIPI.items() if n(k)) + "</ul>"),
          ("In quali regioni si corre?", "<ul>" + "".join(f"<li>{e(g)}: {sum(r['regione'] == g for r in R)}</li>" for g in per_regione) + "</ul>"),
          ("Da dove vengono le date?", "<p>Dai siti ufficiali dei circoli e dai calendari FIV e UVAI. Quando la data non viene dall'organizzatore, la pagina della regata lo dice. Prima di partire controlla sempre il bando.</p>"),
          ("Che cosa resta fuori?", "<p>Le derive, gli Optimist e le regate riservate a una sola classe.</p>"),
          ("Che cos'è il segnale di avviso?", "<p>È il segnale che apre la procedura di partenza di una regata, di solito cinque minuti prima del via.</p>")]
    corpo = f"  <h1>Domande sulle regate {ANNO}</h1>\n" + "\n".join(f"  <h2>{q}</h2>\n  {a}" for q, a in qa) + \
            '\n  <p class="torna"><a href="index.html#calendario">Vai al calendario</a></p>'
    return pagina("domande.html", f"Regate e veleggiate {ANNO} in Italia: domande e risposte",
                  f"Quante regate ci sono nel {ANNO}, quando si corrono Barcolana, Giraglia e 151 Miglia, quali sono le più lunghe e da dove vengono le date.", corpo)


def segna(t, nome, nuovo):
    t, n = re.subn(rf"(<!-- statico:{nome} -->).*?(<!-- /statico:{nome} -->)", lambda m: m[1] + nuovo + m[2], t, flags=re.S)
    if n != 1:
        raise SystemExit(f"index.html: segno statico:{nome} trovato {n} volte")
    return t


def main():
    cart = QUI / "regate"
    cart.mkdir(exist_ok=True)
    nuovi = {f"{r['id']}.html" for r in R}
    for f in cart.glob("*.html"):
        if f.name not in nuovi:
            f.unlink()
            print("tolta:", f.name)
    for r in R:
        (cart / f"{r['id']}.html").write_text(scheda(r), encoding="utf-8")
    (QUI / "domande.html").write_text(domande(), encoding="utf-8")

    oggi = date.today().isoformat()
    pross = sorted((r for r in R if r["confermata"] and r["date"][0][1] >= oggi), key=lambda r: r["date"][0][0])[:5]
    t = segna(INDICE, "elenco", "\n" + elenco() + "\n")
    t = segna(t, "prossime", "".join(f'<li><time datetime="{r["date"][0][0]}">{e(intervallo(r["date"][0]))} {ANNO}</time><a href="regate/{r["id"]}.html">{e(r["nome"])}</a></li>' for r in pross))
    for k, v in (("n-tot", len(R)), ("n-conf", META["confermate"])):
        t = re.sub(rf'(<b id="{k}">)\d+', rf"\g<1>{v}", t)
    t = re.sub(r'(<span id="controllo">)[^<]*', rf"\g<1>{META['controllo']}", t)
    (QUI / "index.html").write_text(t, encoding="utf-8")
    for f in A_MANO:
        p = QUI / f
        t, n = re.subn(r'(<link rel="canonical" href=")[^"]*', rf"\g<1>{SITO}/{'' if f == 'index.html' else f}", p.read_text(encoding="utf-8"))
        if n != 1:
            raise SystemExit(f"{f}: manca il link canonical")
        t = re.sub(r'(<meta property="og:url" content=")[^"]*', rf"\g<1>{SITO}/", t)
        p.write_text(t, encoding="utf-8")
    url = ["", "domande.html", "regolamento.html", "privacy.html"] + [f"regate/{r['id']}.html" for r in R]
    (QUI / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                     "".join(f"<url><loc>{SITO}/{u}</loc></url>\n" for u in url) + "</urlset>\n", encoding="utf-8")
    (QUI / "robots.txt").write_text(f"# Tutti i crawler sono benvenuti, compresi quelli delle chat IA.\nUser-agent: *\nAllow: /\n\nSitemap: {SITO}/sitemap.xml\n", encoding="utf-8")
    print(f"{len(R)} pagine di regata, {len(url)} indirizzi in sitemap.xml, sito {SITO}")


if __name__ == "__main__":
    main()
