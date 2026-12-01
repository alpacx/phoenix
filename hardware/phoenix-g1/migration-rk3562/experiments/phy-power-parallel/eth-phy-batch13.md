# Lotto PHY Ethernet su batch13

## Candidato del nodo di commutazione

Una pista da 1,55 mm su F.Cu raggiunge direttamente U5.30 da L501.1. Il centro dell'estremità lato PHY passa da (60,350; 27,850) a (60,500; 28,040) mm. La pista larga passa da 2,119 a 2,206 mm e il tratto da 0,20 mm lungo 0,480 mm viene rimosso. L'intersezione conservativa fra il rame della nuova pista e la piazzola U5.30 misura 0,016920 mm² sui 0,120 mm² della piazzola. La prova di taglio in memoria apre il collegamento. [Checkpoint candidato](layout-eth-phy-switch-landing.json) · [Geometria e verifica](runs/eth-phy-switch-landing/verification.json)

La distanza minima del nuovo tratto da U5.31 è 0,202619 mm, con 2,619 µm di margine oltre la soglia CAD. Il primo tratto estraneo con alimentazione è +3V3_PHY a 0,213803 mm. La via di strap PHY_CFG_LDO0 dista 0,409597 mm e la pista del clock di ricezione 1,035497 mm. L'area del nodo SW sale da 5,76187 a 5,80928 mm². Il piano In1 copre l'intera proiezione della pista e le differenze poligonali dei piani In1 e In4 sono entrambe zero. Il controllo conserva le posizioni dei componenti, le vie, 2.008 pad, 8.799 oggetti di rame estranei agli interventi e 138 gruppi di piazzole. Restano aperte la corrente alla transizione della piazzola, la sensibilità alle tolleranze di incisione, la commutazione e l'accoppiamento con clock e strap. [Verifica](runs/eth-phy-switch-landing/verification.json)

Sul PCB ricaricato passano 911 coppie ereditate e 33 controlli locali di alimentazione, massa, reset e SW. Il DRC conserva le 121 firme `via_dangling` per oggetto e le 295 unioni aperte su 192 reti. La copia combinata col selettore USB verifica le 911 coppie e le quattro del selettore. Due ricostruzioni riproducono lo stesso SHA-256 del PCB. Batch13 resta il riferimento adottato. [DRC](runs/eth-phy-switch-landing/drc.json) · [USB](runs/eth-phy-switch-landing/usb.json)

## Routing indipendente e riassetto dei componenti

| Area | Verifica su copie e vincolo residuo |
|---|---|
| Inventario | Le 26 unioni Ethernet e PHY estranee a MDI sono state testate con pista e distanza rame da 0,20 mm, maglie da 50 e 25 µm, vie passanti da 0,45/0,20 mm e margine di ricerca di 3 mm. Nessuna è chiusa a piazzamento fisso. MDI rimane sospesa per la scelta dello stack. |
| TX e gestione | I pin U5.13–20 non raggiungono una via ordinaria nelle finestre iniziali. Parcheggiando R510 e aprendo la deviazione di reset e la via GND adiacente, i pin 13–19 raggiungono 50 centri nella stessa tasca di 0,300 × 0,150 mm, quindi al massimo una via. Liberando anche C516 e i suoi due rami di potenza, il modello trova 3.814 centri per ciascuno dei pin 13–19. Il clock TX al pin 20 resta isolato. Le dieci ricostruzioni di C516, con due vie da 0,60/0,30 mm e rami larghi 1,05 mm, introducono conflitti di rame, fori o riserva H8105. R514.2 conserva +3V3_PHY. R514.1, U5.14 e U1.AC2 restano separati. U5.13 e U1.AC1 restano separati. |
| Reset | U5.12 conserva il ramo verso R515.2, R516.1 e C501.1. Tre alternative con riserva per la banca digitale e una frontale non ricompongono quel gruppo a C516 fissa. La ricerca di controllo senza riserva ripropone un tragitto frontale attraverso la zona digitale. A U1.T2 si raggiunge rame frontale, ma nessun centro per una via ordinaria nella finestra esaminata. R515.1 resta separato dal SoC. |
| RX | Con la banca a nord fissa i pin 22, 23, 25 e 26 non raggiungono vie ordinarie. Il rilascio di R507/R509/R511/R512, C517, ramo di massa e clock rivela centri raggiungibili per i pin 25 e 26. Liberando anche C514, le sue vie e il ramo RXD1, appaiono centri anche per i pin 22 e 23. I centri si sovrappongono fra porte e il modello rimuove rame da ripristinare. C517 a (62,200; 26,525) mm mantiene 295 unioni e zero nuove firme DRC. Con il clock fisso le quattro uscite restano chiuse. Parcheggiando R507 e R511 compaiono percorsi per ripristinare RXCLK, ma le 288 prove di riposizionamento delle due terminazioni in tre geometrie del clock non aggiungono alcuna unione. |
| Strap, RSET e alimentazioni | U5.32 raggiunge siti locali dopo il rilascio congiunto di induttore, nodo SW e strap LDO. Applicando soltanto il rilascio di uno o due strap LDO, le ricerche di 2 e 4 mm non raggiungono R527.1. Per U5.39 emergono due centri adiacenti con i bypass rimossi e sette con la rimozione aggiuntiva di XIN. Nella ricerca frontale isolata di R513 entro 2,25 mm non ci sono pose libere. I rami C511 e L501.2 dei carichi 1 V e R530.2–C515 delle alimentazioni a 3,3 V mantengono la continuità sul candidato SW. |
| Lato SoC | La finestra dei dodici pad aperti di gestione, reset e RGMII non offre centri di via raggiungibili con le regole correnti. Il riposizionamento preliminare di R502 e R503 trova rispettivamente due e tredici pose libere, senza collegamenti sul rame esistente. R505 non trova pose libere nel raggio esaminato. Sul bus completo restano da verificare le lunghezze dal driver alle terminazioni, i riferimenti dei cambi strato, il ritardo clock e lo skew. |

Il [rapporto delle prove](screen-eth-phy-batch13.json) conserva terminali, UUID, pose, finestre, geometrie e firma del PCB di partenza. I rilasci sono prove diagnostiche su copie e le loro aperture restano nel modello. Prima di selezionare un riassetto, occorre chiudere ogni ramo rimosso, controllare i ritorni sulla geometria ricaricata e verificare la convivenza col selettore.

## Riproduzione

Dalla root con KiCad 10.0.7 su macOS e NumPy nell'interprete KiCad. Per mantenere il progetto intatto, usare una nuova cartella di esecuzione.

```sh
K=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
D=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
T=hardware/phoenix-g1/tools

"$K" "$T/rebuild_eth_phy_switch_landing.py" \
  "$D/runs/eth-reproduction-switch" "$D/layout-eth-reproduction-switch.json"
"$K" "$D/../usb-current-selector/verify_layout_delta.py" \
  "$D/layout-eth-reproduction-switch.json"

"$K" "$T/screen_eth_phy_escape_sites.py" "$D/screen-eth-phy-batch13.json" tx-resistor-reset
"$K" "$T/screen_eth_phy_escape_sites.py" "$D/screen-eth-phy-batch13.json" rx-bank-and-bypasses

mkdir "$D/runs/eth-reproduction-fixed"
cp "$D/runs/batch13/"{phy-joint.kicad_pcb,phy-joint.kicad_pro,phy-joint.kicad_dru,fp-lib-table,drc.json} \
  "$D/runs/eth-reproduction-fixed/"
"$K" "$T/auto_close_joins.py" "$D/runs/eth-reproduction-fixed" \
  --nets 'ETH_(?!MDI).*|PHY_(?:TX.*|RX.*|CFG_EXT|RSET)' \
  --opts='--grid .05 --guard .45 --margin 3' \
  --opts='--grid .025 --guard .45 --margin 3'
```

Il primo comando ricostruisce il PCB, ricarica il file salvato e ripete i controlli. Gli undici nomi in `escape_screens` selezionano un inventario riproducibile delle uscite su F.Cu. Il conteggio dei centri su griglia misura una finestra geometrica, senza una stima di timing o di fabbricabilità.
