# RESET-N-RELEASE-FANOUT

Analisi del checkpoint LCSC completata su entrambi i raccordi e sul ramo sonda. **La topologia con U16 SN74LVC1G04DBVR direttamente sul nodo RC non passa il limite di pendenza.** Il limite è superato anche con geometria ideale e senza sonda. Il lotto in sola lettura consegna questo esito e i limiti per un eventuale riesame del circuito. Chiusure CAD **0**.

## Base e perimetro

- Branch `feature/reset-n-release-fanout`, prenotazione `d2dd425340c4442c919d3cd6fc455e500c674235`, padre della prenotazione `3b2562350afea8b43effa777b544087387427e64`. La riga del worktree `hardware` coincide con `origin/hardware` locale. Il lock del lotto appartiene a phoenix-server. Le risorse U1-escape e U4-PMIC risultano già riservate. Valgono la finestra x45–66, y5–33 mm, i sei strati e l’analisi con oggetti CAD fissi. Il ramo sonda esistente è a ovest della finestra ed è incluso come carico. [Registro](../../BACKLOG.md)
- Manifest SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. PCB SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il programma legge una copia temporanea, verifica hash, pad, UUID, coordinate, netlist e aperture DRC. Il replay documentale ha riscontrato 289 aperture (189 reti secondo il manifest), 121 firme `via_dangling`, 917 coppie layout e 4 del selettore nel risultato KiCad 10.0.7 archiviato. In questa sessione l’eseguibile KiCad e pcbnew erano assenti. I conteggi nativi provengono dagli artefatti del checkpoint. [Manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) · [Evidenza riproducibile](evidence.json)

| Raccordo o ramo | Estremi verificati | Distanza in pianta |
|---|---|---:|
| SoC aperto | U1.1P12 nPOR (45,60 / 23,90), F.Cu → punto del tronco In2.Cu (49,80 / 31,40) | 8,596 mm |
| PMIC aperto | U4.67 RESETB (57,55 / 5,59), F.Cu → punto del tronco F.Cu (64,80 / 19,20) | 15,421 mm |
| Sonda continuo | U16.2 (28,80 / 19,00), F.Cu → TP9.1 (29,20 / 15,40), B.Cu | 3,622 mm |

Il medesimo gruppo fisico contiene C411.1, R412.2, R1103.1, R1507.2, U16.2 e TP9.1. R412 da 10 kΩ tira a +3V3_PMU, R1103 da 100 kΩ e C411 da 100 nF vanno a massa. U16 è alimentato da +3V3_AON e inverte RESET_N per U6.12. R1507 da 0 Ω porta al ramo THERMAL_SHUTDOWN, aperto verso U1.1R13 sul padre. I due raccordi sono analizzati assumendo il ramo termico inattivo. La rete esistente comprende 128,302 mm complessivi di segmenti su F.Cu, In2, In3 e B.Cu e sette vie. C411.1 è già a **38,454 mm in linea d’aria** da U4.67. Anche il raccordo più corto verso il tronco lascia da riesaminare questo posizionamento per il disaccoppiamento di RESETB. [Netlist esportata](../../experiments/boot-component-review-parallel/sources/current-integrated.xml) · [Guida Rockchip, p. 160](https://dl.xkwy2018.com/downloads/RK3568/RK356X/Hardware/Rockchip_RK3568_Hardware_Design_Guide_V1.2_EN.pdf#page=179)

## Parassiti e sonda

Il modello a costanti concentrate è adatto al confronto dei tempi in µs. Per una pista esterna da 0,20 mm, lo stack di studio dà 47,71 Ω e `εeff = 3,275`, quindi `C′ = √εeff/(c Z₀) = 0,1265 pF/mm`. F.Cu e B.Cu possono usare come riferimenti In1 e In4. Per In2/In3, transizioni PTH e geometrie miste, la sensibilità esplora 0,25 pF/mm, il doppio della distanza diretta e fino a due vie da 1 pF ciascuna. In1/In4 sono riferimenti da preservare. Le distanze e i carichi sono scenari di dimensionamento in assenza di un percorso verificato con DRC. Lo stack e le capacità delle vie non sono estrazioni del PCB. [Stack di studio](../../experiments/phy-power-parallel/jlc-close-reference-stack-simulation.json)

| Ingresso | C nominale | C con deviazione | R della pista con deviazione | Ritardo con due barili |
|---|---:|---:|---:|---:|
| U1.1P12, F.Cu/In2 | 1,59 pF | 6,30 pF | 0,097 Ω | 0,147 ns |
| U4.67, F.Cu o deviazione multistrato | 1,95 pF | 9,71 pF | 0,175 Ω | 0,245 ns |

La linea nominale U1 include una transizione ipotetica da 0,5 pF. La resistenza usa rame da 15,2 µm a 20 °C. Il ritardo assume 7,2 ps/mm e 1,6 mm per barile. Le stime non coprono accoppiamento, induttanza dei ritorni o disturbi sulle soglie. Per il rame, i pad e gli ingressi esistenti si usa un carico aggregato ipotetico di 30 pF. La sonda TP9 aggiunge in parallelo 1 pF/1 MΩ oppure 12 pF/10 MΩ. Sul rilascio nominale a 2 V, la prima aggiunge 7,55 µs e la seconda 0,86 µs. Nel primo caso domina la conduttanza della sonda, che riduce il livello finale da 3,000 V a 2,973 V.

## Asserzione, rilascio e validità dei rail

Con pull-up stabile il nodo segue `V(t) = V∞ + (V0 − V∞) exp(−t/τ)`. In asserzione il modello aggiunge la conduttanza di sink di RESETB, con 100 Ω nominali e 30–150 Ω negli scenari. In rilascio resta il parallelo di pull-up, pull-down e resistenza sonda. `τ = Ctot / G` e `V∞ = (VPMU / R412) / G`. I casi 50–120 nF rappresentano sensibilità di capacità efficace, non tolleranze garantite del montato. Il datasheet e la guida distinguono il RESETB open-drain in uscita e il suo uso come ingresso in esercizio. La guida riporta soglie 0,4 e 1,26 V e lega il limite alto a VCC_RTC. La tabella usa 0,8/2,0 V per U16 a 3,3 V ±0,3 V. Per U1 le stesse soglie sono **parametri di screening**. La specifica RK3562 identifica nPOR sul ball 1P12 ma qui non fornisce livelli e durata minima garantiti per il modello. [RK809 locale](../../../reference/RK809-5-C2939628.pdf) · [Guida Rockchip](https://dl.xkwy2018.com/downloads/RK3568/RK356X/Hardware/Rockchip_RK3568_Hardware_Design_Guide_V1.2_EN.pdf#page=76) · [RK3562 Rev. 2.1](../../../reference/rk3562-datasheet-v2.1.pdf) · [TI SN74LVC1G04](../../../reference/sn74lvc1g04.pdf)

| Caso | U4 cade a 0,4 V | U4 sale a 0,4 / 1,26 V | U1 ipotetico / U16 cade a 0,8 V | U1 ipotetico / U16 sale a 0,8 / 2 V |
|---|---:|---:|---:|---:|
| Nominale, senza sonda | 20,67 µs | 120,19 / 485,42 µs | 13,38 µs | 272,10 / 989,12 µs |
| Nominale, 1 pF / 1 MΩ | 20,58 µs | 120,28 / 486,92 µs | 13,29 µs | 272,55 / 996,67 µs |
| Nominale, 12 pF / 10 MΩ | 20,66 µs | 120,21 / 485,63 µs | 13,37 µs | 272,18 / 989,99 µs |
| Sensibilità 50 nF | 3,20 µs | 54,35 / 206,39 µs | 2,14 µs | 118,50 / 401,14 µs |
| Sensibilità 120 nF | 35,34 µs | 166,05 / 705,51 µs | 22,05 µs | 385,68 / 1547,67 µs |

La caduta parte da rail già stabili, nodo alto e sink appena attivato. La salita parte dal valore basso a regime, a partire dall’istante `t_rel` in cui il PMIC apre il sink. Nell’avvio a freddo con clamp effettivo prima della rampa, il nodo parte già basso. Con clamp tardivo e rampa lineare di +3V3_PMU da 1 ms, il nodo può valere 0,346 V a 500 µs, 1,180 V a 1000 µs e 2,394 V a 2000 µs immediatamente prima che il sink entri in funzione. La verifica del clamp prima che nPOR diventi significativo è quindi distinta dal ritardo di rilascio. Una riasserzione di 25 µs a rail stabili produce circa 208 µs sotto 0,8 V nel nominale e 71 µs nello scenario 120 nF. Il codice usa la tensione al termine dell’impulso per calcolare la successiva risalita.

Per un ingresso con soglia bassa `VIL`, il margine di durata minima a freddo, con clamp già attivo, è `M = t_rel + t↑(VIL) − t_valid − T_min`. `t_valid` è il più tardo tra i rail di interesse al carico e gli eventuali prerequisiti di clock. Per un rilascio con scadenza `t_deadline`, serve anche `t_deadline − t_rel − t↑(VIH) ≥ 0`. Esempi per U1 con le soglie di screening:

- Con `t_rel = 8000 µs` e `t_valid = 9000 µs`, il margine nominale è `−727,90 µs − T_min`. Raggiungere 2 V a 8989,12 µs dà già un anticipo di 10,88 µs rispetto alla validità dei rail.
- A 50 nF, con rail validi all’apertura del sink, si ottiene `118,50 µs − T_min`. A 120 nF, con rail validi 1000 µs dopo l’apertura, si ottiene `−614,32 µs − T_min`. Una scadenza fissata 1000 µs dopo il rilascio darebbe a 2 V margini di +598,86 e −547,67 µs rispettivamente.
- Il criterio da applicare alla scheda è `t_rel − t_valid ≥ T_min − t↑(VIL)`. Mancano `T_min` e le soglie garantite di nPOR, il ritardo effettivo del PMIC e le rampe ai carichi. Gli istanti negli esempi sono ipotesi. Sul padre anche la catena VDC e il ramo da LDO6 verso l’abilitazione CPU hanno aperture documentate. [Audit avvio](../erc-boot-sources/README.md)

## Limiti che determinano la decisione

Il requisito di U16 è al massimo **10 ns/V** sui fronti. Il nominale senza sonda attraversa 0,8–2 V in 717,02 µs, pari a **597.517 ns/V** medi in salita. La discesa media è 7.763 ns/V. Anche lo scenario 50 nF dà 235.531 ns/V medi in salita. Nel modello nominale, imponendo 10 ns/V al punto più lento della banda, la capacità totale consentita è **1,10 pF in salita** e **77,58 pF in discesa**. Usando la sola media di banda il limite in salita è 1,67 pF. Con C411 montato, il margine locale prima dei due raccordi e della sonda è circa **−100.029 pF** includendo l’ipotesi sui carichi esistenti. Ne segue **0 pF aggiuntivi ammissibili per ciascuno dei due raccordi** con U16 direttamente sul nodo attuale. Anche l’ipotesi di rimozione ideale di C411, con soli 4 pF totali, dà 23,89 ns/V medi in salita. [TI, condizioni operative raccomandate](https://www.ti.com/lit/ds/symlink/sn74lvc1g04.pdf#page=5)

Dopo aver risolto il vincolo U16, il solo esempio di timing U1 con scadenza a +1000 µs consente circa **1081,7 pF su U1** o **1085,1 pF su U4**, ciascuno con l’altro raccordo nello scenario di deviazione e la capacità di una sonda da 12 pF. Questo budget isola l’effetto capacitivo e usa il punto nominale senza conduttanza della sonda. Con la sonda reale va ricalcolata anche `G`. I budget si consumano insieme e si riducono a zero o diventano deficit allo scenario lento. Il vincolo di durata minima può invece imporre una capacità minima, o preferibilmente un rilascio PMIC successivo. Il criterio completo richiede entrambi i margini temporali non negativi e i livelli di tensione validi.

Due ipotesi per il riesame, valutate senza modificare lo schema:

1. **Ingresso isteretico sul ramo U16**, mantenendo il filtro reset. Lo SN74LVC1G14 è un esempio DBV con ingresso 2, uscita 4 e tolleranza ai fronti lenti. Nello scenario lento del modello il nodo arriva a 2,672 V a regime e a 0,042 V in asserzione. Con 5 µA addizionali assorbiti in alto dal solo ingresso, il limite alto scende a circa **2,625 V**. Occorrono `VT+ max < 2,625 V` con il budget completo di leakage e `VT− min > VOL massimo`, oltre alla verifica del punto di commutazione durante la rampa di AON, del comando U6 e dei tempi nPOR. [TI SN74LVC1G14, soglie e ingresso](https://www.ti.com/lit/ds/symlink/sn74lvc1g14.pdf)
2. **Condizionamento attivo separato per U16**, mantenendo C411 sul reset. Una sorgente ideale 0–3 V da 50 Ω in salita e discesa con 16,5 pF sul nodo veloce dà 1,03 ns/V al punto peggiore e un limite di 160 pF totali nel medesimo modello. È un requisito d’uscita per lo stadio, da associare a un ingresso idoneo al fronte RC e a uno stato definito durante AON. 

Il riesame deve conservare la funzione di R412, R1103, C411, R1507 e TP9 e verificare separatamente il filtro vicino a RESETB. Il prossimo passo progettuale richiede autorizzazione sul circuito e sulle risorse fisiche. Il verdetto di questo lotto di analisi è già determinato dal limite di U16.

## Riproduzione

Dalla radice del repository, con Python 3 e libreria standard:

```sh
D=hardware/phoenix-g1/migration-rk3562/review/reset-n-release-fanout
python3 "$D/analyze.py" | cmp "$D/evidence.json" -
```
