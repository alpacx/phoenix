# DFM-U4-EP69-STENCIL-OPEN-DRILL

Quattro aperture rettangolari coprono **19,872 mm² su 30,250 mm² (65,692562%)** del pad termico U4.69 (GND). I nove fori passanti metallizzati Ø0,30 mm restano liberi dalla pasta, anche applicando il margine radiale di 0,10 mm. Il disegno usa le coordinate PCB in millimetri, con Y crescente verso il basso. [Disegno quotato](stencil.svg) · [Verifica numerica](verification.json)

| Verifica | Valore | Criterio |
|---|---:|---:|
| Copertura sul rettangolo nominale F.Cu, senza sottrarre i fori dal denominatore | 65,692562% | 50–70% |
| Rapporto minimo area apertura / superficie pareti, stencil da 0,10 mm | 4,077713 | ≥0,66 |
| Ponte minimo fra le quattro aperture | 0,270 mm | ≥0,25 mm |
| Ponte verso la pasta dei terminali periferici U4, limite inferiore dai rettangoli d’ingombro Gerber | 0,390 mm | ≥0,25 mm |
| Distanza minima apertura–bordo nominale del foro | 0,150 mm | >0,10 mm |
| Distanza minima dal bordo del cerchio maggiorato Ø0,50 mm | 0,050 mm | >0 mm |
| Intersezioni con i nove cerchi maggiorati | 0 | 0 |

Il Gerber F.Cu di KiCad 10.0.7 conferma il rettangolo U4.69 da 5,50 × 5,50 mm, centrato in (60,00, 9,00), e i nove land circolari da Ø0,60 mm. F.Mask presenta un'unica apertura rettangolare coincidente. L'Excellon PTH conferma diametri e centri sulla maglia 3 × 3 a passo 1,00 mm. Il flash F.Paste di partenza coincide con tutta la piazzola e attraversa i nove fori. Le quattro aperture del disegno sono una proposta per la sola pasta. Il calcolo usa la distanza euclidea dal centro del foro al rettangolo, meno il raggio. Per il rilascio usa area / (perimetro × spessore).

## Riproduzione

Dalla root, con KiCad CLI 10.0.7 e Python 3. Gli export integrali restano nella directory temporanea privata.

```sh
set -eu
project=hardware/phoenix-g1/migration-rk3562
run="$project/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc"
review="$project/review/dfm-u4-ep69-stencil-open-drill"
scratch=$(mktemp -d)
cp "$run"/phy-joint.kicad_pcb "$run"/phy-joint.kicad_pro "$run"/phy-joint.kicad_dru "$scratch/"
kicad-cli pcb export gerbers -l F.Cu,F.Mask,F.Paste -o "$scratch/cam/" "$scratch/phy-joint.kicad_pcb"
kicad-cli pcb export drill --format excellon --drill-origin absolute -u mm \
  --excellon-separate-th -o "$scratch/cam/" "$scratch/phy-joint.kicad_pcb"
python3 "$review/verify.py" "$scratch" "$scratch/replay"
cmp "$scratch/replay/verification.json" "$review/verification.json"
cmp "$scratch/replay/stencil.svg" "$review/stencil.svg"
```

Prenotazione server `594c14410a1068297cdc9b761021f3e1d7f358b0`, padre Git `930b1ca84938b98c22b747f3ad0f2c70f53659b4`. Il lock autorizza la sola analisi F.Paste/F.Cu/F.Mask/PTH entro x57,25–62,75 e y6,25–11,75. La risorsa U4-PMIC è prenotata per il lavoro sul rame. Questo studio ha usato una copia privata del PCB LCSC, con SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` verificato sul manifest, sulla sorgente e sulla copia.

Saldo **0 chiusure**. L'archivio associato allo stesso hash riporta 289 aperture su 189 reti, 121 segnalazioni `via_dangling`, 917 verifiche di coppia e 4 del selettore USB. Il lotto ha ripetuto le verifiche geometriche CAM e ha consultato l'archivio per la base elettrica e il DRC. Restano da qualificare tolleranze di fabbricazione, trasferimento della pasta e risultato di rifusione. Ore effettive non rilevate.
