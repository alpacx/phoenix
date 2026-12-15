# SOC_VBUS_DET da U1.1P14 a R1506.1

Il PCB ricaricato passa da 124 a **123 aperture su 113 reti**. Si uniscono soltanto P14 e il gruppo di R1505, R1506 e C1503. I 2.008 pad conservano UUID, riferimento, numero e rete. Le partizioni dei pad assegnati passano da 409 a 408. Nessuna modifica al padre.

| Riferimento | Identità |
| --- | --- |
| Registro origin/hardware | 2b6f6f602da02e16aa1c89585b08a30f94fcc34e |
| Manifest adottato | layout-auto-124-10d184c1.json |
| SHA-256 manifest | 906fbb397838d2d4a994457c42e34420b6f087818282653ac248b6830b1c2100 |
| PCB clk-doppio | 10d184c1af4a975fab12fb5acca8d0ca4c1960f9f7715e98d89d19e1305f26c3 |
| PCB p14-divisore | 84f191442649ca5181a9f439a7eb4fb64111bcb9502855143d11b07812bcdde7 |

Dalla radice del worktree, con TMPDIR impostata e il registro disponibile

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-p14-divisore.sh

Il replay estrae input storici fissati e librerie dal registro, ricostruisce da actions.json, riempie i piani e confronta PCB, progetto, tabella e regole byte per byte. KiCad 10.0.7. Il manifest mantiene assembly_ready falso.

## Percorso e continuità

Le 53 piste nuove da 200 µm misurano 8,163469 mm su F, 11,168305 su In3 e 8,653573 su B. Totale 27,985347 mm senza i barili. Tre vie passanti da 450/200 µm, con anelli sui due strati di ciascun passaggio. [percorso.json](percorso.json) segue l'intera catena per coordinate, strato e UUID dal pad al partitore senza diramazioni. Restano i due tratti da 200 µm fra i tre passivi. Le sei serie superano l'erosione a raggio 99 µm.

Verificate le 1.086 coppie precedenti, la nuova coppia e i controlli locali e di banco, 2.665 in totale più le quattro coppie del selettore USB. [verifica.json](verifica.json) e [selector.json](selector.json) includono hash e confronti. In [drc-delta.json](drc-delta.json) le 121 firme via_dangling conservano tipo, gravità, UUID, coordinate e molteplicità. Il DRC archiviato cambia 32 marcatori di apertura vecchi con 31 nuovi. KiCad può scegliere altri oggetti come estremi della stessa partizione. Sono verificati sia il conteggio per rete sia l'insieme dei pad di ciascuna isola. Il solo calo riguarda SOC_VBUS_DET. Regole, severità, esclusioni, parità e librerie invariate.

Il taglio di ciascuna delle tre vie e di una pista per ciascuna serie ripristina le isole precedenti. Ripetendo una rimozione per ciascuno dei 56 oggetti, 51 prove ripristinano il padre. Nei cinque tratti da 131 a 199 µm le estremità vicine restano sovrapposte e la partizione del candidato rimane identica. Dopo ogni ripristino viene ricontrollata la continuità.

[inherited.json](inherited.json) comprende i 481 tagli ereditati. In 477 casi la partizione coincide con quella prevista. Negli altri quattro, su EXP_I2C_SCL, GND, VDD_LOGIC e sul ritorno PMU, il candidato trattiene un gruppo aggiuntivo. [local.json](local.json) ripete i 182 confronti locali di clk-doppio e i quattro tagli del clock eMMC, tutti con esito identico. Ripete anche le 16 prove sui terminali e i tre gruppi di interruzioni PHY.

Su 366 confronti del rame toccato, 354 hanno lo stesso esito e 12 tengono collegati più pad su GND, +3V3_PMU, PHY_TXD0, VDD_LOGIC, EXP_I2C_SCL, EXP_SPI_MOSI e THERMAL_SHUTDOWN. Per ogni taglio si ricostruiscono le connessioni native dopo la rimozione sul padre e sul candidato. La verifica impone che ciascun gruppo atteso sia incluso per intero in un gruppo osservato e che il gruppo osservato sia contenuto nella partizione integra. I casi ripetuti in più elenchi non sono guasti indipendenti. Le aperture simulate sono cancellazioni di oggetti CAD.

## Dipendenze e margini

Spostati C1601, C1606, C1615 e TP12 sul retro, con stessi valori, faccia e orientamento. [margini.json](margini.json) conserva pose precedenti e nuove, misure su film e foratura, contatti e piani. Due raccordi di massa da 300 µm fra N6 e N5 e fra K6 e K7 affiancano il ritorno di L7 ripreso da M6. La diramazione di RESET_N su In2 riduce di 119,202 µm il rame totale. Restano le due sezioni GPU in parallelo e le geometrie di EMMC_CLK, EMMC_IO_1V8, +3V3_IO, WIFI_CLK, WIFI_D1, USB_AVDD_1V8 e dei segnali DDR.

[sections.json](sections.json) riporta 1.213 sezioni, incluse tutte le 855 precedenti. [series.json](series.json) associa le piste sostituite alle azioni di ricostruzione. Residui minimi in µm oltre il requisito, con il valore più stretto fra CAD e film dove disponibili

| Controllo | Residuo |
| --- | ---: |
| Pista verso altro rame | 0,199483 |
| Anello verso altro rame | 0,199753 |
| Contatto spostato verso altro rame | 0,422775 |
| Foro verso rame | 0,081951 |
| Foro verso pad | 0,394573 |
| Foro verso foro | 199,569088 |
| Cortili | 28,110101 |
| Anello radiale oltre 100 dopo arrotondamento Excellon | 24,460659 |
| Riserva +5V_MAIN a 2 mm, tratto aac87709 | 0,206225 |
| Riserve U2 G9 e T9 | 13,619317 e 10,214246 |
| H8105 e foro a nord | 13,396714 e 13,066601 |

Le larghezze dei tratti stretti ereditati non si riducono. La lunghezza cumulata fino a 150 µm diminuisce su tutte e sei le reti EXP interessate. [budget.json](budget.json) indica lunghezze e residui per rete. Restano fra gli altri 2,483 µm su +1V1_LPDDR4, 4,273 su EXP_I2C_SCL, 6,438 su VDDA0V9_IMAGE, 12,235 su EXP_SPI_CS0_N e 14,116 su EXP_SPI_CLK. Sono limiti di variazione geometrica adottati per questo replay. I tratti PHY_TXD0, PHY_TXD1 e PHY_TXD2 cambiano di −100,144, +172,022 e +12,959 µm rispettivamente. I2C0_SDA cresce di 752,665 µm. Verificare anche la risposta di RESET_N e l'effetto sul disaccoppiamento delle tre traslazioni.

## Ritorni

Le 336 vie di massa comuni a In1 e In4 restano collegate. Sia sul PCB sia con il selettore USB, [projection.json](projection.json) e [windows.json](windows.json) verificano le proiezioni e le finestre preesistenti. Nessuna perdita di riferimento aggiunta fuori dalle aperture locali ammesse. Distanze centro-centro in mm al ritorno comune più vicino, in ordine di percorso per P14. Sono riportati anche tutti i peggioramenti precedenti.

| Rete e via | Prima | Dopo | Ritorno attuale |
| --- | ---: | ---: | --- |
| SOC_VBUS_DET 777f6443 | — | 0,905001 | c17bf6c9 |
| SOC_VBUS_DET 61db9ae6 | — | 1,954415 | 0f69bc2c |
| SOC_VBUS_DET efa5b483 | — | 1,153582 | a725a6a1 |
| EXP_SPI_CS0_N 03648d1d | 1,010367 | 1,254346 | bad51cba |
| EXP_SPI_CLK 1e7042c6 | 1,013679 | 1,127088 | 7f5ccf14 |
| RESET_N d1278210 | 1,897623 | 1,936493 | 862f19d9 |
| PMIC_SDA daa19b36 | 1,676150 | 1,827085 | 0f69bc2c |
| VCCA1V8_IMAGE eee09f13 | 1,697560 | 1,796558 | d215c491 |
| EXP_SPI_MOSI ef2d147b | 1,905645 | 1,984223 | bad51cba |

Solo il clock SPI cambia ritorno più vicino fra i sei, da bad51cba. Nel caso peggiore rimangono 15,776 µm rispetto a 2 mm. Queste distanze geometriche non qualificano l'impedenza del ritorno.

## Ipotesi elettriche e limiti

Il PCB conferma 100 kΩ 1% da +3V3_IO, 1 MΩ 1% e 100 nF a massa. Il nodo segue +3V3_IO. Un rilevamento di VBUS indipendente dal rail richiede una verifica di sistema. [route_checks.py](route_checks.py) ripete il calcolo di sensibilità di review/vbus-det-threshold-window al commit cc58c9e94f2c45c926623e7874ec67cd78aeba55, senza riutilizzarne il PCB. Ipotesi di gradino 3,135–3,465 V verso 0 V, resistori ±1,65%, soglie 2,7 e 0,8 V, 126,5 nF e 20 pF fissi. Con ±1 µA restano 49,2 e 707,6 mV. Aggiungendo per ipotesi 5 pF i limiti calcolati sono 47,425 ms in salita e 17,484 ms in discesa. Il budget a 50 ms è 6.876 pF, quello a 20 ms è negativo anche a raccordo nullo. Con ±5 µA l'asserzione non è garantita. A PHY spenta un clamp ideale a zero potrebbe ricevere fino a 35,23 µA statici.

Mancano limiti garantiti per P14, estrazione dei parassiti di piste e barili, sequenza dei rail e prova sul prototipo. Restano da qualificare con il fabbricante i residui submicrometrici, quindi SI, tempi, carico, corrente e termica. La scheda è incompleta.
