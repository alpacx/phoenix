# eMMC VCCQ dopo ETH RXD0

Il PCB candidato collega il gruppo U8001.N4/M4 a R8006.2 con
5,402 mm di pista da 0,20 mm su B.Cu e In3. La via VCCQ ordinaria
da 0,45/0,20 mm si trova a (36,25; 8,00) mm. L'uscita sul retro
inizia al centro della piazzola M4.

Il ramo RESET_N torna a collegare U8001.K5 al rame In3 esistente
attraverso una via ordinaria riposizionata da (36,50; 7,30) a
(36,775; 7,35) mm. Il raccordo GND da 0,30 mm di U8001.J5 mantiene
la via originale e termina dentro il land, a (36,80; 8,25) mm.
Le piazzole, le regole e il resto delle piste e delle vie sono
conservati. Il delta resta nella regione eMMC, fuori da U1, U5 e USB.

Sul PCB ricaricato restano 290 unioni aperte su 190 reti e le stesse
121 firme `via_dangling`. La prova di taglio riapre la sola unione
aggiunta e conserva 915 coppie preesistenti. Sul PCB con il selettore
USB passano 916 coppie del layout e quattro del selettore.

In1 e In4 restano ciascuno in un unico contorno. In 1.934 campioni,
le 65 perdite si concentrano sotto il tratto RESET_N su In3,
entro l'apertura della propria via riposizionata. La proiezione
poligonale registra 0,05215 mm² sotto quel tratto e 0,02884 mm²
sotto il land RESET_N K5 sul retro. Oltre 1 µm² non si rilevano
perdite di riferimento sotto altre piste o piazzole esistenti.
La verifica di proiezione comprende le aperture delle vie.

La sfera VCCQ C6, CMD, CLK e VDDI restano aperti. Il rame da 0,20 mm
e il collegamento RESET_N richiedono ancora qualifica elettrica e
di fabbricazione. Nel rilascio virtuale delle piste locali emergono
percorsi CMD, ma il ripristino del rame originale interferisce con
il fanout. Per VDDI il varco resta bloccato anche liberando il rame
eMMC e GND locale.

Il [checkpoint candidato](../../experiments/phy-power-parallel/layout-peripheral-rxd0-emmc-vccq.json)
rimanda ai rapporti nativi. Per riprodurre da un checkout che contiene
il checkpoint padre, con il Python di KiCad 10:

```sh
KICAD_PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
layout=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
review=hardware/phoenix-g1/migration-rk3562/review/storage-radio-io-rxd0
parent="$layout/layout-eth-rxd0-strap.json"
child="$layout/layout-peripheral-rxd0-emmc-vccq.json"
run="$layout/runs/peripheral-rxd0-emmc-vccq"
"$KICAD_PY" "$review/verify_candidate.py" "$parent" "$run"
"$KICAD_PY" "$layout/../usb-current-selector/verify_layout_delta.py" "$child" --output "$run/usb.json"
```
