# MAIN-5V-IN3-WEST-RISER-MAC

Su copia privata del checkpoint LCSC, il segmento di +5V_MAIN
`01813467-3d5c-4433-8495-781990494682` su In3.Cu passa da 1,00 a
1,25 mm di larghezza. Mantiene l'asse di 2,00 mm fra (16,30; 31,30) e
(18,30; 31,30) mm. La modifica resta nella finestra prenotata x15,55–19,05
e y30,55–32,05 mm.

Dopo il refill e il reload, il confronto serializzato consente la sola
variazione di larghezza, quindi certifica anche l'identità delle geometrie
dei piani In1 e In4. Il confronto DRC per tipo, severità, UUID e XY conserva
le 121 firme. Il saldo resta 289 aperture su 189 reti. Il verificatore
Phoenix conferma 917 coppie del layout e quattro del selettore USB.
Il confronto dei gruppi fisici verifica i 26 pad del ramo +5V_MAIN e le isole di otto
vie di massa nella finestra di verifica. Un secondo replay rigenera il PCB byte per byte. I dati e lo SHA-256 del candidato
sono in [evidence.json](evidence.json).

Il modello resistivo del solo tratto, con rame interno ipotizzato da
15,2 µm a 20 °C, stima 2,268 → 1,815 mΩ, una riduzione del 20%. Caduta
sotto carico, temperatura e qualifica produttiva restano da verificare.
Zero chiusure candidate e zero adottate.

## Riproduzione

Padre Git `11701e4c0f27aa0b48fb1fd37be9da422ef60177`. Il replay adatta il
verificatore del tratto ovest, usa pcbnew per la modifica puntuale e
kicad-cli 10.0.7 per DRC e refill. Riusa la connettività Phoenix del
selettore USB. KiCad è una dipendenza locale GPL v3 o successiva. Il
feature contiene il replay e le evidenze. [Manuale KiCad CLI](https://docs.kicad.org/10.0/en/cli/cli.html) · [Licenze KiCad](https://www.kicad.org/about/licenses/)

Dalla radice del feature su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-west-riser-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
