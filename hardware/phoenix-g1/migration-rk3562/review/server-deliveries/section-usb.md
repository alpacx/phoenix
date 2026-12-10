SOSPESO  
U8.5 raggiunge F.Cu su RX2_N. Ripristinata la dorsale VBUS verso R601.1 e In3, verificate 921 coppie pregresse e quattro controlli USB. **Zero nuove chiusure fra pad.**

Il taglio diagnostico ha diviso i 15 pad VBUS in due gruppi da 6 e 9. La riposa li ha riuniti tutti, riportando la copia da 286 a **285 aperture su 189 reti**. Il PCB adottato resta a **287 aperture**. Le due chiusure TX2 della consegna precedente e i ritorni GND di U8.3 e U8.8 sono conservati.

| Verifica dopo refill e reload | Esito |
|---|---|
| DRC differenziale | 121 firme del padre conservate. Unica aggiunta, `via_dangling` sulla nuova PTH RX2_N |
| Gerber In2 | Rail da 1,500 mm, allungamento di 0,414719 mm. Distacchi RX2_N–VBUS e VBUS–USB_ORIENTATION entrambi di 225 µm |
| Lancio e foratura | Pista B.Cu da 1,408013 mm. Un solo nuovo colpo Ø0,200 mm. Minimo foro–land estraneo di 477,844 µm |
| Ritorni | Perdita aggiuntiva di riferimento sotto le piste fisse di 0 µm². Minimo corona–piano di 200,500 µm |

Tutte le 23 reti sono classificate. Restano 30 aperture USB-C e due add-on. Per RX2_N, J1.A10 e U6.18 rimangono su isole esterne alla finestra autorizzata. Nessuna rete aperta porta nella finestra una seconda isola. Impedenza, portata del rail e tolleranze CAM restano da qualificare. [Inventario e cause per gruppo](hardware/phoenix-g1/migration-rk3562/review/section-usb/rx2-accesso/README.md)

Il replay ha riprodotto il combinato e le evidenze **byte per byte**. L’inverso ha restituito lo SHA-256 del padre privato. Tempo trascorso **0,196 ore CAD**. Consegna locale su `feature/section-usb`. [PCB combinato](hardware/phoenix-g1/migration-rk3562/review/section-usb/rx2-accesso/combined/phy-joint.kicad_pcb) · [Delta e prove](hardware/phoenix-g1/migration-rk3562/review/section-usb/rx2-accesso/evidence.zip) · [Replay](hardware/phoenix-g1/migration-rk3562/review/section-usb/rx2-accesso/replay.sh)

| PCB | SHA-256 |
|---|---|
| Padre privato e inverso | `459abe1529c811790326d10a6a9af3f67dd7ab84e4767f658052e3ab4c1fbed1` |
| Combinato verificato | `568fb0a7b39322d8e5b26848aa5eb3ea0c861fd279352bd9aefe4677fcd39c78` |