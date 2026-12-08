# VDD-CPU-C1605-C1607-MAC

Due pose in rame B.Cu da 0,40 mm su copie del checkpoint LCSC
`8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
Perimetro x32,40–44,75 e y31,45–36,15 mm. Nessuna via o modifica di posa
dei componenti. Il rame aggiunto si rigenera con UUID deterministici.

| Posa | Lunghezza | R a 20 °C, rame 35 µm ipotizzato | Nuove firme DRC dopo reload e refill | Riferimento In4 dopo refill |
|---|---:|---:|---:|---:|
| Sud | 14,023 mm | 17,27 mΩ | 4 | 1.407/1.407 campioni |
| Centrale | 12,886 mm | 15,87 mΩ | 6 | 1.140/1.294 campioni |

A sud il rame incrocia WIFI_VBAT_PG e viola le distanze da +3V3_PMU e
TP3.1 (+5V_MAIN). Al centro incrocia WIFI_VBAT_PG e +3V3_PMU, tocca una
via +3V3_IO e viola altre distanze, fra cui quella dalla via PMIC_INT_N.
Le 121 firme pregresse coincidono per tipo, severità, UUID e posizione.

Entrambe le copie conservano le 917 coppie pregresse e superano le
quattro verifiche del selettore USB. C1605.1 e C1607.1 risultano uniti
nella connettività KiCad, ancora separati dall'uscita L1001.2. I ritorni
C1605.2–C1607.2 sono continui e il confronto con il padre riempito
restituisce delta di area GND zero per In1 e In4. Le resistenze sono
stime del solo raccordo. Caduta, transitori e capacità di corrente
richiedono una geometria valida e un budget del ramo.

Il DRC conta 289→288 aperture grezze per posa anche dopo refill. Le due
pose sono respinte per le regressioni DRC, con zero chiusure idonee e
zero adottate. Per riprendere serve concordare il passaggio a un altro
strato o la riposa dei rami WIFI_VBAT_PG e +3V3_PMU; la posa sud deve
anche aggirare TP3. Il router locale è stato consultato per il corridoio
a rame fisso. Il replay riusa l'integrazione nativa KiCad, il confronto
rame condiviso e il controllo USB già presenti nel progetto. Il router
interattivo KiCad permette di deviare le piste, mentre il replay
registra le coordinate e rende verificabili gli UUID delle due pose.
[CLI KiCad 10](https://docs.kicad.org/10.0/en/cli/cli.html#pcb-drc)

## Replay

Dalla radice del worktree, con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
m=hardware/phoenix-g1/migration-rk3562
r="$m/review/vdd-cpu-c1605-c1607-mac"
layout="$m/experiments/phy-power-parallel"
scratch=$(mktemp -d)
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
PYTHONPATH="$PWD/hardware/phoenix-g1/tools:$PWD/$layout" \
  "$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$r/replay.py" "$layout/runs/eth-cfg-ext-lcsc" "$scratch"
cmp "$scratch/evidence.json" "$r/evidence.json"
```

Due replay hanno restituito evidenze byte per byte identiche.
[evidence.json](evidence.json) contiene hash, delta rame, riscontri DRC
per UUID e XY, connettività e copertura del riferimento.
