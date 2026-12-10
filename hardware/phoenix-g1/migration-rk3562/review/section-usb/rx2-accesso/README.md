# SECTION-USB · accesso RX2_N da U8.5

**SOSPESO per il corridoio completo.** La riposa di VBUS_PROTECTED su In2 libera il foro RX2_N. U8.5 raggiunge la corona su F.Cu con una pista di 1,408013 mm su B.Cu. J1.A10 e U6.18 rimangono su altre due isole. Il lotto ripristina la dorsale, aggiunge un accesso locale e chiude **zero nuove connessioni fra pad**.

| PCB dopo refill e reload | Aperture | Isole di pad | Firme DRC | SHA-256 |
|---|---:|---:|---:|---|
| Adottato C1612 + R1503 | 287 | 572 | 121 | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| A · combinato U8 di ingresso | 285 | 570 | 121 | `459abe1529c811790326d10a6a9af3f67dd7ab84e4767f658052e3ab4c1fbed1` |
| Taglio diagnostico In2 | 286 | 571 | 123 | `2c3a7fb6f4cba210d00e0b97f7b5ac1cb17e6e358206ebf25eba3f4f63363294` |
| Sola dorsale riposata | 285 | 570 | 121 | `fc2c4d19fe76b08fefb951679132d0760714dde0900530b12a203c516de0af8e` |
| B · dorsale e lancio | 285 | 570 | 122 | `568fb0a7b39322d8e5b26848aa5eb3ea0c861fd279352bd9aefe4677fcd39c78` |
| Inverso B → A | 285 | 570 | 121 | `459abe1529c811790326d10a6a9af3f67dd7ab84e4767f658052e3ab4c1fbed1` |

Il taglio apre temporaneamente VBUS_PROTECTED e porta a 190 il numero di reti aperte. A, la dorsale ripristinata, B e l’inverso ne hanno 189. Le due unioni fra pad rispetto all’adottato provengono dalla precedente consegna TX2 su B.Cu. U8.1–C603.2, U8.2–C604.2 e i ritorni distinti di U8.3 e U8.8 sono verificati in ciascuno stadio. I tre PCB di quella consegna hanno già una revisione indipendente in attesa di conferma CAM. Saldo adottato del presente lotto pari a zero.

## Presa in carico

La nota ADAPT-56119f250361d33a è identica nel registro operativo e in `origin/hardware` a `49e116ed77b6c2b0f3217081994cfe7e36caedef`. SHA-256 del BACKLOG `d5d740d51cda37c2bcd57f5774bbc292f1dc7d989fddc95fb50cde75a0e89b88`. Entrambi i lock, SECTION-USB e zona-sezione-USB, indicano phoenix-server, il worktree feature/section-usb e il padre di prenotazione `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. Hash dei due owner `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. Il manifest adottato ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB A proviene da HEAD `0ff9eb63d3546c62790550de5990fbbc78a96ebd`.

Il server era l’esecutore USB attivo. Due CPU, circa 9,3 GiB di RAM disponibili e 222 MiB liberi sul volume all’avvio. Prima del rame la tabella delle lavorazioni attive indicava come altre riserve U2.G9 (x31,75–34,60, y4,90–7,10 mm) e U2.T9 (x29,10–32,75, y9,90–12,65 mm). Entrambe sono esterne alla finestra USB x11,65–13,86, y21,84–26,71 mm. Nessun processo KiCad attivo al controllo iniziale. Il replay usa una directory privata nuova e verifica il lock editor e i descrittori di scrittura visibili sul PCB sorgente prima di ogni delta. La riposa richiede il solo UUID VBUS delegato. F3, U3, K3 e la relativa revisione CAM rimangono alla sezione MEMORY.

## Dal taglio alla presa di R601.1

Il ramo TX2 precedente aveva mantenuto il segmento `bbe209f3-bc9c-4325-b4c8-50f0de1953d4` nella sua sede. Sul Gerber A la dorsale da 1,500 mm ha asse x12,500 da y11 a y36 mm. Al sito (11,900, 24,200) il centro RX2_N penetrerebbe nel rail di 150 µm. Anche il bordo del foro Ø0,200 mm più vicino all’esterno cadrebbe 50 µm dentro il rame. Il lancio diretto sul rail originale è quindi escluso geometricamente.

Il taglio conserva l’asse esterno ai giunti (12,500, 22,600) e (12,500, 25,950). Divide l’isola VBUS da 15 pad nei gruppi seguenti.

| Gruppo | Pad dopo il taglio |
|---|---|
| 6 pad | C1101.1, C1201.1, U11.1/3, U15.3/4 |
| 9 pad | C605.1, C1902.1, R601.1, U6.30, U24.4/5/6/7/8 |

La PTH VBUS `13b3d7d3-d2f9-432c-adc7-5b58f053fd28` a (13,200, 25,000) conserva il ramo In3 verso R601.1 anche durante il taglio. Le due firme temporanee sono `track_dangling`. La riposa con gomiti a (13,100, 23,200) e (13,100, 24,950) riunisce i 15 pad, ripristina le 54 relazioni fra i due gruppi e rimuove entrambe le firme temporanee. La corona del tap Ø0,600 mm cade interamente nel rame del rail, con almeno 0,338197 mm di margine rispetto al suo bordo. Prima del lancio sono verificati tutti e cinque i tratti del rail, la continuità fra i due lati e R601.1, l’intero insieme degli oggetti In3 collegati e le 121 firme del padre per tipo, severità, UUID e XY.

Il solo lancio autorizzato parte da U8.5, UUID `75a08457-89f4-4cdd-a8c4-22182f6abb37`, a (12,050, 25,600). La pista B.Cu da 0,200 mm ha UUID `a7103e23-4875-5838-b990-64d4a546f802`. La PTH RX2_N Ø0,450/0,200 mm ha UUID `3eb7f2fd-33de-51b2-b47c-9e026024a81f`. La sola firma aggiunta sul combinato è `via_dangling` sulla nuova PTH, severità warning, a (11,900, 24,200).

## Verifiche geometriche nominali

| Controllo | Misura |
|---|---|
| Sezione Gerber In2 | Cinque tratti con centri coincidenti ai giunti, tutti da 1,500 mm. Aumento d’asse fra i giunti 0,414719 mm, limite 0,416 mm. |
| Inviluppo conservativo del delta esplicito, sei strati | x11,675–13,850 e y21,850–26,700 mm dopo aver sottratto i due monconi coincidenti. Le primitive Gerber cambiate corrispondono esattamente agli oggetti attesi per strato. |
| RX2_N–VBUS e VBUS–USB_ORIENTATION | 225,000 µm per ciascun distacco, soglia 220 µm. La PTH di orientamento a (14,300, 24,900) ha UUID `9300ce81-5c54-49b6-9f25-77b98dad0d68`. |
| Corona RX2_N–rame estraneo | Minimo 200,500 µm su In1 e In4. Pista B.Cu–rame estraneo 267,628 µm verso U8.4. |
| Foro–land estraneo | Minimo 477,844 µm dal nuovo foro a C604.2. Nel verso opposto, dal foro preesistente più vicino alla nuova corona, 596,954 µm. |
| Foratura | Un solo colpo PTH aggiunto, Ø0,200 mm a (11,900, 24,200). Il resto della sequenza PTH e l’intero NPTH coincidono. Anello nominale RX2_N 125 µm, residuo 100 µm con 25 µm di disassamento ipotetico prima delle altre tolleranze. |
| Riferimento | A larghezza intera, 0 µm² scoperti su In4 fuori dall’antipad RX2_N e 0 µm² su In1 sotto la riposa fra i giunti fuori dall’antipad del tap VBUS. Perdita aggiuntiva nulla sotto 5.112 piste fisse riferite a In1 e 3.070 riferite a In4. |
| Monconi sull’asse originale | Perdita aggiuntiva 0 µm² su entrambi. A sud del giunto y25,950 il padre presenta già un vuoto di riferimento esterno all’antipad VBUS, circa 1,3984 mm² sul moncone, in prossimità di SYS_SW. La misura di copertura completa si riferisce ai tre tratti riposati fra i giunti. |
| Continuità, meccanica e regressioni | Tutte le partizioni di pad del combinato coincidono con A. Passano direttamente le 921 coppie pregresse e, sull’overlay previsto dal progetto, le 921 coppie e i quattro controlli USB. Tutti i record delle impronte, il profilo e i fissaggi coincidono con A. |

Restano da qualificare impedenza del canale, portata della dorsale e tolleranze CAM. Il margine di rame rispetto ai piani supera la soglia nominale di soli 0,500 µm.

## Inventario e limiti del corridoio

Le 23 reti sotto esame totalizzano 30 aperture USB-C e due add-on sul combinato, contro 32 USB-C e due add-on sull’adottato. Per ciascuna isola il replay unisce pad e rame connesso, conservando UUID, XY e oggetti che toccano la finestra. Solo l’isola di U8.5 su RX2_N e il bordo del pad U8.4 su RX2_P vi entrano. La possibilità di riusare una via esistente è esclusa su A per entrambe le isole. Su B la nuova via appartiene alla sola RX2_N. Nessuna delle 23 reti aperte porta nella finestra una seconda isola. [Inventario per rete e pad](perimetro.json)

| Gruppo | Verificato o bloccato sulla copia B | Aperture |
|---|---|---:|
| RX2_N/P | U8.5 raggiunge F.Cu. J1.A10 (7,94, 22,00) e U6.18 (18,00, 18,80) sono fuori finestra con tutto il rame connesso. Anche J1.A11 e U6.19 sono esterni. U8.4 rimane su B.Cu. | 4 |
| TX2_P/N lato J1 | Verificate U8.1–C603.2 e U8.2–C604.2. I due gruppi verso J1.B2/B3 sono esterni. | 2 |
| TX1_P/N e RX1_P/N | J1.A2/A3–U7.1/2–C601.2/C602.2 e J1.B10/B11–U7.5/4–U6.14/15 ricadono fuori finestra. | 8 |
| MUX_TX1/2_P/N | Le quattro connessioni da C601–C604 lato mux a U6.16/17/20/21 richiedono estremi esterni. | 4 |
| USB_DM e USB_DP | Conservato il ponte DM J1.A7/B7. Il ramo U9.2, i gruppi DP J1.A6, J1.B6 e U9.1 e i due pad U1.AF26/27 restano nel corridoio J1/U9 o nell’escape SoC. | 5 |
| SOC_USB_TX/RX_P/N | I quattro raccordi da U6.6/7/9/10 a U1.AD26/27 e AB26/27 richiedono l’escape U1. | 4 |
| SOC_VBUS_DET, USB_AVDD_0V9/1V8 | Conservati i gruppi locali del partitore e dei bypass. U1.1P14, 1L14 e 1M15 sono esterni. | 3 |
| ADDON_USB_DM/DP | J3.19/21 e U1.AE27/26 ricadono nelle interfacce IO e U1. | 2 |
| CC1/2, orientamento, protezioni, VBUS, schermo e masse locali | Verificate le partizioni pregresse, compresi i ritorni. Dorsale e presa R601.1 ripristinate. | 0 dedicate |

## Riproduzione

Dalla radice del worktree, con il runtime KiCad 10.0.7 ARM64 del server, eseguire il replay. Si estraggono gli ingressi Git nelle revisioni indicate, quindi si ripetono taglio, riposa, lancio, refill ordinario di In1/In4, reload e inverso. Per ciascuno stadio le prove includono il DRC, le partizioni, la verifica diretta delle coppie, l’overlay USB e l’inventario pre-delta. I sei Gerber e i due Excellon sono conservati per A, per la dorsale e per B. I timestamp di generazione vengono rimossi per il confronto.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/rx2-accesso/replay.sh
```

Il replay finale in directory nuova ha riprodotto byte per byte il PCB B, le impostazioni del progetto, i due archivi, le misure e l’inventario. L’inverso ha riprodotto A dopo refill e ricarica. Tempo CAD trascorso il 10 dicembre 2026 fra il controllo iniziale delle risorse alle 23:26:18 UTC e la verifica finale alle 23:38:03 UTC: 11 min 45 s (0,196 ore CAD).

[PCB combinato](combined/phy-joint.kicad_pcb) · [Misure per stadio](summary.json) · [Delta diretti e inverso, inventari e firme](evidence.zip) · [Gerber ed Excellon](artwork.zip) · [Replay](replay.sh)
