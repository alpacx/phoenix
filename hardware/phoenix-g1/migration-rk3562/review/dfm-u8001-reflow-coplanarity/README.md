# U8001 durante la rifusione

Sul checkpoint LCSC, il modello dei 153 land richiede **72,19 µm di finestra
utile minima** per lo scenario combinato, oppure **82,19 µm** includendo un
budget illustrativo di ±5 µm per land. Questi valori presuppongono che la
quota media del package possa centrare la distribuzione dei gap a ogni
istante. Con quota al datum fissa e lo stesso budget servono **160 µm**.
L'assemblatore deve verificare sia la finestra utile sia la quota raggiunta
nel processo reale.

## Base e verifiche

Prenotazione read-only DFM-U8001-REFLOW-COPLANARITY del supervisore
`phoenix-server`, ramo `feature/dfm-u8001-reflow-coplanarity`, commit base
`b2648fe0c74866dd64090e3af83bc671f57a1d1e`. Registro del worktree hardware
e lock di lotto concordi. Nessun risultato precedente del lotto nel worktree.
Sono stati verificati lo [SHA del manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json),
il suo PCB `8718a38e…3255` e il PCB padre `dc7fbeb4…c6c0`.
Gli hash completi sono nella [verifica](verification.json).

KiCad 10.0.7 ha esportato B.Cu, B.Mask, B.Paste e B.Fab da una copia privata.
I 153 ID e XY B.Cu coincidono con il PCB. Maschera e pasta hanno ciascuna
153 aperture circolari da 0,250 mm, coincidenti con i land nel CAM. B.Fab
delimita il corpo tra x 32,25–43,75 e y 2,50–15,50 mm. Tutti i land sono
nella finestra x 27–49 e y 0–20 mm. La rianalisi DRC conserva le 121 firme
`via_dangling` per tipo, severità, UUID e XY, e 289 aperture su 189 reti
con conteggio identico per rete. Gli estremi di alcune aperture riportate
dal DRC differiscono fra esecuzioni. Saldo del lotto 0 chiusure, 289 → 289.
Il PCB è identico byte per byte prima e dopo. Il verificatore del
selettore USB, eseguito su una copia privata con le URI delle librerie
risolte, conferma 917 coppie del layout e 4 del selettore. Il suo JSON
coincide byte per byte con quello [del checkpoint](../../experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/usb.json).

## Modello e ipotesi

Usare coordinate PCB in mm, con x longitudinale alla scheda e y trasversale,
anche per il package riproiettato sul retro. Con `u=(x−38)/3,25` e
`v=(y−9)/3,25`, la variazione di gap relativa è
`z=a·u²+b·v²+c·u·v` in µm. Il segno positivo aumenta il gap.
Si assume posa parallela dopo registrazione. La traslazione normale
resta un parametro separato, mentre l'eventuale inclinazione residua
va misurata e inclusa nel budget o direttamente nella mappa dei gap.
I coefficienti sono scostamenti sul semiestensione di 3,25 mm del
campo dei land, equivalenti per `a,b=25 µm` a curvatura locale
`2·0,025/3,25² = 0,004734 mm⁻¹`. Per `c=25 µm` la derivata
mista vale `0,002367 mm⁻¹`. Il cubo ±25 µm per coefficiente è uno
scenario scelto per l'analisi di sensibilità. PCB e package contribuiscono
con la loro differenza firmata alla stessa temperatura.

| Ipotesi | Coefficienti a, b, c in µm | Escursione sui land in µm |
|---|---:|---:|
| Piano | 0, 0, 0 | 0 |
| Curvatura longitudinale | 25, 0, 0 | 24,85 |
| Curvatura trasversale | 0, 25, 0 | 24,85 |
| Torsione | 0, 0, 25 | 50,00 |
| Cupola | 25, 25, 0 | 46,15 |
| Sella | 25, −25, 0 | 49,70 |
| Combinata, massimo sul cubo | ±25 indipendenti | 72,19 |

Per ogni posa la finestra richiesta è `max(z)−min(z)+2U`, dove `U` è il
limite additivo per land. Il massimo sul cubo è raggiunto a un vertice
perché l'escursione è il massimo di differenze lineari tra coppie di land.
Il calcolo confronta gli otto vertici con il massimo indipendente sulle
23.409 coppie ordinate, incluse le autocoppie. Le quote riferite al datum
possono andare da −75 a +75 µm fra scenari. Il risultato di 72,19 µm è
l'escursione peggiore **simultanea** dopo aver centrato il gap per posa.

[margini dei 153 land](lands.csv) contiene XY, rete, estremi di quota al datum,
corsa verso apertura e compressione con centratura, e i due margini verso
i bordi della finestra dopo il budget. Il margine di ciascun land è il
minore dei due. I margini predefiniti usano la finestra minima calcolata.
I 12 land limitanti arrivano a zero. La verifica JSON conserva i pareggi
e indica quale lato della finestra viene raggiunto a ogni vertice.

| Combinazione a, b, c in µm | Primi giunti in apertura, XY in mm | Primi giunti in compressione, XY in mm |
|---|---|---|
| +25, +25, +25 | A14 (41,25 / 12,25), P1 (34,75 / 5,75) | E6 (37,25 / 10,25), F5 (36,75 / 9,75), J10 (39,25 / 8,25), K9 (38,75 / 7,75) |
| +25, +25, −25 | A1 (34,75 / 12,25), P14 (41,25 / 5,75) | E9 (38,75 / 10,25), F10 (39,25 / 9,75), J5 (36,75 / 8,25), K6 (37,25 / 7,75) |

L'inversione simultanea dei tre segni scambia apertura e compressione.
Anche i land privi di rete concorrono al limite geometrico.

## Misure a caldo e criterio di sostegno

Misurare separatamente il lato sfere del package e la superficie dei land
del PCB o del coupon rappresentativo. Usare lo stesso sistema XY, il
profilo reale, la stessa orientazione rispetto alla gravità e la sequenza
di rifusione prevista. Registrare le mappe in riscaldamento e raffreddamento,
con campioni prima della fusione, al liquidus in salita, al picco, al
liquidus in discesa e dopo la solidificazione. Rilevare la temperatura
locale in corrispondenza del package e del PCB. Profilometria ottica a caldo
o shadow moiré possono rilevare le superfici. Se si misura il substrato
del package, integrare nel budget anche la dispersione delle altezze
delle sfere. Riferimento metodologico [JEITA ED-7306, sez. 5 e appendice 3](https://home.jeita.or.jp/tsc/std-pdf/ED-7306_E.pdf).

| Punti XY in mm | Uso |
|---|---|
| (38 / 9) | Datum ottico e termine costante del fit. Punto virtuale fra i land. |
| (34,75 / 9), (41,25 / 9) | Coppia opposta per curvatura x e inclinazione x. |
| (38 / 5,75), (38 / 12,25) | Coppia opposta per curvatura y e inclinazione y. |
| A1, A14, P1, P14 nelle coordinate sopra | Differenza tra diagonali per la torsione. |
| E6, F5, J10, K9, E9, F10, J5, K6 | Verifica del residuo sul gruppo interno limitante. |

Ai punti virtuali ricavare le quote dalla mappa registrata, senza contatti
meccanici. Adattare almeno i termini costante, lineari, quadratici e misto.
Usare la mappa densa sui 153 centri per verificare le deviazioni locali e
valutare il gap residuo, inclusi errore strumentale, spessore di pasta e
dispersione delle sfere. La quota effettiva deve ricadere nell'intervallo
`[g_min+U−min(z), g_max−U−max(z)]` a ogni istante critico, dove
`[g_min,g_max]` è la finestra di giunto che l'assemblatore misura sul
proprio stack, lega, stencil, profilo e ciclo. Se l'intervallo è vuoto
o la quota effettiva esce dall'intervallo, confrontare con un coupon
sostenuto. Il supporto è sufficiente solo se il coupon ripete il criterio
entro il profilo e con margine di processo. Con la stessa incertezza,
dimezzare solo la curvatura x o y richiede ancora **71,54 µm** di finestra,
dimezzare solo la torsione richiede **69,02 µm** e dimezzare tutti e tre
i contributi richiede **46,09 µm**. Sono scenari geometrici, senza
previsione della rigidezza o del comportamento termico del sostegno.

La rev. 1.21 della [scheda Samsung locale](../../../reference/samsung-klm8g1getf-b041.pdf),
§3.1.1, fornisce il disegno dimensionale del package 8 GB. La
documentazione consultata lascia da determinare la finestra utile
accoppiata PCB/package durante il ciclo. Le quote del disegno package
e il diametro delle aperture del CAM non quantificano il collasso della lega,
la bagnabilità o i ponti. La scelta del sostegno rimane da verificare a caldo.

## Riproduzione

Dalla radice del repository, con KiCad 10.0.7 e librerie del progetto
risolte. Il comando usa Python 3 standard per l'analisi. I Gerber e il DRC
completo restano nella copia privata. Usare gli stessi export senza
`--use-drill-file-origin` per conservare le coordinate della scheda.

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
D=hardware/phoenix-g1/migration-rk3562/review/dfm-u8001-reflow-coplanarity
T=$(mktemp -d)
R=phy-power-parallel/runs/eth-cfg-ext-lcsc
mkdir -p "$T/$R" "$T/gerber"
cp "$E/$R"/phy-joint.kicad_{pcb,pro,dru} "$E/$R/fp-lib-table" "$T/$R/"
cp -a "$E/emmc-system" "$E/phy-compact-inductor" "$T/"
cp -a "$E/phy-power-parallel/hanrun-reviewed.pretty" "$T/phy-power-parallel/"
cp "$T/$R"/phy-joint.kicad_{pcb,pro,dru} "$T/"
kicad-cli pcb export gerbers -l B.Cu,B.Mask,B.Paste,B.Fab -o "$T/gerber/" "$T/$R/phy-joint.kicad_pcb"
kicad-cli pcb drc --format json -o "$T/drc.json" "$T/$R/phy-joint.kicad_pcb"
python3 "$D/analyze.py" "$T" "$T/replay"
cmp "$D/lands.csv" "$T/replay/lands.csv"
cmp "$D/verification.json" "$T/replay/verification.json"
```

Per una finestra di processo misurata, passare `--window` in µm.
`--uncertainty` sostituisce il budget illustrativo per land.

La ripetizione di export, DRC e analisi ha rigenerato CSV e JSON identici.
Come prova di soglia, con `--window 80` risultano 24 land con margine
negativo nell'inviluppo e un minimo di −1,095 µm per lato. I 24 land
sono l'unione dei casi su tutte le combinazioni.

Per ripetere anche la prova USB, seguire il
[comando di verifica del checkpoint](../../experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/README.md#riproduzione)
con Python KiCad 10.0.7 su una copia privata della struttura hardware.
Nella sola tabella `experiments/usb-current-selector/fp-lib-table` della
copia, sostituire i prefissi assoluti storici fino a `/experiments/`
con la directory `experiments/` della copia. Questo risolve le librerie
usate dal DRC del selettore senza cambiare regole o geometria.
