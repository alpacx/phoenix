# MEM-RAIL-MID-FCU-MAC

Due pose in rame nativo del raccordo +1V1_LPDDR4 fra i segmenti
`160c7177-1892-41a0-9284-058be84aa066` (34,750 / 18,575 mm) e
`4cdad6ad-61b0-422d-bfe7-33f02d353007` (39,750 / 18,050 mm).
Il ramo ovest raggiunge L403.2 sul padre LCSC
`8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
Le prove aggiungono tre piste F.Cu da 0,200 mm per posa nella finestra
prenotata. Rame preesistente, land, fori, passivi e regole sono fissi.

| Posa | Lunghezza | Nuovi marker DRC | Copertura sotto la mezzeria In1 |
| --- | ---: | --- | ---: |
| Nord | 5,311 mm | 19 (7 corti, 4 incroci, 6 ponti maschera, 2 clearance) | 534/534 |
| Sud | 5,859 mm | 30 (15 corti, 3 incroci, 6 ponti maschera, 6 clearance) | 371/590 |

Nord attraversa il fanout EXP_GPIO0 a (36,750 / 17,750 mm) e il ritorno
GND della fila 1E. Presso la via GND a (38,050 / 18,150 mm) la distanza
effettiva è 0,0993 mm su 0,2000 mm richiesti. Sud attraversa EXP_GPIO1
presso (37,250 / 18,750 mm) e interseca il fanout LCD_DC e LCD_RESET_N,
la via LCD_SCLK e il ritorno GND della fila 1F. Presso la via LCD_RESET_N
a (35,900 / 19,175 mm) la distanza è 0,0888 mm su 0,2000 mm richiesti.

Su entrambe le copie ricaricate, anche dopo refill, il ramo est risulta
topologicamente unito a L403.2 e il contatore scende da 289 a 288.
Le 121 firme DRC pregresse coincidono per tipo, severità, UUID e XY.
Passano 917 coppie pregresse e i quattro controlli del selettore USB.
I poligoni GND In1/In4 coincidono con il padre. La sola resistenza
geometrica stimata del tratto aggiunto vale 13,08 mΩ a nord e 14,43 mΩ
a sud con rame da 35 µm a 20 °C. Restano da qualificare corrente,
caduta, transitori e integrità del ritorno. Entrambe le pose sono
respinte per i corti. **Zero chiusure adottabili o adottate.**

Per proseguire serve concordare un cambio di strato con transizioni
autorizzate, oppure la riposa dei fanout e dei ritorni coinvolti.
Il router locale del progetto usa aree conservative ed è destinato
alla stima geometrica di collegamenti a bassa corrente. È stato usato
per orientare la prova, mentre il verdetto proviene dal DRC nativo e
dalle copie ricaricate. Il replay riprende la procedura U8–U10 e gli
strumenti condivisi per delta rame, connettività e composizione USB.

## Riproduzione

Dalla radice del worktree, con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
m=hardware/phoenix-g1/migration-rk3562
r="$m/review/mem-rail-mid-fcu-mac"
layout="$m/experiments/phy-power-parallel"
scratch=$(mktemp -d)
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
PYTHONPATH="$PWD/hardware/phoenix-g1/tools:$PWD/$layout" \
  "$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$r/replay.py" "$layout/runs/eth-cfg-ext-lcsc" "$scratch"
cmp "$scratch/evidence.json" "$r/evidence.json"
```

[evidence.json](evidence.json) conserva hash PCB, UUID, coordinate,
misure e firme DRC prima e dopo refill. I PCB delle due prove si
rigenerano in `scratch/north` e `scratch/south`.
