# Lancio U1.1P14 per SOC_VBUS_DET

Base `layout-eth-cfg-ext.json`, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. L'audit USB `0f4c8c9` verifica l'isola C1503.1–R1505.2–R1506.1 a circa (37; 34,4) mm. L'unione residua parte da U1.1P14, a (46,9; 23,9) mm. I due tentativi verso R1505.2 con maglie da 50 e 25 µm non trovano un percorso.

Il controllo frontale a 50, 25 e 12,5 µm trova rispettivamente 90, 343 e 1.341 celle raggiungibili e zero centri per una via passante ordinaria. Un esame separato usa le forme KiCad per via da 0,45/0,20 mm e pista da 0,20 mm, campionando ogni quadrante diagonale a 12,5 µm. In ogni quadrante C1606.2 oppure C1634.1 intercetta i 37 centri che rispettano le piazzole di U1 e l'allontanamento dalla propria piazzola. Ignorare in memoria le sole due forme posteriori lascia conflitti su più strati in tutti i siti. Nei quadranti settentrionali ricorrono il rail LPDDR4, GND e le linee EXP. A sud-est ricorrono GND, EXP_I2C_SCL e WIFI_HOST_WAKE. I siti condizionali coprono geometrie diagnostiche, poiché una modifica dovrebbe anche ripristinare bypass e ritorni.

Come controllo indipendente sul settore U1, THERMAL_SHUTDOWN da 1R13 verso R1507.1 non raggiunge l'isola. Il controllo esatto dei quattro quadranti trova ancora zero siti con le piazzole fisse. C1606.2 compare come ostacolo in tutti i quadranti. L'esame restituisce il primo pad bloccante per centro, quindi i conteggi sono sensibili all'ordine di visita.

Il PCB adottato resta invariato. Le 917 coppie del layout, quattro coppie USB e la verifica dei piani restano quelle del checkpoint padre.

## Riproduzione

Dalla radice del progetto, con `$K` impostato al Python di KiCad:

```sh
D=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
R=hardware/phoenix-g1/migration-rk3562/review/u1-soc-vbus-det
T=hardware/phoenix-g1/tools
pcb="$D/runs/eth-cfg-ext/phy-joint.kicad_pcb"
"$K" -B "$R/diagonal_launch.py" "$pcb" 1P14
"$K" -B "$R/diagonal_launch.py" "$pcb" 1P14 C1606.2 C1634.1
"$K" -B "$R/diagonal_launch.py" "$pcb" 1R13
"$K" -B "$T/route_open_join.py" "$pcb" /tmp/unused.kicad_pcb \
  --a U1.1P14 --b R1505.2 --grid .025 --margin 2 --guard .35 --dry
"$K" -B "$T/route_open_join.py" "$pcb" /tmp/unused.kicad_pcb \
  --a U1.1R13 --b R1507.1 --grid .025 --margin 2 --guard .35 --dry
```

Per ripetere il controllo frontale utilizzare `screen_eth_phy_escape_sites.front_reach` con finestra (43,5; 20,5; 50; 27,5) mm. Le guardie erano 0,35 mm sulle griglie da 50 e 25 µm e zero sulla griglia da 12,5 µm.
