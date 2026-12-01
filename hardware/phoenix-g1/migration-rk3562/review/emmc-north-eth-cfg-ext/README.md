# Pull-up CMD e RESET verso il bordo nord

Lo studio usa il checkpoint ETH_CFG_EXT in sola lettura, SHA-256
`dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`.
L'alternativa porta R8002 e R8003 nella fascia sul retro
x = 34,0–47,15 mm e y = 1,0–4,65 mm, oltre la finestra del fanout già
studiata. La prova geometrica lascia fermi il package, le masse, VCCQ,
le aree U1/U5/USB/display e gli altri componenti. Nessun rame è stato
aggiunto al checkpoint.

Per ciascuno dei due resistori, la griglia da 0,125 mm individua
310 pose individuali che rispettano gli ingombri sul retro. Nessun
centro di pista da M5 o K5 raggiunge direttamente quella fascia sul
retro, anche rimuovendo su una copia i due pull-up, le derivazioni
locali e il ramo RESET_N che occupava parte della fuga. Le due
frontiere restano nell'intervallo x = 36,65–38,525 mm e
y = 6,675–7,80 mm. La collocazione remota dei pull-up lascia quindi
la necessità di due transizioni locali.

Con la guardia da 0,35 mm, dopo il rilascio temporaneo, si ottengono
due siti CMD e 21 RESET, di cui 12 coppie con distanza fra i centri
di almeno 0,65 mm. Con guardia da 0,50 mm rimane una sola coppia
separata. Le prove riservano entrambe le posizioni prima di instradare
la prima pista, poi provano la seconda con la prima come ostacolo.
Nessuna coppia realizza i due lanci sul retro in entrambi gli ordini
provati. La ricerca usa piste da 0,20 mm e vie ordinarie da 0,45/0,20 mm.
Il risultato vale per il rame mantenuto e la griglia da 25 µm.

Il PCB accettato è stato ricaricato da una copia privata con le regole
originali. Il confronto verifica le stesse 121 firme DRC, 289 unioni
aperte su 189 reti e 917 coppie del layout più quattro del selettore
USB. Il riempimento e i piani accettati restano nella scheda con il
medesimo hash. Le verifiche elettriche e di fabbricazione restano aperte.

Per riprodurre da un checkout che contiene il checkpoint accettato:

```sh
KICAD_PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
layout=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
review=hardware/phoenix-g1/migration-rk3562/review/emmc-north-eth-cfg-ext
pcb="$layout/runs/eth-cfg-ext/phy-joint.kicad_pcb"
"$KICAD_PY" -B "$review/north.py" "$pcb" "$review/north.json"
"$KICAD_PY" -B "$review/joint_launch.py" "$pcb" "$review/joint-launch.json"
"$KICAD_PY" -B "$review/../wifi-eth-cfg-ext/verify.py" "$layout/layout-eth-cfg-ext.json" "$review/verification.json"
```
