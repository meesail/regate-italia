"""Genera risultati.js da risultati.json (risultati delle edizioni concluse) e documenti.json (link a Racing Rules of Sailing).
Uso: python risultati_build.py"""
import json
from pathlib import Path

QUI = Path(__file__).parent
dati = json.loads((QUI / "risultati.json").read_text(encoding="utf-8"))["regate"]
import re
ids = set(re.findall(r'"id": "([^"]+)"', (QUI / "regate.js").read_text(encoding="utf-8")))
ignoti = [k for k in dati if k not in ids]
if ignoti:
    raise SystemExit(f"id non presenti in regate.js: {ignoti}")
doc = json.loads((QUI / "documenti.json").read_text(encoding="utf-8"))["regate"]
ignoti += [k for k in doc if k not in ids]
if ignoti:
    raise SystemExit(f"id non presenti in regate.js: {ignoti}")
js = ("// Generato da risultati_build.py da risultati.json e documenti.json.\n"
      "window.RISULTATI = " + json.dumps(dati, ensure_ascii=False, separators=(",", ":")) + ";\n"
      "window.DOCUMENTI = " + json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + ";\n")
(QUI / "risultati.js").write_text(js, encoding="utf-8")
print(f"risultati.js: {len(dati)} regate con risultati, {len(doc)} con documenti RRS")
