# Segnale di avviso (prototipo)

Nome scelto il 22/12/2026. Sottotitolo: "Il calendario delle regate e veleggiate in Italia".

Calendario delle regate d'altura e delle veleggiate in Italia, stagione 2027.
Sito statico: `index.html`, `style.css`, `app.js`, `mappa.js` e `regate.js`.

`regate.js` si genera con `python build.py` dal foglio "Calendario regate".
I file del foglio stanno in `data/`, che resta fuori dal repository perché contiene note interne.
Il sito pubblica solo i campi pubblici: nome, porto, mare, tipo, distanza, date e sito ufficiale.

Indirizzo: https://segnalediavviso.it (GitHub Pages, file `CNAME`).

## Risultati delle edizioni concluse
- Sorgente: `risultati.json` (dati pubblici, uno per regata e per anno: line honours, vincitore in compensato, link alla fonte). Campo facoltativo `nota` per le edizioni annullate o rinviate: la regata mostra la nota ma non conta tra quelle "con i risultati".
- Dopo una modifica: `python risultati_build.py` (controlla che gli id esistano in `regate.js`) e alza il `?v=N` in index.html.
- Una regata 2027 si segna da sola come "conclusa" quando la sua ultima giornata è passata.
- Documenti ufficiali (bando, istruzioni, classifica) su Racing Rules of Sailing: `documenti.json` (id evento e id dei documenti, edizione 2026). Lo stesso `python risultati_build.py` li mette in `risultati.js`. Il sito RRS blocca le richieste troppo fitte (errore 403): cercare a piccoli gruppi.

## Ricerca per barca e Classificazza
- La stagione della Classificazza è 2027, dal 1° gennaio al 24 ottobre. Anche la ricerca per barca usa solo il 2027. Regolamento: `regolamento.html`.
- Sorgente: `classifiche/2027.json`, da creare con i primi risultati (`2026.json` resta come archivio e non va nel sito): le classifiche ufficiali di racingrulesofsailing.org trascritte (regata, documento, classi, righe).
- Dopo una modifica, o quando cambiano i coefficienti nel foglio: prima `python build.py`, poi `python classifiche_build.py`, e alza il `?v=N` in index.html.
- I punti usano la colonna "Coefficiente sito" del foglio. Il primo di classe prende 10 punti, il secondo 9 e così via, 1 dal decimo in poi, per il coefficiente. Con meno di 10 barche nella classe i punti si dimezzano. La soglia dell'adesivo è `ADESIVO` in `classifiche_build.py`, ed è scritta a mano anche in index.html.
- Nell'altura una barca si riconosce da nazione e numero velico, nelle vele d'epoca dal nome.

- Immagine dell'adesivo: `img/adesivo-2027.webp`, in index.html e regolamento.html. Una per stagione.
## Motori di ricerca e chat IA
- Molti crawler delle chat IA non eseguono JavaScript. `python pagine_build.py` scrive quindi i dati nell'HTML: elenco in `index.html`, una pagina per regata in `regate/`, `domande.html`, `sitemap.xml` e `robots.txt`.
- Va lanciato per ultimo dopo ogni modifica dei dati, e dopo aver alzato il `?v=N` in index.html. Non modificare a mano i file che genera.
- Gli indirizzi vengono da `CNAME`. Quando cambia il dominio: aggiorna `CNAME`, poi rilancia il programma.
- Se una regata cambia nome nel foglio, aggiungila a `ID_FISSI` in `build.py`: così l'indirizzo della sua pagina resta lo stesso.

`google1fcc4d75a4929595.html` e `BingSiteAuth.xml` dimostrano a Google Search Console e a Bing Webmaster Tools che il sito è nostro: non vanno cancellati.

## Statistiche delle visite
- Cloudflare Web Analytics: lo script sta prima di `</body>` in `index.html`, `privacy.html` e `regolamento.html`. Ogni pagina nuova deve averlo.
- Se cambia lo strumento, aggiorna la sezione "Come contiamo le visite" di `privacy.html` e il piede di `index.html`.

## Cambio di dominio
1. Aggiungi il dominio nuovo in Settings > Pages (aggiorna `CNAME`), poi `python pagine_build.py` e pubblica.
2. `python reindirizzo_build.py regate.michelelonghi.it CARTELLA` prepara il sito che dal vecchio indirizzo manda al nuovo. Va in un secondo repository con Pages attivo e il vecchio dominio.
