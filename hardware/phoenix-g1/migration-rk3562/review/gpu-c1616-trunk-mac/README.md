# GPU-C1616-TRUNK-MAC

Quattro pose native sulla copia privata del checkpoint LCSC
`8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
Le due pose frontali terminano sul tronco F.Cu a (46,25; 18,70) mm.
Il DRC e la maschera strati della piazzola collocano C1616.1 su B.Cu.
Dopo l'estensione pubblicata a registro, le due pose posteriori hanno
raggiunto la via VDD_GPU esistente a (44,825; 19,025) mm senza nuovi fori.

| Posa | Larghezza × lunghezza (mm) | Resistenza stimata (mΩ) | Nuove firme DRC al reload e al refill | Aperture dopo refill | Proiezione fuori dal piano GND adiacente (mm²) |
|---|---:|---:|---:|---:|---:|
| F.Cu diretta | 0,25 × 3,868 | 7,62 | 6 | 289 | 0 / 1,016 |
| F.Cu con deviazione sud | 0,25 × 4,474 | 8,82 | 20 | 289 | 0,210 / 1,167 |
| B.Cu diretta | 0,30 × 5,172 | 8,49 | 7 | 288 | 0,161 / 1,622 |
| B.Cu con gomito | 0,30 × 5,448 | 8,95 | 9 | 288 | 0,186 / 1,704 |

Per ogni posa si conservano 121 firme DRC pregresse per tipo, severità,
UUID e coordinate, 917 coppie di continuità e quattro verifiche USB.
Tolti i soli segmenti aggiunti, i file ricaricati e riempiti coincidono
byte per byte con il padre trattato allo stesso modo. Il confronto include
rame, fori, componenti e piani In1/In4. La copertura sotto il nuovo rame
usa la proiezione dei poligoni su In1 per F.Cu e su In4 per B.Cu.

Entrambe le pose posteriori uniscono C1616.1 al tronco. L402.2 resta in
un'isola separata. La diretta attraversa VCCA_1V8, due piste GND e il
land C1645.1. Il gomito evita il land C1645.1, ma incrocia ancora entrambi
i ritorni GND e viola le distanze dalle vie LPDDR4_DQ13_B e LPDDR4_DQS1N_B.
Le aperture rimangono distribuite su 189 reti in tutte le pose.
Chiusure idonee e adottate **0**. Il PCB adottato resta a **289 aperture**.

Le resistenze sono stime della sola pista con rame da 35 µm a 20 °C.
La caduta al carico segue ΔV = I × R e richiede di includere via, tronco
e percorso di ritorno. Il limite SoC, il transitorio e la temperatura
restano da qualificare. Per riprendere serve una finestra concordata
per riposare i due ritorni GND posteriori oppure una transizione su
strato interno con verifica del riferimento DDR.

## Riproduzione

Dalla radice del feature con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/gpu-c1616-trunk-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il replay riusa pcbnew, kicad-cli e il verificatore Phoenix del selettore
USB. Le verifiche geometriche usano i poligoni nativi di KiCad.
[evidence.json](evidence.json) contiene coordinate, UUID, firme
differenziali e SHA-256 delle copie riproducibili.
