"""Costruisce classifiche.js: ricerca per barca e classifica di prova.

Uso: python classifiche_build.py        (dopo build.py, che aggiorna i coefficienti in regate.js)
- Le classifiche ufficiali 2026 (racingrulesofsailing.org) sono trascritte in classifiche/2026.json.
- I coefficienti sono quelli della colonna "Coefficiente sito" del foglio, letti da regate.js.
Punti del piazzamento: 10 al primo di classe, 9 al secondo, fino a 1 al decimo, per il coefficiente.
Con meno di 5 iscritti nella classe si riducono in proporzione (iscritti / 5).
In più 1 punto fisso per ogni regata a cui la barca partecipa, anche se si ritira; niente a chi non parte (DNS, DNC).
Ogni barca conta una volta per regata, con la classe che le dà più punti.
"""
import datetime, json, re, pathlib, unicodedata
from collections import Counter, defaultdict

QUI = pathlib.Path(__file__).parent
ANNO = 2026                     # stagione dei risultati: l'adesivo si vince dal 2027
MINIMO = 5                      # iscritti nella classe per avere i punti pieni
PRIMO = 10                      # punti del primo di classe, poi uno in meno per ogni posto
PARTECIPAZIONE = 1              # punti fissi per ogni regata corsa, senza coefficiente
ADESIVO = 100                   # punti per avere l'adesivo
EPOCA = "Regate classiche AIVE"  # categoria del foglio che va nella classifica vele d'epoca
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


def partita(pos, prove, stato):
    """Falso per DNS e DNC, anche quando lo stato è incompleto ma tutte le prove sono DNS o DNC."""
    if stato in ("DNS", "DNC") or (pos is None and not stato):
        return False
    esiti = [p.strip() for p in str(prove or "").split(",")]
    return not (stato and all(p in ("DNS", "DNC") for p in esiti))


def punti(coeff, pos, n, stato, prove):
    if not partita(pos, prove, stato):
        return 0
    piazzamento = 0 if stato else coeff * max(0, PRIMO + 1 - pos) * min(1, n / MINIMO)
    return round(piazzamento + PARTECIPAZIONE, 1)


def main():
    regate = {r["id"]: r for r in json.loads(re.search(
        r"window\.REGATE = (\[.*\])", (QUI / "regate.js").read_text(encoding="utf-8"), re.S).group(1))}
    dati = json.loads((QUI / "classifiche" / "2026.json").read_text(encoding="utf-8"))["regate"]
    mancano = [k for k in dati if k not in regate]
    if mancano:
        raise SystemExit(f"regate non presenti in regate.js: {mancano}")

    elenco, barche, nomi = [], {}, defaultdict(Counter)
    for k, r in sorted(dati.items(), key=lambda kv: kv[1]["data"]):
        epoca, coeff = regate[k]["categoria"] == EPOCA, regate[k]["coeff"]
        r = {"id": k, **r, "epoca": epoca, "coeff": coeff}
        migliori = {}
        for g in r["gruppi"]:
            n = len(g["righe"])
            for riga in g["righe"]:
                pos, vel, nome, *_, prove, stato = riga
                ch = chiave(nome, vel, epoca)
                riga.append(ch)          # il sito raggruppa le barche con la stessa chiave
                nomi[(epoca, ch)][(nome, vel)] += 1
                pt = punti(coeff, pos, n, stato, prove)
                if ch not in migliori or pt > migliori[ch][0]:
                    migliori[ch] = (pt, None if stato else pos, n)
        for ch, (pt, pos, n) in migliori.items():
            b = barche.setdefault((epoca, ch), {"chiave": ch, "punti": 0, "regate": []})
            b["punti"] = round(b["punti"] + pt, 1)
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
