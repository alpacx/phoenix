# Chiusura PHY_CFG_EXT

Il candidato parte da `layout-peripheral-rxd0-emmc-vccq.json`. Chiude U5.32–R527.1 con 2,181 mm di pista da 0,20 mm su F.Cu e B.Cu e una via passante da 0,45/0,20 mm. R527 passa sul retro, a (58,025; 30,875) mm. Il suo pull-up raggiunge C517.1 con 7,136 mm di nuovo rame da 0,20 mm su B.Cu e In2.Cu. L501 trasla di −0,200 mm in X e +0,045 mm in Y. Le due piste modificate su PHY_SW e +1V0_PHY conservano 1,55 mm di larghezza. La strozzatura SW preesistente resta in posizione.

Il riassetto sposta anche le vie di LDO0 e LDO1 e ripristina le rispettive connessioni su In3.Cu e In2.Cu. La posizione fissa di L501 ha esaurito i sei ordini di routing locali esaminati. Il feed tentato da C518 non ha raggiunto il pull-up nelle prove selezionate. Il feed da C517 ha chiuso il circuito e la traslazione di +35 µm della sua via ha eliminato l'intersezione con la perdita di riferimento sotto C2004.1 riscontrata nelle prime prove.

Il PCB salvato e riaperto ha 289 giunzioni minime su 189 reti, con le 121 firme `via_dangling` pregresse. Sono state verificate le 916 coppie ereditate, il nuovo strap e cinque coppie locali funzionali. I quattro controlli negativi rimuovono una via alla volta, rifanno il riempimento e interrompono solo la rispettiva coppia fra le sei coppie locali. Il PCB combinato temporaneo verifica 917 coppie del layout e quattro del selettore USB.

Il confronto poligonale sui piani GND In1/In4 non trova perdite sotto la proiezione delle piste estranee conservate e dei pad SMD estranei conservati. Il campionamento delle piste conservate entro 1 mm dalle vie cambiate, con passo 12 µm, non rileva perdite. Le distanze delle quattro via dal collegamento GND attraverso i due riferimenti sono 0,902–1,924 mm. `verification.json` riporta per ogni nuovo tratto la proiezione fuori piano, comprese le aperture attorno ai barili, e rende esplicito il residuo su +1V0_PHY. Servono ancora qualifica al power-on degli strap, misura della caduta e della dinamica di +1V0_PHY e validazione stack/fabbricazione.

## Riproduzione

`geometry.json` conserva le due pose, gli UUID dei 15 oggetti rimossi e la geometria dei 74 oggetti aggiunti. Il replay con `tools/rebuild_eth_rxd2_local.py` riusa `apply_geometry` aggiungendo `In2.Cu: pcb.In2_Cu` e `In3.Cu: pcb.In3_Cu` alla mappa `LAYERS`. Applicare al PCB padre verificato per SHA-256, conservare i riferimenti agli oggetti rimossi fino al riempimento, poi eseguire `pcb.ZONE_FILLER(board).Fill(board.Zones())`. Il replay è stato confrontato per UUID e geometria di ogni oggetto rame e verificato per connettività.

Eseguire `kicad-cli pcb drc --format json -o drc-replay.json phy-joint.kicad_pcb` nel progetto salvato e confrontare le firme `drc_regression.signatures` col padre. Dalla radice della directory `experiments` rieseguire la verifica USB con il Python di KiCad.

```sh
python3 usb-current-selector/verify_layout_delta.py \
  phy-power-parallel/layout-eth-cfg-ext.json --output /tmp/eth-cfg-ext-usb.json
```
