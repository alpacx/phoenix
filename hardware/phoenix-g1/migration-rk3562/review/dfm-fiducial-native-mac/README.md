# DFM-FIDUCIAL-NATIVE-MAC

Il candidato KiCad 10.0.7 aggiunge sei fiduciali globali isolati al
checkpoint LCSC. Le coordinate assolute riprendono le due terne con più
margine dello [studio server](https://github.com/alpacx/phoenix/tree/fce4f39a578b33183e850216cb8081ee1e23c427/hardware/phoenix-g1/migration-rk3562/review/dfm-fiducial-optical-window).
La terna comune alle due facce avrebbe un margine residuo di 0,003484 mm
nel punto nord-est. Le terne distinte conservano almeno 0,224 mm sul fronte
e 0,848 mm sul retro nel modello con errore radiale di 0,10 mm.

| Faccia | Riferimenti e coordinate XY in mm |
|---|---|
| Fronte | FID1 (15,10 / 7,90), FID2 (79,60 / 6,00), FID3 (80,50 / 37,30) |
| Retro | FID4 (15,60 / 4,40), FID5 (87,50 / 8,90), FID6 (81,10 / 36,70) |

Il footprint ufficiale `Fiducial_1mm_Mask2mm` fornisce il disco e
l'apertura prescritti. La variante `Fiducial_1mm_Mask3mm` allargherebbe
l'apertura rispetto al requisito, che prevede un campo ottico libero
di 3 mm e un'apertura di 2 mm. Il replay usa la libreria installata con
KiCad 10 e gli strumenti Phoenix per composizione e verifica USB.
La libreria è CC BY-SA 4.0 con eccezione per i progetti e gli export.
[Licenza ufficiale KiCad](https://www.kicad.org/libraries/license/)

Il DRC conserva le 121 firme per tipo, severità, UUID e XY, sia prima
sia dopo refill. Le aperture per rete restano 289 su 189 reti. Il DRC
può selezionare estremi diversi per rappresentare le stesse isole.
Rimuovendo i sei footprint dal file candidato, il PCB coincide byte
per byte con il padre alla stessa fase di salvataggio, inclusi rame,
fori, zone e ritorni In1/In4. La variante con selettore USB conserva
917 coppie layout e quattro verifiche USB. I sei pad risultano isolati
dopo reload e i Gerber confermano dodici flash, sei di rame Ø1,00 mm
e sei di maschera Ø2,00 mm, senza flash di pasta ai sei centri.

Aperture sul candidato 289 → 289. Chiusure elettriche candidate e
adottate 0. La lettura ottica sulla linea, la sequenza di montaggio e
l'eventuale integrazione definitiva restano da verificare. Ore
effettive non rilevate.

## Riproduzione

Dalla radice del feature su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/dfm-fiducial-native-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il candidato è in `run/refill-native/phy-joint.kicad_pcb`, con progetto
e regole copiati dal checkpoint. Il delta è definito dalle sei pose di
[replay.py](replay.py). UUID e SHA-256 sono in [evidence.json](evidence.json).
