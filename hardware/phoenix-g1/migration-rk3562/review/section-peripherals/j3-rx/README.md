# SECTION-PERIPHERALS · lancio RX di J3.26

**SOSPESO.** La riposa di +5V_ADDON ripristina il gruppo dei dieci pad e supera i controlli anche sul combinato USB. J3.26 raggiunge la corona su B.Cu, ma il refill sottrae riferimento a quattro piste GPIO0 di In2. U1.Y25 resta aperto. Saldo di sezione su copia e adottato pari a **zero nuove chiusure**, con 287 aperture su 189 reti. [PCB del combinato verificato, sola dorsale e USB](dorsale-usb/phy-joint.kicad_pcb) · [Controlli per stadio](evidenze/verification.json)

## Presa in carico

Il 10 dicembre 2026 il registro operativo e il blob di `origin/hardware` a `290449cde00edad7ace16e5787482c762c85f576` avevano lo stesso SHA-256 `d34627a634729698ff70c8407dc3d94ad405d413ef82b72c85a4efda6a5fb2fd`. La riga `ADAPT-23a743591f9e861b` assegnava SECTION-PERIPHERALS a phoenix-server. Il feature a `83b54222161d` discende dal padre indicato `d58ae00d82fb`. Il PCB C1612+R1503 del padre, del feature e del riferimento pubblicato ha lo stesso SHA-256 riportato sotto.

Prima del taglio, i lock SECTION-PERIPHERALS e zona-sezione-PERIPHERALS indicavano phoenix-server e il subentro UART/IO a `8e9818248818`. POWER era sospesa sullo stesso server. Il lock storico IO era di codex-root e il suo worktree risultava assente. La coda indicava PERIPHERALS come unico esecutore delle sette sezioni. Nel namespace visibile non risultavano editor o altri worker CAD. I due lotti attivi U2.G9/T9 sono disgiunti dalla finestra J3. Le riserve U1, U4, PWR, STORAGE, RADIO, Ethernet e USB restano in vigore. KiCad CLI/pcbnew 10.0.7 ARM64, due CPU disponibili, circa 3,6 GiB liberi prima dell’estrazione.

La prova precedente `83b54222` aveva misurato l’interferenza della dorsale fissa con la PTH a (68,500; 3,205) mm. La nuova prova sposta la dorsale prima di inserire il lancio a (68,500; 2,835) mm. Il perimetro di variazione del rame è x66,70–70,10 e y2,40–4,30 mm. Gli estremi del segmento fuori finestra sono conservati. Le porzioni esterne hanno la stessa sagoma e larghezza. In1/In4 sono interessati solo dal refill. [Prova precedente](../uart/server-solo-a.md) · [Oggetti, UUID, XY e preimmagini per stadio](evidenze/objects.json)

## Taglio, ripristino e combinati

| Copia ricaricata | Gruppi fisici di pad | Aperture / reti | Firme DRC | Esito |
|---|---:|---:|---:|---|
| Padre | 899 | 287 / 189 | 121 | Base delle differenze |
| Taglio del segmento In3 | 900 | 288 / 190 | 123 | Un gruppo +5V_ADDON diviso in due, due estremità di pista segnalate |
| Dorsale riposata | 899 | 287 / 189 | 121 | Tutte le partizioni originali ripristinate, XOR dei piani nullo |
| Dorsale + lancio RX | 899 | 287 / 189 | 122 | Solo `via_dangling` in più sulla PTH RX, prova respinta per il ritorno |
| Dorsale + RX + selettore USB | 900 | 287 / 189 | 122 | Stesse partizioni del controllo USB, stessa perdita GPIO0 |
| Dorsale + selettore USB | 900 | 287 / 189 | 121 | Combinato consegnato, 921 coppie pregresse e quattro USB verificate |
| Rollback inverso dal coupon RX | 899 | 287 / 189 | 121 | PCB identico al padre byte per byte |

Il taglio rimuove soltanto `e9ab9573-d5a0-40cc-8a95-7e25b2cd26e3`. C8102.1 e U8101.5 restano connessi tra loro, come gli otto pad J3.1–8 tra loro. Si perde una unione topologica, equivalente alle 16 relazioni fra i due insiemi. La riposa le ripristina tutte. Le 921 coppie storiche passavano anche con il taglio. Per rilevare questa interruzione è servito il confronto delle partizioni complete. Il DRC differenziale usa tipo, severità, UUID e XY, più il conteggio delle aperture per rete. Il confronto dei record conserva piazzamento, fori meccanici, contorno, definizioni delle sette zone e regole. [Inventario delle 189 reti aperte](evidenze/open-nets.json) · [Firme nuove e perdute, partizioni, hash e poligoni](evidenze/verification.json)

| Artefatto | SHA-256 |
|---|---|
| Padre e rollback | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| Dorsale riposata | `7cd9e3ae7987f830510c332080c3bbaa40d216aff26a6f0cd4c1b509c0ba4ccb` |
| Coupon RX respinto | `2e77287f26434208d8c2a807a75122eff6f32e428db35d5c3c752b01b335e567` |
| Coupon RX con USB, diagnostico | `279b9c6c1b4e36769544c0fe1baa05c967a1495e277685d0ba6d7d0eee4c3784` |
| Combinato verificato della sola dorsale con USB | `281f02ba855cde6b769732fb06191b5135511cec1d877bea4a308b6079174ac7` |

## Distanze e causa del blocco

I sette segmenti esportati condividono gli estremi in sequenza e hanno apertura circolare da 1,000 mm. La dorsale passa da 5,400000 a 5,652522 mm, con aumento di 0,252522 mm sul massimo di 0,260. Il lancio F.Cu da J3.26 è lungo 1,020 mm e largo 0,200 mm. L’Excellon aggiunge un unico foro PTH da 0,200 mm. La corona da 0,450 mm compare sui sei strati e lascia 125 µm di anello nominale.

| Misura sui Gerber | Distanza | Margine sopra il minimo |
|---|---:|---:|
| Corona RX – dorsale In3 | 214,408 µm | 14,408 µm |
| Dorsale In3 – corona GPIO1 | 216,919 µm | 16,919 µm |
| Corona RX – pista GPIO0 In2 | 219,266 µm | 19,266 µm |
| Foro RX – land estraneo più vicino sui sei strati | 481,036 µm | 231,036 µm |
| Foro RX – rame estraneo più vicino, inclusi i piani | 325,500 µm | 75,500 µm rispetto a 250 µm |

Uno scostamento radiale ipotetico di 25 µm consuma 25 µm dei 125 µm di anello. Le distanze sono nominali. Tolleranze di processo, portata della dorsale e comportamento elettrico restano da qualificare. [Sei strati Gerber, Excellon e geometria misurata](evidenze/cam.json)

Sul coupon RX, sotto quattro primitive GPIO0 spariscono rispettivamente fino a 539,357, 476,486, 429,349 e 405,482 µm² di massa In1. Le aree sono per primitiva e possono sovrapporsi. Il punto (68,480; 2,325) mm cade dentro una pista GPIO0 e a 510,392 µm dal centro del foro RX. Il Gerber di In1 contiene massa in quel punto sul padre e un vuoto sul coupon. Il punto supera di 75 µm il limite inferiore y2,400 della finestra. Il confronto poligonale misura circa 2.990 µm² di XOR fuori finestra su ciascuno dei due piani. La sola dorsale e il suo combinato con USB danno XOR nullo, pieno riferimento sotto i nuovi tratti e zero perdita sotto le piste esistenti.

Dopo il primo rifiuto, la ricerca ha mantenuto la dorsale riposata e J3.26 fissi. Su 171.981 centri a passo 5 µm nella finestra, 59 superano lo screening di rame e piazzole per un lancio rettilineo. Il refill indipendente di ciascuna posa verifica l’effetto dell’antipad senza spostare altro rame esistente. Tutti i 59 centri perdono riferimento sotto rame preesistente. Anche escludendo un disco di raggio 450 µm, la posa migliore (68,460; 2,855) mm perde fino a 262,205 µm² sotto una pista esistente. Lo screening non dimostra l’impossibilità di geometrie diverse o fuori griglia. [Geometrie provate](evidenze/screen.json) · [Oggetti prima delle 59 pose](evidenze/sweep-before.json) · [Perdite per centro e UUID](evidenze/return-screen.json)

## Classificazione della sezione

| Gruppo | Aperture del padre | Esito e causa |
|---|---:|---|
| Display | 0 | Verificato nel CAD, inclusi LCD_RESET e MOSI. Timing e ritorno elettrico restano da qualificare. |
| UART RX / TX | 2 | RX locale respinto per perdita di piano. Nella finestra il solo oggetto RX originario è J3.26. U1.Y25 è a (48,500; 23,000). Nessun oggetto TX interseca la finestra. J3.25 incontra il ramo SPI_CS0_N e U1.Y26 richiede accesso lato SoC. |
| Altra espansione | 6 | GPIO2/3 e SPI MISO/CS1 richiedono escape U1. ADDON_USB_DP/DM richiedono la coppia differenziale e il riferimento fino ai pad SoC. |
| Comandi | 4 | DEBUG_TX, RECOVERY_ADC e un gruppo RESET_N terminano su U1. L’altra apertura RESET_N coinvolge U4/POWER. |
| I²C lento | 4 | Due aperture lato U1. Lato U10.B1/A3, il replay precedente trova zero PTH nominali e zero dorsali su sei. I due accessi passivi convergono sullo stesso punto di In2. |
| Quarzo | 6 | Due aperture su U1. Quattro locali richiedono un loop compatto con carico e margine di avvio verificati. |
| Ritorni GND | 10 | Sette aperture coinvolgono U1, tre U8001. Il difetto locale GPIO0 riguarda copertura del piano sotto la pista. |
| Interfacce adiacenti | 9 | +3V3_IO, PMIC_SLEEP, PMIC_INT_N e THERMAL_SHUTDOWN coinvolgono POWER/U1. CHASSIS interessa J2/Ethernet. |

[Inventario DRC per gruppo con pad e XY](../inventario.json) · [Prove UART ai quattro terminali](../uart/server-solo-a.md) · [Dorsali I²C](../dorsale/README.md)

MEMORY risultava sospesa nel registro a `b01aa057`. La sua consegna separata registra F3 isolato senza via U3 a 286 aperture, foro–G3 di 265,389 µm e margine di 15,389 µm sul minimo CAD. Il combinato storico F3+U3 in revisione CAM è a 285. Questi sono risultati del lotto MEMORY.

## Riproduzione

Dalla radice del feature, con KiCad CLI e Python pcbnew 10.0.7, Git e Python 3, eseguire su directory vuota:

```bash
kit=hardware/phoenix-g1/migration-rk3562/review/section-peripherals/j3-rx
bash "$kit/replay.sh" "$(mktemp -d)"
```

Per il runtime isolato, `KICAD_CLI` e `KICAD_PYTHON` indicano i wrapper locali e `CAD_REPLAY_ROOT` è il percorso di quella directory visto da KiCad. Il replay estrae da Git il padre e il selettore, genera i singoli stadi e confronta byte per byte il combinato con il PCB consegnato. Il lettore dei Gerber proviene dalla revisione MEMORY `b01aa057`. Tempo trascorso dal primo DRC all’ultimo replay 0.225 h, di cui 179 s (0.050 h) per il replay finale da directory vuota. Il cronometro del replay comprende estrazione, posa CAD automatizzata, DRC, refill, reload, export, sweep e controlli. [Tempi misurati](evidenze/tempo.json)
