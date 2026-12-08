# Strap RXD2 sul checkpoint ETH integrato

R524.1 raggiunge il gruppo **U5.23–R509.2** con 1,675 mm di rame da 0,20 mm su F.Cu. R524 assume la precedente posa di R507 a x = 63,675 mm e y = 25,50 mm. R507 passa sul retro a x = 64,575 mm e y = 31,225 mm. R524.2 raggiunge C517.2 e la via GND esistente attraverso 1,226 mm di rame da 0,20 mm. Il ramo GND preesistente presso il quarzo conserva tutti i suoi oggetti di rame. [Checkpoint](../../layout-eth-rxd2-strap.json) · [Geometria](geometry.json)

Sul PCB ricaricato le unioni scendono da **293 a 292** e le reti aperte da 191 a 190. Passano le 913 coppie ereditate e otto controlli locali, compresa la continuità di RXD1 e del clock. Il DRC conserva le 121 firme per oggetto. I 2.008 pad, gli 8.809 oggetti di rame ereditati e i 140 gruppi connessi sono verificati. Le prove di taglio aprono separatamente lo strap e il suo ritorno. Il selettore USB verifica 914 coppie di layout e quattro proprie. [Verifica](verification.json) · [DRC](drc.json) · [USB](usb.json)

In1 copre tutta la proiezione del nuovo raccordo di segnale, senza differenze poligonali su In1 o In4 rispetto al padre. Il candidato non aggiunge vie. L'intersezione conservativa del nuovo rame con R524.1 misura 0,083026 mm² e con R509.2 misura 0,089673 mm². R524.2 e C517.2 hanno rispettivamente 0,079612 e 0,084357 mm² di contatto. La lettura degli strap all'avvio, il disaccoppiamento e il timing del bus richiedono misure.

## Vincoli residui

- **ETH_RXD2 verso U1.W2.** A rame intatto, la griglia da 25 µm non raggiunge siti da 0,45/0,20 mm nel raggio analizzato. Il rilascio diagnostico locale di GND e delle tracce Ethernet adiacenti amplia l'area frontale raggiungibile, ma resta senza siti liberi. Il controllo nativo del sito a x = 34,725 mm e y = 24,125 mm individua tratti +3V3_IO su In2 e VDD_GPU sul retro. Il sito più vicino alla sfera fra gli esempi riportati, a x = 36,525 mm e y = 22,975 mm, incontra due tratti VDD_NPU su In2 e LCD_CS_N su In3. Questi tratti restano invariati.
- **Gestione e reset al SoC.** U1.AC1, U1.AC2 e U1.T2 restano senza siti con il rame attuale e con il rilascio diagnostico locale dei gruppi Ethernet e GND. Il modello con il rame locale completamente rilasciato trova siti, indicando che le piazzole da sole non esauriscono il vincolo. I tentativi sulla geometria candidata confermano che U1.W2–R509.1, ETH_MDIO, ETH_MDC ed ETH_RESET_GPIO_N restano aperti.
- **MDIO al PHY.** Il rilascio del reset frontale rende raggiungibile la zona di x = 68,90 mm e y = 29,45 mm per U5.14. La ricerca intorno al sito non trova una posa compatibile di R514 entro 2 mm dal punto di accesso e dall'ancora di alimentazione, né sul fronte né sul retro. Intorno alla posa originale emergono 13 pose sul retro. La prova che parte dall'alimentazione non raggiunge la via di alimentazione conservata nelle otto pose esaminate. La prova che parte dal segnale non raggiunge R514.1 nelle 13 pose. Il reset locale resta nel gruppo ereditato. MDI resta sospesa per la scelta dello stack.

[Finestre, UUID, ostacoli e opzioni di ricerca](probes.json)

## Riproduzione

Dalla root con KiCad 10.0.7 su macOS. L'esecuzione su una cartella nuova riproduce lo SHA-256 del PCB conservato.

```sh
K=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
D=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
"$K" hardware/phoenix-g1/tools/rebuild_eth_rxd2_strap.py \
  "$D/runs/eth-rxd2-strap-rebuild" "$D/layout-eth-rxd2-strap-rebuild.json"
"$K" "$D/../usb-current-selector/verify_layout_delta.py" \
  "$D/layout-eth-rxd2-strap-rebuild.json"
```
