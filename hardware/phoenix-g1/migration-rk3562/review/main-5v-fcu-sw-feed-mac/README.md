# MAIN-5V-FCU-SW-FEED-MAC

Su F.Cu, il tratto +5V_MAIN d3712a0b-5de1-45ae-827f-59e36e8d9eba
conserva gli estremi (28,50 / 27,75) e (28,50 / 29,15) mm. La sezione
fra y28,075 e y28,925 mm passa da 0,30 a 0,45 mm e il suo asse si
sposta di 0,075 mm a est. Due raccordi a 45° larghi 0,30 mm ricongiungono
la sezione agli estremi. Il rame editato resta in x28,0–29,0 e
y27,3–29,6 mm. Il confronto dei file dopo refill isola il delta alle
cinque piste e conferma che i piani In1/In4 sono identici.

La prova a 0,60 mm sull'intero asse ha generato sei nuove violazioni di
clearance. Due prove con tratto centrale da 0,55 mm e offset di 0,075 mm
hanno generato una violazione ciascuna verso U21.10 GND. L'ultima aveva
0,188 mm di clearance a fronte di 0,200 mm richiesti. La posa da 0,45 mm
conserva tutte le 121 firme DRC per severità, tipo, UUID e posizione.

La ricarica conserva i 574 gruppi elettrici, tutte le 289 coppie aperte
su 189 reti, le 917 coppie del checkpoint e le quattro del selettore USB.
I raccordi appartengono al gruppo elettrico originale di +5V_MAIN e la
via GND rilevata nella finestra locale conserva il proprio gruppo.
Zero chiusure candidate e zero adottate.

Il modello a sezioni rettangolari con rame esterno da 35 µm a 20 °C
stima 2,299 → 1,935 mΩ (−15,8%) sul solo tratto, inclusi i raccordi.
La caduta sotto carico e la temperatura richiedono verifica fisica.

## Riproduzione

Padre Git 424ab8a2 e checkpoint LCSC 8718a38e. Il replay adatta il delta
e i controlli del lotto F.Cu SW Vertical (85eb8d31), usando pcbnew e il
DRC nativo KiCad 10.0.7 con il verificatore USB del progetto. Il replay
salva il PCB candidato riempito e registra i suoi hash in evidence.json.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-sw-feed-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
