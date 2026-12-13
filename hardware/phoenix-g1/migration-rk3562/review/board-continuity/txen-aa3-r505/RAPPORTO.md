# ETH_TXEN dal SoC a R505

U1.AA3 raggiunge R505.1, ora sul retro, con 0,575 mm su F.Cu, una via passante da 0,45/0,20 mm e 1,377 mm su B.Cu. Entrambi i tratti sono larghi 0,20 mm. La lunghezza planare totale è 1,951454 mm. Il terminale R505.2 verso U5 resta aperto. R505 conserva i 22 Ω di terminazione alla sorgente.

Padre ufficiale `layout-auto-182-c510a797.json` in `82061ed1b7d68e4ec2e6251a9dadcc2a5cde5eb9`. SHA-256 del manifest `cc5131de7a5386a6d22b17b466f621fe0fb5007bc113856478f25c187a8a0db6`. PCB `377ef118c9020c49e7468d228a2159f697a241a7a136a4fb67df5b64f0e23af2`. Per riprodurre dalla root del worktree con TMPDIR impostata eseguire

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-txen-aa3-r505.sh

Il replay isolato con KiCad 10.0.7 riproduce il PCB e le misure. Dopo riempimento e ricarica le aperture scendono da 182 a **181 su 157 reti**. Unica fusione su 2.008 pad, 467 gruppi elettrici prima e 466 dopo. Il taglio della via TXEN su copia ripristina la partizione di partenza. Verificate le 1.028 coppie del padre, la nuova coppia e 397 controlli locali su entrambi i layout, con quattro controlli aggiuntivi sulla copia con selettore USB. Le 121 firme DRC coincidono per tipo, gravità, UUID e posizione. Conservati impostazioni, progetto, regole e tabella delle librerie.

## Ritorni e margini nominali

TP8 si sposta verso ovest, C1644 verso nord-est. La via GPIO1 passa a 0,45/0,20 mm. LCD_SCLK resta invariato. La via GND portata a (38,565 23,575) serve U1.1N1 e C1644.2. C1617.2 raggiunge la via in (38,75 24,25) con un ramo connesso anche a C1622.2. I due percorsi GND da 0,50 mm misurano 2,478 e 2,472 mm. Le sezioni dei ritorni restano continue con erosione da 249 µm. Il ramo di prova CPU conserva 0,30 mm.

Le 301 vie comuni ai due piani restano collegate. La distanza dalla via TXEN al ritorno più vicino è 0,725 mm. TXD2 passa da 0,677 a 0,773 mm, GPIO1 da 2,561 a 2,649 mm. In1 e In4 conservano un contorno ciascuno. I due piani perdono 0,394779 mm² ciascuno e guadagnano rispettivamente 0,406770 e 0,406848 mm². Nessuna scopertura del rame modificato fuori dagli antipad propri. Oltre a TXEN il confronto dei poligoni rileva 0,005581 µm² su LCD_RESET_N dentro l'apertura locale, senza perdita esterna.

| Misura minima su rame o fori modificati | Residuo |
|---|---:|
| Pista o land verso rame estraneo, GND e VCCA | +12,500 µm |
| Pista verso foro estraneo, CPU e GPIO1 | +21,845 µm |
| Foro TXEN verso land U1.Y3 | +15,609 µm |
| Foro verso bordo del piano nell'antipad generato | +0,499 µm |
| Foro verso foro | +223,071 µm |
| Anello nominale da 125 µm rispetto a 100 µm | +25 µm |
| Distanza tra courtyard di R505 e C1644 | 102 µm |

Questi sono margini CAD. Tolleranze CAM, accesso della sonda TP8, anelli reali, disaccoppiamento, risposta dei ritorni e timing RGMII richiedono qualifica.

[Manifest](manifest.json) · [Controlli e taglio](verifica.json) · [DRC per oggetto](drc-delta.json) · [Selettore](selector.json) · [Gerber, fori, piani ed erosione](margini.json)
