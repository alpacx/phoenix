SOSPESO  
Ripristinato su copia il ritorno GND di U9.3, U9.8 e C1105.2 verso la PTH e i piani In1/In4. Verificate 921 coppie pregresse e 4 controlli USB. **Nuove chiusure del lotto: 0 su copia, 0 adottate.**

| Verifica | Esito |
|---|---|
| Taglio e ripristino | 286 → 288 → 286 aperture. Il combinato recupera entrambe le connessioni GND e conserva le 571 isole di pad e le 122 firme DRC per tipo, severità, UUID e XY. |
| Gerber F.Cu | Il collo passa da 0,200 a **0,400 mm** su tutto l’intervallo richiesto. L’asse U9.8–PTH scende da 2,718936 a **2,573610 mm**, entro il limite di 2,575 mm. |
| Margini e ritorni | Distacco di **0,200 mm** da U9.7 e U9.9, esattamente alla soglia nominale, e di 0,313339 mm da C1105.1. In1 copre l’intero nuovo percorso. Perdita aggiuntiva sotto le piste fisse In1/In4 pari a **0 µm²**. Excellon PTH e NPTH coincidenti. |
| Riproduzione | Due replay in directory private hanno prodotto PCB ed evidenze byte per byte identici. Il delta inverso riproduce il padre. Tempo CAD osservato 4 min 59 s. |

Restano **286 aperture su 189 reti sulla copia**, contro 287 su 189 sul PCB adottato. La differenza è la chiusura pregressa J1.A6–U9.1. J1.A7/B7 raggiungono la corona D−, ma il percorso diretto verso U9.2 incontra la corona D+. Fra le 23 reti USB aperte, solo MUX_TX1_N porta un’isola nella finestra autorizzata; il secondo estremo U6.16 è fuori. Il rapporto classifica tutti i gruppi residui e le rispettive riserve. Risposta ESD e tolleranze CAM combinate restano da qualificare.

**SHA-256 del padre e dell’inverso** `926e61c7243b7e23cc838d88699718fdcc832981a949cd307c3354a69af0ce04`  
**SHA-256 del combinato** `b1eb3fdfd22d4072c1141d955f05809c525d3182e1b3ca16efc3cc540fc37ddc`

Consegna locale su `feature/section-usb`, senza commit né push. [PCB combinato](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/u9-ritorno-040/combined/phy-joint.kicad_pcb) · [Rapporto, classificazione e replay](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/u9-ritorno-040/README.md) · [Inventari XY/UUID e delta](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/u9-ritorno-040/evidence.zip)