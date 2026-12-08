# MAIN-5V-IN3-SOUTH-TRUNK-MAC

Su In3.Cu il ramo +5V_MAIN conserva l'asse y35,30 mm e gli estremi
x20,10 e x48,35 mm. Sul segmento 911b0f10-1531-46eb-af2e-4a6341dfe42a
la sezione da x35,50 a x42,00 mm passa da 1,50 a 2,00 mm. Le due code
sono riprodotte sullo stesso asse con gli UUID fissati nel replay e
larghezza originale. Il confronto integrale dopo refill isola il delta
ai tre segmenti e conferma l'identità di piani In1/In4, vie, fori,
componenti e altro rame.

La posa iniziale da x23,00 a x42,00 mm è respinta dal DRC nativo.
Il corto coinvolge 8e4e89ec-f789-4271-aa28-740317441634 a
(31,625; 36,500) mm. La violazione di distanza coinvolge
70b4c468-23c7-4344-b2fb-f2bc59bdbc53 a (34,200; 36,600) mm.
La sezione orientale evita entrambe.

Il candidato ricaricato conserva le 121 firme DRC per tipo, severità,
UUID e XY, le 289 aperture su 189 reti e tutte le 574 isole dei pad.
Le due code sono continue con la nuova sezione. Il ramo conserva 26 pad,
quattro isole delle vie GND locali, 917 coppie e quattro verifiche USB.
Il modello rettangolare a 20 °C con rame interno nominale di 15,2 µm
stima 21,361 → 20,132 mΩ per il segmento completo (−5,75%).
Corrente, caduta sotto carico e temperatura restano da qualificare.
Zero chiusure candidate e zero adottate.

## Riproduzione

Padre Git b0ecac7e e checkpoint LCSC 8718a38e. La procedura riusa il
replay del lotto MAIN-5V-IN3-EAST-SPAN-MAC (e19b1fd6), le verifiche di
connettività Phoenix del selettore USB e DRC, refill e reload nativi
KiCad 10.0.7. Il replay e [il rapporto](evidence.json) identificano
il candidato ricaricabile tramite SHA-256.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-south-trunk-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
