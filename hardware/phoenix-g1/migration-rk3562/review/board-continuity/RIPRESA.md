# Ripresa del PCB Phoenix RK3562

**Ripartire dal [candidato con TX1 lato mux e ritorni U8](u8-returns/phy-joint.kicad_pcb)**. SHA-256 `a2eb6b8d17051fbd34d130605d8285bcf37f7c3cdab3ccd8ccf8a98f9dc1966a`. Restano **277 aperture su 187 reti**, quattro in meno rispetto alla ripresa da 281 e dieci in meno rispetto al checkpoint C1612 + R1503. Il PCB adottato dal README di `origin/hardware@0edeb80c` ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`.

| Copia ricaricata | Aperture | Cambiamento verificato |
|---|---:|---|
| [Combinato](combinato/verifica.json) | 283 | U2.F3/U3/K3 raggiungono L403.2 e J1.A6 raggiunge U9.1. Recuperati i PCB privati `702a7af6` da `feature/section-memory@b01aa05` e `2f27eb91` da `feature/section-usb@b10b283`. Delta per UUID disgiunti, bordo per bordo su In1/In4. |
| [Ponte B6](b6/verifica.json) | 282 | J1.B6 raggiunge A6 e U9.1 su F.Cu in 1,753 mm. Spostati CC2, CC1, VBUS_RAW e il ritorno GND di J1. Minimo pista D+–rame estraneo 207,261 µm. |
| [Collegamento D−](dm/verifica.json) | 281 | J1.A7 e B7 raggiungono U9.2. D− riusa la PTH a (9,300; 17,000). La nuova transizione CC1 a (11,300; 21,500) ripristina J1.A5–U9.4–U6.2. Nessuna perdita di riferimento sotto le piste fisse. |
| [Ritorno comune](ritorno/verifica.json) | 281 | PTH GND Ø0,45/0,20 mm a (8,510; 15,135), collegata a In1/In4. Lato U9 le distanze D+ e D− al via GND più vicino passano da 1,776 e 2,150 mm a 0,926 e 2,025 mm. Distanza minima corona–rame estraneo 260,097 µm. |
| [TX2 sul retro di U8](u8-tx2/verifica.json) | 279 | Integrato il delta del PCB privato `459abe15` su padre comune. U8.1–C603.2 e U8.2–C604.2 sono continue su B.Cu, con entrambi i ritorni della protezione. |
| [TX1 lato mux](mux-tx1/verifica.json) | 277 | U6.17–C601.1 e U6.16–C602.1 sono continue su F.Cu. C601/C602 passano sul fronte, AON_READY gira a est. P e N misurano entrambi 1,749300 mm. In1 copre le piste e i quattro land. Il taglio ripristina le partizioni del padre. |
| [Ritorni U8](u8-returns/verifica.json) | 277 | PTH GND Ø0,55/0,20 mm. U8.3–via passa da 0,814 a 0,765 mm e U8.8–via da 0,772 a 0,660 mm. L’anello nominale passa da 125 a 175 µm. Il distacco minimo corona–rame estraneo sulle due vie passa da 235 a 255,147 µm. |

KiCad 10.0.7 verifica 921 coppie del checkpoint, dieci unioni private e quattro collegamenti del selettore. Le 121 segnalazioni pregresse sono tutte `via_dangling`. Per ciascuno stadio il confronto comprende tipo, severità, UUID e XY, più la partizione fisica dei pad ricaricati. Gli estremi del ratsnest possono cambiare dentro la stessa isola. [Differenze DRC per oggetto e per rete](drc-objects.json)

**Ostacolo aperto su TX2.** La prova da J1.B2/B3 a U8 raggiunge 275 aperture e introduce sette violazioni. Il lancio verso ovest attraversa il keepout F.Cu di J1 e la PTH N tocca USB_SHIELD su In3. A est, fra una PTH N da 0,45 mm a (7,100; 21,640) e la CC2 esistente resterebbero 0,442 mm tra corone. VBUS_RAW da 0,30 mm richiede 0,70 mm con le due distanze di 0,20 mm. Per questa posa occorre spostare la discesa VBUS o riprogettare insieme il ponte, CC2 e il tronco In2 da 1,50 mm. [Oggetti, coordinate e perdita di riferimento della prova respinta](j1-west-rejected.json)

**Vincoli.** Conservare il corridoio Mac `4751da88` su In3 e il fanout U1 riservato. Lato B7 la PTH GND più vicina dista 2,411 mm. A U8 l’anello residuo calcolato con 25 µm di disassamento è 150 µm. Restano da qualificare il processo CAM, il montaggio posteriore, l’impedenza, lo skew delle coppie complete e la risposta ESD. Su U2.U3 restano solo 3,892 µm nominali oltre il minimo foro–pad.

**Tentativi esclusi.** Il centro CC2 (7,145; 20,560) toglie riferimento al lato B.Cu. A (7,150; 20,735) e (7,158; 20,745) la perdita residua passa sul segmento CC2 fisso F.Cu, rispettivamente 43,155 e 4,717 µm². Per il nuovo CC1, y 21,375 e 21,450 causano una perdita sotto VBUS_RAW. Il percorso D− da (9,000; 17,300) attraversa un vuoto oltre l’antipad terminale. La ricerca di un ritorno per B7 a rame fisso, su griglia da 25 µm fra 0,66 e 2,10 mm dal centro, non ha trovato una sede con 205 µm di spazio libero. La ricerca ha escluso anche i land esistenti di massa.

Il replay da directory vuota ha riprodotto byte per byte i sette PCB e i rispettivi rapporti di verifica. Il DRC del candidato riaperto con la tabella librerie consegnata conferma 277 aperture e le 121 firme. Anche la prova respinta ha riprodotto il proprio hash e le sette violazioni aggiunte. Dalla root del worktree, con i riferimenti Git privati e il runtime KiCad del server, eseguire

```sh
bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay.sh
```
