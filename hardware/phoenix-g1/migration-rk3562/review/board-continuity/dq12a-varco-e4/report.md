# DQ12_A attraverso la sede E4 di U8001

Chiusa U1.A4–U2.F9 sulla copia di dq10b-anello-sud. Da 95 a 94 aperture e da 87 a 86 reti aperte. Il controllo completo dei pad mostra una sola fusione, da 380 a 379 gruppi. U1.B11–U2.H4 di CS0 appartiene già al padre. Delle 14 unioni storiche di dq5-dm, 10 erano presenti e questa è l'undicesima. Il recupero usa il rame attuale.

## Riproduzione

Padre registrato origin/hardware b48db2afdaef514aec996fa2b53f4295336155f2. Manifest layout-auto-95-d114374a.json con SHA-256 64146987d59dbbb21b03e99478c5dbbff7ee808139114d2e5be927cb8f2818e4. PCB padre d114374a18e15a526836100c7d285740889477c75ce7522f75ab1df4eabac929.

PCB candidato 7489f22d5b97befe4d0267857ef417df2986ee6f362a7ca19a7d1bd206d8273b. Dalla radice del registro, con lo stadio e il replay presenti e TMPDIR impostata, eseguire

```sh
bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq12a-varco-e4.sh
```

Per una copia senza lo storico, impostare PHOENIX_REGISTRY sul repository del registro. Il replay estrae padre, librerie e controlli dai riferimenti storici, applica [actions.json](actions.json) in µm, riempie i piani e confronta i byte della scheda e dei file di progetto. [route.json](route.json) identifica suddivisioni, interventi e controlli. Le firme DRC includono UUID, posizione e molteplicità. Per le aperture si confrontano separatamente partizioni e conteggi per rete, perché KiCad può proporre estremi diversi sulla stessa isola.

## Percorso e dipendenze

Su B.Cu il percorso da 76,2 µm aggira CLKP_A, attraversa il varco fra A4 e A5 di U8001 e raggiunge la via a nord di U1.A4. I 39 segmenti aggiungono 15,018982 mm, per 15,740525 mm di piste complessive. Nessun foro aggiunto. Curva massima di DQ12_A 43,530°, massimo sulle LPDDR4 riposate 44,571° su DQ9_A.

* Cambio strato di DM1_A anticipato in E4 a (36,263 9,964) mm. Riposati DQ9_A sul retro e A0_A e A1_A su In3. D0, GPIO e NPU conservano la loro sede.
* R8005 si sposta su F a (35,828 8,875) mm con orientamento invariato. Rifatti il ramo di massa, STRB, RESET_N della eMMC e la distribuzione M4–C6 a 350 µm su In2.
* La via 798a295b di +1V1_LPDDR4 passa a (29,265 7,804) mm. Raccordi a 300 e 500 µm e ponte a 350 µm presso P12. Corretto LCD_BL_PWM e conservati i 500 µm di +1V8_SYS su B. Raccordi di massa presso T12, C1 e G1. Su a805f742, 798a295b e 44d19fce restano rispettivamente gli anelli attivi In1/In4, F/In2 e F/B.

## Risoluzioni e controllo USB

[verifica.json](verifica.json) e [drc-delta.json](drc-delta.json) documentano i soli due via_dangling risolti. Per entrambe le PTH su LPDDR4_DQ12_A restano identici UUID, coordinate, diametro 450 µm, foro 200 µm, tipo, estensione e anelli sui sei strati. KiCad 10.0.7 verifica contatti diretti su F.Cu e B.Cu e raggiunge entrambi i pad da ciascuna via anche con il selettore.

| UUID | Posizione in mm | Padre su F.Cu | Candidato su F.Cu e B.Cu | Via GND e distanza in mm |
|---|---|---|---|---|
| 9b320e69-ccd1-4cf2-9d00-233b006c0c0f | 31,600 · 5,750 | U2.F9 | U2.F9 e U1.A4 | b7afe60a · 0,853302 |
| 66b8b933-35aa-4972-b9c5-30928affb3bf | 37,950 · 13,300 | U1.A4 | U1.A4 e U2.F9 | 79e63b96 · 0,578468 |

Nessuna nuova firma, nessuno spostamento, 72 warning invariati e nessun errore. Il controllo indipendente rigenera lo stesso delta. [Selettore USB](selector.json) 75bc74af77aad2bde3c329e9545eb5350eb332dec0f67cafd0fcb0556ca28e5c con le quattro coppie, le stesse 72 firme del candidato e le stesse aperture per rete. Progetto, regole e tabella delle librerie invariati.

## Margini

In [margini.json](margini.json) le 348 vie GND comuni a In1 e In4 sono conservate. Nessuna delle 659 distanze di ritorno aumenta. STRB passa da 0,963581 a 0,918883 mm, +1V1 da 0,726722 a 0,659501, RESET_N da 1,074259 a 1,035299 e DM1_A da 1,727947 a 1,160035. Per piano si perdono 0,626141 mm² e si recuperano 0,887426 mm². Nessuna nuova perdita di riferimento esterna agli antipad propri.

Minimi residui in µm da [guard.json](guard.json) e [cam.json](cam.json), inclusi Gerber ed Excellon. **Pista–rame 0** sul punto iniziale invariato di e70944ed al centro di U2.C1, a 200 µm dai 200 richiesti verso +1V1_LPDDR4. Pista–foro 4,504146, pad–rame 73,344895, pad–foro 24,544895, anello–rame 13,016567, foro–rame 0,499396, foro–pad 12,226679 e foro–foro 209,500569. Anello oltre 100 pari a 25. M6 conserva 3,732725. Courtyard R8005–U2 di 68. Distanze in mm dalle riserve G9 0,1119, T9 1,115, H8103 0,748765, H8104 2,026740, H8105 35,572598 e bordo nord 3,075.

[Budget](budget.json) ed [evidenza elettrica](electrical.json) nelle due configurazioni. I residui sono riferiti ai limiti adottati.

| Rete | Variazione in µm | Residuo in µm |
|---|---:|---:|
| +1V1_LPDDR4 | +201,646 | 392,537 |
| +1V8_SYS | +38,823 | 701,919 |
| EMMC_IO_1V8 | +542,830 | 17,055 |
| EMMC_RESET_N | −315,576 | 329,957 |
| EMMC_STRB | −129,870 | 175,732 |
| GND | +345,544 | 50,388 |
| LCD_BL_PWM | −25,213 | 63,989 |
| LPDDR4_A1_A | −5,338 | 22,167 |

A0_A cresce di 6,309 µm fino a 19,653499 mm. DM1_A si accorcia di 39,315 µm fino a 13,574276 mm. DQ9_A cresce di 20,100 µm fino a 18,362747 mm. DQ15_B resta a 31,479655 mm con 20,345 µm residui. Clock invariato. Il tratto modificato di EMMC_IO_1V8 su In2 passa da 8,707740 a 10,258681 quadri, quello GND su F da 38,161498 a 37,822273. Restano da qualificare caduta sotto carico, integrità di segnale e alimentazione, skew, impedenza e tolleranze del fabbricante. Scheda ancora aperta.

## Controlli di interruzione e sezioni

Ricaricati 2.008 pad e 13.096 piste e vie. Verificate le 1.115 coppie precedenti, la nuova unione e 2.258 controlli locali e di banco. [Tagli](local.json) con 3.403 insiemi distinti ereditati, 45 prove sul percorso del padre, 57 oggetti modificati e 8 suddivisioni di tratti. Rimuovendo singolarmente ciascuno dei [39 nuovi tratti](percorso.json) o una delle due vie si ritrova la partizione del padre. Confermati i controlli PHY e le 11 cuciture indipendenti. Passano le [4.106 sezioni](sections.json) e il confronto delle [4.253 proiezioni](projection.json) con e senza selettore, incluso TX1_N.
