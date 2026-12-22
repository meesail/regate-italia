# Design system del sito "Segnale di avviso"

Riferimento scelto da Michele il 22/12/2026: lo stile di caibo.it (CAI Bologna).
Prendiamo solo lo stile: niente logo, nome o immagini del CAI. Al posto delle curve di livello
usiamo le **batimetriche**, cioè le linee di profondità del mare.

## Colori
| Nome | Hex | Uso |
|---|---|---|
| Blu notte | `#13304A` | barra, eroe, fasce scure, titoli, tessere data |
| Blu notte 2 | `#1D4466` / `#2C5A80` | batimetriche sul blu, paesi vicini sulla mappa |
| Blu mare | `#0E60C6` | marchio, fuoco della tastiera, regate nazionali |
| Rosso | `#BC0000` | date, categorie, boe sulla mappa (unico accento) |
| Testo | `#4D4D4D` | testo corrente |
| Bianco / Bianco fantasma / Carta | `#FFFFFF` / `#F8F8FF` / `#F2F2F2` | fasce alternate |
| Righe | `#D2D3D5` | separatori, bordi dei filtri |

## Caratteri
Solo **Titillium Web** (300, 400, 600, 700). Testo 17px con interlinea 1,68.
Titoli in peso 500 e in blu notte, con il titolo dell'eroe a 600.
Corsivo 300 per i nomi dei mari sulla mappa.

## Elementi
- **Titoli di sezione** centrati, con una grande parola in filigrana dietro (`data-filigrana`), al 6% di opacità.
- **Pulsanti** a filo: bordo da 1px, angoli quasi vivi (2px), testo 14px grassetto. Al passaggio del mouse si riempiono di blu notte.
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

## Bandiera dell'eroe
- Il sottofondo dell'eroe è la bandiera P del marchio (blu `#0e60c6`, variabile `--bandiera`), intera e riconoscibile: asta con pomo, drizza, telo che ondeggia con il bordo libero visibile e il quadrato bianco al centro.
- È issata a sinistra del titolo. Il telo (al 20%) passa dietro il titolo e finisce prima della cartina. Quando la cartina è sotto il testo, il telo è largo come il testo e l'asta si accorcia.
- Non farla più grande dell'eroe: tagliata, non si capisce più che è una bandiera (prova scartata il 22/12/2026).
- Sventola circa 3,5 secondi all'apertura e poi resta ferma. Con "riduci movimento" è ferma da subito.
- Il blu della bandiera non si usa altrove.
