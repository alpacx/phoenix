# Coupon DS1 per prova di saldatura diretta

Il [PCB KiCad](ds1-flex-fixture.kicad_pcb) è un provino separato a due strati di 36,00 × 22,00 mm e spessore nominale 1,60 mm. Riusa la [libreria di impronta già verificata](../coupons.pretty/DS1_H13_DirectFlex_Coupon.kicad_mod). I tredici land sono isolati, da 0,40 × 2,20 mm, con passo 0,70 mm, distanza fra i centri estremi 8,40 mm e luce rame nominale 0,30 mm. Il rame e le aperture sono sul lato di saldatura F.Cu/F.Mask. La fila è a (18,00; 17,25) mm e il bordo di uscita a Y = 22,00 mm, per replicare i 4,75 mm del caso studiato sul retro di Phoenix. Vista dal lato di saldatura del provino, il pin 1 è a sinistra. [Disegno Wisevision rev. B](../../../../reference/display-C2890616.pdf) · [Studio della posa](../../../review/ds1-finestra-coupon-e-registrazione.md)

Il [disegno della dima](dima-ds1.svg) deriva dai layer `Edge.Cuts,F.Cu,F.SilkS,User.Drawings`. I numeri 1–13 e i riferimenti ottici ai contatti 1 e 13 sono sul layer di disegno. Le marcature serigrafiche identificano gli estremi 1 e 13. Col banco centrato su X = 18 mm, la finestra utile della dima è 9,30 × 2,70 mm, la guida della coda è larga 13,10 mm e la fascia di ritenzione è 13,10 × 1,50 mm fra Y = 18,85 e Y = 20,35. Un’area di regole su entrambi i lati vieta piste, via, piazzole, riempimenti e footprint nella fascia. Il disegno è una proiezione XY della dima. Altezza del ponte isolante, forza di serraggio, interfaccia della termode e raggio di piega richiedono la prova meccanica.

Il footprint è DNP ed escluso da BOM e posizionamento. Le piazzole non hanno aperture di pasta. Il provino serve a confrontare registrazione e isolamento tra contatti prima della prova su pannello. Il montaggio automatico SMT e lo stencil non fanno parte del processo. Confermare orientamento e lato esposto sul campione, poi qualificare profilo termico, quantità di lega, resistenza meccanica e ispezionabilità. Conservare il sostegno del pannello separato dal giunto. I pad non sono connessi a un circuito, quindi il coupon non permette di accendere il display.

## Verifiche

KiCad 10.0.7 rilegge [geometria e posizioni](dimensions.json) identiche alla libreria per tutti i tredici land, tolti posa e rotazione dell’istanza. Il [DRC nativo](drc.json) dà zero violazioni e zero elementi non connessi. Il controllo riguarda il provino isolato e le regole KiCad di default, con fascia di ritenzione dichiarata come area di regole. La compatibilità con un particolare fabbricante, la capacità produttiva della giunzione e il collegamento al PCB Phoenix restano da verificare.

Per ripetere il DRC, eseguire dalla cartella del coupon:

```sh
kicad-cli pcb drc --format json --exit-code-violations \
  -o /tmp/ds1-coupon-drc.json ds1-flex-fixture.kicad_pcb
```
