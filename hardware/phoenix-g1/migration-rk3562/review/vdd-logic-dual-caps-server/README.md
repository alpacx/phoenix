# VDD-LOGIC-DUAL-CAPS-SERVER

**Sospeso.** Zero chiusure ammissibili, zero adottate, zero miglioramenti di rame. Il checkpoint resta a 287 aperture su 189 reti.

La riga del lotto coincide nel registro operativo e in `origin/hardware` a `527873bbd08cfed74dd98dd4b152502332c30d24`. Il lock del lotto e `zona-L401-dual-loads` riportano `phoenix-server`, questo worktree e il padre `81d9c2cd2c399b2d1e57b8b2d5200e01cdab3a56`. Il PCB estratto coincide con lo SHA-256 del manifest C1612+R1503. Restano attivi i lock `VDD-LOGIC-C1613-L401-FCU`, `zona-C1613-sede-posteriore` e `zona-L401-uscita-frontale` del lotto sospeso, assegnati a un altro worktree. Il primo ritorno da ripristinare, C1613.2, coinvolge il raccordo protetto `42e93018-f870-488f-a7b6-9c3fdad2048d`. Il ritorno C1615.2 coinvolge `f3929179-076d-4e80-a6ed-9e921c66e494`. Il registro e i lock sono rimasti intatti.

Il DRC del padre elenca C1615.1 a (45,95, 28,50) mm e C1613.1 a (31,70, 31,50) mm come isole distinte del rail. L401.2 a (66,70, 12,50) mm alimenta C431.1, C441.1, C451.1 e R421.1. Il banco C1610/C1611/C1612/C1614 è in un gruppo distinto. Due raccordi locali alla sorgente, da soli, lascerebbero aperto il collegamento al banco di carico. La funzione di disaccoppiamento al carico richiede quel collegamento e la misura o il dimensionamento del percorso di andata e ritorno.

## Verifica riproducibile

Lo screening usa copie in memoria dei due footprint, entro 4 mm dal centro di L401.2, con proiezione dell'ingombro frontale J2 su entrambe le facce, 0,10 mm tra courtyard e 0,202 mm come filtro preliminare fra rame estraneo e pad. F.Cu e B.Cu sono ipotesi distinte. La finestra frontale già esclusa sotto J2 cade nel filtro meccanico. Sono risultate zero sedi individuali e zero coppie su ciascuna faccia. La griglia e gli ingombri fissi delimitano l'esito. Il filtro meccanico blocca prima della scelta di una sezione di rame o di un percorso di ritorno.

Dalla root, con Python di KiCad 10.0.7:

```sh
layout=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
review=hardware/phoenix-g1/migration-rk3562/review/vdd-logic-dual-caps-server
fixture=$(mktemp -d)
git archive HEAD "$layout/runs/c1612-r1503" "$layout/layout-c1612-r1503.json" |
  tar -x -C "$fixture"
for settings in '200000 90' '100000 15'; do
  python3 "$review/screen.py" "$fixture/$layout/runs/c1612-r1503/phy-joint.kicad_pcb" \
    $settings "$fixture/$layout/layout-c1612-r1503.json"
done
```

I JSON riportano tempi di calcolo e ostacoli per faccia. Le 921 coppie del manifest includono le verifiche di C1612 e R1503. Sul padre, il DRC nativo riproduce le 121 firme `via_dangling` per tipo, severità, UUID e XY e conta 287 aperture. Il comando isolato aggiunge 199 segnalazioni di libreria footprint e restituisce 44 firme di aperture diverse rispetto al DRC archiviato, a saldo invariato. Il confronto delle aperture usa il DRC archiviato per l'identificazione dei pad. I quattro controlli USB risultano dalla verifica archiviata del padre. Il replay differenziale con refill, reload e USB resta da eseguire su un eventuale candidato.

Per riprendere serve coordinare il lock dell'origine di C1613 e quotare una finestra meccanicamente libera che permetta di avvicinare il banco al percorso verso il carico. La ricollocazione di J2 o di altri componenti richiede un nuovo perimetro.
