# SECTION-STORAGE · Margine fra la corona D1 e il ramo di U2.W12

**SOSPESO per il completamento della sezione.** La riposa prescritta da `ADAPT-69812290bfdbd3d7` supera entrambe le soglie Gerber. Ripristina la continuità del rail da U2.W12 al banco di C1647.1. U8001.A4 raggiunge la corona D1 su In3, mentre U1.J26 rimane isolato. Restano 19 aperture STORAGE, 287 aperture globali su 189 reti, zero nuove chiusure sulla copia e zero adottate. [PCB combinato](combined/phy-joint.kicad_pcb) · [Inventari UUID/XY, delta, DRC, partizioni e misure CAM](batch.json)

## Presa in carico e perimetro

Il 10 dicembre 2026 la riga SECTION-STORAGE del registro operativo era «In lavorazione» per `phoenix-server`, ramo `feature/section-storage`. Il registro e `origin/hardware@dfa9c72ca2c23c7b160b8b2b68cd8dfb8d6c6c07` avevano SHA-256 `b2c8fc7fdef6166442b9c8f98b68826bca5b6cfdc131c4f2bb1a3c1fdd28032e`. I lock SECTION-STORAGE e zona-sezione-STORAGE concordavano su titolare, worktree e padre di prenotazione `0c3262e89f03c7a06e5e65ed87339e4f61a7fd26`. Manifest adottato C1612 + R1503 verificato, SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Risorse iniziali circa 1,3 GiB liberi su disco e 9,3 GiB di RAM disponibili.

La coda indicava STORAGE come unico esecutore. Le due righe attive G9 e T9 di altro titolare terminano rispettivamente a y7,10 e y12,65 mm. La finestra assegnata è x34,650–34,900 e y16,330–17,080 mm su F.Cu, con In1/In4 solo refill. Il controllo dei processi era limitato al namespace. Prima di ogni delta il generatore ottiene un lease Linux di lettura sull'ingresso privato e di scrittura esclusiva sull'uscita nuova. Registra UUID, rete, XY e geometria prima del taglio (81 oggetti), della ricucitura (82) e dell'inverso (85). Il confronto globale comprende footprint, piste, vie, montaggi, contorno e configurazione delle zone.

Il precedente lotto aveva aggiunto a D1 cinque segmenti posteriori e una PTH. Questa prova conserva tutti e sei gli oggetti. L'unico oggetto sostituito è il segmento F.Cu +1V1_LPDDR4 `c8ab6353-f18c-4fc9-b2d3-965ad3356ee1`, fra (34,750 / 14,325) e (34,750 / 18,575) mm. I punti di deviazione sono (34,750 / 16,430), (34,785 / 16,580), (34,800 / 16,720), (34,750 / 16,980). I terminali circolari e il rame che cambia rientrano nella finestra. Restano fissi la PTH D1 `e2aef1a4-468d-5e62-b5dc-b232e23a1355` a (34,200 / 16,600) e i due segmenti PWM al gomito (35,200 / 16,400), UUID `36624151-f901-5694-b823-33585bb283a8` e `a5725b50-0105-4e8f-aea9-e7aa290d2e46`.

## Connettività e DRC dopo refill e ricarica

| Copia | Partizioni di pad | Aperture / reti | Firme DRC | Coppie pregresse | USB |
|---|---:|---:|---:|---:|---:|
| A, combinato D1 di e95a33d8 | 900 | 287 / 189 | 122 | 921 | 4 |
| Taglio temporaneo fra i due rientri | 901 | 288 / 189 | 124 | 920 | 4 |
| B, ramo ripristinato | 900 | 287 / 189 | 122 | 921 | 4 |
| Inverso | 900 | 287 / 189 | 122 | 921 | 4 |

Il taglio separa il solo pad U2.W12 dagli altri 71 pad dell'isola +1V1_LPDDR4, inclusi C1647.1 e L403.2. B riunisce esattamente le due parti. Il confronto delle partizioni di **tutti** i pad con A dà zero gruppi persi o aggiunti. I due `track_dangling` temporanei scompaiono. Le 122 firme finali coincidono per tipo, severità, UUID e XY, incluso `via_dangling` sulla corona D1. Passano R1801.1–U1.L1, A3–R8001.2, RESET_N da K5 a R8003.2, STRB locale e i controlli VCC, VCCQ e GND. L'accesso U8001.A4–In3 è verificato sull'oggetto PTH ricaricato.

## Rame, foratura e riferimento

| Misura sui Gerber | Risultato | Criterio |
|---|---:|---:|
| D1 verso tutto il rail su F.Cu | 249,242 µm, prima 225,000 | ≥244 µm |
| Tre segmenti deviati verso tutto LCD_BL_PWM, inclusi terminali | 245,045 µm | ≥244 µm |
| Ramo completo verso LCD_BL_PWM, incluse le code sul vecchio asse | 205,759 µm sia su A sia su B | ≥200 µm |
| Sezione continua del ramo | 0,200 mm | 0,200 mm |
| Aumento di lunghezza, da 4,250000 a 4,259595 mm | 0,009595 mm | ≤0,010 mm |

Il controllo geometrico alternativo della traslazione uniforme di 50 µm dà 200,000 µm al gomito PWM e 155,771 µm sul resto del PWM. La deviazione locale mantiene il margine di progetto anche sul tratto originario. Su In1 la proiezione dell'intero ramo misura 0,883322 mm² con 0 mm² scoperti. In1 e In4 hanno zero area guadagnata o persa dopo refill, quindi zero perdita aggiuntiva di riferimento sotto le piste fisse.

| Distanze dalla PTH D1 al rame estraneo, µm | F.Cu | In1 | In2 | In3 | In4 | B.Cu |
|---|---:|---:|---:|---:|---:|---:|
| Corona–rame | 249,242 | 200,500 | 376,388 | 376,388 | 200,500 | 260,272 |
| Foro–rame | 374,242 | 325,500 | 501,388 | 501,388 | 325,500 | 385,272 |

I cinque Gerber diversi da F.Cu e i due programmi Excellon sono identici fra A e B a parità di metadati temporali. Corona Ø0,450 mm, foro Ø0,200 mm, anello nominale 125 µm. Con un disassamento ipotetico di 25 µm restano 100 µm di anello. Il minimo corona–piano supera di 0,500 µm la regola nominale. Tolleranze di processo, impedenza e comportamento elettrico restano da qualificare.

## Classificazione dei gruppi STORAGE

I 19 collegamenti aperti del DRC di A sono stati verificati uno per uno anche su B mediante i rispettivi gruppi fisici di pad. Nel primo replay indipendente KiCad ha scelto R8001.2 come testimone D0 al posto del tratto B.Cu della medesima isola. Il replay usa i [testimoni salvati dal primo DRC su A](parent-edges.json) e richiede su ogni nuovo DRC le stesse coppie di partizioni di pad, con le stesse molteplicità. Le estensioni geometriche degli oggetti su tutti gli strati forniscono un limite superiore all'accessibilità. Nessuna coppia di isole ha entrambi gli estremi accessibili nella finestra. Il solo rame mobile è il segmento del rail. [Testimoni, pad, UUID e appartenenza alla finestra](batch.json)

| Gruppi bloccati | N. | Ostacolo nella finestra assegnata |
|---|---:|---|
| D1 A4–J26 | 1 | Entra l'isola di A4. J26 è un pad isolato a x49,000 mm nell'escape U1. |
| D0 A3/R8001.2–J25 | 1 | Entrambe le isole sono esterne. J25 richiede l'escape U1. |
| D2 A5–H25, D3 B2–K27, D4 B3–K26, D5 B4–K25, D6 B5–H26, D7 B6–H27 | 6 | Per ciascuna rete entrambi i gruppi, eMMC e SoC, sono fuori finestra. |
| CMD M5–R8002.2–M26 | 2 | Tutti e tre i gruppi sono esterni. M5 condivide il fanout con RESET_N/VCCQ. |
| CLK M6–R8004.2 e SOC_CLK M25–R8004.1 | 2 | Né il lancio M6 né la terminazione lato SoC entrano nella finestra. |
| STRB H5/R8005.1–L26 | 1 | H5–R8005.1 è continuo. Entrambe le isole da unire sono esterne. |
| VCCQ C6–banco e 1F14–R8001.1 | 2 | C6 richiede il settore del ritorno E7. L'altro collegamento richiede il fanout U1/PWR. Tutti gli estremi sono esterni. |
| VDDI C8001.1–C2 | 1 | Entrambi esterni. Il collo B.Cu a C2 misurato nel lotto precedente è 57,1 µm contro 200 µm richiesti. |
| GND U8001.C4, N2, N5 | 3 | L'isola principale di massa entra nella finestra. Ciascuna delle tre sfere è un'isola isolata esterna. |

La prova separata MEMORY F3 ha già documentato 265,389 µm foro–pad verso U2.G3 e 15,389 µm di margine nominale. Il registro corrente indica MEMORY sospesa. Il combinato MEMORY e la sua revisione CAM rimangono archiviati separatamente. [Riscontro F3](../MEMORY-F3-REPLAY.md)

## Riproduzione

Dalla radice del repository, con KiCad CLI/pcbnew 10.0.7 su Linux, inizializzare una directory privata vuota. Per un runtime separato si possono impostare `KICAD_CLI`, `KICAD_PYTHON` e il percorso montato `CAD_MOUNT`. Il replay verifica il manifest, ricostruisce taglio, B e inverso, riesporta sei strati e due forature per A/B e riapre il progetto consegnato al suo percorso relativo con le librerie del padre. Verifica byte per byte il PCB e il rapporto.

```sh
export CAD_SCRATCH="$(mktemp -d)"
bash hardware/phoenix-g1/migration-rk3562/review/section-storage/d1-w12/run.sh
```

| Artefatto | SHA-256 |
|---|---|
| PCB adottato C1612 + R1503 | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| A e inverso | `575cce79ec9650abe58d3c74ec82972a02bb573903cd77063e0edc9b72eb4261` |
| B, combinato privato | `bfd1461c356ebe8ace3a3e5ff9165291035ce2437308e3430e5ac72ee0aaab58` |
| Rapporto di lotto | `9c01856d9694956387a8ef81eec46ceddaa46528aaddf44babcb86100f6c8262` |

Il 10 dicembre 2026 sono trascorse 0,0847 ore CAD dal primo inventario prima del taglio (21:57:47 UTC) alla verifica del rapporto nel replay finale (22:02:52 UTC). Il replay integrale in directory vuota è terminato con codice 0. PCB, inverso, rapporto e hash normalizzati dei 16 plot e programmi di foratura A/B coincidono fra le esecuzioni.
