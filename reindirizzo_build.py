"""Prepara il piccolo sito che, al vecchio indirizzo, manda a quello nuovo.

GitHub Pages tiene un solo dominio per repository e non reindirizza quello vecchio: serve un secondo repository.
Uso, dopo aver messo il dominio nuovo in CNAME e lanciato pagine_build.py:
  python reindirizzo_build.py regate.michelelonghi.it ../regate-vecchio-indirizzo
I file creati vanno nel secondo repository, con Pages attivo. Ogni pagina rimanda alla sua gemella;
i link alle schede (#r-...) arrivano alla scheda giusta.
"""
import re, sys
from pathlib import Path

QUI = Path(__file__).parent
PAGINA = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Segnale di avviso ha cambiato indirizzo</title>
{canonico}<script>location.replace({sito!r} + location.pathname + location.search + location.hash);</script>
<noscript><meta http-equiv="refresh" content="0; url={url}"></noscript>
</head>
<body>
<p>Il calendario delle regate ha cambiato indirizzo: <a href="{url}">{url}</a></p>
</body>
</html>
"""


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    vecchio, dove = sys.argv[1], Path(sys.argv[2])
    nuovo = (QUI / "CNAME").read_text(encoding="utf-8").strip()
    if vecchio == nuovo:
        raise SystemExit("CNAME contiene ancora il vecchio dominio: aggiornalo prima")
    sito = "https://" + nuovo
    url = re.findall(r"<loc>(.*?)</loc>", (QUI / "sitemap.xml").read_text(encoding="utf-8"))
    if not all(u.startswith(sito + "/") for u in url):
        raise SystemExit("sitemap.xml ha ancora il vecchio dominio: lancia prima pagine_build.py")
    for u in url:
        f = dove / (u[len(sito) + 1:] or "index.html")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(PAGINA.format(sito=sito, url=u, canonico=f'<link rel="canonical" href="{u}">\n'), encoding="utf-8")
    (dove / "404.html").write_text(PAGINA.format(sito=sito, url=sito + "/", canonico=""), encoding="utf-8")
    (dove / "CNAME").write_text(vecchio + "\n", encoding="utf-8")
    print(f"{len(url)} reindirizzamenti da {vecchio} a {nuovo} in {dove}")


if __name__ == "__main__":
    main()
