"""Genera regate.js (dati pubblici del sito) dal foglio "Calendario regate".

Ingresso (in data/):
  foglio-valori.json  risultato di get_values  calendario!A1:P (tutte le righe)
  foglio-link.json    risultato di get_spreadsheet, colonna "Link Ufficiale" (M, da M2 in giu': hyperlink)
Uscita:
  regate.js           window.REGATE = [...]  (solo campi pubblici)

Le colonne si riconoscono dal titolo nella prima riga, non dalla posizione.
Escluse di proposito: Note e Partecipazioni.
Coefficiente: dal 25/12/2026 e' la colonna "Coefficiente sito" del foglio, che Michele modifica a mano.
"Categoria" (F) contiene il gruppo della scheda.
Il coefficiente dal 27/12/2026 sta in H, accanto a "Coefficiente" (G, FIV/UVAI), che non si usa piu'. Se la cella e' vuota vale la regola di base:
veleggiata 1, regata a bastone 2, altura <50 mn 2,5, 50-99 3, 100-199 4, da 200 in su 5.
Le date 2027 non si deducono mai: se "Data prevista 2027" e' vuota la regata e' "da confermare".
Uso:  python build.py
"""
import json, re, sys, unicodedata
from datetime import date
from pathlib import Path

QUI = Path(__file__).parent
DATI = QUI / "data"
CONTROLLO = "27/12/2026"  # data dell'ultimo controllo delle fonti

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]

# localita' del foglio -> (nome pubblico, regione, lon, lat)
LUOGHI = {
    "Ancona": ("Ancona", "Marche", 13.50, 43.62),
    "Alassio": ("Alassio", "Liguria", 8.17, 44.00),
    "Anzio": ("Anzio", "Lazio", 12.63, 41.45),
    "Nettuno": ("Nettuno", "Lazio", 12.66, 41.45),
    "Bari": ("Bari", "Puglia", 16.87, 41.13),
    "Brindisi": ("Brindisi", "Puglia", 17.95, 40.64),
    "Caorle": ("Caorle", "Veneto", 12.88, 45.60),
    "Capo d'Orlando": ("Capo d'Orlando", "Sicilia", 14.75, 38.16),
    "Chioggia": ("Chioggia", "Veneto", 12.28, 45.22),
    "Compagnia della Vela A.S.D. - Sede Sociale": ("Venezia", "Veneto", 12.34, 45.43),
    "Duino": ("Duino", "Friuli Venezia Giulia", 13.60, 45.77),
    "Fiumicino": ("Fiumicino", "Lazio", 12.23, 41.77),
    "Forio": ("Forio d'Ischia", "Campania", 13.86, 40.74),
    "Gaeta": ("Gaeta", "Lazio", 13.57, 41.21),
    "Genova": ("Genova", "Liguria", 8.93, 44.41),
    "Imperia": ("Imperia", "Liguria", 8.03, 43.88),
    "La Spezia": ("La Spezia", "Liguria", 9.83, 44.10),
    "Lignano Sabbiadoro": ("Lignano Sabbiadoro", "Friuli Venezia Giulia", 13.14, 45.67),
    "Livorno": ("Livorno", "Toscana", 10.31, 43.55),
    "Manfredonia": ("Manfredonia", "Puglia", 15.92, 41.63),
    "Marina Monfalcone": ("Monfalcone", "Friuli Venezia Giulia", 13.53, 45.80),
    "Marina di Carrara": ("Marina di Carrara", "Toscana", 10.04, 44.04),
    "Marina di Ravenna": ("Marina di Ravenna", "Emilia-Romagna", 12.28, 44.48),
    "Monfalcone": ("Monfalcone", "Friuli Venezia Giulia", 13.53, 45.80),
    "Monte Argentario": ("Monte Argentario", "Toscana", 11.12, 42.43),
    "Napoli": ("Napoli", "Campania", 14.25, 40.83),
    "Palermo": ("Palermo", "Sicilia", 13.36, 38.12),
    "Pescara": ("Pescara", "Abruzzo", 14.22, 42.46),
    "Porto Civitanova": ("Civitanova Marche", "Marche", 13.73, 43.31),
    "Porto di Civitanova Marche": ("Civitanova Marche", "Marche", 13.73, 43.31),
    "Porto Santo Stefano": ("Porto Santo Stefano", "Toscana", 11.12, 42.44),
    "Porto Turistico Riva di Traiano": ("Riva di Traiano (Civitavecchia)", "Lazio", 11.82, 42.06),
    "Portofino": ("Portofino", "Liguria", 9.21, 44.30),
    "Portopiccolo Sistiana": ("Portopiccolo Sistiana", "Friuli Venezia Giulia", 13.62, 45.77),
    "Punta Ala": ("Punta Ala", "Toscana", 10.74, 42.81),
    "Rimini": ("Rimini", "Emilia-Romagna", 12.57, 44.07),
    "Saint-Tropez": ("Saint-Tropez", "Francia", 6.64, 43.27),
    "San Benedetto del Tronto": ("San Benedetto del Tronto", "Marche", 13.88, 42.95),
    "San Felice Circeo": ("San Felice Circeo", "Lazio", 13.09, 41.23),
    "San Vincenzo": ("San Vincenzo", "Toscana", 10.54, 43.09),
    "Santa Maria di Leuca": ("Santa Maria di Leuca", "Puglia", 18.36, 39.80),
    "Santa Marina Salina": ("Santa Marina Salina", "Sicilia", 14.87, 38.56),
    "Senigallia": ("Senigallia", "Marche", 13.22, 43.72),
    "Siracusa": ("Siracusa", "Sicilia", 15.29, 37.07),
    "Talamone": ("Talamone", "Toscana", 11.14, 42.55),
    "Taranto": ("Taranto", "Puglia", 17.23, 40.47),
    "Torre Annunziata": ("Torre Annunziata", "Campania", 14.45, 40.75),
    "Torre del Greco": ("Torre del Greco", "Campania", 14.37, 40.78),
    "Trieste": ("Trieste", "Friuli Venezia Giulia", 13.76, 45.65),
    "Venezia": ("Venezia", "Veneto", 12.34, 45.43),
    "Viareggio": ("Viareggio", "Toscana", 10.25, 43.87),
    "Yacht Club Adriaco": ("Trieste", "Friuli Venezia Giulia", 13.76, 45.65),
    "Yacht Club Venezia": ("Venezia", "Veneto", 12.34, 45.43),
    "Ameglia": ("Ameglia", "Liguria", 9.99, 44.05),
    "Cala dei Sardi": ("Cala dei Sardi (Porto Rotondo)", "Sardegna", 9.52, 40.99),
    "Capraia": ("Capraia Isola", "Toscana", 9.85, 43.05),
    "Chiavari": ("Chiavari", "Liguria", 9.32, 44.31),
    "Golfo del Tigullio": ("Golfo del Tigullio", "Liguria", 9.26, 44.32),
    "Lavagna": ("Lavagna", "Liguria", 9.34, 44.30),
    "Marina di Pisticci": ("Marina di Pisticci", "Basilicata", 16.75, 40.30),
    "Messina": ("Messina", "Sicilia", 15.57, 38.19),
    "Sorrento": ("Sorrento", "Campania", 14.38, 40.63),
    "Le Grazie": ("Le Grazie", "Liguria", 9.84, 44.07),
    "Lerici": ("Lerici", "Liguria", 9.91, 44.07),
    "Porto Cervo": ("Porto Cervo", "Sardegna", 9.54, 41.14),
    "Porto Venere": ("Porto Venere", "Liguria", 9.84, 44.05),
    "Procida": ("Procida", "Campania", 14.03, 40.77),
    "Rosignano": ("Rosignano", "Toscana", 10.42, 43.40),
    "Sanremo": ("Sanremo", "Liguria", 7.78, 43.82),
}

# testo della cella Link senza URL -> sito ufficiale gia' presente nel foglio
LINK_DA_TESTO = {
    "Società Triestina della Vela": "https://stv.ts.it/",
    "Yacht Club Monfalcone": "https://www.ycmonfalcone.com/",
    "Yacht Club Adriaco": "https://ycadriaco.it/",
}


# testo del link -> nome pulito del circolo (i testi che sono solo il nome della regata si scartano)
ORGANIZZA_FIX = {
    "Est105 - Cus Bari | Ex Nihil Per Aspera Ad Multa": "CUS Bari",
    "Home | Sezione Lni Di TARANTO": "Lega Navale Italiana, sezione di Taranto",
    "club amici della vela": "Club Amici della Vela",
    "YACHT CLUB LIGNANO": "Yacht Club Lignano",
    "yacht club parma": "Yacht Club Parma",
    "Triestina della Vela": "Società Triestina della Vela",
}
PAROLE_CIRCOLO = ("club", "circolo", "lega navale", "yacht", "società", "compagnia", "cus ")


def organizzatore(testo):
    t = ORGANIZZA_FIX.get(testo, testo)
    return t if any(k in t.lower() for k in PAROLE_CIRCOLO) else ""


# equipaggi ammessi, dove il nome e "Double Handed" del foglio non bastano
EQUIPAGGI_FIX = {
    "Roma X Uno Due Tutti": ["X1", "X2", "Xtutti"],  # Roma Sailing Week 2027: solitario, doppio, equipaggio
    "Riva X Uno Due Tutti": ["X1", "X2", "Xtutti"],
    "Regata Accademia Navale - RAN 630": ["X1", "X2", "Xtutti"],  # nel 2026 anche solitari in classe IRC
    "Carthago Dilecta Est": ["X1", "X2", "Xtutti"],  # bandi 2026 distinti per X1 e per X2/equipaggio
    "Trofeo Miramare": ["X2"],  # bando 2026: solo ORC Double Handed
    "Trofeo Rosa dei Venti (NARC)": ["X2"],  # circuito Solo 2, equipaggio di due persone
    "Lei & Lui - Tino x2": ["X2"],  # da qui in giu': in coppia
    "Noi Due": ["X2"],
    "25x2 - Trofeo Cian": ["X2"],
    "Io & Te - Un uomo e una donna in vela": ["X2"],
    "Veleggiata Lei e Lui": ["X2"],
}


def equipaggi(nome, x2):
    if nome in EQUIPAGGI_FIX:
        return EQUIPAGGI_FIX[nome]
    n = nome.lower()
    if "solitario" in n or n.startswith("alone around"):
        return ["X1"]
    if n.startswith(("x2 ", "la x2 ")) or "double handed trophy" in n:
        return ["X2"]
    return ["X2", "Xtutti"] if x2 else ["Xtutti"]


# regate rinominate: l'id resta quello vecchio, a cui sono legati risultati, documenti e link condivisi
ID_FISSI = {
    "Aeolian Cup": "eolian-cup",
    "Ionio e Isole Sicilia e Sardegna": "isole-sicilia-e-sardegna",
    "Fiumicino - Giannutri - Fiumicino": "fiumicino-giannutri",
    "Italian Cup - Camp. d'Area Alto Adriatico": "italian-cup",
    # la vecchia "Roma / Riva per Tutti": il risultato 2026 (Viva Malta, 540 miglia) e' della Roma, non della Riva
    "Roma X Uno Due Tutti": "roma-riva-per-tutti",
}


def coefficiente(tipo, nome, valore, mn):
    valore = pulisci(str(valore))
    if valore:
        return round(float(valore.replace(",", ".")), 2)  # un testo non numerico ferma tutto: va corretto nel foglio
    print(f"coefficiente sito mancante, uso la regola di base: {nome}")
    if tipo == "veleggiata":
        return 1.0
    if not mn or mn < 15:  # senza miglia o percorso cortissimo: a bastone
        return 2.0
    return 2.5 if mn < 50 else 3.0 if mn < 100 else 4.0 if mn < 200 else 5.0


# titoli della colonna "Categoria" (F) -> gruppo del sito. I primi 8 sono i raggruppamenti del calendario nazionale
# (Normativa altura FIV-UVAI 2027, pagine 26-27), gli altri 4 raccolgono le regate che non ne fanno parte.
GRUPPI = {
    "Campionati Continentali in Italia": "continentali",
    "Campionati Italiani d'Altura": "italiani",
    "Campionati Nazionali d'Area": "area",
    "Campionati Nazionali d'Area di Minialtura": "area-minialtura",
    "Altre Regate Nazionali Inshore": "inshore",
    "Coppa Italia UVAI": "coppa-italia",
    "Campionato Italiano Offshore": "italiano-offshore",
    "Altre Regate Nazionali Offshore": "offshore",
    "Altre regate d'altura e open": "altre",
    "Regate di club": "club",
    "Veleggiate": "veleggiata",
    "Vele d'epoca": "epoca",
}


def gruppo(cat, nome):
    if cat not in GRUPPI:  # un titolo scritto in altro modo ferma tutto: va corretto nel foglio
        raise SystemExit(f"categoria non riconosciuta: {cat!r} ({nome})")
    return GRUPPI[cat]


def pulisci(s):
    return re.sub(r"\s+", " ", s or "").strip()


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def mese(nome):
    return MESI.index(nome.strip().lower()) + 1


def date_da(testo, anno):
    """'27-29 Marzo' / '30 Maggio - 01 Giugno' / '10 Maggio' / 'a; b; c' -> [(inizio, fine)]"""
    out = []
    for pezzo in [p.strip() for p in (testo or "").split(";") if p.strip()]:
        m = re.fullmatch(r"(\d{1,2})\s+(\w+)\s*-\s*(\d{1,2})\s+(\w+)", pezzo)
        if m:
            a = date(anno, mese(m[2]), int(m[1]))
            b = date(anno, mese(m[4]), int(m[3]))
            out.append((a, b))
            continue
        m = re.fullmatch(r"(\d{1,2})\s*-\s*(\d{1,2})\s+(\w+)", pezzo)
        if m:
            mm = mese(m[3])
            out.append((date(anno, mm, int(m[1])), date(anno, mm, int(m[2]))))
            continue
        m = re.fullmatch(r"(\d{1,2})\s+(\w+)", pezzo)
        if m:
            d = date(anno, mese(m[2]), int(m[1]))
            out.append((d, d))
            continue
        raise ValueError(f"data non riconosciuta: {pezzo!r}")
    return out


def distanza(t):
    t = pulisci(t)
    if not t or t.lower() == "n.d.":
        return None, ""
    m = re.fullmatch(r"(\d+)\s*\+\s*(\d+)", t)
    if m:
        return int(m[1]) + int(m[2]), f"{m[1]} + {m[2]} mn"
    m = re.fullmatch(r"~\s*(\d+)", t)
    if m:
        return int(m[1]), f"circa {m[1]} mn"
    m = re.fullmatch(r"(\d+)\s*\((.+)\)", t)
    if m:
        return int(m[1]), f"{m[1]} mn {m[2]}"
    if t.isdigit():
        return int(t), f"{t} mn"
    return None, t


# titoli delle colonne del foglio, nell'ordine usato in main()
COLONNE = ["Regata / Evento", "Distanza NM", "Località", "Mare", "Double Handed", "Categoria", "Coefficiente",
           "MESE", "Data Prevista 2026", "Data prevista 2027", "Note", "Link Ufficiale", "Coefficiente sito"]


def main():
    valori = json.loads((DATI / "foglio-valori.json").read_text(encoding="utf-8"))["values"]
    link = json.loads((DATI / "foglio-link.json").read_text(encoding="utf-8"))
    righe_link = link["content"]["sheets"][0]["data"][0]["rowData"]
    regate, visti = [], set()
    titoli = [pulisci(x).lower() for x in valori[0]]
    posti = [titoli.index(c.lower()) for c in COLONNE]  # una colonna rinominata o tolta ferma tutto
    for i, r in enumerate(valori[1:]):
        r = [r[p] if p < len(r) else "" for p in posti]
        sito = r[12]
        nome = pulisci(r[0])
        if not nome:
            continue
        luogo = LUOGHI.get(pulisci(r[2]))
        if not luogo:
            raise KeyError(f"localita' senza coordinate: {r[2]!r} ({nome})")
        cella = (righe_link[i].get("values") or [{}])[0] if i < len(righe_link) else {}
        url = cella.get("hyperlink") or ""
        testo = pulisci(cella.get("formattedValue", ""))
        if not url and testo.startswith("http"):
            url = testo
        if not url:
            url = LINK_DA_TESTO.get(testo, "")
        organizza = "" if testo.startswith("http") else organizzatore(testo)
        d27 = date_da(r[9], 2027)
        d26 = date_da(r[8], 2026)
        rif = d27 or d26
        if rif:
            m, g = rif[0][0].month, rif[0][0].day
        else:
            m, g = mese(r[7]), 15
        nm, ntesto = distanza(r[1])
        s = ID_FISSI.get(nome) or slug(nome)
        while s in visti:
            s += "-2"
        visti.add(s)
        tipo = gruppo(pulisci(r[5]), nome)
        regate.append({
            "id": s,
            "nome": nome,
            "luogo": luogo[0], "regione": luogo[1], "lon": luogo[2], "lat": luogo[3],
            "mare": pulisci(r[3]),
            "x2": r[4].strip().upper() == "TRUE",
            "equipaggi": equipaggi(nome, r[4].strip().upper() == "TRUE"),
            "coeff": coefficiente(tipo, nome, sito, nm),
            "tipo": tipo,
            "categoria": pulisci(r[5]),
            "mn": nm, "distanza": ntesto,
            "confermata": bool(d27),
            # data presa dal calendario di un altro circolo e non dall'organizzatore (nota "Fonte data: ...")
            "fonte": "Lega Navale di Lerici" if d27 and pulisci(r[10]).startswith("Fonte data: calendario 2027 LNI Lerici") else (
                "stagione dei circoli di Chioggia (pubblicato da VelaVeneta)" if d27 and "calendario 2027 dei circoli di Chioggia" in r[10] else (
                "Federazione Italiana Vela con UVAI (Normativa altura 2027)" if d27 and "Fonte data: calendario nazionale FIV-UVAI 2027" in r[10] else (
                "piattaforma di eventi Evients" if d27 and "Fonte data: Evients" in r[10] else ""))),
            "date": [[a.isoformat(), b.isoformat()] for a, b in d27],
            "date2026": [[a.isoformat(), b.isoformat()] for a, b in d26],
            "mese": m, "giorno": g,
            "url": url, "organizza": organizza,
        })
    regate.sort(key=lambda x: (x["mese"], x["giorno"], x["nome"]))
    meta = {"controllo": CONTROLLO, "totale": len(regate),
            "confermate": sum(x["confermata"] for x in regate)}
    js = ("// Generato da build.py dal foglio \"Calendario regate\". Non modificare a mano.\n"
          f"window.REGATE_META = {json.dumps(meta, ensure_ascii=False)};\n"
          "window.REGATE = [\n" +
          ",\n".join(json.dumps(x, ensure_ascii=False) for x in regate) + "\n];\n")
    (QUI / "regate.js").write_text(js, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"regate.js: {meta['totale']} regate, {meta['confermate']} con data 2027 confermata")


if __name__ == "__main__":
    main()
