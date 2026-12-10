SOSPESO  
U8001.K5–R8003.2 ripristinata e verificata. U8001.M6–R8004.2 resta aperta. **0 nuove chiusure su copia, 0 adottate.**

Le quattro ripose di RESET_N su In2 sono state respinte. Le due corrette lasciano **240,685 µm** tra il nuovo tronco e la corona prevista per M6, oltre i 225 µm richiesti. Il blocco è il ramo fisso EMMC_3V3, che attraversa la finestra autorizzata. Per aggirarne la via mancano almeno **425 µm**. La PTH di M6 è rimasta virtuale.

Il taglio ha interrotto soltanto K5–R8003.2, portando le aperture da 287 a 288. Il ripristino ha ricostruito il padre byte per byte. Dopo refill e reload, il combinato C8001 + USB conserva **287 aperture su 189 reti, 121 firme DRC identiche per UUID e XY, 921 coppie pregresse e 4 verifiche USB**. Entrambi i replay hanno prodotto lo stesso PCB. Le 19 aperture STORAGE sono classificate nel rapporto. Tempo CAD trascorso **0,14 h**.

| PCB | SHA-256 |
|---|---|
| Padre e copia ripristinata | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| Combinato verificato | `7bbade4a5d0a87b1b085b2b1382171df4645a76dc0258a88d828a00fdbc0e9dd` |

Le modifiche sono locali al lotto STORAGE. Il PCB adottato, il registro, i lock e la revisione CAM di MEMORY sono intatti. [Rapporto e riproduzione](hardware/phoenix-g1/migration-rk3562/review/section-storage/reset-in2/README.md) · [PCB combinato](hardware/phoenix-g1/migration-rk3562/review/section-storage/reset-in2/combined.kicad_pcb) · [Evidenze A/B](hardware/phoenix-g1/migration-rk3562/review/section-storage/reset-in2/reset-in2.json)