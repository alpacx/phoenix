# MEM-U2-D8-IN2-FEED

## Verifica della prenotazione

Il worktree del lotto è su `feature/mem-u2-d8-in2-feed` al commit
`eaea1001ee4ec0d4db20dacdc7e83d64423cafb4`, coincidente con
il riferimento locale `origin/hardware`. Il genitore e il commit del worktree
operativo `hardware` coincidono con `3ac8008721cec0ce97996572baec3be3c37cfa69`.
I lock `MEM-U2-D8-IN2-FEED` e `zona-U2-D8-feed-In2` corrispondono al
worktree del lotto, al commit padre e al perimetro richiesto. Le finestre
riservate a B5–D5 e G9 sono esterne al rettangolo del lotto.

La riga «In lavorazione» è presente nel commit di prenotazione. Al controllo
mancava nella copia operativa del BACKLOG sul worktree `hardware`. La
procedura del BACKLOG richiede che il supervisore confermi la registrazione
in quel worktree prima della posa. Il punto di ripresa è quella conferma.

## Checkpoint e saldo

SHA-256 del PCB LCSC verificato su disco:
`8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
Le evidenze salvate nel checkpoint riportano 289 aperture su 189 reti,
121 firme `via_dangling`, 917 coppie di layout e quattro verifiche USB.
Sono risultati del padre. Il lotto è rimasto al controllo di avvio, con
zero chiusure candidate e zero adottate. Restano da verificare su una
copia privata U2.D8–L403.2, la deviazione e la continuità +1V8_SYS,
i margini della PTH, i ritorni DDR e le regressioni dopo refill e reload.
U2.F8 è riservato al suo corridoio.

## Riproduzione

Dalla radice del worktree del lotto. Per il registro operativo usare il
percorso del worktree `hardware` restituito dal primo comando.

```sh
git worktree list
git rev-parse HEAD^ origin/hardware
p=hardware/phoenix-g1/migration-rk3562
git show "HEAD:$p/BACKLOG.md" | rg -n '^\| MEM-U2-D8-IN2-FEED \|'
rg -n '^\| MEM-U2-D8-IN2-FEED \|' "/percorso/worktree-hardware/$p/BACKLOG.md"
sha256sum "$p/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/phy-joint.kicad_pcb"
```
