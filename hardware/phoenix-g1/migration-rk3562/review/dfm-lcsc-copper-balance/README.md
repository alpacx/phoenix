# DFM-LCSC-COPPER-BALANCE

Chiedere al fabbricante sia il bilanciamento globale sulle guide sia la verifica CAM della densità locale dentro Edge.Cuts. Per conservare tutto il rame interno, il limite ammesso su finestre da 10 × 10 mm deve raggiungere almeno **28,76 pp** per F.Cu/B.Cu, **8,89 pp** per In1.Cu/In4.Cu e **22,79 pp** per In2.Cu/In3.Cu sulle quattro griglie provate. Un limite comune deve raggiungere almeno **28,76 pp**. I valori sono i massimi calcolati arrotondati per eccesso al centesimo di punto. Chiedere di confermare metrica, griglia, trattamento delle celle di bordo e limiti del processo scelto. Uno scorrimento continuo delle finestre o una diversa metrica CAM può dare massimi diversi.

## Copertura su 3.600 mm²

| Strato | Rame netto (mm²) | Frazione |
|---|---:|---:|
| F.Cu | 864,928 | 24,026% |
| In1.Cu | 3.147,981 | 87,444% |
| In2.Cu | 513,176 | 14,255% |
| In3.Cu | 563,279 | 15,647% |
| In4.Cu | 3.118,565 | 86,627% |
| B.Cu | 628,350 | 17,454% |

L’area comprende le piazzole dei tre BGA, con 478 land U1 e 200 U2 su F.Cu e 153 U8001 su B.Cu. Nessun land dei tre BGA cade nelle finestre limitanti delle coppie confrontate.

## Finestre complete da 10 × 10 mm

Un valore positivo indica più rame sul primo strato della coppia. Le coordinate sono `x min, y min → x max, y max` in millimetri. I pad citati identificano metallizzazioni presenti nella finestra. [Inventario di tutti i pad per strato e finestra limitante](windows.json).

| Coppia | Origine (0,0) | Origine (5,5) | Origine (5,0) | Origine (0,5) |
|---|---|---|---|---|
| F.Cu / B.Cu | +23,796 pp · 0,0 → 10,10 | **+28,759 pp** · 5,25 → 15,35 | +27,556 pp · 5,30 → 15,40 | +21,741 pp · 0,5 → 10,15 |
| In1.Cu / In4.Cu | +6,777 pp · 50,10 → 60,20 | +6,999 pp · 55,5 → 65,15 | **+8,882 pp** · 45,30 → 55,40 | −8,800 pp · 10,25 → 20,35 |
| In2.Cu / In3.Cu | +16,130 pp · 0,10 → 10,20 | +21,733 pp · 5,15 → 15,25 | **+22,789 pp** · 5,10 → 15,20 | +20,185 pp · 0,15 → 10,25 |

- **F.Cu/B.Cu** · Nella finestra peggiore 35,732% contro 6,973%. Sul fronte ricadono 45 pad, fra cui U11.1–5, U15.1–9 e pad di U17 e U8. Sul retro ricadono C1202.1/2, C1302.1 e TP14.1.
- **In1.Cu/In4.Cu** · Nella finestra peggiore 90,037% contro 81,155%, senza land sugli strati della coppia. Anche lontano dal bordo, a 10,25 → 20,35, rimane uno scarto di 8,800 pp a favore di In4, senza land. Il pad U4.69 compare nei massimi delle griglie (0,0) e (5,5).
- **In2.Cu/In3.Cu** · Nella finestra peggiore 33,744% contro 10,955%, con J1.SH su entrambi gli strati.

La griglia traslata lascia celle ritagliate al bordo da 25 o 50 mm². La loro densità è normalizzata all’area effettiva. I massimi assoluti di bordo sono **23,085 pp** su F.Cu/B.Cu a 15,35 → 25,40 (10 pad sul fronte fra cui L1301.2, zero sul retro), **13,090 pp** su In1.Cu/In4.Cu a 45,35 → 55,40 e **27,291 pp** su In2.Cu/In3.Cu a 45,0 → 55,5 (più rame su In3). Nelle ultime due finestre non ricadono pad sugli strati confrontati. Se il fabbricante applica lo stesso criterio anche alle celle ritagliate, proporre limiti per coppia di almeno **28,8 / 13,1 / 27,3 pp**, arrotondati per eccesso al decimo.

## Effetto delle guide

In uno scenario ideale di parità globale per area, a parità di superficie di pannello per ogni strato, occorrerebbero sulle guide **236,58 mm²** di rame in più su B.Cu rispetto a F.Cu, **29,42 mm²** in più su In4.Cu rispetto a In1.Cu e **50,10 mm²** in più su In2.Cu rispetto a In3.Cu, per scheda ripetuta nel pannello. Sono differenze nette di area. Capacità delle guide, distanze CAM, laminazione, distribuzione di spessori e limiti di processo richiedono riscontro del fabbricante. Anche se le guide ottenessero la parità globale, il rame aggiunto fuori Edge.Cuts avrebbe intersezione nulla con ciascuna finestra misurata sul PCB. Resterebbero perciò tutti gli scarti locali della tabella, anche quelli interamente interni.

## Controlli

Il modello unisce piste, piazzole e anelli effettivamente presenti per strato, grafica in rame e i due riempimenti, sottraendo i fori di 714 vie passanti e 36 pad forati. La frazione usa l’intero rettangolo Edge.Cuts, fori inclusi nel denominatore. Le giunzioni tra oggetti sovrapposti contano una volta sola. Il modello descrive l’area in pianta del rame nominale KiCad e non include correzioni di incisione o aggiunte CAM.

- Le quattro partizioni ricompongono ciascuna i sei totali con un residuo massimo di **0,000012 mm²** nelle tre esecuzioni, entro il limite di 0,1 mm².
- Il riempimento ricalcolato in memoria con le regole del progetto restituisce le stesse aree in tutte le finestre. Le **917 coppie** del manifest sono state verificate sia con il riempimento salvato sia con quello ricalcolato. Le quattro coppie del selettore USB provengono dalla prova salvata del checkpoint.
- Cambiando la tolleranza impostata per la discretizzazione delle curve da 100 a 400 nm, il massimo scarto osservato per strato è 0,389 mm² sul totale e 0,0382 mm² per finestra. I massimi per coppia restano nelle stesse finestre e variano al più di 0,0024 pp.
- Il DRC nativo sulla copia con le librerie risolte riproduce le **121 firme `via_dangling`** per tipo, severità, UUID e coordinate. Restano **289 aperture su 189 reti**, con conteggi per rete identici. **Zero chiusure** in questo studio. Il PCB e i vincoli coincidono byte per byte con gli ingressi verificati.

[Evidenza numerica e confronto DRC](verification.json) · [Aree di ciascuna finestra](windows.json) · [Checkpoint LCSC e verifiche USB](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json).

## Riproduzione

Usare KiCad 10.0.7. Dalla radice, con `KPY` impostato al Python dotato di `pcbnew` e `CLI` a `kicad-cli`, predisporre una cartella privata. Nell’ambiente isolato ARM64 puntare ai percorsi equivalenti visibili al runtime. Per il DRC, impostare `KICAD10_FOOTPRINT_DIR` sulla raccolta di footprint standard oppure risolvere la sua URI nella sola tabella privata.

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
R=hardware/phoenix-g1/migration-rk3562/review/dfm-lcsc-copper-balance
L="$E/phy-power-parallel"
S="$L/runs/eth-cfg-ext-lcsc"
D=$(mktemp -d)
P="$D/phy-power-parallel/runs/eth-cfg-ext-lcsc"
mkdir -p "$P" "$D/emmc-system/system/kicad" "$D/phy-compact-inductor/pcb"
cp "$S"/phy-joint.kicad_* "$S/fp-lib-table" "$L/layout-eth-cfg-ext-lcsc.json" "$P/"
cp -R "$E/emmc-system/system/kicad/"*.pretty "$D/emmc-system/system/kicad/"
cp -R "$E/phy-compact-inductor/Phoenix_Compact.pretty" "$D/phy-compact-inductor/"
cp -R "$L/hanrun-reviewed.pretty" "$D/phy-power-parallel/"

"$KPY" -B "$R/audit.py" "$P" > "$D/saved.json"
"$KPY" -B "$R/audit.py" "$P" --refill > "$D/refill.json"
"$KPY" -B "$R/audit.py" "$P" --curve-nm 400 > "$D/coarse.json"
"$KPY" -B "$R/audit.py" "$P" --connectivity-only > "$D/pairs.json"
"$KPY" -B "$R/audit.py" "$P" --connectivity-only --refill > "$D/refilled-pairs.json"
"$CLI" pcb drc --format json -o "$D/drc.json" "$P/phy-joint.kicad_pcb"
python3 -B "$R/compare.py" "$D/saved.json" "$D/refill.json" "$D/coarse.json" \
  "$S/drc.json" "$D/drc.json" "$D/pairs.json" "$D/refilled-pairs.json" > "$D/verification.json"
diff -u "$R/windows.json" "$D/saved.json"
diff -u "$R/verification.json" "$D/verification.json"
```

Padre Git `f95e00b8de3b48ce6268ef79607daae1b3f0eb28`. SHA-256 manifest `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. SHA-256 PCB `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
