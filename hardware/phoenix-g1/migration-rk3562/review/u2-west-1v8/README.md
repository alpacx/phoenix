# U2-WEST-1V8 · collo di bottiglia quotato

**Zero chiusure adottabili.** Nella finestra x 25,10–28,40 e y 10,80–13,20 mm, U2.U1 non raggiunge il rail o un sito di via nel reticolo esplorato. U2.T4 raggiunge il rail con una via passante, ma entrambi i replay nativi provati riducono i piani GND e il riferimento di DQ4_B. Il checkpoint LCSC conserva 289 aperture su 189 reti.

La base ha SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il DRC padre indica U2.T4 (28,000; 11,925) a 0,515 mm dal punto testimone del rail su B.Cu, UUID `6b993be1-70fb-4fe8-acea-bb8c3071043a`. U2.U1 (25,600; 12,575) è a 1,472 mm dal secondo testimone B.Cu, UUID `70483ef5-0f58-4c31-9330-b378314ff209`, sullo stesso gruppo connesso. Le distanze sono quelle fra i punti riportati dal DRC. [Checkpoint](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json)

## Collo di bottiglia U2.U1

Il router riusato dal repository ha esplorato F.Cu/B.Cu con piste da 0,250, 0,200 e 0,127 mm, via passante Ø 0,450/0,200 mm, maglia da 25 µm e maglia da 12,5 µm con due fasi distanziate di 6,25 µm. Il rame nuovo deve rientrare fisicamente nella finestra. Piazzole, passivi e rame esistente sono fissi in queste prove. La pista da 0,127 mm è la larghezza minima ammessa dalla regola del rail e richiede qualifica elettrica prima dell'uso.

- Il rail dà zero celle di contatto su F.Cu in tutti e nove i profili. Le zone raggiungibili dal fronte di U2.U1 e U2.T4 restano disgiunte.
- I siti passanti geometricamente compatibili sono 5 a 25 µm e 22 in ciascuna fase da 12,5 µm. U2.T4 può raggiungerli, U2.U1 ne raggiunge zero. Nessuno supera anche lo screening di non sovrapposizione ai due piani GND con raggio nominale di antipad di 0,425 mm.
- Con pista da 0,127 mm il migliore distacco fra il fronte raggiungibile da U2.U1 e un sito via è **1,338026 mm**. Il raccordo rettilineo di prova fra (26,25625; 12,29375) e (27,59375; 12,25625) interseca la pista `68707b68-b4fd-4443-a822-b52d6a19832f` e la via `4df0707f-ab36-4828-9858-390a17d6953c`, entrambe su `LPDDR4_DQ3_B`. Le intersezioni sono calcolate sulle forme rame native, a margine zero. [Screening e UUID](screen.json)

Il risultato è circoscritto alle larghezze, alla via ordinaria, alla griglia e agli ostacoli congelati. Un nuovo studio deve trovare un accesso fisicamente diverso per U2.U1 e verificare ogni interferenza con il fanout DQ3_B. I due collegamenti non vanno contati come chiusi sulla base di una sola prova T4.

## Replay nativi U2.T4

| Prova | Via XY, mm | Pista, mm | GND perso In1 / In4, mm² | Riferimento perso sotto pista DQ4_B su In1, mm² |
| --- | --- | ---: | ---: | ---: |
| Standard, via più economica nel reticolo da 25 µm | (27,650; 12,175) | 0,250 | 0,806755 / 0,806755 | 0,020400 |
| Via a minore sovrapposizione stimata tra le vie raggiungibili a 0,127 mm | (27,600; 12,2625) | 0,127 | 0,733414 / 0,733414 | 0,020400 |

Entrambi i replay chiudono T4 e lasciano U1 aperta. Dopo refill e riapertura, il solo delta di aperture è −1 su `+1V8_SYS`, con 288 aperture su 189 reti. Il DRC conserva le 121 firme per tipo, severità, UUID e XY, anche con il selettore USB. Entrambi conservano i 2.008 pad, gli 8.895 oggetti rame originali, 141 gruppi di piazzole già connesse e le 917 coppie ereditate più quattro USB. Il nuovo antipad toglie anche 0,070396 mm² di riferimento sotto ciascuna delle piazzole U2.U4 (DQ4_B) e U2.U3 (+1V1_LPDDR4). La pista DQ4_B coinvolta ha UUID `e0e1c60c-cd2a-48f7-a903-9509b8286041`. I delta sono aree geometriche di proiezione su rame GND, senza stima di impedenza o ritardo. [Verifica e hash dei PCB](verification.json)

Il precedente router sul batch5 aveva già misurato perdite di riferimento DQ4_B e CS0N_B. Le vecchie vie centrate a x 28,350 proiettano il bordo del land fino a x 28,575, cioè 0,175 mm oltre il limite attuale. Il replay standard conferma invece sul checkpoint corrente la via interna a x 27,650 e i suoi effetti. [Prove precedenti](../../experiments/phy-power-parallel/rejected-303-lpddr-t4-alternate-barrels.json)

## Riproduzione

Dalla radice del worktree, KiCad 10.0.7 macOS con NumPy nel suo Python. Si riusano il router `route_open_join.py`, il controllo di raggiungibilità MEM, il confronto poligonale KiCad dei piani, la verifica delle partizioni e lo script del selettore USB. Tutti i PCB sperimentali e i DRC sono scritti nella directory temporanea.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/3.9/bin/python3"
r=hardware/phoenix-g1/migration-rk3562/review/u2-west-1v8
scratch=$(mktemp -d)
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
"$p" -B "$r/screen.py" "$scratch/screen.json"
cmp "$scratch/screen.json" "$r/screen.json"
"$p" -B "$r/replay.py" "$scratch/screen.json" "$scratch/native"
cmp "$scratch/native/verification.json" "$r/verification.json"
```
