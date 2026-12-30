"""Costruisce classifiche.js: ricerca per barca e Classificazza.

Uso: python classifiche_build.py        (dopo build.py, che aggiorna i coefficienti in regate.js)
- Le classifiche ufficiali (racingrulesofsailing.org) sono trascritte in classifiche/ANNO.json, un file per anno.
- La ricerca usa le regate dell'anno ANNO, i punti solo quelle dal 1° gennaio al 24 ottobre.
- I coefficienti sono quelli della colonna "Coefficiente sito" del foglio, letti da regate.js.
Punti: 10 al primo di classe, 9 al secondo e così via, 1 dal decimo in poi, per il coefficiente.
Con meno di 10 barche nella classe i punti si dimezzano. Niente a chi non parte, si ritira o è squalificato.
Ogni barca conta una volta per regata, con la classe che le dà più punti.
"""
import datetime, json, re, pathlib, unicodedata
from collections import Counter, defaultdict

QUI = pathlib.Path(__file__).parent
ANNO = 2027                     # stagione della Classificazza
FINE = "10-24"                  # ultimo giorno della stagione (mese-giorno)
MINIMO = 10                     # con meno barche nella classe i punti si dimezzano
PRIMO = 10                      # punti del primo di classe, poi uno in meno per ogni posto, mai meno di 1
ADESIVO = 100                   # punti per avere l'adesivo
EPOCA = "epoca"  # gruppo di regate.js (colonna Categoria del foglio) che va nella classifica vele d'epoca
# stessa barca scritta in modi diversi nelle classifiche (nome già ripulito -> nome unico)
STESSO_NOME = {"PALAYATYCHE": "PALAIATYCHE", "PARVASIDERA": "PARVADISERA"}


def pulito(s):
    s = unicodedata.normalize("NFD", s.upper())
    return re.sub(r"[^A-Z0-9]", "", "".join(c for c in s if not unicodedata.combining(c)))


def chiave(barca, velico, epoca):
    """Altura: nazione e numero velico (da 3 cifre in su), altrimenti nome e numero. Epoca: il nome."""
    nome = pulito(barca)
    nome = STESSO_NOME.get(nome, nome)
    if epoca:
        return nome
    m = re.match(r"^\s*([A-Z]*)[\s\-]*0*(\d+)", velico.upper())
    if m and len(m.group(2)) >= 3:
        naz = "ITA" if m.group(1) in ("", "I", "ITA") else m.group(1)
        return naz + m.group(2)
    return nome + "|" + (re.sub(r"\D", "", velico) or pulito(velico))


def punti(coeff, pos, n, stato):
    if stato or pos is None:
        return 0
    return round(coeff * max(1, PRIMO + 1 - pos) * (0.5 if n < MINIMO else 1), 2)


def main():
    regate = {r["id"]: r for r in json.loads(re.search(
        r"window\.REGATE = (\[.*\])", (QUI / "regate.js").read_text(encoding="utf-8"), re.S).group(1))}
    dati = [kv for f in sorted((QUI / "classifiche").glob("20[0-9][0-9].json"))
            for kv in json.loads(f.read_text(encoding="utf-8"))["regate"].items() if kv[1]["data"].startswith(str(ANNO))]
    mancano = [k for k, _ in dati if k not in regate]
    if mancano:
        raise SystemExit(f"regate non presenti in regate.js: {mancano}")

    elenco, barche, nomi = [], {}, defaultdict(Counter)
    for k, r in sorted(dati, key=lambda kv: kv[1]["data"]):
        epoca, coeff = regate[k]["tipo"] == EPOCA, regate[k]["coeff"]
        r = {"id": k, **r, "epoca": epoca, "coeff": coeff}
        migliori = {}
        for g in r["gruppi"]:
            n = len(g["righe"])
            for riga in g["righe"]:
                pos, vel, nome, *_, stato = riga
                ch = chiave(nome, vel, epoca)
                riga.append(ch)          # il sito raggruppa le barche con la stessa chiave
                nomi[(epoca, ch)][(nome, vel)] += 1
                pt = punti(coeff, pos, n, stato)
                if ch not in migliori or pt > migliori[ch][0]:
                    migliori[ch] = (pt, None if stato else pos, n)
        if not f"{ANNO}-01-01" <= r["data"] <= f"{ANNO}-{FINE}":
            migliori = {}            # fuori stagione: solo nella ricerca
        for ch, (pt, pos, n) in migliori.items():
            b = barche.setdefault((epoca, ch), {"chiave": ch, "punti": 0, "regate": []})
            b["punti"] = round(b["punti"] + pt, 2)
            b["regate"].append([k, pos, n, pt])
        elenco.append(r)

    classifica = {"altura": [], "epoca": []}
    for (ep, ch), b in barche.items():
        scritture = nomi[(ep, ch)].most_common()
        b["barca"] = scritture[0][0][0]
        velici = [v for (_, v), _ in scritture if re.match(r"[A-Z]+[\s\-]*\d", v)] or [v for (_, v), _ in scritture if v]
        b["velico"] = velici[0] if velici else ""
        classifica["epoca" if ep else "altura"].append(b)
    for v in classifica.values():
        v.sort(key=lambda b: (-b["punti"], -len(b["regate"]), b["barca"]))

    oggi = datetime.date.today().strftime("%d/%m/%Y")
    js = "// Generato da classifiche_build.py. Non modificare a mano.\nwindow.CLASSIFICHE = " + \
         json.dumps({"aggiornato": oggi, "anno": ANNO, "adesivo": ADESIVO, "regate": elenco, "classifica": classifica},
                    ensure_ascii=False, separators=(",", ":")) + ";\n"
    (QUI / "classifiche.js").write_text(js, encoding="utf-8")
    n = sum(len(g["righe"]) for r in elenco for g in r["gruppi"])
    print(len(elenco), "regate,", n, "righe,", len(barche), "barche")
    for k, v in classifica.items():
        print(k, [(b["barca"], b["punti"], len(b["regate"])) for b in v[:6]])
    return nomi


if __name__ == "__main__":
    main()
