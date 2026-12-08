# MAIN-5V-IN3-WEST-SPAN-MAC

Su In3.Cu il tratto +5V_MAIN 332fd547-8a3e-4f1b-a142-7e1da5f23941
mantiene l'asse y35,25 mm e gli estremi x13,75 e x20,05 mm.
La sezione da x15,25 a x16,65 mm passa da 1,50 a 2,00 mm.
Le due code mantengono la larghezza iniziale. Il confronto integrale
dopo refill e reload isola la modifica ai tre segmenti e verifica che
i ritorni In1/In4, vie, fori, componenti e altro rame siano identici.

La prima posa a 2,00 mm, da x15,25 a x18,25 mm, lasciava 0,025 mm
dalla via +3V3_SYS 531d1c85-d3b0-4889-aff2-22ae74bacfa6
a (17,60; 36,50) mm, a fronte di 0,200 mm richiesti dal DRC.
La posa più corta conserva le 121 firme preesistenti per tipo, severità,
UUID e XY e le 289 aperture su 189 reti. Dopo reload risultano continui
i due raccordi aggiunti e invariati i gruppi dei 26 pad del ramo e della
via GND locale. Passano le 917 coppie del layout e le quattro USB.

Il modello di resistenza della sola pista con rame interno nominale
di 15,2 µm a 20 °C stima 4,764 → 4,499 mΩ (−5,56%).
Portata, caduta sotto carico e temperatura richiedono qualifica.
Zero chiusure candidate e zero adottate.

## Riproduzione

Padre Git 51aae835, checkpoint LCSC 8718a38e. Si riusano il replay
del lotto SOUTH-TRUNK (261ea06b), le verifiche Phoenix del selettore
USB e DRC, refill e reload nativi KiCad 10.0.7.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-west-span-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
