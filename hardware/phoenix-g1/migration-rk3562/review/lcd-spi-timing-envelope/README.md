# LCD-SPI-TIMING-ENVELOPE

Studio in sola lettura sul checkpoint LCSC. Il corridoio da U1 agli ingressi di
U21 è continuo. Le uscite U21.18/17/14 sono piazzole isolate e DS1.3/4/7 sono
presenti nello schema, con DS1 assente dal PCB. Il checkpoint quindi non offre
una frequenza operativa end-to-end verso il display. Il modello seguente
quantifica il budget per un futuro collegamento senza alterare la geometria.

## Base e verifica

- Padre Git `214f5c642cf1ab13f3ef8759d2b2d46407e1d622`, prenotazione
  `f204254e0f4c73c3aae16303a15aba5f60a8d301`. Riga e lock del lotto
  verificati nel worktree hardware. La copia temporanea contiene il solo PCB.
- [Manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json),
  SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`.
  PCB SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
- Estrazione indipendente di nove percorsi fra piazzole, con tre controlli
  negativi sul grafo rimuovendo il primo collegamento BGA in memoria. In ciascun
  caso si perde il collegamento al SoC e si conserva quello fra U21 e il
  resistore. Sei coppie pad–resistore riscontrate anche nel manifest.
  Le prove native già salvate sullo stesso hash riportano 917 coppie CAD,
  quattro del selettore USB, 121 firme `via_dangling`, 289 unioni aperte su 189
  reti. Il nuovo controllo è geometrico e riusa questi esiti nativi.
  [Verifica LCSC](../../experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/verification.json)
  · [USB](../../experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/usb.json)
- Zero nuove chiusure CAD. Nessuna prova fisica. Nuova esecuzione con Python
  3.9 o successivo, dalla directory di questo rapporto.

  ```sh
  python3 study.py | cmp - study.json
  ```

## Geometria e ritardi di volo

Coordinate PCB assolute in mm. U1.T3/N3/M3 a x 37,50 e y 21,00/19,50/19,00.
Datum U21 (25,00; 25,00). I millimetri di contatto sono proiezioni dal terminale
al centro della piazzola o della via, oppure fra estremi sovrapposti. La
lunghezza verticale usa la variante JLC06161H-3313 fra i centri dei fogli.
Il progetto dichiara 1,6 mm e il PCB LCSC non serializza lo stackup. Il volo
assume ε effettiva 2,8–3,8 sul fronte e 4,1–4,6 per strati interni e vie.
[Stackup candidato](../../../review/stackup-3313-candidate.json)

| Percorso | F.Cu / In2 / In3 (mm) | PTH / contatti (mm) | Volo (ns) | Skew contro SCLK (ns) |
|---|---:|---:|---:|---:|
| U1.T3 → U21.2 | 6,901 / 17,392 / 7,733 | 1,627 / 1,041 | 0,225–0,243 | +0,090–+0,118 |
| U1.N3 → U21.3 | 3,818 / 0 / 12,970 | 1,627 / 0,860 | 0,125–0,135 | riferimento |
| U1.M3 → U21.6 | 21,241 / 0 / 13,212 | 1,627 / 0,866 | 0,224–0,250 | +0,089–+0,125 |

R1811.1 e R1812.1, pull-down da 47 kΩ, formano code frontali da 2,953 e
1,944 mm oltre gli ingressi U21.2/3 (0,016–0,019 e 0,011–0,013 ns).
Il pull-up R1815.1 da 47 kΩ è lungo il percorso del CS, con 0,114–0,123 ns
da M3 al suo pad. Da R1815.1 a U21.6 il percorso frontale misura 19,575 mm e
arriva a y 36,625. Il calcolo include l'intero percorso elettrico. La verifica
dei piani è limitata alla finestra prenotata x 18–39 e y 18–33.

I riferimenti campionati al centro delle piste a intervalli ≤0,1 mm sono
In1 per F.Cu/In2 e In4 per In3. Campioni privi di GND nella finestra, per
F.Cu/In2/In3, rispettivamente 9/10/8 su MOSI, 9/0/31 su SCLK e 8/0/9 su CS.
SCLK su In3 presenta 31 campioni scoperti su 131. Il dato include le
aperture attorno alle vie e ai terminali. Conta punti, con densità variabile
fra segmenti. La verifica non calcola l'impedenza di ritorno.
Le sette vie sono PTH 0,45/0,20 mm. La via GND passante più vicina si trova
fra 0,728 e 1,912 mm, distanza centro-centro. Il solo barile residuo
verso B.Cu misura circa 0,814 mm da In2 e 0,690 mm da In3 nel candidato.
Il volo include il barile percorso e lascia alla qualifica SI gli effetti
di stub, discontinuità di riferimento, riflessioni e diafonia.

## Condizioni elettriche

- RK3562 SPI2_M0 su T3 (MOSI), N3 (CLK), M3 (CSN0). Il progetto assegna
  VCCIO6 a +3V3_IO. La tabella Rockchip riporta 2,97/3,30/3,63 V per il gruppo
  GPIO a 3,3 V. Questi sono valori di alimentazione. Per il confronto
  servono ancora gli estremi ai ball di VOH/VOL, slew, skew di lancio, duty
  e durata effettiva di CS della configurazione SPI2. Il modello assume
  livelli validi. Un segnale che raggiunga soltanto 1,8 V all'ingresso di
  U21 fallisce il requisito VIH di 2,0 V indipendentemente dal clock.
  [RK3562 rev. 2.1, pp. 21–24](https://rockchip.fr/RK3562%20datasheet%20V2.1.pdf)
  · [Mappa di progetto](../io-domain-plan.json)
- U21 è un SN74LVC541APWR con OE1/OE2 a massa e VCC nominale 3,0 V.
  TI richiede VIH ≥2,0 V e VIL ≤0,8 V alla tensione di progetto e indica Ci
  tipica di 4 pF a 3,3 V. Le tabelle 5.7/5.8 riportano tpd 1,5–5,1 ns
  a −40…85 °C e 1,0–5,6 ns a −40…125 °C nella colonna 3,3 V ±0,3 V.
  La colonna del singolo punto 2,7 V riporta 1,0–5,6 / 1,0–6,1 ns.
  Il fixture è da 50 pF con transizioni di ingresso ≤2,5 ns. Lo skew TI
  di 1,0/1,5 ns fra uscite a pari condizioni non copre carichi, fronti o
  soglie diversi. Per i budget seguenti si usa l'estremo alto del fixture
  e un estremo basso pari al solo volo, includendo quindi fino a 5,1/5,6 ns
  di incertezza dal buffer prima delle altre tolleranze. Un rail che scenda
  sotto 3,0 V richiede una verifica alla tensione effettiva.
  [TI SCAS298O, §§5.3, 5.5, 5.7, 5.8 e 6](https://www.ti.com/lit/ds/symlink/sn74lvc541a.pdf)
- Il modulo Wisevision N096-1608TBBIG11-H13 usa ST7735S e quattro fili.
  I pin 3/4/7 sono SDA/SCL/CS. La specifica del modulo non dà il carico
  d'ingresso, il timing al connettore o il legame interno VDD/VDDIO.
  Il controller Sitronix §8.4 a 25 °C richiede in scrittura ciclo ≥66 ns,
  impulsi SCLK ≥15 ns, setup e hold dati ≥10 ns, setup e hold di CS ≥45 ns,
  CS alto ≥40 ns e fronti ≤15 ns. Le soglie temporali sono 30%/70% di VDDI.
  Gli 8 e 30 pF della tabella del controller non specificano la capacità del
  modulo. D/C deve soddisfare anch'esso setup e hold di 10 ns per il protocollo
  completo. Il suo raccordo è fuori dal lotto.
  [Modulo e pinout](https://datasheet.lcsc.com/datasheet/pdf/2fcf1691a36c56b1ed6d83dcbd39868e.pdf?productCode=C2890616)
  · [Identificazione del controller](https://www.jx-wisevision.com/13-096-small-size-tft-display-module-screen-product/)
  · [Sitronix ST7735S v1.3 §8.4](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/908/ST7735S_5F00_v1.3.pdf#page=36)

## Confine pass/fail

Tempi in ns, capacità esterna per uscita in pF, resistenze in Ω. Per il canale
i il ritardo precoce è il minimo di volo. Quello tardivo somma volo massimo,
`0,001204 × Rdriver × Cin`, tpd massimo TI, `0,001204 × Rout × Ci_est`
e una riserva per l'errore di lancio e le tolleranze residue. `Cin`
somma 4 pF tipici e una stima a 40 Ω della capacità del percorso e delle
code oltre U21. `Ci_est` comprende PCB futuro, flex e ricevitore.
Un ulteriore ritardo di volo a valle va compreso nella riserva o aggiunto
alla finestra del rispettivo canale. L'addizione della RC al massimo TI
mantiene l'intero ritardo del fixture, con una penalità parametrica
separata. È uno screening concentrato, senza validazione di fronti,
ringing o prestazioni del carico al di fuori del fixture.

Per ciascuna riga, il requisito applicabile passa quando è ≤ al budget
indicato. D, K e S sono MOSI, SCLK e CS. Gli indici E/L indicano arrivo
precoce/tardivo. T è il periodo. Gli intervalli di CS sono quelli programmati
sui ball rispetto al primo e all'ultimo fronte pertinente della transazione.
La durata alta fra transazioni ha un vincolo indipendente.

| Requisito | Budget disponibile (ns) |
|---|---|
| Setup dati | T/2 − max(0, D_L − K_E) |
| Hold dati | T/2 − max(0, K_L − D_E) |
| Setup CS | anticipo CS − max(0, S_L − K_E) |
| Hold CS | ritardo CS − max(0, K_L − S_E) |
| Impulsi del clock | T/2 − (K_L − K_E) |
| CS alto | durata programmata − (S_L − S_E) |

Verificare inoltre T ≥ ciclo minimo. Per un fronte RC ideale da 30% a 70%,
il requisito di slew passa se `0,0008473 × Rout × Ci_est ≤ t_front_max`.
Le formule consentono anche capacità diverse per canale. Il confine si
sposta quando un requisito eccede uno dei budget. Le prove usano lancio e
campionamento a mezzi periodi opposti con duty 50%. Un duty differente
richiede la durata più corta pertinente al singolo margine.

| Scenario, 30 pF per uscita | CS ai ball | Massimo (MHz) | Setup / hold dati (ns) | Setup / hold CS (ns) |
|---|---:|---:|---:|---:|
| Driver 25 Ω, uscita 25 Ω, tpd 5,1 ns, riserva 0 ns | T/2 | 9,721 | +35,00 / +35,29 | 0,00 / +0,29 |
| Driver 100 Ω, uscita 50 Ω, tpd 5,6 ns, riserva 2 ns | T/2 | 8,966 | +34,97 / +35,52 | 0,00 / +0,52 |
| Driver 25 Ω, uscita 25 Ω, tpd 5,1 ns, riserva 0 ns | T | 15,152 | +16,56 / +16,86 | +14,56 / +14,85 |
| Driver 100 Ω, uscita 50 Ω, tpd 5,6 ns, riserva 2 ns | T | 15,152 | +12,20 / +12,76 | +10,24 / +10,76 |

Le resistenze e la riserva sono ipotesi distinte, con 8/30/50 pF nel JSON.
A 66 ns il caso con 30 pF e riserva di 2 ns richiede ai ball anticipo e hold
CS di almeno 55,77 e 55,24 ns, più almeno 50,67 ns di CS alto. Con 33 ns
di anticipo fallisce già il requisito intrinseco del controller di 45 ns.
Con un intero periodo riservato al CS, è invece il ciclo minimo del
controller, 66 ns, a fissare il limite a 15,15 MHz. Il volo del rame produce
al massimo circa 0,125 ns di skew rispetto al clock. Il buffer è il maggior
contributo singolo all'incertezza del modello, da 5,1 a 5,6 ns, e gli effetti
di carico e driver erodono il margine residuo. I risultati restano
condizionati alla rete a valle, ai livelli validi, alla configurazione del
driver e alla verifica delle forme d'onda sul prototipo.
