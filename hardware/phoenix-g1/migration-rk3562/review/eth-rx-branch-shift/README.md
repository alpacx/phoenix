# Ramo RXD0 alla strap e lanci MAC RX

Il checkpoint adottato PHY_CFG_EXT ha SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. L'unione PHY_RXD0 rimasta aperta va da U5.25 al gruppo R507.2–R526.1. La prova agisce sulla via di PHY_RXCLK e sui due segmenti incidenti, mantenendo PHY_RXD1 e i rail fissi. I centri provati si allontanano dalla tasca Wi‑Fi in direzione sud. Il limite inferiore di 27,975 mm lascia la corona nominale della via fuori dalla tasca che termina a y 27,73 mm.

La ricerca con forme KiCad, passo 12,5 µm e distanza 0,20 mm prova 2.835 centri. Tutti interferiscono con rame esistente. +3V3_PHY interviene in 2.832 geometrie ed ETH_RXCLK in 2.205. I conteggi per rete si sovrappongono. La variante con due sole reti coinvolte a (62,400; 27,975) mm è stata salvata in un progetto privato, rifillata, ricaricata dal DRC nativo e scartata. Restano 289 aperture e le 121 firme `via_dangling` per tipo. Compaiono tre cortocircuiti, due violazioni di distanza rame, una di distanza foro e due ponti di maschera. Tra i cortocircuiti figurano la piazzola ETH_RXCLK di R512 e il ramo +3V3_PHY su In2.

La ricerca indipendente lato MAC copre ETH_RXCLK, ETH_RXD0 ed ETH_RXD1. Il rilascio temporaneo del ramo ETH_TXCLK amplia l'accesso frontale più visibilmente su W1. Il rilascio dei quattro segmenti GND scelti amplia la regione di W3. Nei tre scenari e per tutti i pad di partenza rimangono zero centri di via e i tentativi verso le resistenze non trovano continuità. Il modello non sposta i componenti e non dimostra l'equivalenza dei ritorni delle geometrie diagnostiche.

Il PCB adottato resta invariato, con 917 coppie layout e quattro USB già verificate sullo stesso hash.

## Riproduzione

Dalla radice del progetto usare il Python di KiCad come `$K`.

```sh
D=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
R=hardware/phoenix-g1/migration-rk3562/review/eth-rx-branch-shift
T=hardware/phoenix-g1/tools
pcb="$D/runs/eth-cfg-ext/phy-joint.kicad_pcb"
export PYTHONPATH="$PWD/$T"
"$K" -B "$R/rxclk_shift.py" "$pcb"
"$K" -B "$R/probe.py" "$pcb" clk
"$K" -B "$R/probe.py" "$pcb" gnd
"$K" -B "$T/route_open_join.py" "$pcb" /tmp/unused.kicad_pcb \
  --a U1.W1 --b R508.1 --grid .05 --margin 1.5 --guard .35 --dry
```

Per ricreare la variante nativa passare come secondo argomento a `rxclk_shift.py` il percorso del PCB nel progetto privato. Copiare il progetto e le regole del padre e risolvere i percorsi della tabella librerie rispetto al progetto originale. Rifare il riempimento con `pcbnew.ZONE_FILLER` prima del DRC. Le coppie degli altri due tentativi sono U1.U2–R512.1 e U1.W3–R507.1. Per il rilascio temporaneo TXCLK passare al router gli UUID in `mac_launch`.
