# MAIN-5V-IN3-WEST-VERTICAL-MAC

Su copia privata del checkpoint LCSC, il segmento di +5V_MAIN
`81d51ba0-77a0-4f69-a130-4ec09bb3b8c0` su In3.Cu passa da 1,00 a
1,25 mm. Il suo asse verticale misura 2,20 mm e unisce (20,10; 33,10)
a (20,10; 35,30) mm. L'ingombro del rame candidato è x19,475–20,725
e y32,475–35,925 mm, entro il perimetro pubblicato.

Il confronto serializzato dopo refill e reload ammette la sola variazione
di larghezza. I piani In1 e In4 sono identici. Il DRC conserva le 121 firme
per tipo, severità, UUID e XY. Restano 289 aperture su 189 reti. Il
replay conferma le stesse 574 isole elettriche dei pad per UUID. KiCad può
scegliere oggetti diversi per rappresentare la stessa apertura. Il verificatore Phoenix conferma le 917 coppie del layout e le quattro
del selettore USB. Il replay confronta anche l'isola da 26 pad del ramo
+5V_MAIN e le isole di cinque vie GND vicine. Due esecuzioni rigenerano lo stesso
PCB byte per byte. Hash e risultati sono in [evidence.json](evidence.json).

Per il solo tratto, il modello a sezione rettangolare con rame interno
nominale di 15,2 µm a 20 °C stima 2,495 → 1,996 mΩ (−20%). Caduta sotto
carico e temperatura restano da misurare. Zero chiusure candidate e zero
adottate.

## Riproduzione

Padre Git `da41e0aa`, PCB LCSC `8718a38e`. Il replay adatta il
verificatore del [riser ovest](https://github.com/alpacx/phoenix/commit/f0a925d7)
e riusa le verifiche di connettività Phoenix del selettore USB. Usa pcbnew
per l'edit puntuale e kicad-cli 10.0.7 per DRC e refill. KiCad è una
dipendenza locale. [Manuale KiCad CLI](https://docs.kicad.org/10.0/en/cli/cli.html) · [Licenze KiCad](https://www.kicad.org/about/licenses/)

Dalla radice del feature su macOS

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-west-vertical-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
