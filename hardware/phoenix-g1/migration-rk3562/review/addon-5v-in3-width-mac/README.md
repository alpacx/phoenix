# ADDON-5V-IN3-WIDTH-MAC

Il candidato allarga da 1,00 a 1,20 mm il tratto orizzontale da 5,40 mm
di +5V_ADDON su In3.Cu, fra (65,350; 3,300) e (70,750; 3,300) mm.
Il delta riguarda il solo UUID `e9ab9573-d5a0-40cc-8a95-7e25b2cd26e3`.
Il confronto byte per byte dopo refill, ripristinando nel testo la
larghezza iniziale, verifica tutti gli altri oggetti e il rame dei
piani, compresi In1 e In4. Il padre Git è `16e9ed9f`. Gli hash completi
del PCB LCSC e del candidato sono in [evidence.json](evidence.json).

Dopo refill e ricarica KiCad conserva le 121 firme DRC per tipo,
severità, UUID e posizione e le 289 aperture, con conteggi invariati
per ciascuna delle 189 reti. Il confronto delle aperture usa i
conteggi per rete perché KiCad può cambiare gli estremi rappresentativi
delle linee di collegamento anche su reti senza modifiche al rame. Restano continue le 917 coppie del
checkpoint e le quattro del selettore USB. Il tronco, U8101.5, C8102.1
e gli otto pad di alimentazione J3 condividono la stessa isola del
padre. I sei pad GND J3 conservano la propria isola di ritorno,
separata dall'alimentazione. Chiusure candidate e adottate pari a zero.

Per il solo tratto, il modello di rame rettangolare a 20 °C con
spessore assunto di 35 µm stima 2,660 → 2,217 mΩ (−16,7%).
La stima esclude transizioni e contatti. Caduta, corrente e temperatura
del percorso completo restano da qualificare a banco.

## Riproduzione

Dalla root del feature, con KiCad 10.0.7 su macOS. Il replay riusa
pcbnew, kicad-cli e il verificatore Phoenix di continuità con selettore
USB. Il controllo della posa deriva dalla procedura J3-5V-SPOKES-MAC.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/addon-5v-in3-width-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il candidato ricaricato è in `run/refill-candidate/phy-joint.kicad_pcb`.
