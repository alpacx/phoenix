# SECTION-USB · accesso D− da J1.A7

**SOSPESO.** La riposa ripristina i 21 pad di +3V3_AON. Il coupon porta J1.A7 e J1.B7 fino a B.Cu ma il confronto con l’antipad terminale isolato misura 0,01532 µm² scoperti su In1. U9.2 resta separato. Il lotto aggiunge zero chiusure rispetto al combinato di ingresso. Rispetto all’adottato il combinato conserva la sola chiusura pregressa J1.A6–U9.1, già in revisione CAM B72F241B05CF95B2. Saldo adottato zero. [Riposa verificata](rail/phy-joint.kicad_pcb) · [Coupon diagnostico B](combined/phy-joint.kicad_pcb)

## Presa in carico

La nota ADAPT-d4b8a0a99f326b89 di SECTION-USB autorizza una riposa di +3V3_AON su In3 e un lancio da A7 con una sola PTH. Il registro del worktree hardware e il blob di `origin/hardware` a `d179f27c5a514e31b33ffa60d963d2e9680107fe` hanno SHA-256 `66f970e63e58541499b670a8a3a299e348b5dcb9b20f91325f6584990606284b`. Il manifest C1612+R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. I blob del manifest e del PCB adottato coincidono fra padre di prenotazione, HEAD e riferimento pubblicato.

La coda indicava phoenix-server sulla sola SECTION-USB. I due owner SECTION-USB e zona-sezione-USB avevano entrambi SHA-256 `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`, worktree feature/section-usb e padre `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. Le altre due prenotazioni in lavorazione (U2.G9 e U2.T9) iniziano rispettivamente a x 31,75 e 29,10 mm. La concessione specifica del registro copre la differenza di rame esplicito entro x 7,83–8,87 e y 19,39–21,16 mm. Le richieste di accesso più ampie a J1/U9 e al mux risultano ancora aperte. Le riserve connettore USB, PWR/U4, STACK, IO ed escape U1 restano ai loro titolari. MEM F3/U3, K3 e le revisioni CAM in corso appartengono ad altri lotti.

Disponibili all’avvio 2 CPU, 9,3 GiB di RAM e 47 MiB sul volume del worktree. L'elaborazione usa copie in una directory privata nuova sotto /tmp, su tmpfs da 512 MiB. Il controllo iniziale dei processi visibili non ha rilevato altri esecutori CAD. Ogni mutazione geometrica verifica i lock di editor e i descrittori di scrittura visibili sull’inode sorgente, salva UUID, reti, XY, ingombri, SHA e geometria prevista prima di applicare il delta. Il confronto dei record dell’intera scheda vincola le differenze agli UUID previsti. [Inventari pre-delta, partizioni, conteggi, firme e delta inverso](evidence.zip)

## Taglio, riposa e accesso

Il segmento mobile `709faf13-4e37-4ff9-954f-30034099ddfb` unisce (8,400; 17,100) a (8,400; 23,350) mm su In3.Cu. Il taglio conserva le code rettilinee fino a y 19,500 e da y 21,050. La riposa collega le code passando per (8,000; 19,900) e (8,000; 20,650), con larghezza continua di 0,200 mm. Il lancio separato unisce il centro di J1.A7 a (8,635; 20,260) con pista frontale da 0,200 mm e PTH da Ø0,450/0,200 mm. J1, U9 e il ponte A7–B7 conservano la geometria iniziale. La differenza del solo rail misura x 7,900–8,500 e y 19,458578–21,091421 mm. La prova storica su J1.B6 impegnava la sede di CC2 per D+. Questa prova usa il ponte D− esistente e riposa il rail posteriore interno. [Prova storica](../../../experiments/usb-connector-bundle/README.md)

| Stadio dopo refill e ricarica | Aperture / reti | Isole | Firme DRC | Verifica |
|---|---:|---:|---:|---|
| C1612+R1503 adottato | 287 / 189 | 572 | 121 | J1.A6 e U9.1 separati |
| A · combinato dp-in2 | 286 / 189 | 571 | 121 | J1.A6–U9.1 continuo |
| Taglio locale del rail | 287 / 190 | 572 | 123 | +3V3_AON si divide in gruppi da 15 e 6 pad, due avvisi track_dangling |
| Sola riposa del rail | 286 / 189 | 571 | 121 | Ripristinate tutte le partizioni di A |
| B · rail e lancio | 286 / 189 | 571 | 122 | A7/B7 fino alla corona B.Cu, U9.2 separato |
| Inverso B → A | 286 / 189 | 571 | 121 | Riprodotto lo SHA-256 di A |

Al taglio U6.8 resta con C606.1, C1104.1, C1106.1, U16.5 e U13.5. R604.1 e R602.1 restano nell'altro gruppo. Il collegamento fra i due gruppi viene ripristinato e verificato prima di aggiungere il lancio. La partizione per UUID di tutti i pad di tutte le reti coincide con A sulla sola riposa, su B e sull’inverso. Tutti gli stadi superano le 921 coppie pregresse e i quattro controlli dell’overlay del selettore USB. Verificati anche CC1 (A5–U9.4–U6.2), CC2 (B5–U9.5–U6.1), A6–U9.1 sul combinato e i ritorni U9.3/8 ai piani tramite la PTH GND esistente. Su B le 121 firme del padre coincidono per tipo, severità, UUID e XY. L’unica aggiunta è via_dangling sulla nuova PTH `5714d848-bd47-5f6e-8e60-edb1e958cd12`. [Misure per stadio, pad del rail e SHA-256](summary.json)

| PCB | SHA-256 |
|---|---|
| Adottato C1612+R1503 | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| A e inverso | `47de204f5e6ca6e6c11c8bb92ddea3fd2e7c18edb9c5cf764a73bf07e5844bcb` |
| Sola riposa | `e2800fdcfbd0534012ff6bcbaa527b5bd7a8efcb6c4ac86345df4958f93c776e` |
| B | `d1d99a33d85e3613f8d60efdbf9d019db29858bbd971cb67974e065782a970db` |

## Gruppi del DRC e confine della finestra

L’inventario confronta 45 reti dedicate. Sul padre adottato ci sono 32 aperture USB-C e due add-on. Sul combinato ce ne sono 31 USB-C e due add-on. Delle 23 reti aperte entrano nella finestra solo USB_DM con l’isola J1.A7/B7 e USB_DP con l’isola J1.A6/U9.1. Le altre 21 reti aperte non vi portano alcuna isola. Perimetro e pad sono rilevati sul PCB ricaricato, comprese le piste e gli oggetti che toccano la finestra dai bordi. [Inventario per isola e pad di ogni stadio](evidence.zip) · [Inventario sul padre e interfacce](../evidence.json)

| Gruppo | Aperture adottato → B | Stato e causa del blocco residuo |
|---|---:|---|
| CC1/2, orientamento, controllo mux e corrente, protezioni, VBUS locale, schermo | 0 → 0 | Verificati i gruppi già continui, inclusi i 13 pad VBUS_RAW e i 15 VBUS_PROTECTED. |
| D+ e D− locali e verso il SoC | 5 → 4 | A6–U9.1 e A7–B7 verificati. Per D− manca una seconda isola nella finestra. Per D+ il ramo da B6 incontra il ponte D− e richiede il corridoio J1. Le sfere isolate U1.AF26/27 richiedono l’escape SoC. |
| TX1 lato J1 e capacità | 4 → 4 | Tre isole per polarità su J1.A2/A3, U7.1/2 e C601/602.2. I lanci dal connettore incontrano VBUS_RAW e il proseguimento dal clamp incontra CC1/2. |
| TX2 lato J1 e capacità | 4 → 4 | Tre isole per polarità su J1.B2/B3, U8.1/2 e C603/604.2. La posa con U8 sul retro è in revisione CAM separata. In questa posa le proiezioni dal clamp incontrano CC_OUT1_N. |
| RX1 e RX2 | 8 → 8 | J1.B11/B10–U7.4/5–U6.15/14 e J1.A11/A10–U8.4/5–U6.19/18 sono fuori finestra. I lanci frontali da B11 e A11 incontrano VBUS_RAW e +3V3_AON. |
| Lato mux dei condensatori TX1/2 | 4 → 4 | U6.16/17/20/21 e i pad 1 di C602/601/604/603 richiedono il corridoio mux e transizioni della coppia coordinate con STACK. |
| SS lato SoC | 4 → 4 | U6.6/7/9/10 e U1.AD26/27, AB26/27 richiedono accesso alle uscite mux e all’escape U1. |
| SOC_VBUS_DET e USB_AVDD_0V9/1V8 | 3 → 3 | Verificati partitore e banchi di bypass locali. Restano isolate U1.1P14, 1L14 e 1M15 su interfacce U1/PWR. |
| ADDON_USB_DP/DM | 2 → 2 | J3.19/21 e U1.AE27/26 ricadono nelle riserve IO ed escape U1. |

Sui domini condivisi +3V3_AON, +5V_MAIN e AON_READY sono continui. Le aperture remote di GND, +3V3_IO e RESET_N conservano i gruppi locali USB. Su VDDA_0V9 presso R1601.1 e VCCA_1V8 presso C1635.1 restano le aperture verso U1. Il confronto delle partizioni comprende anche questi domini.

## Distanze e foratura

| Misura sul rame esportato | B | Limite della nota |
|---|---:|---:|
| Aumento dell’asse del rail, 6,250000 → 6,581371 mm | 0,331371 mm | ≤ 0,332 mm |
| Lancio frontale A7–PTH | 0,735272 mm | ≤ 0,736 mm |
| Corona D− → rail +3V3_AON su In3 | 310,000 µm | ≥ 300 µm |
| Corona D− → corona GND a (9,300; 20,300) | 216,202 µm | ≥ 210 µm |
| Corona D− → corona D+ a (8,970; 19,680) | 219,795 µm | ≥ 210 µm |
| Corona D− → rame estraneo, minimo su sei strati | 200,500 µm su In1/In4 | ≥ 200 µm |
| Foro D− → land estraneo, minimo su sei strati | 341,202 µm verso GND | ≥ 250 µm |
| Fori preesistenti → nuova corona | 341,202 µm | ≥ 250 µm |

Gli Excellon confrontati per utensile, centro, estremi delle asole e molteplicità aggiungono soltanto il colpo metallizzato Ø0,200 mm in (8,635; 20,260). L’NPTH resta identico. La sola riposa cambia un unico Gerber, In3. Su F.Cu il nuovo lancio conserva almeno 250 µm verso rame estraneo. Le due code rettilinee del rail conservano 200 µm da VBUS_RAW. Il land da Ø0,450 mm dà 125 µm di anello nominale e 100 µm con 25 µm di solo disassamento. La tolleranza combinata del processo richiede conferma CAM. [Misure per strato e per segmento](geometry.json) · [Gerber e forature A, rail e B](artwork.zip)

Sul padre A, tre proiezioni di PTH in (8,635; 20,260), (8,200; 20,260) e (8,635; 20,480) si sovrappongono al rail originale rispettivamente di 90, 125 e 90 µm. Sul coupon B la proiezione rettilinea dalla PTH a U9.2 incontra la corona D+ a (8,970; 19,680) su F, In2, In3 e B, con sovrapposizione di 304,201 µm per una pista da 0,200 mm. Il raccordo frontale diretto da A7 incontra CC1. Il secondo gruppo D− e le altre sedi di uscita sono fuori dalla finestra assegnata. Le sonde misurano geometrie specifiche e non escludono un percorso in una futura finestra più ampia.

## Riferimento del lancio e del rail

Sui Gerber di B si misurano **0 µm² di nuova perdita** sotto 5.131 piste fisse riferite a In1 e 3.066 riferite a In4. I tre segmenti che deviano il rail godono di copertura In4 su tutta la loro larghezza. Sulle code che ricalcano l’asse preesistente, due aree da 66,82775 µm² accanto a VBUS_RAW sono identiche su A, sulla sola riposa e su B. Entrambe sono fuori finestra, fra x 8,4995 e 8,5000 mm, a y 18,432238–18,567760 e 21,432238–21,567760 mm. Il confronto integrale impedisce di attribuirle al lancio o di dichiarare coperto l’intero tronco da 6,581371 mm.

Il vuoto locale di In1 si congiunge a un altro antipad. Il replay usa una calibrazione indipendente con la sola PTH D− nello stesso punto, contorno scheda, regole, piani e ancora GND equivalenti. La calibrazione dà un raggio massimo del poligono di 0,429172 mm. Sul combinato il contorno congiunto raggiunge 1,096733 mm dal centro. Per l’esenzione terminale si usa il contorno isolato. Con sottrazioni poligonali di pcbnew la proiezione della pista espone 100.271,353529 µm² totali e **0,0290095 µm² fuori dalla calibrazione**.

Una seconda misura integra direttamente i contorni X2 di B e della calibrazione. Elimina le cuciture a doppio passaggio, ordina con aritmetica razionale vertici e intersezioni e integra la larghezza scoperta in ogni fascia. Le approssimazioni interna ed esterna del lancio con errore di costruzione di 10 nm danno **0,01532154119–0,01532154287 µm²** fuori dal contorno isolato. Il residuo cade fra y 20,424239 e 20,489671 mm, dove il refill suddivide diversamente il bordo dell’antipad sul reticolo da 1 nm. La verifica geometrica di copertura integrale fuori dall'antipad resta quindi aperta. Questo numero caratterizza l’artwork digitale. Per la scheda fisica mancano dati di processo e misure. [Calcolo sui contorni](contours.py) · [Intervallo esatto, coperture e geometrie alternative](geometry.json)

Il rail da solo supera il confronto differenziale di DRC, partizioni, ritorni e foratura. Il coupon B riproduce il lancio prescritto con una sola nuova PTH. Cambiare traiettoria o sito per correggere il residuo richiederebbe una geometria diversa da quella autorizzata. La [copia A](../dp-in2/combined/phy-joint.kicad_pcb) e la sua revisione CAM restano separate dalla diagnosi.

## Riproduzione

Dalla radice del worktree, con il runtime server KiCad 10.0.7 ARM64 e il supporto ai namespace utente, eseguire:

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/dm-a7-aon/replay.sh
```

Il comando rigenera in una nuova directory privata gli stadi, la calibrazione e l’inverso. Confronta per byte i due PCB, i file di progetto e regole, le tabelle librerie, i due JSON e i due archivi. Un argomento facoltativo indica una nuova directory per l’esportazione. Il responso del replay riguarda la riproducibilità degli esiti, compreso il criterio di copertura fallito su B.

Due replay completi da directory private nuove hanno riprodotto byte per byte gli artefatti della consegna. L’inverso riproduce lo SHA-256 di A. Intervallo CAD osservato l’11 dicembre 2026, dal primo avvio al riscontro finale, 00:54:46–01:07:17 UTC, 12 min 31 s (0,2086 h), inclusi taglio diagnostico, affinamento della metrologia e riproduzione.
