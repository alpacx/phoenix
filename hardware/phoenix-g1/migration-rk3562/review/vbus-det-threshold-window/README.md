# SOC_VBUS_DET · finestra di rilevamento RK3562

**Decisione del lotto** — Richiedere i limiti specifici di **USB30_OTG0_VBUSDET su U1.1P14** e l'inviluppo di +3V3_IO prima di decidere i valori. Il gruppo attuale è compatibile con alcuni scenari, compreso quello da 50 ms riportato sotto. La finestra da 20 ms fallisce già con capacità di raccordo zero. Se il requisito è rilevare VBUS indipendentemente da +3V3_IO, il partitore su quel rail non può farlo con nessuna delle tre combinazioni studiate.

## Prenotazione e geometria

Lotto read-only VBUS-DET-THRESHOLD-WINDOW, proprietario del lock `phoenix-server`, ramo `feature/vbus-det-threshold-window`, padre Git `9acc4172dbe1bb99d66da846cf68093ce7bb0dac`. Riga, proprietario, padre e worktree del lock concordano. SHA-256 del manifest LCSC `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`, identico al padre Git. SHA-256 del PCB LCSC `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`; il PCB PHY_CFG_EXT indicato dal manifest ha SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`.

| Pad F.Cu | X/Y (mm) | Funzione nel modello |
| --- | --- | --- |
| R1505.2 | 37,010 / 35,500 | 100 kΩ da +3V3_IO, alimentazione da R1505.1 |
| R1506.1 | 37,000 / 34,400 | 1 MΩ a GND da R1506.2, punto di partenza |
| C1503.1 | 35,980 / 34,400 | 100 nF a GND da C1503.2 |
| U1.1P14 | 46,900 / 23,900 | Ingresso VBUSDET, piazzola Ø0,25 mm |

I due segmenti F.Cu da 0,20 mm collegano i tre passivi, senza vie sulla rete. L'apertura DRC identifica il segmento `0e004bfd-af06-4ab3-944e-57be16370725` e la piazzola `57a4af79-0006-40e1-aea1-f510a5cceeb9`. Il raccordo è delimitato dai due estremi, con 14,431 mm in linea retta e 20,400 mm come riferimento ortogonale senza ostacoli. Nessuna geometria instradabile è implicita in queste distanze. Le ricerche storiche [una via](../../experiments/phy-power-parallel/soc_vbus_det-one-via-islands.json) e [due lanci](../../experiments/phy-power-parallel/soc_vbus_det-dual-launch-islands.json) hanno un padre diverso e nessuna coppia di frontiere utile.

Come ordine di grandezza, per una microstriscia uniforme da 50 Ω con riferimento In1 integro, `C' = sqrt(εeff)/(50·c)` dà circa 0,123/0,122 pF/mm negli stack 3313/7628. Si ottengono 1,77/1,76 pF per la distanza in linea retta. Il valore è un riferimento elettrico, non una stima estratta dei pad, dei colli e delle eventuali transizioni. Il budget riportato sotto riguarda la capacità aggiunta complessiva sul nodo. [Stack del progetto](../stack-high-speed.md)

La lettura su copia privata del PCB, del progetto e delle regole ha verificato hash, pad, segmenti e corrispondenza con l'apertura del DRC archiviato. Il checkpoint riporta **289 unioni aperte su 189 reti, 121 firme via_dangling, 917 coppie verificate più quattro del selettore USB**. In questo lotto si verificano gli artefatti archiviati, con KiCad CLI e pcbnew assenti nell'ambiente. Chiusure fisiche **0**, compresa l'apertura oggetto dello studio. [Manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json)

## Dati e ipotesi

- Il datasheet RK3562 v2.1 identifica 1P14 come USB30_OTG0_VBUSDET. Le tabelle General I/O e USB D+/D− non specificano per 1P14 soglie di asserzione/disasserzione, leakage, capacità, clamp a PHY spenta o corrente d'iniezione permessa. Il riferimento RK3562 Oomwoo mostra il gruppo VCC_3V3, R1802 da 0 Ω e C1800 da 100 nF presso VBUSDET. È evidenza di una topologia di riferimento, senza limiti elettrici garantiti. Il range 2,7–3,3 V con nominale 3,0 V del progetto affine RK3568 serve a motivare i livelli di sensibilità, senza trasferire i limiti al RK3562. [Datasheet RK3562 locale](../../../reference/rk3562-datasheet-v2.1.pdf) · [Schema di riferimento locale](../../../reference/rk3562-oomwoo-reference.pdf) · [Guida Rockchip RK3568](https://dl.xkwy2018.com/downloads/RK3568/RK356X/Hardware/Rockchip_RK3568_Hardware_Design_Guide_V1.2_CN.pdf#page=76)
- R1505 e R1506 sono UNI-ROYAL C25741 e C26083, ±1% e ±100 ppm/°C. Lo screening usa ±1,65% indipendente per −40…+85 °C rispetto a 25 °C. C1503 è Samsung CL05B104KO5NNNC C1525, 100 nF ±10% X7R. Il tetto usato è 126,5 nF, cumulando +10% e +15%. La sensibilità inferiore 38,25 nF include un fattore ipotetico 0,50 per bias e invecchiamento. Il calcolo dei ritardi massimi usa il tetto. [BOM e codici](../bom-batch13-pwr-local-jlc.tsv) · [Specifiche R1505](https://www.lcsc.com/product-detail/C25741.html) · [Specifiche R1506](https://jlcpcb.com/partdetail/26826-0402WGF1004TCE/C26083) · [Scheda MLCC locale](../../../reference/capacitor-C1525.pdf)
- Rail alto 3,135–3,465 V come ipotesi ±5%, con sensibilità 2,97–3,63 V. Rail in assenza 0 V, residuo di 0,3 V, alta impedenza oppure rail ancora alto. Leakage bipolare simulato 0/1/5 µA, incluse rispettivamente assorbenza e sorgente ai due estremi. I livelli di prova alto 2,7/2,9/3,0 V e basso 0,3/0,8 V, le finestre 20/50/100 ms e la riserva fissa di 20 pF per ingresso, pad e rame esistente sono parametri di studio. Il raccordo aggiunge 0/5/50 pF nelle prove.

Con sorgente a gradino, `Rth = R1505 || R1506` e `V∞ = Vrail·R1506/(R1505+R1506) − Ileak·Rth`, con corrente positiva assorbita dall'ingresso. Il ritardo è `Rth·Ctot·ln(|Viniz−V∞|/|Vsoglia−V∞|)` per un attraversamento effettivo. Il limite conservativo combina separatamente il massimo Rth e le tensioni finali/iniziali peggiori dei corner. È riferito al gradino di +3V3_IO, senza ritardo del rail rispetto a VBUS né debounce della PHY o del software. Per ogni finestra, il massimo raccordo è il minore dei due budget `T/(Rth_max·fattore_log) − C1503_max − C_fissa`. Un valore negativo indica che la finestra fallisce anche senza raccordo. Se manca un attraversamento, il budget è vuoto.

## Margini e ritardi

Tempi massimi in µs con 0 pF di raccordo, capacità massima del raccordo in pF per 50 ms. Rail spento forzato a zero, salvo indicazione. Le soglie sono 2,7/0,8 V salvo indicazione.

| Ipotesi | Margini alto / basso (mV) | Salita / discesa (µs) | Max raccordo (pF) |
| --- | ---: | ---: | ---: |
| Attuale, leakage 0 µA | +141,3 / +800,0 | 35 085 / 16 058 | 53 783 |
| Attuale, ±1 µA | +49,2 / +707,6 | 47 423 / 17 483 | 6 876 |
| Attuale, ±5 µA | −319,3 / +338,0 | mai / 26 099 | — |
| Attuale, 2,9 V alto, ±1 µA | −150,8 / +707,6 | mai / 17 483 | — |
| Attuale, 3,0 V alto, 0 µA | −158,7 / +800,0 | mai / 16 058 | — |
| Attuale, residuo 0,3 V, ±1 µA | +49,2 / +434,9 | 46 246 / 22 119 | 10 272 |
| Attuale, residuo 0,3 V e soglia bassa 0,3 V, ±1 µA | +49,2 / −65,1 | 46 246 / mai | — |
| Attuale, rail ancora a 3,465 V, ±1 µA | +49,2 / −2 449,0 | già alto / mai | — |
| Attuale, rail alto 2,97–3,63 V, ±1 µA | −100,3 / +707,6 | mai / 18 028 | — |
| Solo C1503 a 10 nF, ±1 µA | +49,2 / +707,6 | 4 749 / 1 751 | 120 726 |
| Partitore 10 kΩ / 100 kΩ, ±5 µA | +95,3 / +753,8 | 3 970 / 1 675 | 1 467 038 |

Con ±1 µA, 5 pF di raccordo e rail forzato a zero, il circuito attuale dà 47 425 / 17 484 µs. Per 20/50/100 ms il corrispondente budget massimo è **−73 162 / 6 876 / 140 272 pF**. A sorgente scollegata e PHY ancora attiva, la sola scarica attraverso R1506 porta la discesa a 180 249 µs con leakage nullo, a 193 639 µs con +0,1 µA erogati dal pin e impedisce l'attraversamento a +1 µA. Quindi una finestra dal distacco di J1 richiede anche il profilo di scarica di +3V3_IO. Diminuire C1503 riduce il ritardo ma lascia invariato il margine DC. Abbassare l'impedenza del partitore migliora il margine al leakage senza cambiare il rapporto, aumentando la corrente disponibile al clamp.

## SoC spento

Per un clamp ideale a `Vc` e rail fermo, `Iinj = max(0, (Vrail−Vc)/R1505 − Vc/R1506)`. Una topologia effettivamente fail-safe richiede la specifica Ioff e il massimo livello al pin ad alimentazione assente. I livelli di clamp della tabella sono ipotesi. La corrente qui è quella disponibile al ramo del clamp di ingresso, non una misura della corrente effettiva nella rail interna.

| Stato +3V3_IO | Clamp ipotizzato | Attuale (µA, min–max) | 10 kΩ / 100 kΩ (µA, min–max circa) |
| --- | ---: | ---: | ---: |
| Forzato a 0 V | 0…0,7 V | 0 | 0 |
| Residuo 0,3 V | 0 V | 2,95–3,05 | 29,5–30,5 |
| Residuo 0,3 V | 0,3…0,7 V | 0 | 0 |
| Ancora a 3,465 V | 0 V | 34,09–35,23 | 340,9–352,3 |
| Ancora a 3,465 V | 0,3 V | 30,83–31,89 | 308,3–318,9 |
| Ancora a 3,465 V | 0,7 V | 26,49–27,43 | 264,9–274,3 |

Se la PHY perde alimentazione con il nodo ancora carico a 3,249 V, C1503 e i parassiti del caso da 5 pF accumulano fino a circa 411/373/323 nC sopra un clamp da 0/0,3/0,7 V. È la carica disponibile dal condensatore, prima di sottrarre la carica deviata negli altri rami, e la corrente DC del rail può aggiungersi. Per il picco in µA e la durata servono curva I–V del clamp, impedenza del percorso e sequenza delle rail. Il modello di clamp ideale da solo non dà un picco finito per l'inserzione istantanea.

## Criterio di chiusura elettrica

Per conservare i valori nel caso da 50 ms e 5 pF occorre confermare almeno questo inviluppo sufficiente per la fase analogica da gradino: +3V3_IO da 3,135 a 3,465 V con scarica attiva assunta, soglie garantite `Vrise ≤ 2,700 V` e `Vfall ≥ 0,800 V`, leakage di modulo ≤1 µA incluso il percorso sulla scheda e capacità fissa ≤20 pF. Il limite statico di assorbimento a 2,7 V è **1,534 µA** e quello statico di corrente erogata a soglia bassa 0,8 V è **8,657 µA** con rail a zero. Il limite temporale è più stretto. Nel caso suddetto l'ingresso acceso deve tollerare almeno 3,249 V. Se il rail può restare alto a SoC spento, serve un limite di iniezione ammesso ≥35,23 µA per coprire lo screening con clamp a zero, oltre alla compatibilità con il transitorio di carica. Con comportamento fail-safe occorre invece la tolleranza alla tensione a PHY spenta e il limite Ioff.

I dati discriminanti da Rockchip sono le due soglie su 1P14 con isteresi e impostazione PHY, tolleranza alla tensione per ciascuna sequenza di alimentazione, leakage nei due versi, capacità, limite Ioff o curva di clamp con corrente continua e impulso ammessi. La misura discriminante sul primo campione con collegamento autorizzato è una cattura simultanea di VBUS_RAW (TP2), +3V3_IO (TP6), alimentazioni PHY, SOC_VBUS_DET e BVALID a inserimento, distacco e reinserimento. Usare sonda a bassa capacità e caratterizzare prima la sua influenza sul nodo ad alta impedenza. Se il solo vincolo violato è il tempo, l'ipotesi 10 nF è la prima da riesaminare. Se è il livello in presenza di leakage, il partitore a impedenza inferiore richiede anche la verifica d'iniezione. Se +3V3_IO resta alto quando VBUS è assente, serve una sorgente di rilevamento che segua VBUS o un meccanismo equivalente approvato.

## Riproduzione

Dalla radice del repository, con Python 3 e libreria standard:

```sh
python3 hardware/phoenix-g1/migration-rk3562/review/vbus-det-threshold-window/replay.py |
  diff -u hardware/phoenix-g1/migration-rk3562/review/vbus-det-threshold-window/results.json -
```

[Tabella completa](results.json) · [Replay](replay.py)
