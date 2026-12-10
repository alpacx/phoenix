# MAC-UART-RESTORE-A

**Sospeso al controllo del perimetro.** Registro verificato su
`476340ca9ce999d09444a7dd1b9bc0471bb9705e`, feature padre
`9ddb5673cdf50bc10b3ccef075c98d758b27a138`, PCB C1612+R1503 SHA-256
`4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`.
I lock di sezione restano a codex-mac, quelli storici a codex-root.

Il ciclo precedente lasciava fisso tutto il rame e provava solo due
finestre locali. Il cambio proposto è rimuovere temporaneamente i soli
ostacoli indispensabili ai due lanci, tentare TX/RX fino a J3 e ripristinare
le reti disturbate. La finestra completa x47–70, y0–23,6 mm include il
fanout del lavoro attivo SECTION-STORAGE / EMMC-CMD-CLK-PAIR-A:

| Oggetto F.Cu | XY (mm) | UUID |
| --- | --- | --- |
| U1.M25, SOC_EMMC_CLK | 48,50 / 19,00 | `9de909d8-7796-4f1d-b941-becc99729a92` |
| U1.M26, EMMC_CMD | 49,00 / 19,00 | `22e92dfa-251b-4bed-a174-d9bcb20795b5` |
| R8004.1, SOC_EMMC_CLK | 49,01 / 19,00 | `f47ed0db-4190-42b5-b626-077aa7a56eca` |
| R8004.2, EMMC_CLK | 47,99 / 19,00 | `fa8f621c-6a23-4afe-ade3-83b8508320ee` |

La finestra Ethernet x35–68, y23,8–40 mm è separata nominalmente da
0,20 mm. La verifica della separazione deve includere le proiezioni fisiche
complete sui sei strati e il refill dei piani In1/In4. Per Storage manca un
perimetro quotato che delimiti i raccordi, le vie e i loro antipad per il
lotto CMD/CLK attivo. I limiti dei precedenti lotti eMMC non lo delimitano.

Vicino a Y25/Y26 il rilievo in sola lettura individua, fra gli ostacoli
da verificare, GND F.Cu `563a1c9f-4bd7-4a81-9f6b-bd4602c4a1ba`
da (49,00 / 23,50) a (49,50 / 23,50), GND B.Cu
`10046165-4fac-4562-9581-88476df22d9e` da (48,60 / 22,98) a
(48,618286 / 24,385714), e +3V58_WIFI In3
`2350ae70-185d-4248-8e2a-6651b08491d7` da (49,70 / 24,90) a
(49,70 / 19,90). Gli ultimi due oltrepassano il bordo y23,6 e il
segmento Wi-Fi non rientra nella delega. Questi sono oggetti censiti,
non un insieme minimo dimostrato. Oggetti mobili autorizzati per questa
prova: zero. Nessuna rimozione, nessun nuovo sito via qualificato,
nessun candidato separabile. Costo posa CAD: 0 ore.

SPI ha terminali U1.AE16/AE18 a y25,5, AF15 a y26,0 e AG17/AG19 a y26,5,
tutti fra x43,5 e x45,5. Ricadono nella finestra Ethernet proposta e
fuori dalla delega UART. I²C resta chiusa come prova in `eabbca64`.

[Replay del padre](restore-a-parent-replay.json) dopo refill e ricarica:
PCB byte identico, sette zone identiche, 121 firme DRC UUID/XY,
287 aperture su 189 reti, 921 coppie pregresse e quattro controlli USB.
Saldo effettivo 287→287, zero nuove chiusure e zero adozioni.

Per riaprire, quotare il fanout CMD/CLK attivo per strato e antipad,
oppure acquisire la fine scrittura Storage. Delimitare un sottocorridoio
UART disgiunto e ottenere dai titolari la delega per UUID integrali per
ogni ostacolo indispensabile, con ripristino delle continuità e dei
riferimenti. Per SPI serve un accesso U1 distinto autorizzato nel registro.
