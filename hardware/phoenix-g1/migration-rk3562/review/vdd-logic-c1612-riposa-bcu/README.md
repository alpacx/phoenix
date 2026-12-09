# VDD-LOGIC-C1612-RIPOSA-BCU

Candidato per revisione indipendente. Sul solo B.Cu, C1612.1 raggiunge il banco C1610.1–C1611.1–C1614.1 e C1612.2 torna alla via GND esistente. Una chiusura topologica candidata, da 289 a 288 aperture su 189 reti. Zero chiusure adottate.

## Prenotazione e base

Il registro operativo su disco e `origin/hardware` coincidono nella prenotazione `In lavorazione` di `phoenix-server`, pubblicata con `983c449`. I lock `VDD-LOGIC-C1612-RIPOSA-BCU` e `zona-C1612-banco-logic-posteriore` indicano lo stesso titolare, worktree e padre Git `ab8873555671c71e396678ca0be54854265abeb7`. Il [manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) coincide con lo SHA-256 del PCB di partenza `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il lavoro è stato ripreso dalla base prenotata dopo la sincronizzazione del registro.

## Posa e rame candidati

- Centro di C1612 a (52,65; 21,95) mm con pad 1 a nord, in (52,65; 21,47) mm. Il raccordo da 0,35 mm al termine del tronco in (53,32; 19,34) mm misura 2,233 mm.
- Ritorno GND da 0,30 mm, dal pad 2 in (52,65; 22,43) mm via il gomito (53,37; 22,43) mm alla via esistente (54,00; 21,80) mm. Lunghezza totale 1,611 mm. Rimosso il precedente raccordo `e088fe31-dfb0-41aa-8e4c-d70e9e3bc0b1`. I soli contatti erano C1612.2 e i due segmenti rimasti uniti in (50,02; 23,70) mm. Il taglio isolato conserva tutte le isole dei pad fissi.
- La posa verticale nominale fallisce per sovrapposizione di cortile e serigrafia su C1614. La posa sud con raccordo GND ortogonale fallisce per corto e distanza insufficiente. Due pose a sud con ritorno diagonale e positivo da 0,20 mm superano il DRC. Il candidato usa la posa (52,65; 21,95) mm con 0,35 mm sul positivo, pari alla larghezza del tronco d’arrivo.

## Controlli CAD

Dopo refill, salvataggio e ricarica, KiCad 10.0.7 conserva tutte le 121 firme `via_dangling` per tipo, severità, UUID e XY. Zero nuove violazioni, inclusi corti e clearance verso +3V3_IO e WIFI_VBAT. Restano identici i poligoni riempiti GND di In1/In4 e le 573 isole dei pad fissi. Le 917 coppie pregresse e le quattro verifiche del selettore USB passano anche sul PCB combinato. Il confronto dei record PCB circoscrive il delta a C1612, al raccordo GND rimosso e ai tre segmenti nuovi. Regole, fori, vie, altri componenti e rame estraneo sono preservati.

Un raccordo di prova da 0,20 mm verso il carico raggiunge (52,22; 20,95) mm da C1612.1. Il DRC aggiunge solo la segnalazione prevista per l’estremità aperta. Questo raccordo è escluso dal candidato. Resta l’apertura dal banco al tratto VDD_LOGIC su F.Cu in (44,95; 20,65) mm e resta aperta l’alimentazione a monte. L’estensione verso il carico richiede un altro corridoio. Distribuzione di corrente, disaccoppiamento e qualifica fisica restano da verificare.

## Riproduzione

Dalla radice del worktree, con KiCad CLI e Python KiCad 10.0.7:

```sh
bash hardware/phoenix-g1/migration-rk3562/review/vdd-logic-c1612-riposa-bcu/replay.sh
```

Il replay estrae le risorse dal padre Git in una nuova directory sotto `/tmp` e scrive l’evidenza JSON su stdout. Per KiCad nativo usare `KICAD_NATIVE=1`, con `KICAD_PYTHON` e `KICAD_CLI` se i binari non sono sul PATH. Per l’ambiente isolato è possibile indicare `KICAD_ROOTFS`.

Il [delta parametrico](route.py) ricostruisce tutte le ipotesi e il candidato. L’[audit](audit.py) verifica i PCB ricaricati e prepara la combinazione temporanea USB. Due generazioni producono lo stesso PCB candidato, SHA-256 `199549a9a506a952e717b7025d673dddd22868b4908dde1eb58d64e4f5ca4196`. Le firme e i risultati delle prove sono in [evidence.json](evidence.json).
