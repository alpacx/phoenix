# Ramo locale RXD2 su batch13-pwr-local

Il candidato chiude **U5.23–R509.2** con 1,835 mm di pista da 0,20 mm su F.Cu. Le unioni aperte scendono da **294 a 293** su 191 reti. La chiusura riguarda il segmento PHY del resistore serie. Lo strap R524.1 e il segmento verso U1.W2 restano aperti. [Checkpoint](../../layout-eth-rxd2-local.json) · [Geometria riproducibile](geometry.json)

R509 assume la posa frontale precedente di R508. R508 passa sul retro a x = 65,15 mm e y = 29,375 mm. Il ramo U5.24–R508.2 impiega circa 4,37 mm di rame, una via da 0,45/0,20 mm a x = 63,35 mm e y = 27,10 mm e pista da 0,20 mm. R525.1 rimane sullo stesso gruppo tramite un ramo posteriore da circa 2,20 mm. R507 passa sul fronte a x = 63,675 mm e y = 25,50 mm, conservando identità e reti delle piazzole. R507 ha ancora entrambi i segmenti da instradare.

C517 sale di 0,475 mm sul fronte. Il ramo di alimentazione sostituito misura 1,391 mm e quello di massa 1,728 mm, entrambi da 0,20 mm. La massa riusa la via a x = 64,225 mm e y = 27,00 mm, a 0,881 mm dalla nuova via di RXD1. Il distacco tra i fori della nuova via e della via RXCLK è 0,462 mm. Il controllo geometrico rileva sovrapposizioni conservative di 0,075612 mm² su U5.23, 0,085511 mm² su R509.2, 0,130537 mm² su R508.2 e 0,078577 mm² su R525.1 con i collegamenti estesi al centro delle piazzole. [Verifica](verification.json)

Il DRC del PCB ricaricato conserva le 121 firme `via_dangling` per oggetto. Sono verificate 912 coppie ereditate più il nuovo raccordo, i gruppi fisici preesistenti e la continuità di RXD1, RXCLK, alimentazione e massa di C517. Il taglio in memoria della tratta lunga di RXD2 apre il nuovo raccordo. La rimozione della singola via RXD1 separa il PHY e lascia il resistore collegato allo strap. La copia combinata con il selettore USB verifica 913 coppie di layout e quattro del selettore. [DRC](drc.json) · [Verifica](verification.json) · [USB](usb.json)

Il confronto dei poligoni di In1/In4 e 633 campioni rilevano zero perdite di riferimento sotto piste e piazzole preesistenti nei punti esaminati. In ciascun piano la nuova via apre circa 0,505 mm² e il sito della via rimossa recupera circa 0,572 mm². In1 copre il nuovo RXD2. I vuoti di riferimento del nuovo RXD1 sono confinati entro 0,430 mm dal centro della sua via. La lunghezza include il rame in pianta. Timing, skew, disaccoppiamento e margini di fabbricazione richiedono qualifica.

## Altre chiusure provate

- I 26 raccordi Ethernet e PHY aperti del padre sono stati provati con la geometria fissa. Le opzioni su griglia da 25 µm su quattro strati o da 12,5 µm sui soli strati esterni trovano zero chiusure. I sei raccordi RX riprovati dopo il riassetto restano aperti.
- Le pose alternate R508/R509 hanno mostrato interferenze con il ritorno C517 o il reset. Sei varianti con C517 riposizionato, R507 sul fronte e RXD1 a via singola ripristinata raggiungono 293 unioni senza nuove firme DRC. La posa selezionata combina il segmento RXD1 più corto fra quelle sei con l'estensione dei contatti.
- Il riposizionamento posteriore di R510 trova una posa che ricompone il suo ramo a R521.1, ma la ricerca non raggiunge U5.14 da R514.1 dopo l'apertura temporanea del reset. Le pose con C516 sul retro falliscono sul ramo RXD3 o introducono conflitti di rame e riserva meccanica.
- Le otto posizioni provate per separare il foro del bypass da 1 V e l'uscita RSET vicino a U5.39 conservano le larghezze. I conflitti geometrici con i rami e il quarzo presenti impediscono l'adozione. MDI resta sospesa per lo stack.

[Esiti, pose e opzioni di ricerca](probes.json)

## Riproduzione

Dalla root, con KiCad 10.0.7 su macOS e il checkpoint padre disponibile. La ricostruzione ha riprodotto lo stesso SHA-256 del PCB salvato.

```sh
K=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
D=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
"$K" hardware/phoenix-g1/tools/rebuild_eth_rxd2_local.py \
  "$D/runs/eth-rxd2-rebuild" "$D/layout-eth-rxd2-rebuild.json"
"$K" "$D/../usb-current-selector/verify_layout_delta.py" "$D/layout-eth-rxd2-rebuild.json"
```
