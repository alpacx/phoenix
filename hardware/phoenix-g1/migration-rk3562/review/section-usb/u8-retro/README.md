# SECTION-USB · TX2 sul retro di U8

**SOSPESO per la sezione completa.** Il combinato chiude U8.1–C603.2 e U8.2–C604.2 sul padre adottato C1612 + R1503. Entrambi i segnali sono interamente su B.Cu. Rispetto al controllo con le stesse due chiusure, il combinato elimina le due PTH di segnale e ripristina i due ritorni GND. Il saldo è 287 → 285 aperture su copia, su 189 reti. Il PCB adottato rimane a 287, con zero chiusure adottate.

## Consegne su base comune

| Stadio | Aperture | Isole di pad | SHA-256 del PCB |
|---|---:|---:|---|
| Padre adottato | 287 | 572 | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| Controllo con le due PTH di segnale | 285 | 570 | `18c89cc409c6cf5d02a89073aeed2dcec816f11092366afbb20e9b23c38d3e27` |
| Taglio diagnostico | 289 | 574 | `2be156c411b81c78c8d5ed97b2fc75e64d0bf9a71bc62bd0ebb221d5a293bfff` |
| Posa alle coordinate della nota | 285 | 570 | `697781b292b82e708d4adeceb6052647dd5b9cb79518641aa6b3e44dd905c9ae` |
| [P · U8.1–C603.2](p/phy-joint.kicad_pcb) | 286 | 571 | `d18b373d672677762da315d1881ed03db7e21e84d9e307e45aa3e4e57439bb5f` |
| [N · U8.2–C604.2](n/phy-joint.kicad_pcb) | 286 | 571 | `183fb6f5d84db2ae68901d0bdc9dcc307b8bd18cc5e32c291193d2b598f184f6` |
| [Combinato P+N](combined/phy-joint.kicad_pcb) | 285 | 570 | `459abe1529c811790326d10a6a9af3f67dd7ab84e4767f658052e3ab4c1fbed1` |
| Inverso del combinato | 285 | 570 | identico al controllo |

I due PCB singoli si riproducono direttamente dall'adottato. Condividono U8 e il ripristino GND. P conserva C604 nella sede adottata e N conserva C603 nella sede adottata. L'unione dei due insiemi di record per UUID dà esattamente il delta del combinato. Le due chiusure e la geometria dei ritorni si contano una volta sola.

## Mandato e condizioni iniziali

Il registro operativo e il riferimento `origin/hardware` a `92f3ef3a43ec9d734a92a8082c20c678cf3d8b16` avevano lo stesso SHA-256 del BACKLOG, `6d7283a22edd6960612e593973afe1a95bea89f8779ab18d2ab2a7979c26cb99`. La nota ADAPT-cbae6fc10e0f5897 assegna la prova U8 a phoenix-server. Il branch è `feature/section-usb`, HEAD iniziale `a866e42a643904e2e7eee5986d79f2fc295232f9`. I lock SECTION-USB e zona-sezione-USB concordavano su titolare, worktree e padre di prenotazione `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`, con SHA-256 dei due owner `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. Il manifest C1612 + R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. L'hash del PCB adottato coincide su HEAD e sul riferimento pubblicato.

La coda indicava SECTION-USB come esecutore. Erano visibili due CPU, circa 9,3 GiB di RAM disponibili e 452 MiB liberi sul volume. Al controllo iniziale non risultavano processi KiCad attivi. Per ogni delta il replay usa una directory privata nuova, verifica il lock KiCad e i descrittori di scrittura visibili del sorgente e salva l'inventario prima della modifica. La finestra rispetto al controllo va da (8,15; 22,18) a (12,60; 28,45) mm. Le sedi adottate di C603 e C604 sono lette separatamente per il controllo e le proiezioni singole. Le due riserve attive di terzi U2.G9 e U2.T9 sono esterne alla finestra e alle sedi dei condensatori. Nessun subentro sul connettore J1, su U1 o sulle sezioni adiacenti. Le prove F3/U3 e la revisione CAM K3 appartengono a SECTION-MEMORY.

Il tempo osservato dalla verifica iniziale (22:53:55 UTC) alla conferma del replay byte-identico (23:06:58 UTC) è 13 min 03 s, **0,218 ore CAD** il 10 dicembre 2026. Con una ripetizione integrale finale, conclusa entro le 23:09:21 UTC, il tempo trascorso complessivo è 0,257 ore. Entrambi i replay hanno riprodotto PCB e archivi byte per byte.

## Prove e ripristini

1. **Controllo A.** Dal confronto per UUID fra il combinato storico `8bee1b2e…` e il suo padre privato `92614593…` si estraggono i soli 18 record TX2. Per ciascuno, il replay verifica che l'oggetto da sostituire sull'adottato corrisponda al pre-delta. Il controllo contiene le due unioni TX2 e le 121 firme originali. CC2, TX1 e le modifiche della variante con selettore restano fuori dal delta.
2. **Interruzione.** Il taglio rimuove i due lanci fronte/retro con le PTH `aa364839-d63a-5b3f-955a-fc737a0e8a28` a (9,910; 27,150) e `5edbc16d-fbd2-5c27-9a0f-0676feb042ee` a (10,590; 27,150), e i cinque raccordi frontali GND. Rispetto al controllo si separano soltanto U8.1–C603.2, U8.2–C604.2, U8.3–GND e U8.8–GND. Rispetto all'adottato il taglio perde soltanto i due ritorni.
3. **Posa prescritta.** U8 passa su B.Cu a (11,050; 26,000). C603 a (10,050; 23,112893) e C604 a (11,050; 23,320) ruotano a −90°. I percorsi misurano entrambi 2,007107 mm. La verifica del perimetro respinge la posa. Il bordo del tratto B.CrtYd di C603, UUID `d7295393-8c41-435a-a613-43bab4fd97cc`, arriva a y22,177893 mm, 2,107 µm oltre il limite. Il bounding box conservativo del poligono KiCad arriva a y22,157893 mm. Il DRC elettrico da solo accetta questa posa.
4. **Combinato B.** I due condensatori e il gomito di N avanzano di 0,030 mm verso y crescente. Le sedi finali sono C603 (10,050; 23,142893) e C604 (11,050; 23,350). P collega direttamente (10,050; 25,600) a (10,050; 23,622893). N parte da (10,550; 25,600), passa per (10,550; 24,330) e termina a (11,050; 23,830). Larghezza 0,200 mm. I pad 1 restano sulle rispettive MUX_TX2_P/N. Il bordo del tratto B.CrtYd più a nord passa a y22,207893 mm. Si ripristinano esattamente tutte e quattro le connessioni interrotte. L'inverso reinserisce i record locali ai loro vicini originari e riproduce il controllo byte per byte dopo refill.

## Misure sul combinato ricaricato

| Verifica | Misura CAD |
|---|---|
| Lunghezze P / N su B.Cu | 1,977107 / 1,9771068 mm. Scarto inferiore a 0,001 µm. I tratti d'asse, le larghezze e i layer sono confrontati con le primitive dei sei Gerber. |
| U8.3–GND | 0,813941 mm fino alla PTH `693c6fad-3cf2-49e0-8879-e65612ed276b` a (11,200; 24,800). |
| U8.8–GND | 0,772010 mm fino alla PTH `5280365d-6213-4488-9480-bce1f95cb2b1` a (11,270; 27,140). Ogni pad ha una pista e un foro propri. |
| Riferimento | Copertura In4 a larghezza intera su entrambe le piste TX2 e sui ritorni. Corone GND interamente coperte su In1/In4. Perdita aggiuntiva 0 µm² sotto 5.113 piste fisse riferite a In1 e 3.065 riferite a In4, sia rispetto al controllo sia rispetto all'adottato. |
| Fabbricazione nominale | Rame estraneo ≥200 µm sui nuovi conduttori e land. Foro–land estraneo minimo 391,636 µm, foro–nuova pista minimo 450 µm. PTH di segnale eliminate. Le due PTH GND Ø0,450/0,200 mm conservano un anello nominale di 125 µm. |
| Foratura | Nell'Excellon PTH del controllo si cancellano esattamente i due colpi TX2. Tutti gli altri comandi PTH e l'intera sequenza NPTH coincidono. |
| Meccanica | Distanza minima fra courtyard C603/C604 di 0,090 mm, fra U8 e C604 di 0,780 mm. Tutte le impronte sul retro hanno un courtyard. I corpi mossi sono a est degli inviluppi di servizio posteriori J1 considerati negli studi DFM. Sagoma, fissaggi e J1 conservati. |
| DRC e continuità | 121 firme `via_dangling` invariate per tipo, severità, UUID e XY anche dopo reload. Le 921 coppie passano direttamente sull'adottato e su ciascun PCB. I quattro controlli USB passano anche sul taglio mediante l'overlay del selettore previsto dal progetto. R1104/R1105 esistono nell'overlay. |

Il punto limitante foro–land è U8.7 rispetto alla PTH GND a (11,270; 27,140). Il distacco minimo fra la corona GND e il rame estraneo, misurato sui sei Gerber, è 0,235 mm verso CC_VBUS_SERIES_2 su F.Cu. Su In2 rimangono 0,255 mm verso VBUS_PROTECTED. Il bordo destro conservativo degli utensili J1 posteriori è x9,100 mm, ricavato dai profili della saldatura selettiva (41be680) e del rework (ef37cac). Il margine in X dei corpi mossi è almeno 0,465 mm.

Le misure sono nominali. Restano da qualificare impedenza differenziale, conversione di modo, risposta ESD, processo di montaggio posteriore, ingombri reali in Z e tolleranze CAM dei fori GND. La rimozione delle PTH TX2 elimina il vincolo di anello sui segnali.

## Inventario della sezione

Il padre contiene 32 aperture dedicate e due add-on su 23 reti. Sul combinato ne rimangono 30 dedicate e due add-on. L'archivio riporta le isole con pad, UUID, coordinate e oggetti nella finestra. Dopo il combinato, solo USB_RX2_P presenta due isole che toccano la finestra.

| Gruppo | Padre → combinato | Classificazione |
|---|---:|---|
| TX2 lato protezione e connettore | 4 → 2 | Verificati U8.1–C603.2 e U8.2–C604.2. Bloccati i proseguimenti J1.B2/B3, interamente fuori finestra. |
| RX2 lato connettore e mux | 4 → 4 | Per P il solo bordo di J1.A11 entra a x8,15–8,29 su F.Cu, mentre U8.4 è solo B.Cu. Nessuna via RX2 nella finestra, budget di nuovi colpi pari a zero. Per N è accessibile solo U8.5. J1.A10 e U6.18/19 sono esterni. |
| TX1 e RX1 lato connettore | 8 → 8 | Bloccati nel corridoio riservato J1/U7. Nessuna delle isole entra nella finestra. |
| Quattro segnali lato mux dei condensatori TX | 4 → 4 | Sono accessibili solo C603.1 e C604.1 sulle proprie reti. U6.20/21 e gli estremi TX1 sono esterni. |
| USB2 locale | 3 → 3 | Il ponte DM J1.A7/B7 è conservato. DP A6/B6 e U9 richiedono il corridoio J1/U9. I lanci già provati interferiscono con ponte DM e CC2. |
| USB2 e SuperSpeed lato SoC | 6 → 6 | Bloccati U9.1/2–U1.AF27/26 e U6.6/7/9/10–U1.AD26/27, AB26/27 nell'escape U1. |
| VBUS detect e bypass | 3 → 3 | Gruppi locali del partitore e dei bypass verificati. Bloccati U1.1P14, 1L14 e 1M15, con interfacce PWR e U1. |
| Add-on | 2 → 2 | Bloccati J3.19/21–U1.AE27/26 nelle interfacce IO/U1. |
| CC1/2, orientamento, protezioni, VBUS, schermo e masse locali | 0 dedicate | Partizioni complete del padre conservate, inclusi i ritorni di U7/U8/U9. Le aperture remote sui rail o sul GND sono censite nelle sezioni adiacenti. |

## Riproduzione

Dalla radice del worktree, con il runtime KiCad 10.0.7 ARM64 del server:

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/u8-retro/replay.sh
```

Il replay estrae le sorgenti Git in una nuova directory privata, salva il pre-delta per stadio, ripete refill, reload, DRC e verifica delle partizioni, quindi confronta i PCB consegnati, le configurazioni e gli archivi. I Gerber e gli Excellon sono normalizzati solo nei timbri di generazione. [Misure e hash](summary.json) · [Inventari pre-delta, partizioni, firme DRC e coppie](evidence.zip) · [Gerber e forature](artwork.zip) · [Ritorni su sei strati e interfacce residue](interfaces.json)
