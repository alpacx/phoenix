# MAIN-5V-FCU-SW-VERTICAL-MAC

Il tratto +5V_MAIN b8c5883c-686b-4f13-98b8-1b82843690f7 su F.Cu
conserva gli estremi (27,30; 30,35) e (27,30; 32,65) mm. Fra y31,325 e
y32,425 mm la larghezza passa da 0,30 a 0,34 mm e l'asse da x27,300
a x27,325 mm. Due raccordi a 45° e le code da 0,30 mm chiudono il delta
entro x26,85–27,75 e y29,90–33,10 mm.

Le prove su copie KiCad salvate e riempite hanno inizialmente dato
3 nuove violazioni a 0,60 mm con asse x27,35, 2 a 0,45 mm sullo stesso
asse, 2 a 0,45 mm con asse x27,25 e 1 a 0,40 mm con asse x27,30.
La pista LCD_CS_N a ovest e il pad GND U20.2 a est limitano l'allargamento.
Il modello a sezioni rettangolari con rame esterno da 35 µm a 20 °C
stima 3,776 → 3,598 mΩ (−4,7%) per il tratto, inclusi i raccordi.
La caduta sotto carico e la temperatura richiedono verifica fisica.

Dopo refill e ricarica KiCad conserva le 121 firme DRC per tipo,
severità, UUID e posizione, 574 gruppi elettrici, 917 coppie pregresse
e 4 del selettore USB. I quattro raccordi appartengono al gruppo
+5V_MAIN originale. I piani In1/In4 sono identici e il gruppo della
via GND rilevata nella finestra estesa conserva la continuità.
Restano 289 aperture su 189 reti, con zero chiusure candidate e adottate.

## Riproduzione

Padre Git 0f437f5b e checkpoint LCSC. Il replay riusa il delta e i
controlli del lotto F.Cu West Vertical (e3c69c46), le API pcbnew e
il DRC nativo KiCad 10.0.7, oltre al verificatore Phoenix del selettore
USB. `evidence.json` riporta hash padre e candidato. Il replay produce
il PCB candidato con refill nella directory di output.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-sw-vertical-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
