# Candidato MEM locale U2

Il [checkpoint MEM](../../layout-mem-u2-local-width.json) parte da [batch13](../../layout-batch13.json) e dal suo [audit delle 121 vie](../../../../review/gnd-batch13-via-audit.md). La finestra di lavoro va da x = 25,20 a 34,80 mm e da y = 1,25 a 16,25 mm. Comprende i land di U2 e le tre sezioni modificate. Il rame dei gruppi remoti dei 63 segnali aperti comincia a x = 35,475 mm o più a est. La finestra esclude le piazzole U1 e il PHY.

## Byte lane, clock e comandi

L'[inventario KiCad](signal-inventory.json) mostra che ciascun byte dei canali A e B ha 11 reti aperte, per un totale di 32 DQ, quattro DM e otto polarità DQS. Restano aperte anche le quattro polarità CK e 15 comandi. U2.J2 raggiunge già U1.A10 su LPDDR4_A1_A. Tutte le 63 reti aperte citate hanno una via fisicamente collegata alla rispettiva sfera U2 e riportano `via_dangling` su quella via. Ogni gruppo locale termina sul rame del fanout. I terminali remoti e il loro rame attuale si trovano oltre la finestra, perciò il solo lavoro locale non può chiudere una di queste reti. La più vicina piazzola U1 dei 64 segnali inventariati ha centro a x = 36,50 mm.

Il corridoio DQS1_A già sottoposto a prova a due polarità resta documentato nel [coupon del byte alto](../../lpddr-318-channel-a-upper-byte-strobe.json). Per completare i bus occorre valutare il corridoio tra i due BGA, la coesistenza delle coppie e il riferimento, quindi verificare impedenza, skew di coppia e allineamento DQ/DM–DQS e CA–CK per lo stackup scelto. In questo candidato restano le vie e la geometria dei fanout già inventariate.

## Rail locale +1V1_LPDDR4

Tre sezioni conservano gli stessi estremi e si allargano dove la geometria locale lascia margine. La colonna dell'interruzione riporta le sfere che perdono connettività con L403.2 quando si rimuove la singola sezione dalla copia ricaricata. La resistenza stimata si riferisce alla sola sezione a 20 °C con rame da 35 µm su F.Cu e 15,2 µm su In2. [Geometria](geometry.json) · [Verifica](verification.json)

| Sezione | Larghezza prima → dopo | Interruzione | Stima prima → dopo |
| --- | --- | --- | --- |
| F.Cu, (29,240; 6,540) → (30,980; 6,600) mm | 0,35 → 0,35–0,55 mm | H5 | 2,450 → 2,033 mΩ |
| F.Cu, (30,525; 6,800) → (29,675; 7,650) mm | 0,30 → 0,30–0,50 mm | H5, H8 | 1,974 → 1,508 mΩ |
| In2, (30,100; 7,400) → (30,100; 9,500) mm | 0,50 → 0,50–0,75 mm | R5, R8 | 4,764 → 3,970 mΩ |

I tratti allargati hanno almeno 0,2095 mm verso il rame estraneo e 0,3345 mm verso il foro estraneo più vicino. In proiezione, il tratto In2 conserva 0,4259 mm dal rame LPDDR4 su In3. Per l'incremento di rame, la sottrazione dei poligoni non rileva aree scoperte sotto il riferimento In1. Tutte le zone, i riempimenti, le vie, i footprint e le regole CAD sono identici nei due file. La stima della resistenza riguarda le piste a geometria locale. Restano da caratterizzare caduta al carico, distribuzione della corrente nelle vie, disaccoppiamento e risposta ai transitori.

Le dodici sfere isolate sono D5, D8, F3, F5, F8, F10, K3, N3, U3, U5, U8 e U10. W5 e W8 condividono una propria isola, ancora separata da L403.2. Lo [screening frontale](front-screen.json) prova piste da 0,20 mm su griglie da 25 e 12,5 µm, senza nuova via e con geometria fissa. La ricerca usa 0,10 mm verso i land U2, 0,20 mm verso il rame estraneo e 0,25 mm verso i fori. Per tutte le 14 sfere, nessuna cella raggiungibile tocca il gruppo di L403.2. Lo screening delimita il risultato alla finestra e ai parametri provati. L'aggiunta di una via di alimentazione con foratura passante richiederebbe rivalutare i piani e l'effetto sul riferimento, come già emerso nel [coupon di alimentazione a via](../../rejected-304-memory-power-reference.json).

## Verifica e riproduzione

KiCad 10.0.7 conserva le 121 segnalazioni `via_dangling` con gli stessi oggetti, severità, posizioni e descrizioni. Restano 295 unioni aperte su 192 reti, con lo stesso numero per singola rete. I gruppi fisici precedenti, le 911 coppie di layout e le 71 piazzole già alimentate da L403.2 sono verificati sul PCB ricaricato. Il selettore USB verifica le 911 coppie più le quattro proprie su una copia combinata e riempita. [DRC](drc.json) · [Verifica USB](usb.json)

Dalla root del worktree, con l'edizione macOS di KiCad.

```sh
r=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
d="$r/runs/mem-u2-local-width"
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
"$k/MacOS/kicad-cli" pcb drc --format json -o "$d/drc.json" "$d/phy-joint.kicad_pcb"
"$p" "$d/verify.py"
"$p" "$d/inventory-signals.py" "$r/runs/batch13" "$d/signal-inventory.json"
"$p" "$d/screen-power-front.py" "$r/runs/batch13/phy-joint.kicad_pcb" "$d/front-screen.json"
"$p" "$r/../usb-current-selector/verify_layout_delta.py" "$r/layout-mem-u2-local-width.json" --output "$d/usb.json"
```
