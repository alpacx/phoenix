SOSPESO
C1612.1–C1610.1 e il nuovo ritorno C1612.2–GND restano da realizzare. Verificati hash, lock e prove salvate del padre. Zero chiusure, 289 aperture.

- Il padre Git `ab8873555671` e il PCB LCSC `8718a38e` coincidono con la prenotazione. I due lock appartengono a `phoenix-server` e indicano il worktree della feature.
- La prenotazione compare nella feature e nel riferimento locale `origin/hardware`, ma manca nel registro operativo su disco del worktree `hardware`. Il BACKLOG richiede quel riscontro prima di intervenire sul rame. La ripresa dipende dal riallineamento del registro da parte del supervisore.
- Le prove archiviate del padre riportano 121 firme DRC, 917 coppie di continuità e quattro verifiche USB. Restano da eseguire le prove di posa e i controlli sul candidato dopo refill e ricaricamento.

L’unica modifica locale è il [verbale riproducibile di verifica e ripresa](/home/francesco/.local/state/phoenix-queue/jobs/feature/vdd-logic-c1612-riposa-bcu/hardware/phoenix-g1/migration-rk3562/review/vdd-logic-c1612-riposa-bcu/README.md).