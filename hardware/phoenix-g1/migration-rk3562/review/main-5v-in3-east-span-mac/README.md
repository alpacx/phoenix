# MAIN-5V-IN3-EAST-SPAN-MAC

Su In3.Cu il tratto +5V_MAIN `a683aaed-8833-4014-b8bb-21ad98c3b15c`
mantiene gli estremi (70,75 / 13,00) e (66,45 / 13,00) mm. Il coupon
allarga da 1,00 a 1,25 mm i 3,10 mm orientali. I 1,20 mm occidentali,
da (67,65 / 13,00) a (66,45 / 13,00) mm, conservano larghezza e asse
originali con UUID `85102e97-a2d9-4aea-a17e-0bdfc11fd143`. L’allargamento
uniforme è stato respinto dal DRC nativo. Il gioco verso la via GND
`a948e7ce-969b-4ba6-9cf3-8788cdb6985b` a (66,80 / 14,00) mm
scendeva a 0,075 mm contro 0,200 mm richiesti.

Dopo refill e reload, la posa parziale conserva 121 firme DRC per tipo,
severità, UUID e XY. Conserva anche le 289 aperture su 189 reti, le 574
isole elettriche, 917 coppie del layout e 4 del selettore USB. Il nuovo
segmento è continuo con il tratto allargato. I 26 pad del ramo e le quattro
vie GND locali conservano le rispettive isole. Il confronto integrale
dei file ricaricati verifica che piani In1/In4, fori, pad, componenti
e altro rame coincidano con il padre dopo refill.

Il modello a sezione rettangolare con rame interno nominale di 15,2 µm
a 20 °C stima 4,877 → 4,174 mΩ per il tratto, una riduzione del 14,4%.
Corrente, caduta sotto carico e temperatura restano da qualificare.
Zero chiusure candidate e zero adottate.

## Riproduzione

Padre Git `ceca3c77`, checkpoint LCSC `8718a38e`. Il replay adatta
la procedura del lotto [MAIN-5V-IN3-SOUTH-NECK-MAC](https://github.com/alpacx/phoenix/commit/171e9db8),
riusa il controllo di connettività Phoenix del selettore USB ed esegue
[DRC, refill e salvataggio nativi](https://docs.kicad.org/10.0/en/cli/cli.html)
con KiCad 10.0.7. Due esecuzioni hanno prodotto lo stesso PCB
ricaricabile e lo stesso rapporto [evidence.json](evidence.json).

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-east-span-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
