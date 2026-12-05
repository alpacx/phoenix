# DFM-U5-EP41-CAP-PLANARITY

Per U5.41 proporre al fabbricante **−8 µm di depressione massima e +8 µm di rilievo massimo**, con obiettivo **0 µm**, riferiti alla superficie finita del pad GND sul fronte. Il limite viene da un budget di screening scelto per il lotto pari al 10% del volume locale sotto stencil da almeno 80 µm. Il rilievo positivo è accettabile solo se l’assemblatore conferma la tenuta della stampa e la quota di posa fino al valore proposto. Per un processo che esige una superficie senza rilievi, usare **+0 µm** come limite geometrico superiore. Lo spessore di riferimento di 100 µm è un’ipotesi di calcolo. L’apertura CAD resta quella del checkpoint.

## Geometria verificata

Finestra x60–66 e y28–34 mm. U5.41 è una piazzola GND quadrata di 3,60 × 3,60 mm centrata a (63,00; 31,00), con apertura F.Mask e F.Paste di pari misura. Area nominale 12,96 mm². La via passante GND a (63,70; 31,00) ha land da 0,55 mm su F.Cu e B.Cu, foro PTH da 0,30 mm, anello radiale da 0,125 mm e margine minimo di 0,825 mm dal bordo dell’apertura. KiCad salva la via con riempimento e ricopertura e verifica la continuità fra via e pad. Il Gerber F.Mask apre il pad in tutta la sua estensione e il Gerber F.Paste include la ricopertura all’interno dell’unica apertura. Nel drill Excellon il punto è assegnato all’utensile PTH T3 da 0,300 mm. I file CAM usano il segno opposto per y rispetto al PCB.

| Oggetto | UUID |
|---|---|
| U5.41 | `5b133c03-ce04-49aa-bf82-19339991d435` |
| Via GND | `daaf8f3c-10ad-4f07-b86b-128b39baf0d3` |

## Modello e limiti

Il modello applica una quota uniforme con segno *h* al disco di diametro 0,55 mm, cioè all’intera impronta del land della via. L’area interessata è 0,237583 mm². Il solo foro misura 0,070686 mm² ed è riempito nel caso studiato. La stima utilizza il disco maggiore per coprire un difetto che si estenda a tutta la ricopertura.

- **Depressione.** Il volume geometrico aggiuntivo della cavità vale area del disco × profondità. Il modello lo addebita interamente al volume di pasta utile sopra il datum del pad, assumendo che la pasta riempia la cavità e vi resti.
- **Rilievo.** Il disco sottrae lo stesso volume dal deposito geometrico a quota superiore dello stencil fissa. Il volume sottratto è pasta spostata, con esito di stampa da verificare. L’apertura include tutto il disco e il bordo dello stencil è lontano almeno 0,825 mm dalla ricopertura.
- **Appoggio.** Fuori dal disco restano 12,722417 mm² a quota nominale, il **98,1668%** dell’area del pad per entrambi i segni. A quota zero resta il 100%. Questa è l’area geometrica residua a quota nominale. L’appoggio effettivo del package dipende anche dalla quota di posa, dalla stampa e dalla rifusione. Un rilievo può diventare un punto alto rigido se la giunzione collassa fino a quella quota.

La matrice usa stencil da 80, 100, 120 e 150 µm e quote da −30 a +30 µm. Il volume ideale a 100 µm è 1,296 mm³. La colonna percentuale locale è `100 × |h| / spessore` e la colonna globale divide il volume perso per il volume nominale di tutta l’apertura. Applicando il budget locale del 10%, il limite calcolato è 8, 10, 12 o 15 µm rispettivamente a 80, 100, 120 o 150 µm. Il limite comune è quindi 8 µm.

| Quota della ricopertura | Volume trattenuto o spostato | Perdita sul pad a 80 µm | Scostamento locale a 80 µm |
|---|---:|---:|---:|
| 0 µm | 0 mm³ | 0% | 0% |
| −8 / +8 µm | 0,001901 mm³ | 0,1833% | 10% |
| −15 / +15 µm | 0,003564 mm³ | 0,3437% | 18,75% |
| −30 / +30 µm | 0,007127 mm³ | 0,6875% | 37,50% |

**Fabbricante.** Quotare il massimo e il minimo sulla ricopertura finita, rispetto al piano stimato sul rame finito circostante entro U5.41, fuori dal disco Ø0,55 mm e lontano dai bordi del pad. Acquisire una mappa profilometrica centrata a (63,70; 31,00), con almeno due profili ortogonali attraverso il centro. Concordare risoluzione e incertezza della misura rispetto al limite di 8 µm.

**Assemblatore.** Confermare il budget del 10% e lo spessore effettivo dello stencil mantenendo l’apertura CAD. Validare il limite positivo con un coupon che riproduca il pad e la via, confrontando deposito SPI e quota di posa a ricopertura piana, depressa e in rilievo. Verificare anche la giunzione dopo rifusione. L’apertura integrale F.Paste è specifica di questo checkpoint. L’approvazione dello stencil e i criteri di vuoti restano della qualifica specifica U5. [Contesto generale QFN/SON di Texas Instruments](https://www.ti.com/lit/an/slua271c/slua271c.pdf)

## Riproduzione

Dalla radice del repository con KiCad CLI e Python pcbnew 10.0.7. Copiare in una directory privata del progetto di prova il run LCSC con `.kicad_pro`, `.kicad_dru` e librerie risolte, più le dipendenze del verificatore USB. Mantenere i percorsi relativi in `experiments/`. Nel solo `fp-lib-table` privato del selettore, sostituire il prefisso assoluto storico fino a `phy-compact-inductor/pcb` con la directory corrispondente della copia. Eseguire i comandi seguenti dalla radice della copia privata, usando un percorso assoluto per `T`.

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
L="$E/phy-power-parallel"
P="$L/runs/eth-cfg-ext-lcsc/phy-joint.kicad_pcb"
mkdir -p "$T/cam"
kicad-cli pcb drc --format json -o "$T/drc.json" "$P"
kicad-cli pcb export gerbers -l F.Cu,F.Mask,F.Paste,B.Cu -o "$T/cam/" "$P"
kicad-cli pcb export drill -o "$T/cam/" "$P"
python3 -B "$E/usb-current-selector/verify_layout_delta.py" \
  "$L/layout-eth-cfg-ext-lcsc.json" --output "$T/usb.json"
python3 -B - "$P" <<'PY'
import sys
import pcbnew
board = pcbnew.LoadBoard(sys.argv[1])
board.BuildConnectivity()
pad = board.FindFootprintByReference("U5").FindPadByNumber("41")
assert pad.GetNetname() == "GND"
assert any(item.m_Uuid.AsString() == "daaf8f3c-10ad-4f07-b86b-128b39baf0d3"
           for item in board.GetConnectivity().GetConnectedItems(pad))
PY
```

Dalla radice del worktree del lotto, con i report temporanei appena prodotti:

```sh
D=hardware/phoenix-g1/migration-rk3562/review/dfm-u5-ep41-cap-planarity
python3 "$D/analyze.py" "$T/cam" "$T/drc.json" "$T/usb.json" "$D"
```

La prenotazione `697514842fd0799adae6a5a1cd1045b92b82fd7b` e il lock del lotto corrispondono alla base `a2d6ba07a9261b16257e7b2741b13673d843b86f`. Gli hash SHA-256 del manifest, del PCB LCSC e del suo predecessore sono in [geometry.json](geometry.json). Il DRC nativo conferma 121 firme `via_dangling` per tipo, severità, UUID e coordinate. Restano 289 aperture su 189 reti con conteggi identici per rete. Il DRC sceglie 81 coppie di estremi diverse per le linee di collegamento aperte rispetto al report salvato. Il verificatore USB ha riprodotto il report adottato con 917 coppie layout e 4 del selettore, senza nuove firme. Chiusure nette 0. Le 60 combinazioni sono in [sweep.csv](sweep.csv). Restano da verificare con fabbricante e assemblatore la capacità di processo, il deposito reale e il giunto rifuso.
