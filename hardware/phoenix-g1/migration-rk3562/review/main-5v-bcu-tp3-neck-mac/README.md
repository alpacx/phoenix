# MAIN-5V-BCU-TP3-NECK-MAC

Sul checkpoint LCSC, il segmento B.Cu di +5V_MAIN
`4dde4774-279e-44d0-8343-86680146eaaa` collega (45,60; 33,40) e
(45,60; 32,50) mm sul ramo di TP3. Il candidato porta da 0,30 a
0,50 mm la larghezza su tutti i 0,90 mm. Il rame risultante resta entro
x45,35–45,85 e y32,25–33,65 mm, con gli estremi esistenti.

Dopo refill indipendente e ricarica, la larghezza è l’unica differenza tra
i due PCB. Rimangono 121 firme DRC per tipo, severità, UUID e XY, 289 aperture
su 189 reti e gli stessi 574 gruppi elettrici. Verificate 917 coppie e quattro
del selettore USB, la continuità TP3.1–C1203.1 nel gruppo +5V_MAIN e le isole
delle quattro vie GND più vicine. Le zone riempite coincidono. Saldo del
candidato e saldo adottato entrambi zero.

Per il solo tratto, il modello rettangolare a 20 °C con rame esterno
da 35 µm stima 1,478 → 0,887 mΩ (−40%). La misura sotto carico,
la temperatura e l’impedenza dei ritorni restano da qualificare.

## Riproduzione

Padre Git `f5781bc48c1896206ea7c1e45c6208e440918eca`.
Il replay adatta il [replay dell’ingresso nord-est](https://github.com/alpacx/phoenix/commit/1fe0bfe6dee4d659e3d34bf70cdeacdae125aed3)
e riusa KiCad 10.0.7 ARM64 e l’audit USB del progetto. Anche l’editor
KiCad consente di cambiare la larghezza del singolo segmento dalle
proprietà. Il replay permette di ripetere la modifica per UUID e verificare
il risultato senza interventi manuali. [Manuale KiCad](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.pdf#page=75)

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-bcu-tp3-neck-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
