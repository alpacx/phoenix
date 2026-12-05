# EMMC-CMD-CLK-STRB-SKEW

Lotto di analisi in sola lettura. Cinque raccordi modellati, zero chiusure fisiche. La lettura DAT rispetto a STRB in HS400 e HS400ES ha il margine minore nei sei scenari d'esempio. Con DAT fino a 220 ps, l'ipotesi esterna richiede un costo di setup del ricevitore e delle incertezze complessive ≤490,9–491,7 ps, secondo lo stack. Le ipotesi interne ammettono ≤549,4–556,4 ps, ai rispettivi limiti di hold riportati sotto. Il gruppo limitante effettivo dipende dai tempi ai pin, dalla fase del controller e dalle lunghezze finali dei singoli DAT.

## Riproduzione

Dalla directory di questo rapporto, eseguire `python3 model.py > /tmp/phoenix-emmc-skew.json`. Il programma usa Python 3.9 o successivo e la libreria standard. L'opzione `--parameters` accetta un file con la struttura di [example.json](example.json), dove ritardi e costi sono in ps. I valori nell'esempio sono ipotesi di sensibilità. Il JSON prodotto riporta tutti i raccordi, le transizioni, i margini, i confini pass/fail e i budget in mm per scenario e modo. L'audit ferma il calcolo se cambiano gli hash o l'inventario atteso. I controlli aritmetici esercitano entrambi i lati della soglia e il caso esatto di margine zero.

## Base e geometria

Prenotazione server verificata sul ramo `feature/emmc-cmd-clk-strb-skew`, padre `e5a18b1e0c56e15b2dcd8f6ceab5cec6dba7597e`. Finestra x36–50, y1–20 mm. La copia temporanea del PCB ha SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il manifest ha SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. L'audit associa i cinque raccordi agli UUID del DRC archiviato, conferma le net nel PCB e identifica le zone GND In1/In4. Le evidenze native del padre riportano 289 raccordi aperti su 189 reti, 121 avvisi `via_dangling`, 917 verifiche di coppia e quattro del selettore USB. KiCad CLI e pcbnew erano assenti nell'ambiente. Il DRC e le verifiche di continuità citate provengono dal checkpoint. [Manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json)

| Raccordo | Estremi (mm) | Ipotesi esterna 45°, mm di pista |
|---|---|---:|
| CMD lato SoC | U1.M26 (49;19) → R8002.2 (45,99;2) | 18,247 |
| CMD lato memoria | R8002.2 → U8001.M5 (36,75;6,75) | 11,208 |
| CLK lato SoC | U1.M25 (48,50;19) → R8004.1 (49,01;19) | 0,510 |
| CLK lato memoria | R8004.2 (47,99;19) → U8001.M6 (37,25;6,75) | 16,699 |
| STRB lato SoC | Tronco F.Cu (36,31;9,345) → U1.L26 (49;18,50) | 16,482 |

CMD attraversa il nodo di pull-up R8002.2 sullo stesso net. Il resistore da 10 kΩ costituisce il ramo di polarizzazione. CLK passa invece in serie per R8004 da 22 Ω. L'esempio aggiunge 0–50 ps sul CLK per sensibilità al passaggio serie e alle soglie. Questo intervallo va sostituito con una caratterizzazione a carico e per fronte. Il percorso STRB include i 0,450 mm B.Cu da U8001.H5, la via PTH esistente 0,45/0,20 mm e i 0,690 mm F.Cu fino al tronco. In 3313 questo tratto fisso contribuisce 16,8–17,9 ps. [Audit eMMC](../../experiments/boot-component-review-parallel/README.md)

Le ipotesi esterne usano distanza ottile sugli strati dei pad di arrivo. Le ipotesi interne usano distanza Manhattan su In2 o In3 e lasciano corto il primo raccordo CLK per isolare il contributo di R8004 presso U1. I lanci esterni delle ipotesi interne hanno lunghezza proiettata zero nel calcolo e il ritardo reale va aggiunto al budget. La PTH usa la distanza fra i centri dei fogli di rame effettivamente attraversati. Una PTH F.Cu–B.Cu contribuisce circa 10,3–11,1 ps. In1 e In4 sono piani di riferimento e ricevono solo le transizioni PTH nel modello. I budget di lunghezza su questi due strati sono quindi inapplicabili. Il modello non include stub PTH, discontinuità degli antipad, copertura locale dei piani, carico delle derivazioni o diafonia. Le distanze geometriche sono ipotesi, senza prova di instradabilità o DRC. Il calcolo usa piste da 0,20 mm e i due stack candidati, con Dk dei materiali variato di ±0,3 come sensibilità. [Costruzioni e vincoli locali](../stack-high-speed.md)

| Stack | F.Cu → In1 e B.Cu → In4 (ps/mm) | In2 e In3 fra In1 e In4 (ps/mm) |
|---|---:|---:|
| 3313 | 5,710–6,100 | 6,553–7,384 |
| 7628 | 5,748–6,106 | 6,754–7,384 |

## Margini e confine pass/fail

Sia `[d_min,d_max]` l'intervallo dello skew tra dato e istante di campionamento, positivo quando il dato arriva in ritardo. Indicando con `L,R` le distanze dal punto di campionamento nominale ai lati dell'occhio ideale e con `S,H` i costi massimi effettivi di setup e hold, sono richiesti entrambi:

- `Msetup = L − S − d_max ≥ 0`
- `Mhold = R − H + d_min ≥ 0`

Per CMD o DAT in scrittura, `d = t_dato − t_CLK`. Per risposta CMD e lettura DAT campionate rispetto al clock locale, `d = t_CLK + t_ritorno − fase_host`. Per lettura DAT in HS400 e per risposta CMD con Enhanced Strobe, `d = t_ritorno − t_STRB`. Gli intervalli sottraggono gli estremi opposti. Lo skew aggiuntivo ammesso è `[−Mhold,+Msetup]`. Per extra lunghezza su un solo strato, dividere il margine corrispondente per il massimo ps/mm dello strato. Per un vincolo simmetrico usare il minore dei due margini. Per tratti misti usare la somma dei ritardi, includendo i lanci e la PTH.

Le frequenze d'esempio seguono le modalità dei valori EXT_CSD Samsung. Nei modi SDR il punto nominale è centrato e `L=R=T/2`. Per DAT in DDR52 l'esempio usa `T/4`. La fase residua del ricevitore, la dispersione del lancio, setup, hold, jitter, DCD e variazioni di soglia vanno contabilizzati nei costi rispettivi. La fase dichiarata per il campionamento in ritorno al SoC può essere sottratta esplicitamente tramite `host_phase_ps` e `host_dat_phase_ps`. Per HS400 in scrittura l'esempio centra l'occhio sui 2.200 ps di impulso minimo Samsung, con 400 ps/400 ps riservati alla memoria dentro `S,H`. In lettura l'esempio campiona 1.000 ps dopo STRB e usa un impulso minimo di 2.000 ps e `tRQ` max di 400 ps. Usa quindi `L=600`, `R=1.000` ps senza prendere credito dal limite `tRQH`. Con una fase diversa, aggiungere lo scarto a `L` e sottrarlo da `R`, oppure rappresentarlo nei costi secondo il verso. Il limite DAT della tabella HS400 non si applica al CMD. Il controllo CMD con Enhanced Strobe richiede i suoi costi separati. DAT è un intervallo ipotetico per il peggiore degli otto bit e include l'intero percorso fra package. [Samsung rev. 1.21, §§4, 5.3, 8.2–8.3 e tabelle 4, 28–29](../../../reference/samsung-klm8g1getf-b041.pdf) · [JESD84-B51 §6.15.9, riferimento per la funzione Enhanced Strobe](https://www.pedestrian.com.cn/_downloads/85144a0ce56d3ff92011c04edde4f8bc/eMMC_V5.1.pdf#page=178)

Margini di esempio per 3313, ipotesi esterna, in ps (setup / hold).

| Modo | CMD scrittura | CMD risposta | DAT scrittura | DAT lettura |
|---|---:|---:|---:|---:|
| Legacy 26 MHz | 18648,7 / 18743,3 | 18174,2 / 18817,7 | 18419,3 / 18464,8 | 18144,8 / 18739,3 |
| HS SDR 52 MHz | 9033,3 / 9127,9 | 8558,8 / 9202,3 | 8803,9 / 8849,5 | 8529,5 / 9123,9 |
| DDR52 | 9033,3 / 9127,9 | 8558,8 / 9202,3 | 3996,2 / 4041,8 | 3721,8 / 4316,2 |
| HS200 | 1917,9 / 2012,5 | 1443,4 / 2087,0 | 1688,5 / 1734,1 | 1414,1 / 2008,5 |
| HS400 | 1917,9 / 2012,5 | 1443,4 / 2087,0 | 288,5 / 334,1 | −9,1 / 481,5 |
| HS400ES | 1917,9 / 2012,5 | 1720,2 / 1860,0 | 288,5 / 334,1 | −9,1 / 481,5 |

A parità di ipotesi su DAT e fase, il confine della lettura HS400/HS400ES è:

| Stack e ipotesi | S massimo (ps) | H massimo (ps) | Skew simmetrico extra (ps) con S=H=500 ps | F.Cu/B.Cu (mm) | In2/In3 (mm) |
|---|---:|---:|---:|---:|---:|
| 3313 esterna | 490,9 | 981,5 | FAIL | — | — |
| 7628 esterna | 491,7 | 981,3 | FAIL | — | — |
| 3313 In2 | 549,4 | 910,7 | 49,4 | 8,09 | 6,68 |
| 3313 In3 | 551,0 | 908,9 | 51,0 | 8,36 | 6,91 |
| 7628 In2 | 553,4 | 911,1 | 53,4 | 8,75 | 7,23 |
| 7628 In3 | 556,4 | 907,9 | 56,4 | 9,23 | 7,63 |

A costo di setup di 500 ps e fase invariata, l'ipotesi esterna 3313 richiede `t_DAT,max ≤ 210,9 ps` oppure `t_STRB,min ≥ 120 ps`. La seconda soglia equivale a guadagnare almeno 9,1 ps di ritardo minimo su STRB, circa 1,60 mm di pista esterna nella stessa ipotesi, restando entro il limite di hold. Il parametro dominante è lo skew effettivo DAT–STRB al ricevitore. Per decidere il fanout servono i limiti RK3562 di setup/hold, fase utile e jitter per ciascun modo, i limiti Samsung ai pin per comando e risposta e gli otto ritardi DAT con carichi e transizioni reali. Il datasheet Rockchip locale indica il supporto eMMC 5.1 e il pin mapping. I tempi del controller restano parametrici. [RK3562 rev. 2.1](../../../reference/rk3562-datasheet-v2.1.pdf)
