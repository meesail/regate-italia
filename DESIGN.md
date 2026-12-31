# Design system del sito "Segnale di avviso"

Riferimento scelto da Michele il 22/12/2026: lo stile di caibo.it (CAI Bologna).
Prendiamo solo lo stile: niente logo, nome o immagini del CAI. Al posto delle curve di livello
usiamo le **batimetriche**, cioè le linee di profondità del mare.

## Colori
| Nome | Hex | Uso |
|---|---|---|
| Blu notte | `#13304A` | testo della testata, fasce scure, titoli, tessere data |
| Blu notte 2 | `#1D4466` / `#2C5A80` | batimetriche sul blu, paesi vicini sulla mappa |
| Blu mare | `#0E60C6` | marchio, porti sulla mappa, fuoco della tastiera, regate nazionali |
| Rosso | `#BC0000` | date, categorie, boe sulla mappa (unico accento) |
| Testo | `#4D4D4D` | testo corrente |
| Bianco / Bianco fantasma / Carta | `#FFFFFF` / `#F8F8FF` / `#F2F2F2` | fasce alternate |
| Righe | `#D2D3D5` | separatori, bordi dei filtri |

## Caratteri
Solo **Titillium Web** (300, 400, 600, 700). Testo 17px con interlinea 1,68.
Titoli in peso 500 e in blu notte, con il titolo dell'eroe a 700.
Corsivo 300 per i nomi dei mari sulla mappa.

## Elementi
- **Titoli di sezione** centrati, con una grande parola in filigrana dietro (`data-filigrana`), al 6% di opacità.
- **Pulsanti** a filo: bordo da 1px, angoli quasi vivi (2px), testo 14px grassetto. Al passaggio del mouse si riempiono di blu notte.
- **Torna in cima** (`.su`): quadrato bianco a filo da 48px, in basso a destra. Compare dopo circa una schermata, in tutte le pagine.
- **Moduli** con la sola riga sotto e l'etichetta sopra.
- **Tessera data**: quadrato blu notte con giorno della settimana, giorno e mese. Le regate da confermare hanno la tessera tratteggiata grigia.
- **Fila "prossime"**: data in rosso e titolo sotto, come la fila delle notizie di caibo.it.
- **Batimetriche** (`.batimetria.scura` o `.chiara`): disegnate da `app.js` come immagine di sfondo, con linee sottili al 7-10% di opacità.
  - Nella mappa le batimetriche seguono la costa: tratti larghi coperti da tratti più stretti del colore del mare.
- Alternanza delle fasce:
  1. eroe blu con batimetriche;
  2. bianco;
  3. carta con batimetriche;
  4. bianco fantasma;
  5. piede blu con batimetriche.

## Cosa evitare
- Ombre sulle schede, angoli molto arrotondati e sfumature.
- Altri colori di accento oltre al rosso.
- Foto prese da altri siti.

## Termini di vela
- Per il doppio si scrive "double handed" (sigla X2), non "in doppio".
- Per il primo al traguardo in tempo reale si scrive "line honours".
- Il vincitore in tempo compensato resta "vincitore in tempo compensato" (oppure "overall").

## Testata ed eroe (proposta 6b, scelta da Michele il 22/12/2026)
- **Testata** chiara e semitrasparente (bianco al 72% con sfocatura), alta 92px (64px sul telefono), appoggiata sopra l'eroe. Modello: la testata di 151miglia.it.
  - Marchio a sinistra (bandiera P 40px e nome a 22px).
  - Menu a destra in maiuscolo, 14px grassetto: la voce attiva è sottolineata in rosso.
- **Eroe**: la cartina occupa la parte destra.
  - Sale appena sotto la testata: i richiami di Trieste devono restare visibili.
  - Sborda un poco a destra e sfuma ai lati nello sfondo con le batimetriche.
- Il testo sta a sinistra, sul mare libero: non deve sovrapporsi all'Italia. Sotto il testo c'è un velo chiaro che sfuma verso la cartina.
  - Niente riquadro dietro al testo.
  - I numeri sono separati da una riga sottile.
- **Cartina pulita**:
  - porti in blu mare;
  - niente reticolo, cornice, scala, freccia del nord o nomi dei paesi;
  - sotto Tirreno e Adriatico c'è il numero di regate.
- **Titolo** (proposta T2, scelta il 22/12/2026):
  - sopra il titolo c'è un "5:00" rosso, in peso 300, come il conto alla rovescia del segnale di avviso;
  - il titolo è "Mancano cinque minuti. La stagione 2027 è in calendario." in Titillium 700;
  - il sottotitolo spiega il segnale di avviso: niente numeri di regate nel testo, quelli stanno nelle cifre.
- Scartate il 22/12/2026: la bandiera P come sottofondo dell'eroe, prima tagliata e poi intera sull'asta; la barra blu notte in alto.
