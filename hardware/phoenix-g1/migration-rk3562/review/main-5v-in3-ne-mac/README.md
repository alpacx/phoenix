# MAIN-5V-IN3-NE-MAC

Sul padre Git `1bd24be4906dfec160bee9740e69eb2172affde5`, il tratto
+5V_MAIN In3.Cu `a99793d8-020a-4f5a-a8e7-b41df5a8807a` passa da
**1,00 a 1,08 mm**. L'asse resta fra (78,50; 7,70) e (77,75; 8,45) mm.
Il delta riusa KiCad 10.0.7, il replay Mac di ADDON-5V-IN3-J3-BRANCH-MAC
e il verificatore Phoenix del checkpoint LCSC.

La prova da 1,30 mm è stata scartata al primo reload. KiCad ha rilevato
clearance di 0,10 mm verso due tratti VDD_LOGIC
(`2fc7b081-05ac-4744-a802-789308dca73e`, `ecc35e87-862a-4a33-ab2c-3d5a9b086294`)
e di 0,15 mm verso il tratto +1V1_LPDDR4 `25a67333-bd6b-4a4f-ae07-a5e51653f04e`,
contro 0,20 mm richiesti. La variante da 1,08 mm ritrae il bordo di
0,11 mm rispetto a quella da 1,30 mm e conserva le 121 firme DRC per tipo,
severità, UUID e posizione, con 289 aperture su 189 reti dopo refill e reload.

Il checkpoint conserva le 917 coppie verificate e i quattro collegamenti
del selettore USB. TP3.1 raggiunge C1203.1, C8101.1 e U8101.3/4 attraverso
la stessa isola +5V_MAIN. Le isole GND di C8101.2, C444.2 e C434.2
conservano gli stessi oggetti e restano separate dal positivo. Ripristinando
la sola larghezza originaria, il candidato ricaricato coincide byte per byte
con il padre preparato allo stesso modo, inclusi In1/In4, fori, land e altro rame.

Per il solo tratto di 1,061 mm, il modello a sezione rettangolare con
rame da 35 µm e resistività a 20 °C stima **0,522 → 0,484 mΩ** (−7,4%).
Corrente, temperatura, tolleranze CAM e impedenza del ritorno sull'assieme
restano da qualificare. Zero chiusure candidate e zero adottate.

## Riproduzione

Dalla root del feature, con KiCad 10.0.7 su macOS.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-ne-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```

Due replay hanno prodotto PCB ed [evidenza](evidence.json) byte-identici.
