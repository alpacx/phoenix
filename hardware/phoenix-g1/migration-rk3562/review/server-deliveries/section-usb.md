SOSPESO  
J1.B7–J1.A7 ripristinato su In2, con 121 firme DRC, 921 coppie pregresse e 4 controlli USB verificati. Il coupon chiude J1.B6–J1.A6–U9.1, ma perde riferimento sotto CC2. **0 nuove chiusure ammissibili, 0 adottate.**

| PCB | Aperture / reti | Esito |
|---|---:|---|
| Padre adottato C1612+R1503 | 287 / 189 | Invariato |
| Combinato privato di ingresso | 286 / 189 | J1.A6–U9.1 già chiusa |
| [Combinato D− verificato](</home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/b7-in2/combined/phy-joint.kicad_pcb>) | 286 / 189 | Ponte di 2,523 mm, zero perdita di riferimento sotto le piste fisse |
| Coupon con D+ | 285 / 189 | Una chiusura topologica, respinta per il ritorno In4 |

Il D+ misura **1,753 mm**. I distacchi Gerber sono **207,217 µm** dalla corona CC2 e **207,261 µm** dal raccordo B7, entrambi sopra i 205 µm richiesti. Il trasferimento della PTH CC2 sottrae però circa **14.518 µm²** di In4 sotto il segmento B.Cu fisso `57ae9e72`. Con CC2 nella sede originale, l’aggiramento richiede almeno **2,127 mm**, oltre il limite di 1,755 mm. Tutti i 45 gruppi di rete dedicati sono inventariati e le aperture residue sono classificate nel [rapporto di sezione](</home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/b7-in2/README.md>).

Dopo i tagli sono stati ripristinati `USB_MAIN_ENABLE`, `USB_CC1`, `USB_DM` e `USB_CC2`. Il replay indipendente ha riprodotto byte per byte PCB, delta e artwork. L’inverso ha recuperato lo SHA-256 del padre privato `b1eb3fdfd22d4072c1141d955f05809c525d3182e1b3ca16efc3cc540fc37ddc`. Lo SHA-256 del combinato D− consegnato è `2f27eb913068ec10514b6aa940fa704cc9379f373399719d7641f4b34d7417c3`. Tempo CAD trascorso **20 min 11 s**. [Misure per stadio](</home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/b7-in2/summary.json>) · [Inventari e delta](</home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/b7-in2/evidence.zip>)