# DQ6_B da U2.Y4 a U1.C22

**89 aperture su 83 reti, una chiusura netta rispetto a W1.** Il [candidato](phy-joint.kicad_pcb) conserva le 1.120 coppie del [padre](../w1-varco-mdc/report.md). Il [manifest](manifest.json) ne verifica 1.121. La sola fusione interessa i due gruppi di LPDDR4_DQ6_B. Le partizioni dei 2.008 pad passano da 375 a 374.

## Origine e riproduzione

- Registro origin/hardware alla revisione `61a56163584e77fac29c9ebf46ad765a433da2bb`. Il manifest `layout-auto-90-ef3e7523.json` ha SHA-256 `92e58cf9589023d6be789bf000158b7bcdd2ae62e09071e31f6418d7730e6bfd`.
- PCB di partenza `ef3e7523e7cb5ae095abf906288f0dde0c74ea2865bdf143eaa276a44b24b42b`. SHA-256 del candidato `7cf1e0c7716d24986377555542fb01fb8774e7c554a7d93fa5a6b53baa58f8b1`. Identici progetto, regole e tabella delle librerie. KiCad 10.0.7+dfsg-1.
- Dalla radice del worktree, con TMPDIR impostata e PHOENIX_REGISTRY rivolto al registro se separato, eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq6b-doppio-varco.sh`. Il [replay](../replay-dq6b-doppio-varco.sh) estrae padre, librerie e strumenti dalle revisioni fissate e applica le [modifiche](actions.json) su copia. Verifica gli hash, le partizioni e i risultati dopo il salvataggio e la ricarica.

## Percorso e dipendenze

La pista misura **29,393760 mm** di rame planare fra i pad, barilotti esclusi. I 49 tratti interni da 76,2 µm sono distribuiti fra In2, In3 e In2 in gruppi di 5, 25 e 19. Il cambio di direzione massimo sugli angoli interessati è 44,907°. Le due nuove vie passanti da 450/200 µm hanno rame funzionale e contatti su In2 e In3. La [prova del percorso](percorso.json) riporta i singoli elementi in ordine.

Il passaggio fra DQ7_A e CKE0_A richiede la riposa dei rami CPU, GPU e delle masse di C1603 e C1604. Si spostano anche C1644, TP8 e R506. Il foro di LCD_DC è a meno di 0,5 µm dall'estremo del tratto In4, con sezione verificata fino al suo centro. Il raccordo su In4 cambia direzione di meno di 0,001° a 33,1 × 20,949998 mm. Il [confronto geometrico](margini.json) copre 316 tratti, 15 vie e 9 pad. Spostate 12 vie preesistenti. Tre riduzioni agli anelli funzionali, su 6f9187b9, a6169965 e d9950abc, conservano tutti gli strati collegati.

## DRC, continuità e USB

Il [DRC nativo](drc.json) lascia 68 avvisi via_dangling e nessun errore. Il [delta per oggetto](drc-delta.json) mantiene 68 firme, senza aggiunte o spostamenti. Le due rimozioni sono sulla stessa rete DQ6_B. La [verifica KiCad](verifica.json) registra per ciascuna via UUID, posizione, geometria, pad e tratti direttamente connessi, prima e dopo.

| Via | Centro in mm | Prima su F | Dopo su F e In2 |
| --- | --- | --- | --- |
| ebd15138-8aec-41d1-b09e-d1e5ce876f36 | 28,4 × 14,2 | U2.Y4 | U2.Y4 e U1.C22 |
| d2ffed99-3181-46f9-8d1d-a21ef0e462ac | 46,9 × 14,8 | U1.C22 | U1.C22 e U2.Y4 |

Entrambe restano da 450/200 µm con gli stessi sei anelli e gli stessi contatti su F. Il [selettore USB](selector.json) ripete i quattro collegamenti USB, le 1.121 coppie e i 2261 controlli locali. Conferma le stesse due risoluzioni, le aperture per rete e le firme del candidato. Verificati i 24 record del selettore del padre e gli arrotondamenti di 1 nm dei poligoni Fab di C514 e R523.

Ciascuno dei 51 nuovi elementi DQ6_B, interrotto da solo, ripristina la partizione del padre. Ripetuti 4313 insiemi distinti di [tagli ereditati](inherited.json), 248 [interruzioni singole](touched.json) sugli oggetti ritoccati e 54 prove sulle 22 serie e sulle loro parti. I [controlli locali](local.json) includono le cuciture di massa, le alimentazioni duplicate e le due estremità separate di DQ0_B. Il [confronto dei recuperi](continuita.json) conferma U1.B11–U2.H4 e 12 delle 14 coppie dq5-dm. U1.B1–U2.E11 e U1.B2–U2.F11 rimangono aperte nella riserva G9.

## Ritorni e sezioni

Restano connesse a entrambi i piani tutte le 354 vie comuni di massa. Nessuna delle 670 distanze preesistenti aumenta. I [ritorni](return.json) delle due vie interne sono misurati rispetto alla massa comune più vicina.

| Via | GND | Distanza in mm | Residuo su 1,80 mm in µm |
| --- | --- | --- | --- |
| 660ac713 | 49dbae96 | 0,984921 | 815,079 |
| 6dd66159 | 44b7cbce | 0,575490 | 1224,510 |

Le [proiezioni](projection.json) coincidono sulle due configurazioni per 5211 oggetti e strati. In1 e In4 sono continui. La differenza fra i piani intercetta due sagome GPU già scoperte in parte. Sottraendo per ogni oggetto la propria esposizione precedente si ottengono 0 µm² aggiuntivi, anche su C1620.1 e sul tratto 17e88d0b. Tutti gli oggetti ritoccati risultano coperti fuori dalle proprie aperture. USB_TX1_N conserva il contorno anche nella prova senza linee di frattura.

Delle 5941 [sezioni verificate](sections.json), 5.513 sono ereditate. Il contatto C1603.2 conserva 249 µm di raggio, con 229 µm fino al centro di cb90a86b. Per +3V3_PHY il percorso In2 include anche 0a3f311a e a76ffeab del padre e mantiene 524 µm sui tratti continui e 523 µm nel raccordo fra assi sfalsati. Il [controllo delle riserve](guard.json) trova almeno 2,200000 mm rispetto a G9, 0,948390 mm rispetto a T9 e 12,502000 mm per gli otto tratti riservati sulla futura alimentazione. Le sei vie di alimentazione riservate restano ferme.

## Lunghezze e limiti

Il [bilancio](budget.json) applica i limiti del padre. Per ciascuna rete con rame modificato sono riportate le lunghezze totali KiCad senza barilotti. I residui sono i minimi fra le misure KiCad e le misure lungo gli assi. Un trattino indica che il padre non assegna quel margine alla rete.

| Rete | Prima in mm | Dopo in mm | Variazione in µm | Residuo incrementale in µm | Residuo cumulativo in µm |
| --- | --- | --- | --- | --- | --- |
| +1V1_LPDDR4 | 340,952945 | 340,903153 | -49,792 | — | 445,521 |
| +3V3_IO | 297,384623 | 297,383334 | -1,289 | — | 815,454 |
| DDR_RZQ | 0,912464 | 0,979110 | 66,646 | — | — |
| EMMC_D0 | 35,075446 | 35,074589 | -0,857 | 404,136 | — |
| ETH_RESET_GPIO_N | 80,964358 | 80,963592 | -0,766 | — | — |
| ETH_TXD2 | 6,534781 | 6,576531 | 41,750 | — | — |
| EXP_GPIO1 | 103,816618 | 103,874507 | 57,889 | 2370,469 | — |
| EXP_GPIO3 | 46,751175 | 46,751027 | -0,148 | 49,482 | — |
| GND | 666,972575 | 666,772310 | -200,265 | 1153,704 | — |
| LCD_BL_PWM | 16,755554 | 16,740723 | -14,831 | 78,820 | — |
| LCD_DC | 23,240149 | 23,203438 | -36,711 | — | — |
| LCD_MOSI | 34,651785 | 34,651785 | 0,000 | — | — |
| LCD_RESET_N | 24,096228 | 24,693871 | 597,643 | — | — |
| LPDDR4_CKE0_A | 25,054028 | 25,051803 | -2,225 | — | — |
| LPDDR4_DQ10_B | 29,468149 | 29,250322 | -217,827 | — | — |
| LPDDR4_DQ5_A | 40,111017 | 40,066101 | -44,916 | — | — |
| LPDDR4_DQ6_B | 0,831616 | 29,393760 | 28562,144 | — | — |
| LPDDR4_DQ7_A | 34,781466 | 34,989982 | 208,516 | — | — |
| LPDDR4_DQ9_B | 72,176284 | 72,175397 | -0,887 | — | — |
| VDD_CPU | 106,683084 | 106,655902 | -27,182 | — | 1597,075 |
| VDD_GPU | 54,673506 | 54,419024 | -254,482 | — | — |
| VDD_NPU | 67,750699 | 67,763384 | 12,685 | — | 48,661 |

DQ5_A, DQ9_B, DQ10_B e CKE0_A si accorciano. DQ7_A cresce di 208,516 µm, con 10,018 µm di margine rispetto all'obiettivo locale di 35 mm scelto per questa riposa. Il limite locale di 30 mm su DQ6_B lascia 606,240 µm. Questi due obiettivi geometrici richiedono ancora la verifica temporale dell'intero gruppo LPDDR4. Il massimo tra le svolte interessate è 44,907°.

La rete VDD_NPU cresce di 12,685 µm, con 1,315 µm residui sul limite di 14 µm per l'intervento. Il ponte da C434.1 a C1623.1 resta di 30,345105 mm con 54,895 µm su 30,4 mm. Le [stime di resistenza](electrical.json) del ponte rimangono invariate. Conservati anche i due rami GPU paralleli su F, le larghezze minime e i contatti dei condensatori. Il percorso ETH_RXD1 introdotto da W1 e il ramo PHY_RXD1 con la derivazione di configurazione sono invariati.

## Margini geometrici

I [risultati CAM](cam.json) confrontano le coordinate di progetto con i Gerber e la foratura Excellon. Valori residui minimi sugli oggetti modificati, in µm oltre la regola applicabile.

| Controllo | Residuo in µm | Oggetto |
| --- | --- | --- |
| Pista verso rame | 0,039578 | 1535f235 |
| Pista verso foro | 0,036021 | 3b63e9ed |
| Pad verso rame | 0,048083 | 4b37886c |
| Pad verso foro | 0,905000 | 836116dc |
| Anello verso rame | 0,217296 | 7c8edfd0 |
| Foro nominale verso rame | 0,469139 | cb90a86b |
| Foro esportato verso rame | 0,034049 | 9b13976e |
| Foro nominale verso pad | 0,523000 | e9e466a4 |
| Foro esportato verso pad | 0,905000 | e9e466a4 |
| Fori nominali | 125,127781 | a6169965 |
| Fori esportati | 124,783437 | 44b7cbce |
| Anello esportato oltre 100 µm | 24,311207 | cb90a86b |
| Cortili | 1,500082 | C1603 e C1644 |

Il minimo di 0,034049 µm riguarda il foro di 9b13976e su In1. I margini submicrometrici sono risultati nominali e richiedono verifica con le tolleranze del fabbricante. Restano aperte la qualifica CAM, le misure di impedenza, skew e integrità del segnale, la verifica delle correnti, delle cadute e delle temperature. Il candidato resta escluso dalla produzione.
