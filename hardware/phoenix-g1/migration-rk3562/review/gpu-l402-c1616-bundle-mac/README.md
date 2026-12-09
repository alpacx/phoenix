# GPU-L402-C1616-BUNDLE-MAC

Esito negativo sul checkpoint adottato `layout-c1612-r1503` (PCB
`4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`).
Due raccordi erano aperti: L402.2 verso il tronco VDD_GPU lato U1 e C1616.1
verso la stessa alimentazione. Il tronco di destinazione è il segmento
`bb0b1994-8ff5-4377-83c9-99bc4f3bc387`.

Le copie native spostano C1616 sul retro da (49,50; 16,00) a (53,30; 15,20) mm.
Il percorso alimenta il tronco direttamente da L402.2 e deriva C1616.1
dalla prima via. C1616.2 si raccorda alla via GND esistente a (54,70; 15,80) mm.
I due coupon mantengono lo stesso piazzamento e le stesse transizioni
passanti da 0,60/0,30 mm e confrontano In2.Cu e In3.Cu. Il rame preesistente
rimane fisso. I siti provati non sono idonei alla foratura.

| Misura dopo refill e reload | In2.Cu | In3.Cu |
| --- | ---: | ---: |
| Aperture totali | 285 | 285 |
| Aperture VDD_GPU | 2 | 2 |
| Nuove firme DRC per tipo, severità, UUID e XY | 41 | 29 |
| Segnalazioni di corto fra le nuove firme | 13 | 10 |
| Firme DRC pregresse conservate | 121 | 121 |
| Coppie pregresse e USB | 921 + 4 | 921 + 4 |

La connettività nominale di KiCad conferma L402.2–tronco, L402.2–C1616.1
e C1616.2–via GND. Entrambi i coupon falliscono sullo stesso vincolo
multistrato. La via lato sorgente risulta in corto con il land GND di C1616
e quella lato tronco con il land GND di C1618. Il DRC misura rispettivamente
0,040 e 0,000 mm di distanza foro–rame contro 0,250 mm richiesti.
Scambiare In2.Cu e In3.Cu non risolve questo vincolo. Servono altri siti
di transizione o una geometria che eviti quei fori.

Le perdite di rame GND dopo refill sono 1,593 mm² su In1 e 4,270 mm² su In4.
Nella finestra esaminata, la perdita non interseca le proiezioni delle piste
DDR preesistenti sugli strati adiacenti. La prova copre il rame delle piste
e non sostituisce la verifica dei ritorni sui pad e delle transizioni.

Il ramo principale ha una pista F.Cu da 0,50 × 0,70 mm e due tratti interni
larghi 0,40 mm per 9,107 mm complessivi. Con rame esterno/interno da
35/15,2 µm a 20 °C, la sola pista vale circa 26,5 mΩ, pari a 26,5 mV/A.
Restano da includere vie, tronco, temperatura e corrente di transitorio
per stabilire la caduta al carico.

**Zero chiusure ammissibili e zero adottate.** Il PCB adottato resta a
287 aperture. Il registro conserva l’esito e le riserve.

## Riproduzione

Dalla radice del feature con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/gpu-l402-c1616-bundle-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il replay riusa pcbnew, kicad-cli e il verificatore Phoenix del selettore
USB. Il replay C1616 precedente è servito da base per il DRC differenziale.
[evidence.json](evidence.json) registra firme, connettività e hash PCB.

Il secondo replay ha richiesto 17,9 s. I due replay hanno prodotto gli
stessi hash PCB e le stesse firme UUID/XY al reload finale. Nelle fasi
intermedie KiCad ha attribuito diversamente alcune segnalazioni di In2.Cu
agli oggetti vicini, a conteggio invariato. Per quelle fasi si conserva
il conteggio. Le firme nel JSON si riferiscono al PCB finale ricaricato.
