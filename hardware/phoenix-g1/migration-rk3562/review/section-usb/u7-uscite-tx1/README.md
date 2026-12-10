# SECTION-USB · uscite TX1 dalla protezione U7

**SOSPESO.** U7.1 (P) e U7.2 (N) dispongono ciascuno di 1,200 mm di uscita rettilinea su F.Cu riferita a In1. Il ritorno U7.3/U7.8 raggiunge la PTH GND trasferita ed entrambi i piani. Il corridoio locale arriva a y21,600 mm. J1.A2/A3 e C601.2/C602.2 sono fuori dalla finestra e le tre isole di ciascuna polarità restano distinte. **Saldo netto sulla copia 0 chiusure, saldo adottato 0.** Restano 287 aperture su 189 reti. [PCB combinato](combined/phy-joint.kicad_pcb) · [Misure e SHA-256 per stadio](summary.json)

## Presa in carico e perimetro

Il registro operativo e la copia pubblicata a `origin/hardware` (`2aa75442610b0b9e0c01f6f3de399193829e964e`) hanno entrambi SHA-256 `0d34099d41bd0e7c58d5968748556966b16b24976ff35a93240cc5094837b65e`. La riga SECTION-USB *In lavorazione*, la coda e i lock SECTION-USB e zona-sezione-USB concordano su phoenix-server e sul worktree feature/section-usb. I due file owner hanno SHA-256 `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. Il padre di prenotazione è `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. Il manifest C1612+R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il suo PCB ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` su padre e riferimento pubblicato.

La nota ADAPT-9f969fb19d21496a autorizza questa riposa su copia privata del combinato `bec1032a` entro **x9,07–11,33 e y19,49–21,68 mm**. Nella prova precedente l’ostacolo mobile era il gomito di alimentazione vicino al mux U6. Qui è il ritorno frontale di U7. La riserva storica USB di codex-root copre il resto del lato connettore. Le richieste per J1–U9 e per la posa completa mux–condensatori risultano ancora aperte. Le finestre terze attive U2.G9 e U2.T9 sono esterne anche in proiezione. Cinque altre sezioni server erano sospese, PERIPHERALS pronta per integrazione. Restano ai rispettivi titolari il fanout U1, STACK, le interfacce PWR/IO e la revisione CAM MEMORY.

Prima della prova la coda indicava SECTION-USB come unico esecutore, senza altro processo CAD visibile. Risorse all’avvio 2 CPU, 9,2 GiB di RAM disponibili e 1,6 GiB liberi sul volume. Il replay estrae A in una directory privata nuova, modo 0700. Prima di ogni delta e dell’inverso controlla i lock KiCad e i descrittori di scrittura visibili sulla sorgente, salva gli oggetti della finestra con UUID, reti, XY, strati, dimensioni e ingombri. Il confronto dei record e della parte immutabile del PCB controlla anche piazzamenti, land, stackup, contorni e zone. [Inventari pre-delta, partizioni, inventario USB e firme DRC](evidence.zip)

## Taglio e ripristino

In A il segmento GND `59ef553f-4688-40f3-83f4-64c2b1cc6687` da (10,900; 21,000) a (9,600; 21,000) attraversa entrambi gli assi, a 0,600 mm dai centri di U7.1 e U7.2. L’inventario del taglio identifica per UUID tutti i sette segmenti da 0,200 mm e la PTH `3288e1ee-6b7d-4c42-89e5-52288682b18f`. Il DRC ricalcolato sul padre adottato ripete le sue 121 firme e 287 aperture. A include il selettore e i due precedenti lanci su U6, con le relative firme `via_dangling`.

| Copia dopo refill e reload | Aperture | Isole di pad | Esito sulla rete GND |
|---|---:|---:|---|
| A, combinato di partenza | 287 | 573 | U7.3 e U7.8 fanno parte della stessa isola di 590 pad. |
| Taglio dei sette segmenti e della PTH | 289 | 575 | U7.3 e U7.8 diventano due singoletti. I restanti 588 pad dell’isola conservano tutti i collegamenti reciproci. |
| Solo ponte fra i centri di U7.8 e U7.3 | 288 | 574 | I due pad tornano uniti, ancora isolati dalla massa principale. |
| B, ponte e ritorno fino alla nuova PTH | 287 | 573 | Ripristinate entrambe le connessioni a massa, le partizioni di tutti i 1.685 pad e la continuità verso C1663.2. |
| Inverso applicato a B | 287 | 573 | Il refill ricostruisce A byte per byte. |

Il replay esegue **921 coppie pregresse e quattro controlli USB** per ciascuno dei cinque stadi, compresi taglio e ponte. Questi quattro controlli riguardano il selettore. Il confronto di tutte le partizioni rileva anche i due pad U7 che si isolano durante il taglio. Le **123 firme DRC** di A e B coincidono per tipo, severità, UUID e XY, anche con quelle archiviate nella consegna precedente.

- A e inverso hanno SHA-256 `4dcf98dc595c7efd197610770b929669783e5a54dcda2156ad73fedbedfc697d`.
- B ha SHA-256 `dd062aede1c8ebb538c407ee0c4e347477241e160fd959ca7a63c3bafd467cc6`.

## Uscite, ritorni e margini nominali

Sul Gerber F.Cu il replay sovrappone due stroke da 0,200 mm con asse a x10,000 e x10,500 mm, dai centri dei pad a y20,400 fino a y21,600 mm. I file `measurement-overlay.gbr` nell’archivio sono destinati alla misura. Le sei uscite rame di ciascuno stadio contengono la geometria effettiva del PCB. [Gerber A/B, sovrapposizioni di misura ed Excellon](artwork.zip)

| Misura sul combinato B | Nominale | Criterio |
|---|---:|---:|
| Lunghezza continua P / N | 1,200 / 1,200 mm | ≥ 1,200 mm |
| Distacco minimo sagoma P / N dal rame estraneo | 0,300 / 0,200 mm | ≥ 0,200 mm |
| Distacco tra i bordi delle sagome | 0,300 mm | ≥ 0,300 mm |
| Distacco nuova corona–sagoma N su F.Cu / nuova corona–USB_CC1 su B.Cu | 0,275 / 0,275 mm | 0,275 mm ciascuno |
| Ritorno U7.3 / U7.8 fino al centro PTH | 1,091421 / 1,891421 mm | ≤ 1,10 / 1,90 mm |
| Corona–rame estraneo sui sei strati, minimo | 0,275 mm su B.Cu | ≥ 0,200 mm |
| Nuovi segmenti GND–rame estraneo, minimo | 0,300 mm su F.Cu | ≥ 0,200 mm |
| Bordo foro–land estraneo, minimo | 0,630 mm su F.Cu verso USB_ORIENTATION | ≥ 0,250 mm |

La PTH mantiene UUID, Ø0,450/0,200 mm e anello nominale di 0,125 mm. L’Excellon sposta il solo colpo PTH da (9,300; 20,300) a (11,100; 21,450) mm e conserva tutti i colpi NPTH. I tratti GND seguono (11,000; 19,600), (11,000; 20,400), (11,000; 21,350) e (11,100; 21,450). La corona è interamente nel rame GND plottato su In1 e In4. Entrambe le sagome di segnale e i tre tratti del ritorno risultano coperti da In1 a piena larghezza. Sulle 5.116 piste fisse riferite a In1 e sulle 3.073 riferite a In4 la perdita aggiuntiva è **0 µm²**. Il bordo del nuovo foro resta rispettivamente ad almeno 0,550 e 0,400 mm dalle loro proiezioni.

La sagoma N raggiunge esattamente il minimo di 0,200 mm presso il land GND U7.3. La distanza fra le due sagome raggiunge esattamente il minimo di 0,300 mm. Il controllo laterale sposta entrambi gli assi di ±0,025 mm con un gomito di 45° dai centri dei pad. Con entrambi i gomiti la distanza minima tra i bordi scende a 0,275657 mm. Verso destra N scende anche a 0,175 mm da U7.3. Si conserva la posa rettilinea delle sagome. Impedenza differenziale, risposta ESD e tolleranze CAM effettive rimangono da qualificare.

## Classificazione delle aperture della sezione

Il confronto degli oggetti con le isole ricalcolate su adottato, A e B individua **32 aperture USB-C e due add-on su 23 reti**. La finestra intercetta una sola isola di USB_TX1_P (U7.1) e una sola di USB_TX1_N (U7.2). Nessun’altra isola delle 23 reti aperte raggiunge la finestra. Gli estremi, gli UUID e le coordinate di ogni isola sono nei tre file `usb-islands.json` dell’archivio. [Inventario e ostacoli delle precedenti prove di sezione](../README.md#classificazione-delle-aperture)

| Gruppo | Aperture | Classificazione |
|---|---:|---|
| USB2 J1–U9 | 3 | Bloccato. DM conserva il ponte J1.A7/B7, con U9.2 separato. DP ha J1.A6, J1.B6 e U9.1 separati. La riposa richiede il corridoio riservato J1–U9 e il ripristino di DM, CC2 e massa U9. |
| TX1 lato J1 | 4 | Uscite U7.1/2 e ritorni verificati. Bloccati i tratti fino a J1.A2/A3 (x7,94, y17,50 per A2) e C601.2/C602.2 (y15,50), esterni alla finestra. |
| TX2 lato J1 | 4 | Bloccato. J1.B2/B3, U8.1/2 e C603.2/C604.2 separati nel corridoio riservato, con transizioni a posa fissa in conflitto. |
| RX1 / RX2 lato J1 | 4 + 4 | Bloccati. J1.B11/B10–U7.4/5–U6.15/14 e J1.A11/A10–U8.4/5–U6.19/18 richiedono le altre uscite delle protezioni e i terminali mux. Entrambi i percorsi escono dal perimetro. |
| Mux TX1 / TX2–condensatori | 2 + 2 | Lanci U6.16/17 e ritorno locale pregressi conservati. Bloccati i collegamenti verso C602/601.1 e quelli da U6.20/21 verso C604/603.1. La posa appaiata richiede la finestra USB/STACK. |
| USB2 e SS lato U1 | 2 + 4 | Bloccati. U9.1/2–U1.AF27/AF26 e le quattro uscite di U6 verso AD26/AD27 e AB26/AB27 richiedono il fanout U1 riservato. |
| VBUS detect e bypass analogici | 1 + 2 | Gruppi locali del partitore e dei bypass verificati. Bloccati gli accessi a U1.1P14, 1L14 e 1M15, con rail condivisi VDDA_0V9 e VCCA_1V8 all’interfaccia PWR. |
| Add-on USB | 2 | Bloccato. J3.19/21 e U1.AE27/AE26 richiedono le interfacce IO e U1. Il trasferimento PERIPHERALS/IO lascia l’escape U1 al suo titolare. |
| Orientamento, CC1/2, selettore, ESD, VBUS e masse locali | 0 dedicate a questi gruppi | Verificati i gruppi del selettore, U9.3/8, U7.3/8, VBUS_RAW, VBUS_PROTECTED, GND locale e USB_SHIELD. I rami remoti dei rail e della massa restano alle sezioni adiacenti. |

## Riproduzione

Dalla radice del repository sul server con KiCad 10.0.7 ARM64 eseguire il replay. Il comando stampa il percorso della directory privata con i PCB di ciascuno stadio, i DRC nativi e i due archivi. Confronta il riepilogo, gli archivi e il combinato con i file consegnati. La normalizzazione degli artwork rimuove le sole righe contenenti la data di generazione.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/u7-uscite-tx1/replay.sh
```

Due replay completi in directory private nuove hanno riprodotto byte per byte i cinque PCB, il riepilogo ed entrambi gli archivi. Tempo CAD trascorso il 10 dicembre 2026 dalla prima copia al confronto conclusivo **0,1392 h** (8 min 21 s, 21:32:50–21:41:11 UTC), inclusi preparazione, diagnostica e replay.
