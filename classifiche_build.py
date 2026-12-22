"""Costruisce classifiche.js: tutte le classifiche 2026 lette dai PDF di racingrulesofsailing.org.

Uso: python classifiche_build.py <cartella con i .txt estratti dai PDF>
- I PDF con testo (Primaverile ORC, Galiola, Alassio) si leggono dai .txt.
- I PDF in immagine sono trascritti a mano in classifiche/trascritte.json.
Punti di prova: coefficiente della regata x 100 x (iscritti - posizione + 1) / iscritti,
0 a chi non è partito o non ha finito. Ogni barca conta una volta per regata (la classe migliore).
"""
import json, re, sys, pathlib

QUI = pathlib.Path(__file__).parent
TXT = pathlib.Path(sys.argv[1])
SPAZI = re.compile(r"\s{2,}")
ORA = re.compile(r"^\d\d:\d\d:\d\d$")
NUM = re.compile(r"^\d+(\.\d+)?$")

# coefficienti dal foglio "Calendario regate" (1.0 dove il foglio non ne ha uno)
COEFF = {"coppa-carnevale": 1.3, "settimana-velica-internazionale": 1.3, "trofeo-rosa-dei-venti-narc": 1.0,
         "regata-della-galiola": 1.0, "campionato-primaverile-orc": 1.0, "profumo-di-legno": 1.0,
         "coppa-del-commodoro": 1.0, "portopiccolo-classic": 1.0}
EPOCA = {"coppa-del-commodoro", "profumo-di-legno", "portopiccolo-classic"}


def righe(nome):
    for l in (TXT / f"{nome}.txt").read_text(encoding="utf-8").splitlines():
        yield l.replace("E´", "É").replace("\ufffd", "'").replace("´", "'")


def classe(s):
    return s.title().replace("Orc", "ORC") if s.isupper() else s


def primaverile():
    out = []
    for l in righe("campionato-primaverile-orc"):
        f = SPAZI.split(l.strip())
        if len(f) >= 7 and f[0].isdigit() and not f[1].isdigit():
            while f[-1] in ("DNS", "DNF", "DNC", "OCS", "UFD"):
                f.pop()
            prove = [x for x in f[6:-1] if NUM.match(x)]
            out.append([int(f[0]), f[1], f[3], classe(f[2]), f[5], "", f[4], "", "" if prove else "DNS"])
    return {"titolo": "Campionato Primaverile ORC", "data": "2026-04-18", "doc": 184245,
            "gruppi": [{"nome": "Classifica generale (classi 0, A, B, C)", "righe": out}]}


def galiola():
    out = []
    for l in righe("regata-della-galiola"):
        f = SPAZI.split(l.strip())
        if len(f) >= 6 and f[0].isdigit() and f[1].startswith("ITA"):
            out.append([int(f[0]), f[1], f[3], classe(f[2]), "", "", f[4], "", "DNF" if "DNF" in f else ""])
    return {"titolo": "Galiola 2026", "data": "2026-06-21", "doc": 195221,
            "gruppi": [{"nome": "Classifica finale (classi 0, A, B, C)", "righe": out}]}


def alassio():
    """Il PDF ha solo le prove: la classifica finale è la somma dei punti, senza scarti (calcolata qui)."""
    prove, cl = {}, None
    for l in righe("settimana-velica-internazionale"):
        m = re.search(r"RISULTATI PROVA : (\d+)\s+Classe : (.+)", l)
        if m:
            cl, n = m.group(2).strip(), int(m.group(1)); continue
        f = SPAZI.split(l.strip())
        if cl and len(f) > 4 and f[0].isdigit():
            if ORA.match(f[4]) or f[4] in ("DNC", "DNF", "DNS"):   # armatore mancante
                f.insert(3, "")
            b = prove.setdefault(cl, {}).setdefault(f[1], {"barca": f[2], "arm": f[3], "club": f[4], "p": {}})
            b["p"][n] = (float(f[-1]), next((x for x in f if x in ("DNC", "DNF", "DNS", "OCS")), ""))
    gruppi = []
    for cl, barche in prove.items():
        tot = sorted(((sum(v[0] for v in b["p"].values()), v, b) for v, b in barche.items()), key=lambda x: x[0])
        out, prec, pos = [], None, 0
        for i, (t, v, b) in enumerate(tot, 1):
            pos = pos if t == prec else i; prec = t
            pp = ", ".join((s or f"{p:g}") for p, s in (b["p"][k] for k in sorted(b["p"])))
            tutte_dn = all(s for _, s in b["p"].values())
            out.append([pos, v, b["barca"], cl, "", b["arm"], b["club"], pp, "DNC" if tutte_dn else ""])
        gruppi.append({"nome": cl, "calcolata": True, "righe": out})
    return {"titolo": "Vela d'altura Alassio (Settimana Velica Internazionale)", "data": "2026-03-22",
            "doc": 180409, "gruppi": gruppi}


def chiave(barca, velico):
    cifre = re.sub(r"\D", "", velico) or re.sub(r"\W", "", velico.upper())
    return re.sub(r"[^A-Z0-9]", "", barca.upper()) + "|" + cifre


def main():
    man = json.loads((QUI / "classifiche" / "trascritte.json").read_text(encoding="utf-8"))
    man.pop("_nota")
    reg = {"campionato-primaverile-orc": primaverile(), "regata-della-galiola": galiola(),
           "settimana-velica-internazionale": alassio()}
    for k, r in man.items():
        for g in r["gruppi"]:
            for x in g["righe"]:
                tutte = x[7] and all(p.strip().startswith("DN") for p in x[7].split(","))
                x.append("DNC" if x[0] == "DNC" else ("DN" if tutte else ""))
                if x[0] == "DNC": x[0] = None
        reg[k] = r
    elenco = []
    for k, r in sorted(reg.items(), key=lambda kv: kv[1]["data"]):
        r["id"], r["epoca"] = k, k in EPOCA
        elenco.append(r)

    # classifica di prova
    barche = {}
    for r in elenco:
        migliori = {}
        for g in r["gruppi"]:
            n = len(g["righe"])
            for pos, vel, nome, cl, mod, arm, club, prove, stato in g["righe"]:
                pt = 0 if (stato or pos is None) else round(COEFF[r["id"]] * 100 * (n - pos + 1) / n)
                ch = chiave(nome, vel)
                if ch not in migliori or pt > migliori[ch][0]:
                    migliori[ch] = (pt, pos, n, nome, vel, g["nome"])
        for ch, (pt, pos, n, nome, vel, gr) in migliori.items():
            b = barche.setdefault((r["epoca"], ch), {"barca": nome, "velico": vel, "punti": 0, "regate": []})
            b["punti"] += pt
            b["regate"].append([r["id"], pos, n, pt])
    classifica = {"altura": [], "epoca": []}
    for (ep, _), b in barche.items():
        classifica["epoca" if ep else "altura"].append(b)
    for v in classifica.values():
        v.sort(key=lambda b: (-b["punti"], -len(b["regate"]), b["barca"]))

    dati = {"aggiornato": "22/12/2026", "regate": elenco, "classifica": classifica}
    js = "// Generato da classifiche_build.py. Non modificare a mano.\nwindow.CLASSIFICHE = " + \
         json.dumps(dati, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (QUI / "classifiche.js").write_text(js, encoding="utf-8")
    n = sum(len(g["righe"]) for r in elenco for g in r["gruppi"])
    print(len(elenco), "regate,", n, "righe,", len(barche), "barche")
    for k in classifica:
        print(k, [(b["barca"], b["punti"], len(b["regate"])) for b in classifica[k][:6]])


main()
