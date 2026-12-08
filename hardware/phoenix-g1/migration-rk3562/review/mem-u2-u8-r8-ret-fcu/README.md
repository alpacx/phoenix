# MEM-U2-U8-R8-RET-FCU

**Sospeso.** U2.U8 raggiunge L403.2 nel tracciato diagnostico a ovest, che interrompe T8–U4.69. Ripristinare il ritorno GND nel corridoio provoca un incrocio o un corto. La copia di ripristino conserva R8–L403.2 e T8–U4.69, con 289 aperture su 189 reti e zero chiusure adottabili.

La prenotazione `phoenix-server` coincide nel registro operativo e in `origin/hardware` al commit `e15b990c0ae8d69ad180bc8afbed344355f855d4`. Il commit è presente anche al tip del checkout e modifica il solo registro. I lock del lotto e di `zona-U2-U8-R8-FCu` concordano sul titolare, sul worktree e sul padre CAD `0edf28ce66ba51f1edb5830e1b743b03b7f81de5`. Il manifest e il file PCB confermano SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.

## Prove

- **Ovest, GND originale.** U8 raggiunge il ramo alimentato di R8 e le aperture scendono a 288. Il DRC rileva l’incrocio con il raccordo GND di T8.
- **Ovest, GND riposato a sud e a nord.** Entrambe le prove rimettono in continuità T8–U4.69 e mantengono gli estremi e la larghezza di 0,30 mm del ritorno. Il percorso a sud va in corto sul rail. Quello a nord confligge anche con il fanout LPDDR4.
- **Est e sudovest.** Il passaggio a est confligge con l'escape DQ12_B. Quello a sudovest incontra il rame GND fisso attorno alla via da 0,60 mm a (29,82 / 11,45 mm).
- **Ovest, isolamento diagnostico.** Togliendo in copia il solo raccordo GND di T8, la deviazione da 0,20 mm chiude U8 su L403.2 con tutte le 121 firme DRC preesistenti. Si apre T8–U4.69 e il saldo torna a 289. La sezione stimata della nuova pista è 0,007 mm² assumendo rame da 35 µm. I 1,865 mm di rame aggiunto valgono circa 4,59 mΩ a 20 °C, esclusi i contributi di via, pad e rail comune.

I segmenti nuovi, incluse le estremità arrotondate, ricadono tutti nella finestra F.Cu x29,40–31,95 y10,70–12,65 mm. Il confronto dei record KiCad verifica che l'unico UUID preesistente rimosso nelle prove di riposa o di isolamento è `a94f4d0f-9e8d-4886-b32c-e1a5a05f3eac`. La via, i fori, i footprint, il fanout DDR e il rame B.Cu conservano i record originali. I piani GND In1 e In4 dopo refill e reload hanno XOR nullo, perciò mantengono la copertura di riferimento geometrica del fanout DDR preesistente. I file progetto e regole provengono dal checkpoint.

### Vincolo geometrico

La finestra impone una geometria a estremi alternati. Il pad U8 raggiunge il bordo sud con il suo alone di esclusione per il ritorno da 0,30 mm. Il rame alimentato di R8 prosegue verso il bordo nord e quello ovest, sopra il ramo di massa. Il raccordo fisso dalla via di T8 va verso ovest fino a uscire dalla finestra. A est, T8, la via DQ12_B a (31,60 / 12,25 mm) e il margine del corridoio formano una barriera al centro della pista da 0,20 mm. La distanza T8–via è 0,5154 mm. Già con clearance zero servirebbero 0,575 mm tra i centri per passare fra il pad Ø0,30 e l'annulus Ø0,45. Dal centro della via al limite est percorribile dall'asse del rail, x31,85, restano 0,25 mm a fronte di 0,325 mm di raggio combinato. Queste estensioni collegano ai bordi i quattro punti di innesto. Due percorsi sullo stesso piano fra coppie alternate devono intersecarsi. L'isolamento diagnostico rimuove proprio uno di questi percorsi e conferma quale connessione si perde.

### Ripristino

La copia finale è rigenerata dal padre e ricaricata dopo il refill. Ha lo stesso SHA-256 del PCB LCSC. Conserva 121 firme DRC per tipo, severità, UUID e XY senza violazioni aggiunte, 917 coppie di layout e quattro verifiche del selettore USB. Il candidato diagnostico, con il proprio hash in [evidence.json](evidence.json), resta un esperimento riproducibile. Due esecuzioni hanno rigenerato PCB byte-identici per tutti i coupon. Il lotto consegna zero chiusure valide.

## Riproduzione

Dalla radice del checkout, preparare una directory privata e ricopiare il checkpoint e il selettore. Il manifest del padre comune USB fornisce il percorso del PCB storico. Estrarre dal Git store i file esclusi dal checkout.

```sh
umask 077
W=$(mktemp -d)
H=hardware/phoenix-g1
E="$H/migration-rk3562/experiments"
L="$E/phy-power-parallel"
P="$H/migration-rk3562/review/mem-u2-u8-r8-ret-fcu"
M="$L/layout-pmic-image-c468.json"
O=$(git show "HEAD:$M" | python3 -c 'import json,sys; print(json.load(sys.stdin)["board"])')
mkdir -p "$W/$L/runs" "$W/$H/tools" "$W/$E/phy-compact-inductor/pcb"
cp -R "$L/runs/eth-cfg-ext-lcsc" "$W/$L/runs/"
cp "$L/layout-eth-cfg-ext-lcsc.json" "$W/$L/"
cp -R "$E/usb-current-selector" "$W/$E/"
cp "$H/tools/drc_regression.py" "$W/$H/tools/"
git archive HEAD "$M" "$L/$O" | tar -x -C "$W"
git ls-tree -r --name-only HEAD "$E" | rg '\.pretty/' |
  xargs -r git archive HEAD | tar -x -C "$W"
cp "$P/replay.py" "$W/"
```

Con il Python di KiCad 10.0.7 e `kicad-cli` della stessa versione, eseguire `python3 -B "$W/replay.py" "$W/$E" "$W/output"` dall'ambiente KiCad, con le librerie footprint standard accessibili. Su un ambiente isolato che monta la copia privata in `/work`, sostituire `$W` con `/work` negli argomenti interni. L'output contiene i coupon, i DRC temporanei e il riepilogo `evidence.json`.
