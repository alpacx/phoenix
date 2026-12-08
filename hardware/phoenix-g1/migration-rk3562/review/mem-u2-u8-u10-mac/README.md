# MEM-U2-U8-U10-MAC · Raccordo +1V1_LPDDR4

**Esito:** tre pose respinte, zero chiusure idonee e zero adottate. Il checkpoint
LCSC conserva 289 aperture. Le tre copie scendono a 288 aperture grezze e
uniscono topologicamente U2.U8 e U2.U10, ancora isolati da L403.2.
Tutte introducono corti con il fanout DDR.

## Perimetro e prove native

PCB padre LCSC SHA-256
`8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
Sole aggiunte F.Cu da 0,20 mm nella finestra x31,05–33,05, y12,66–13,49 mm.
Le estremità entrano dal bordo sud dei land esistenti, con ingombro rame a
y ≥ 12,67 mm, oltre la finestra T9. Oggetti originali, fori, regole e passivi
sono fissi. Le coordinate e gli UUID delle aggiunte si trovano nell'evidenza.

| Posa | Lunghezza | Nuove firme DRC, reload / refill | Asse coperto da In1, dopo refill | Principali ostacoli |
|---|---:|---:|---:|---|
| `south-land-edge` | 1,600 mm | +7 / +7 | 31/161 | DQ13 e DQS1N in corto, DQ10 a 0,2206 mm dal foro contro 0,2500 richiesti, ponte maschera U9 |
| `south-of-dq12` | 1,815 mm | +8 / +8 | 30/185 | Incroci DQ13 e DQS1N, corti su entrambe le vie, ponte maschera V9 |
| `south-of-dqs-via` | 2,409 mm | +18 / +18 | 101/246 | Corti DQ13, via DQS1P e land V10 DQS1N, clearance verso GND e ponti maschera V9/V10 |

Le 121 firme pregresse restano identiche per tipo, gravità, UUID e XY.
Ogni posa conserva le 917 coppie del checkpoint e passa i quattro controlli
della copia con selettore USB. Il confronto dei poligoni GND In1/In4 dà
0 mm² persi e 0 mm² guadagnati, con refill e senza. Il riferimento In1 sotto
il nuovo rame è discontinuo in tutte le pose. La resistenza del solo rame
aggiunto è stimata in 3,94 / 4,47 / 5,93 mΩ a 20 °C con 35 µm di rame.
La stima esclude contatti, diffusione di corrente nei land e qualifica PI/DDR.

## Limite geometrico e punto di ripresa

Il raccordo F.Cu deve attraversare x = 32,40 mm. Su quella sezione, i fori
DQS1N e DQS1P hanno centri a y12,90 e y13,55 mm e diametro 0,20 mm:
`15ec3ce2-697d-4a68-8f44-b299662deee7` e
`b61961b4-760e-4fbc-a117-044c4bd1af1b`.
Fra i bordi dei fori restano 0,45 mm. La regola foro-rame richiede 0,25 mm su
ciascun lato, quindi manca già 0,05 mm prima di aggiungere una pista. Le
fasce di interdizione y12,55–13,25 e y13,20–13,90 mm coprono per intero la
sezione prenotata. Una ripresa richiede una nuova delega per estendere il
corridoio, cambiare strato o riposare il fanout. La ripresa dovrà verificare
anche l'alimentazione verso L403.2 e il ritorno locale.

## Riproduzione

Dalla radice del feature, con Python di KiCad 10.0.7 ARM64 e il relativo
`kicad-cli` nel PATH:

```sh
b=hardware/phoenix-g1/migration-rk3562
lot="$b/review/mem-u2-u8-u10-mac"
out=$(mktemp -d)
PYTHONPATH="$b/../tools" python3 "$lot/replay.py" \
  "$b/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc" "$out"
```

Il replay riusa `pcbnew`, il DRC JSON di KiCad, l'inventario rame di
`make_join_checkpoint.py` e la verifica USB esistente. Il router a griglia
del progetto prefiltra gli ostacoli, mentre qui servono i PCB salvati, le
firme DRC native e una misura del varco con i fori fissi. La verifica del
refill usa `kicad-cli pcb drc --refill-zones --save-board` sulle copie,
come descritto nella [documentazione KiCad](https://docs.kicad.org/10.0/en/cli/cli.html#pcb-drc).

Due esecuzioni indipendenti riproducono gli hash dei PCB e i delta delle
violazioni. KiCad può scegliere coppie e posizioni diverse per le linee del
ratsnest. L'evidenza conserva il saldo del ratsnest e la scomparsa del marker
U8–U10, con la continuità verificata direttamente sugli oggetti.
