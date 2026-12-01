# Ramo locale dello strap RXD0

R507.2 raggiunge R526.1 con **1,197 mm** di pista da 0,20 mm su B.Cu. R526 si sposta a x = 66,075 mm e y = 31,215 mm con rotazione di 315°. R526.2 raggiunge la via +3V3_PHY esistente di C516 a x = 66,90 mm e y = 32,00 mm con **0,640 mm** di pista posteriore da 0,20 mm. La vecchia giunzione del rail vicino a R527 conserva tutte le piste ereditate. [Checkpoint](../../layout-eth-rxd0-strap.json) · [Geometria](geometry.json)

Il PCB ricaricato passa da **292 a 291 unioni aperte** su 190 reti. Conserva le 914 coppie del padre, le 121 firme DRC per oggetto e tutti gli oggetti di rame preesistenti. La copia combinata col selettore verifica 915 coppie di layout e quattro proprie. Sono state aggiunte quattro piste e zero vie. In1 e In4 sono poligonalmente identici al padre. In4 copre tutta la proiezione della nuova pista RXD0. [Verifica](verification.json) · [DRC](drc.json) · [USB](usb.json)

La sovrapposizione conservativa della nuova pista RXD0 è 0,089313 mm² su R507.2 e 0,083915 mm² su R526.1. La pista di alimentazione sovrappone R526.2 per 0,071719 mm². Due tagli in memoria verificano separatamente il nuovo collegamento di segnale e il nuovo ramo di alimentazione. U5.25 e il lato MAC di R507 restano aperti. Le soglie di avvio, il timing RGMII e i margini di fabbricazione richiedono qualifica.

## Altri corridoi

- **MDC e MDIO al MAC.** Liberare il ramo frontale ETH_TXD3 aumenta le celle raggiungibili per U1.AC1 e U1.AC2. Nella finestra esaminata restano zero siti di via ordinaria a rame residuo intatto. Intorno a x = 35,850 mm e y = 24,825 mm il modello trova collegamenti frontali da entrambi i pad e alcune deviazioni di +3V3_IO da 0,25 mm. Il ramo VDD_NPU_COM resta chiuso fra le geometrie esistenti su B.Cu in tutte le sedici prove. Cinque spostamenti aggiuntivi della derivazione VDD_NPU non recuperano VDD_NPU_COM. Il rame di queste prove resta escluso dal candidato.
- **Reset al MAC.** Il rilascio diagnostico locale delle sole tracce frontali del display lascia zero siti utilizzabili per U1.T2. I tentativi diretti verso R515.1 e quelli separati su PHY_CFG_EXT e PHY_RSET non trovano raccordi.
- **RXDV_CRS.** Il percorso proposto tra R511.2 e R523.1 richiede 19,066 mm di rame e due vie nel modello con guardia extra a zero. Il riassetto congiunto posteriore trova 39 pose di R523, ma nessuna coppia di rami corti verso R511.2 e una massa locale.
- **Continuazione RXD0 e RXDV_CRS.** Sul PCB della nuova chiusura sono stati provati U5.25–R507.2 e U5.26–R511.2 con geometria fissa, rilascio temporaneo di RXCLK e rilascio contemporaneo del ritorno di C517. Tutti gli otto tentativi restano senza percorso. W2 e RXD3 rimangono nel rapporto precedente.

[Coordinate, ostacoli e opzioni](probes.json)

## Riproduzione

Dalla root con KiCad 10.0.7 su macOS e il checkpoint RXD2 con strap integrato. La ricostruzione riproduce lo SHA-256 del PCB conservato.

```sh
K=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
D=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
"$K" hardware/phoenix-g1/tools/rebuild_eth_rxd0_strap.py \
  "$D/runs/eth-rxd0-strap-rebuild" "$D/layout-eth-rxd0-strap-rebuild.json"
"$K" "$D/../usb-current-selector/verify_layout_delta.py" \
  "$D/layout-eth-rxd0-strap-rebuild.json"
```
