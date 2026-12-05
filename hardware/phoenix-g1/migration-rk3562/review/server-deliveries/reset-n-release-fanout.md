PRONTO
Analizzati U1.1P12, U4.67 e il ramo U16.2–TP9.1 sul checkpoint LCSC. Confermate due aperture RESET_N e zero chiusure CAD. La topologia attuale supera il limite di pendenza di U16.

- Con C411 montato e senza sonda, il fronte nominale attraversa la banda di ingresso di U16 a circa **597.517 ns/V**, contro il massimo di **10 ns/V**. Il budget aggiuntivo è **0 pF per entrambi i raccordi**. [Specifiche TI](https://www.ti.com/lit/ds/symlink/sn74lvc1g04.pdf#page=5)
- Il rapporto confronta due carichi sonda, il clamp tardivo e due ipotesi di condizionamento di U16. I margini di avvio del SoC restano condizionati alle soglie nPOR, alla durata minima del reset e ai tempi di validità dei rail. [Rapporto](/home/francesco/.local/state/phoenix-queue/jobs/feature/reset-n-release-fanout/hardware/phoenix-g1/migration-rk3562/review/reset-n-release-fanout/README.md)
- Verificati hash, pad, UUID e aperture. Il replay Python ha riprodotto il JSON byte per byte. Le 121 firme DRC e le 917+4 verifiche di continuità provengono dal checkpoint archiviato. KiCad non era disponibile per un nuovo DRC nativo. [Evidenze](/home/francesco/.local/state/phoenix-queue/jobs/feature/reset-n-release-fanout/hardware/phoenix-g1/migration-rk3562/review/reset-n-release-fanout/evidence.json)

Consegna locale in `review/reset-n-release-fanout/`. PCB adottato, registro e lock intatti. Nessun commit o push.