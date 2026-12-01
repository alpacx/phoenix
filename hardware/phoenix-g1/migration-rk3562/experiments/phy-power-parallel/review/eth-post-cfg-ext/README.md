# Corridoi ETH dopo il riassetto CFG_EXT

Il confronto riguarda la geometria a pose fisse prima e dopo lo spostamento di L501 e R527, dal checkpoint eMMC a `layout-eth-cfg-ext.json`. Le 43 configurazioni provate su ciascun PCB hanno dato gli stessi conteggi di accesso agli estremi e nessun percorso nel modello. Sono coperti PHY_RSET, i due rami PHY_RXDV_CRS e i sei collegamenti PHY TX da U5 alle relative resistenze. I risultati valgono per le finestre, le griglie e la via passante modellate.

`evidence.json` registra i risultati e i parametri. Per ogni riga eseguire il comando sui due PCB indicati dai corrispondenti checkpoint, usando il Python di KiCad. Sostituire le variabili con i valori della riga. I tentativi con guardia zero servono a sondare la topologia prima della verifica del riferimento.

```sh
python3 hardware/phoenix-g1/tools/route_open_join.py "$board" /tmp/unused.kicad_pcb \
  --a "$a" --b "$b" --layers "$layers" --width .2 --clearance .2 \
  --grid "$grid_mm" --guard "$guard_mm" --margin "$margin_mm" --dry
```

Non è emerso un nuovo candidato. Il checkpoint CFG_EXT resta il riferimento verificato per le 917 coppie layout, le quattro USB e i piani.
