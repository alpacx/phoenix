# MEM-U2-U3-T2-MAC

Tre pose F.Cu da 0,20 mm sul rail +1V1_LPDDR4 nella finestra
x26,15–27,50 e y11,65–12,85 mm. Land, fori, segnali e passivi fissi.
Sul checkpoint LCSC `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`
T2 raggiunge L403.2 e U3 è isolato.

| Posa | Lunghezza | Nuove violazioni dopo reload |
|---|---:|---|
| Diagonale diretta | 1,031 mm | 2, incrocio della pista DQ3_B e corto alla sua via |
| Deviazione est | 1,304 mm | 6, clearance DQ3_B, corti verso GND e ponte in maschera |
| Deviazione ovest | 1,245 mm | 5, incrocio della pista DQ3_B, corto alla sua via, interferenze DQ2_B e ponte in maschera |

La via DQ3_B `4df0707f-ab36-4828-9858-390a17d6953c` a
(26,80; 12,25) mm lascia 0,0109 mm contro 0,0762 mm richiesti sul lato
est. La stessa deviazione incontra il land GND a (27,20; 11,925) mm.
A ovest il lancio DQ3_B `68707b68-b4fd-4443-a822-b52d6a19832f`
attraversa il raccordo. La via DQ2_B lascia 0,0038 mm contro 0,0762 mm
richiesti e cortocircuita il tratto finale. Per riprendere sulla faccia
superiore serve coordinare una riposa del fanout DQ3_B e il perimetro dei
ritorni; un cambio strato richiede una nuova prenotazione.

I tre PCB ricaricati conservano 121 firme DRC per tipo, gravità, UUID e
XY, 917 coppie pregresse e 4 coppie del selettore USB. Le verifiche
topologiche T2–U3 e U3–L403.2 passano in ciascuna copia. Il confronto dei
poligoni GND salvati su In1 e In4 dà 0 mm² persi e guadagnati. Il marker
T2–U3 scompare e il conteggio grezzo passa da 289 a 288 per posa; gli
estremi scelti per altri marker sono variati tra esecuzioni KiCad. Le violazioni aggiunte
respingono tutte le pose. Il PCB adottato resta a 289 aperture, con zero
chiusure adottate. Caduta sotto carico, integrità DDR e fabbricazione
restano da qualificare. Ore effettive di progettazione non rilevate.

## Riproduzione

Dalla root del feature branch, con KiCad 10.0.7. Il replay riusa gli
strumenti Phoenix di inventario rame e verifica del selettore USB.
[evidence.json](evidence.json) registra hash, piste aggiunte, firme DRC,
rimozione del marker T2–U3 e verifiche dopo reload.

```sh
p=hardware/phoenix-g1/migration-rk3562
out=$(mktemp -d)
ki_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$ki_python" "$p/review/mem-u2-u3-t2-mac/trials.py" \
  "$p/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc" "$out" > "$out/evidence.json"
```
