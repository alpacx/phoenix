# TEST-POWER-POGO-ENVELOPE

Nel modello planare LCSC una dima posteriore può raggiungere contemporaneamente
TP1.1, TP3.1, TP4.1 e TP6.1 con quattro punte a faccia piatta Ø0,45 mm e
guide di diametro esterno Ø0,90 mm. Con errore radiale di 0,25 mm resta
un margine minimo di 0,025 mm all'interno dell'apertura di maschera e
di 0,050 mm tra guide e ostacoli, anche escludendo dal loro inviluppo
il rame mascherato di altre reti. Le due guide più vicine conservano
6,678 mm di separazione, con errori indipendenti verso l'altra guida.

## Limiti per pad

Quote in mm e coordinate in vista PCB, nella finestra x31–58, y24–40.
Dal retro si specchia la disposizione completa rispetto al datum della dima.
I diametri massimi sono limiti geometrici a margine nullo. La colonna
del margine usa la guida Ø0,90 mm e il criterio più restrittivo.

| Pad e rete | Centro XY | Ø utile della punta con errore di 0,25 | Ø esterno guida max, isolante | Ø esterno guida max, evitando anche rame estraneo | Margine guida Ø0,90 e ostacolo limitante |
|---|---:|---:|---:|---:|---|
| TP1.1 GND | 42,00 / 26,50 | ≤0,500, disco pieno | 1,000 | 1,000 | 0,050 · PTH Ø0,30 a (42,00; 27,40) |
| TP3.1 +5V_MAIN | 45,00 / 34,00 | ≤0,500, disco pieno | 1,553 | 1,553 | 0,326 · B.CrtYd di C1607 |
| TP4.1 +3V3_SYS | 55,50 / 38,50 | >0,400 e ≤0,500, faccia piana sull'anello | 2,500 | 1,122 | 0,111 · pista B.Cu WIFI_REG_ON |
| TP6.1 +3V3_IO | 33,40 / 37,40 | ≤0,500, disco pieno | 1,563 | 1,563 | 0,331 · PTH Ø0,20 a (34,20; 36,60) |

Su tutti i pad il Gerber conferma land e apertura B.Mask da Ø1,00 mm.
TP4 ha anche un flash di via da Ø0,80 mm su B.Cu e un foro passante nominale
Ø0,40 mm concentrico, privo di riempimento o tappatura nel PCB.
Per TP4 il diametro ammesso per una faccia interamente su rame è zero.
La faccia piatta Ø0,45 mm scavalca il foro e conserva almeno 0,033379 mm²
di sovrapposizione con l'anello esposto. Il caso peggiore per l'area è
l'allineamento concentrico. Nello stesso caso, il margine radiale oltre
il foro è 0,025 mm. Il foro di TP4 è parte della superficie di contatto
modellata. La guida è arretrata in Z rispetto alla punta e il suo
appoggio sulla scheda è escluso dal modello.

## Calcolo e ipotesi distinte

- Per la punta, il raggio esterno deve soddisfare `r + 0,25 ≤ 0,50`.
  Per coprire rame a TP4 anche quando la punta è centrata, vale inoltre
  `r > 0,20`. Quando la faccia rimane nell'apertura, l'area utile minima
  è l'area della faccia meno al più l'area nominale del foro.
- La guida sottrae il proprio raggio e 0,25 mm dalla minima distanza
  centro–ostacolo. Lo scenario isolante usa aperture B.Mask estranee,
  B.CrtYd altrui, bordo e foratura esterna al bersaglio. Lo scenario più
  restrittivo considera anche B.Cu di altre reti. Per TP4 il limite
  isolante deriva da y=40, a 1,50 mm dal centro. Nel criterio restrittivo
  la pista WIFI_REG_ON è a circa 0,811 mm. B.CrtYd rappresenta la riserva
  planare del componente e i contorni curvi sono tessellati con errore
  di 0,001 mm verso l'esterno per i poligoni rame/maschera generati.
- La matrice prova 30 coppie di diametri. A guida Ø0,90, le punte Ø0,30
  e Ø0,40 falliscono su TP4, la Ø0,45 lascia margine e la Ø0,50 raggiunge
  il limite della maschera. La Ø0,60 supera l'apertura con l'errore pieno.
  A punta Ø0,45 la guida Ø1,00 arriva al limite del PTH presso TP1,
  mentre Ø1,20, Ø1,50 e Ø2,00 lo invadono. Ø0,80 supera il controllo
  geometrico come Ø0,90. Lo studio esamina gli oggetti dell'intera
  scheda che possono determinare un minimo, compresi quelli appena
  oltre la finestra, per evitare tagli artificiali della geometria.

Il risultato riguarda geometria nominale XY e sovrapposizione della faccia
conduttiva. Per il contatto fisico restano da verificare diametro finito
e finitura di TP4, tolleranze di punta e guida, corsa, planarità e quote Z
dei componenti. Con la punta nominale scelta il foro effettivo deve
restare più piccolo del diametro effettivo della faccia e la faccia deve
rimanere entro l'apertura anche a 0,25 mm di errore totale.

## Evidenze e riproduzione

- Prenotazione server in sola lettura verificata sul branch
  `feature/test-power-pogo-envelope`, commit padre
  `4d9bce2e5b82fe163abe1f5244aa92d6fe645ddc`. Nessun lock di zona
  necessario per il lotto registrato.
- Manifest LCSC SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`.
  PCB SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`,
  identico nelle copie prima e dopo l'analisi. Verificato anche il PCB
  padre PHY_CFG_EXT indicato dal manifest.
- Esportati B.Cu, B.Mask, B.CrtYd, Edge.Cuts e gli Excellon separati con
  743 hit PTH e 7 NPTH. Le distanze derivano dalle forme native, dal
  contorno PCB e dalla foratura Excellon. Il [report JSON](geometry.json)
  contiene quote per ostacolo, UUID disponibili e margini per ipotesi.
  La ripetizione su una seconda copia privata produce lo stesso JSON, byte per byte.
- KiCad 10.0.7 ripete 121 firme `via_dangling` per tipo, severità, UUID
  e coordinate. Le aperture restano 289 su 189 reti, con conteggi uguali
  per rete. Verificate 917 coppie del layout e i gruppi di continuità
  dei quattro pad. Il checkpoint conserva inoltre le quattro verifiche
  storiche del selettore USB. Zero chiusure nel lotto in sola lettura.

Dalla root, con KiCad 10.0.7 e il relativo Python con modulo `pcbnew`.
Impostare `KICAD10_FOOTPRINT_DIR` al percorso delle librerie standard
dell'installazione se il CLI non lo trova automaticamente.

```sh
R=hardware/phoenix-g1/migration-rk3562/review/test-power-pogo-envelope
W=$(mktemp -d)
python3 "$R/prepare.py" "$W"
kicad-cli pcb export gerbers -l B.Cu,B.Mask,B.CrtYd,Edge.Cuts \
  -o "$W/cam/" "$W/phy-joint.kicad_pcb"
kicad-cli pcb export drill --excellon-separate-th -o "$W/cam/" "$W/phy-joint.kicad_pcb"
kicad-cli pcb drc --format json -o "$W/drc.json" "$W/phy-joint.kicad_pcb"
"$KICAD_PYTHON" "$R/measure.py" "$W" > "$W/geometry.json"
cmp "$R/geometry.json" "$W/geometry.json"
```
