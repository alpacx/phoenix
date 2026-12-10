SOSPESO  
Verificate su copia U8.1–C603.2 (TX2_P) e U8.2–C604.2 (TX2_N). Due nuove chiusure, zero adottate. Il combinato passa da 287 a 285 aperture su 189 reti e conserva le 123 firme DRC, le 921 coppie pregresse e i quattro controlli USB.

La posa prescritta introduceva quattro errori. La PTH GND lasciava solo 0,075 mm verso `VBUS_PROTECTED` e C603.1 toccava una seconda PTH GND. Nel combinato verificato ho spostato la prima PTH di 0,180 mm verso ovest e ruotato C603 a 90°, entro la finestra assegnata. Il taglio temporaneo ha isolato soltanto U8.3. La riposa ne ha ripristinato il ritorno a In1/In4 in 0,851838 mm, conservando il ritorno indipendente di U8.8.

| Verifica sul combinato ricaricato | Risultato |
|---|---:|
| Isole di pad | 573 → 571 |
| Lunghezza P / N, escluso il barilotto | 1,586007 / 1,588490 mm |
| Scarto di lunghezza | 0,002482 mm |
| Minimo rame–rame / foro–land estraneo | 0,200 / 0,355 mm |
| Riferimento aggiuntivo perso sotto le piste fisse | 0 µm² |
| Excellon | Un foro GND trasferito e due nuovi fori TX2 |

Due replay indipendenti hanno riprodotto byte per byte i tre PCB e gli archivi di verifica. Togliendo P dal combinato si riottiene N, e viceversa. L’inverso completo riproduce il padre privato SHA-256 `926145936646a8ee19321f922ecf35740e6cbf5568b07b78d2e5fe7fa40c2fd2`. Tempo CAD trascorso, inclusi i replay, **0,2411 h**.

| Candidato | SHA-256 |
|---|---|
| P | `67dc9ec9a9416abd564477ff5fc615fdfa16936ce7b53ddd394b7e81b55357a9` |
| N | `0dba14c123d93ac5c7bc985a27938dcec090bcc413e5e5a723833ef0856e44f6` |
| P+N | `8bee1b2e50e12986f9678ee65ca28a1f42a1c22054dcae77cd5a4647b3b30424` |

La sezione resta sospesa. Per TX2 rimangono aperti J1.B2/B3 e il lato mux U6.20/21. Per ogni rete USB residua la finestra assegnata raggiunge al più una delle isole da unire. Impedenza, risposta ESD e tolleranze di produzione restano da qualificare. Il PCB adottato conserva 287 aperture e 121 firme DRC. La consegna è locale su `feature/section-usb`. [Rapporto, classificazione dei gruppi e comando di replay](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/u8-tx2/README.md)

CANDIDATO_PARZIALE hardware/phoenix-g1/migration-rk3562/review/section-usb/u8-tx2/p/phy-joint.kicad_pcb

CANDIDATO_PARZIALE hardware/phoenix-g1/migration-rk3562/review/section-usb/u8-tx2/n/phy-joint.kicad_pcb

CANDIDATO_PARZIALE hardware/phoenix-g1/migration-rk3562/review/section-usb/u8-tx2/combined/phy-joint.kicad_pcb