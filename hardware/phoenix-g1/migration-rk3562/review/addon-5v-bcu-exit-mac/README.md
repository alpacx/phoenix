# ADDON-5V-BCU-EXIT-MAC

Due tratti B.Cu di +5V_ADDON sono stati allargati sulla copia LCSC
del checkpoint. Il padre Git è `bf361c0b67f81f7a366bd1b7b81ed340dd3061a4`.
Gli hash PCB sono in [evidence.json](evidence.json).

| UUID | Asse XY (mm) | Lunghezza | Larghezza prima → dopo |
|---|---|---:|---:|
| `58381d73-2382-4cb4-b3b0-afd26e9bd3f1` | (75,70; 8,00) → (74,48; 8,00) | 1,220 mm | 0,30 → 0,65 mm |
| `a3ae1bf2-749e-4b8c-8535-00d0fcd9db60` | (75,70; 6,75) → (75,70; 8,00) | 1,250 mm | 0,30 → 0,35 mm |

La prova con tratto verticale da 0,45 mm produce due clearance sotto
0,200 mm verso EXP_GPIO1. KiCad riporta 0,1750 mm verso la pista e
0,1605 mm verso U8101.6. I marker con UUID e XY sono in
[rejected-045.json](rejected-045.json). Riducendo il verticale a 0,35 mm
si recuperano 0,050 mm geometrici di clearance verso entrambi gli ostacoli.

Dopo refill e ricarica il confronto conserva 121 firme DRC per tipo,
severità, UUID e XY, e 289 aperture su 189 reti con gli stessi conteggi
per rete. La scelta dei terminali del ratsnest può cambiare fra oggetti
equivalenti. Il verificatore Phoenix conferma 917 coppie del checkpoint e
4 del selettore USB. Entrambi i tratti appartengono all'isola di U8101.5,
C8102.1 e degli otto pad di alimentazione J3. I sei pad GND J3 conservano
la propria isola di ritorno, separata da +5V_ADDON. Ripristinando nel testo
le due larghezze iniziali, i PCB ricaricati coincidono byte per byte,
incluso il rame In1/In4. Zero chiusure candidate e zero adottate.

Per i due soli tratti, il modello a sezione rettangolare con rame da
35 µm e resistività a 20 °C stima 4,06 → 2,68 mΩ, circa −34%.
Corrente, temperatura e tolleranze del fabbricante restano da qualificare.
Ore effettive non rilevate.

## Riproduzione

Dalla root del feature, con KiCad 10.0.7 su macOS. Il replay riusa pcbnew,
kicad-cli e il verificatore Phoenix già usati per ADDON-5V-FCU-FEED-MAC.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/addon-5v-bcu-exit-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il candidato è in `run/refill-candidate/phy-joint.kicad_pcb`. Passando
`0.45` come secondo argomento su un nuovo output si riproduce il rifiuto
per due clearance in `candidate/drc.json`.
