# SECTION-STORAGE · Accesso EMMC_D1 da U8001.A4 a In3

**SOSPESO.** Sul combinato privato A4 raggiunge la corona D1 su In3 a (34,200 / 16,600) mm. Il lancio misura 4,862344 mm su B.Cu, entro il massimo di 4,870 mm. U1.J26 a (49,000 / 17,500) mm è ancora isolato. Restano 19 aperture STORAGE e 287 aperture globali su 189 reti. Il saldo del lotto è di zero nuove chiusure fra gruppi su copia e zero adottate. [PCB combinato](combined/phy-joint.kicad_pcb) · [Delta diretto e inverso, inventari, gruppi, DRC e misure CAM](batch.json)

## Presa in carico e perimetro

Il 10 dicembre 2026 la nota operativa `ADAPT-c34195c625d6f2f6` assegnava SECTION-STORAGE a `phoenix-server` su `feature/section-storage`. BACKLOG operativo e `origin/hardware@ad2eafb0f89df1d87cdba3e0e5822ba950027b16` avevano lo stesso SHA-256 `3c1010d058dff612efa03b1b1dd3aac14c122b67af102d95f5f57ebf04337c49`. Entrambi i lock, SECTION-STORAGE e zona-sezione-STORAGE, corrispondevano al worktree e al padre di prenotazione `0c3262e89f03c7a06e5e65ed87339e4f61a7fd26`. SHA-256 del manifest C1612 + R1503 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. La base fisica del delta è il combinato D0 della consegna `adef74d9585df24bd45411c2395b1b38e07d66b2`.

La coda riportava il solo esecutore STORAGE. Gli altri sei lotti server erano sospesi. La finestra assegnata comprende tutto il rame esplicito, x33,95–36,36 e y12,14–16,85 mm. La nota autorizza cinque segmenti D1 su B.Cu, una PTH D1 e il refill ordinario di In1/In4. Piazzamento, rame preesistente, montaggi e tutte le altre riserve sono fissi, compresi FLASH C2/C4, IO/PWM, piani MEM/PWR e l'escape U1. Risorse all'apertura della copia, 1,8 GiB liberi su disco e 9,3 GiB di RAM disponibili. Il controllo dei processi era limitato al namespace. Il replay verifica l'esclusione degli scrittori direttamente sui file privati con lease Linux di lettura sull'ingresso e di scrittura sull'uscita appena creata.

## Ipotesi e oggetti

A4 ha UUID `d3143fef-9f44-4996-854a-f878d587e753` su B.Cu. J26 ha UUID `0a533cc5-f508-4686-a0d4-cf3ca256d2fd` su F.Cu. Il lancio frontale corto a (36,250 / 12,850) incontrava GND `98eb4c18-a613-4694-906e-b3b22351fdb4`, dal punto (36,175 / 13,025) a (36,175 / 11,575). Il centro di foratura sarebbe interno al suo rame di 25 µm. Il combinato D0 ha reso disponibile il vecchio sito passante. La PTH D0 `d7baf347-468c-4a15-8a04-e4e06c162af4` rimane a (35,500 / 12,750). Questa condizione differisce dallo screening a rame fisso anteriore alla riposa D0. [Screening storico](../CMD-CLK.md) · [Consegna D0](../d0-pwm/README.md)

La prova sul Gerber A della diagonale diretta A4–vecchio sito D0 dà 30,075 µm verso LPDDR4_DQ8_A a fronte dei 200 µm prescritti. Il percorso a cinque segmenti realizza il cambio di strato e rispetta le distanze sotto riportate. Il rapporto salva 116 geometrie di pad, piste e vie prima del delta e registra gli ulteriori sei UUID con le geometrie ricaricate prima dell'inverso. La rimozione interessa soltanto questi sei oggetti della copia privata.

| Tratto B.Cu da 0,200 mm | Estremo iniziale → finale, mm | Minimo Gerber verso rame estraneo |
|---|---|---:|
| 1 | (36,250 / 12,250) → (36,125 / 12,700) | 214,848 µm verso D0 |
| 2 | (36,125 / 12,700) → (35,950 / 13,075) | 220,220 µm verso D0 |
| 3 | (35,950 / 13,075) → (35,575 / 13,450) | 223,008 µm verso LPDDR4_DQ11_A |
| 4 | (35,575 / 13,450) → (35,175 / 14,050) | 222,766 µm verso LPDDR4_DQ8_A |
| 5 | (35,175 / 14,050) → (34,200 / 16,600) | 236,805 µm verso LPDDR4_DQ8_A |

## Confronto A/B, foratura e ritorni

Dopo refill, salvataggio e reload, tutte le 121 firme del padre coincidono per tipo, severità, UUID e XY. B aggiunge solo `via_dangling` sulla nuova PTH `e2aef1a4-468d-5e62-b5dc-b232e23a1355` a (34,200 / 16,600). L'isola di A4 include fisicamente i cinque segmenti e la PTH passante fino alla corona In3. La rete comprende solo A4, J26 e questi sei oggetti. Fra A e B coincidono tutte le 900 partizioni di pad e i conteggi DRC delle aperture per rete. Connessioni preesistenti perse 0, da ripristinare 0. Le 921 coppie pregresse e i quattro controlli USB passano. A3–R8001.2, R1801.1–U1.L1, K5–R8003.2, H5–R8005.1, sette raccordi VCC, quattro VCCQ e otto ritorni C8001.2 passano su A e B.

L'Excellon aggiunge un solo colpo PTH Ø0,200 mm. I sei Gerber danno Ø0,450 mm sulla corona. Minimo richiesto corona–rame 200 µm e foro–land estraneo 250 µm.

| Strato | Corona–rame, µm | Oggetto più vicino | Foro–land estraneo più vicino, µm |
|---|---:|---|---:|
| F.Cu | 225,000 | +1V1_LPDDR4 | 501,388 |
| In1.Cu | 200,500 | Piano GND | 501,388 |
| In2.Cu | 376,388 | Corona GND | 501,388 |
| In3.Cu | 376,388 | Corona GND | 501,388 |
| In4.Cu | 200,500 | Piano GND | 501,388 |
| B.Cu | 260,272 | C1604.2 su GND | 385,272 |

Il margine nominale più stretto è 0,500 µm fra corona e piano. Il foro dista almeno 325,500 µm da qualsiasi rame estraneo e 385,272 µm dal land estraneo più vicino. Con 25 µm di disassamento ipotetico restano rispettivamente 300,500 e 360,272 µm. L'anello passa da 125 a 100 µm, pari al minimo CAD prima di tolleranza del diametro e incisione. Processo CAM e timing eMMC restano da qualificare.

In4 copre tutta la proiezione del nuovo lancio (1,003864 mm²) salvo 0,100242 mm² dentro l'antipad terminale. Su In1 e In4 la perdita di riferimento aggiuntiva sotto ogni pista e pad preesistente è 0 µm². L'antipad automatico supera il rettangolo del rame esplicito. Su ciascun piano il refill toglie circa 0,572058 mm² complessivi, dei quali 0,166152 mm² fuori dal rettangolo. Il confronto dei record conferma l'identità di footprint, rame preesistente, contorno, stack e impostazioni delle zone.

## Classificazione completa dei gruppi aperti

L'inventario sul padre usa i testimoni DRC effettivi. Per ciascun estremo il replay identifica tutti i pad connessi e confronta i gruppi fisici in A e B anche quando KiCad cambia il testimone grafico. I bounding box su tutti gli strati sovrastimano l'accessibilità. Per ciascuna delle reti aperte raggiungono al massimo un gruppo fisico. [Testimoni del padre](parent-edges.json) · [Gruppi, ubicazione e firme nell'evidenza](batch.json)

| Gruppo | Aperture | Causa del blocco nel perimetro |
|---|---:|---|
| D1 A4–J26 | 1 | Accesso A4–In3 verificato. Il solo altro pad è J26 a x49,000 mm, nell'escape U1. |
| D0 A3/R8001.2–J25 | 1 | Entra il gruppo A3/R8001.2. J25 è isolato fuori finestra, nel campo U1. |
| D2 A5–H25, D3 B2–K27, D4 B3–K26, D5 B4–K25, D6 B5–H26, D7 B6–H27 | 6 | In ciascuna rete entrambi i gruppi sono interamente esterni. Le uscite SoC richiedono l'escape U1. |
| CMD M5–R8002.2–M26 | 2 | Tutti e tre i gruppi sono esterni. Il lancio M5 interessa RESET_N e VCCQ, M26 il campo U1. |
| CLK M6–R8004.2 e M25–R8004.1 | 2 | L'accesso M6 del coupon separato e la terminazione lato SoC sono esterni. |
| STRB H5/R8005.1–L26 | 1 | I due gruppi sono esterni. Il ramo H5/R8005.1 è continuo e L26 è nel campo U1. |
| VCCQ C6–banco e 1F14–R8001.1 | 2 | Tutti i gruppi esterni. La prima chiusura richiede la zona del ritorno E7, la seconda il fanout U1/PWR. |
| VDDI C8001.1–C2 | 1 | Entrambi esterni. Il collo B.Cu storico da 57,1 µm a C2 è insufficiente per la pista da 200 µm. |
| GND U8001.C4, N2, N5 | 3 | Entra il gruppo GND principale. Ciascuna delle tre sfere è un'isola di un pad interamente esterna. |

## Riproduzione

Dalla radice del repository con KiCad CLI/pcbnew 10.0.7 su Linux, inizializzare una directory privata vuota. Per un runtime separato impostare anche `CAD_MOUNT`, `KICAD_CLI` e `KICAD_PYTHON`. Il replay verifica l'archivio padre, genera A/B e l'inverso, esporta forature e sei strati per entrambi, controlla il progetto consegnato al suo percorso relativo e confronta byte per byte PCB e rapporto.

```sh
export CAD_SCRATCH="$(mktemp -d)"
bash hardware/phoenix-g1/migration-rk3562/review/section-storage/d1-a4/run.sh
```

| Artefatto | SHA-256 |
|---|---|
| PCB adottato C1612 + R1503 | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| A, combinato D0 di partenza e inverso | `34d9758d3925d648322ec8fb0e3ad506710d90b7a9f70764ae2083164474e7b2` |
| B, combinato privato con accesso D1 | `575cce79ec9650abe58d3c74ec82972a02bb573903cd77063e0edc9b72eb4261` |
| Rapporto di lotto | `2967e2dc869e8257cf46e64a0daf238bb2d46118065ffcfca1e1da59043c0d46` |

Dal primo inventario prima della posa (20:56:20 UTC) al termine del replay integrale in una seconda directory privata (21:00:37 UTC) sono trascorse **0,0714 ore CAD**. Il replay ha restituito codice 0. PCB, rapporto, delta e 16 hash di Gerber/Excellon normalizzati coincidono. Il rollback riproduce byte per byte il padre con D0, PWM, RESET_N, C8001 e USB.

SECTION-MEMORY è sospesa nel registro pubblicato. Il replay F3 isolato già consegnato misura 265,389 µm foro–pad verso U2.G3 e 15,389 µm nominali di margine. Il combinato F3 + U3 e la revisione CAM rimangono nei rispettivi archivi. [Risultato MEMORY distinto](../MEMORY-F3-REPLAY.md)
