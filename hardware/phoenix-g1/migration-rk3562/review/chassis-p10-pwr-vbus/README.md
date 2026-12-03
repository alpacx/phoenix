# Composizione PWR, CHASSIS-P10 e shoulder VBUS

Il replay parte dalla composizione PWR/P10 `bc82ae7c8a7e1eaf1f3f5a8aaf45696667bc45ef45b171aa716316d860db6e78` e applica il solo delta geometrico VBUS del donor USB `94de18ae1486a50e8cc37344a18ae46bf847712bbb700d60c3c44b952598f6d9`. Tre UUID di pista vengono aggiornati e si aggiunge il collo da 0,50 mm verso U15. Nessuna posa o via viene importata. Il PCB in scratch rifillato e ricaricato ha SHA-256 `caa47a4070fc4df3a657b366643086547f7de85ae94e68b13e292a3d28040ffc`.

Il DRC nativo e quello della copia combinata col selettore conservano le 121 firme per tipo, severità, oggetto e coordinate. Restano 287 aperture su 188 reti. Passano tutte le 919 coppie layout e le quattro coppie USB. Il confronto delle partizioni delle piazzole non rileva variazioni rispetto a PWR/P10. Le cinque quantità del rapporto di preservazione e il delta puntuale del rame sono in `evidence.json`. In1 e In4 sono poligonalmente identici a quelli di PWR/P10.

I quattro tagli diagnostici riproducono gli esiti del donor sulle due banche U24 e sul ramo U15.3/4. Il taglio della sola sezione larga U15 mantiene la continuità con C1902.1, mentre il taglio di entrambe le sezioni apre il ramo lasciando uniti U15.3 e U15.4. Il bypass analogico U4.44–C414.1 e P10–SHIELD0 restano connessi in tutti i tagli.

## Studio locale SHIELD1

La ricerca geometrica su rame fisso individua un percorso senza vie da P10, già unito a SHIELD0, fino a SHIELD1 su B.Cu. La soluzione sulla griglia da 25 µm ha pista da 0,20 mm e asse di 12,809 mm. Le prove a 0,225–0,40 mm sulla stessa griglia non trovano continuità. Le prove frontali sulla griglia da 50 µm non trovano continuità.

Il percorso posteriore passa a 0,203001 mm da J2.P4 e J2.P6, appartenenti a coppie MDI ancora aperte. Le intersezioni conservative con i pad di estremità sono 0,001621 e 0,001632 mm². La proiezione GND In4 copre 2,507608 mm² di 2,589408 mm² di pista. Questi margini descrivono una possibilità geometrica stretta dalla quale partire per riprogettare i contatti e coordinare MDI, il riferimento e la decisione sullo chassis. La prova non scrive rame di SHIELD1 su alcun PCB e non ha un DRC nativo di adozione.

## Riproduzione

Usare `compose.py` del rapporto `chassis-p10-pwr-composition` per ricostruire il replay PWR/P10 in `$base`. Impostare `$usb_variant` al checkpoint VBUS shoulder e `$K` al Python di KiCad.

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
R=hardware/phoenix-g1/migration-rk3562/review/chassis-p10-pwr-vbus
T=hardware/phoenix-g1/tools
export PYTHONPATH="$PWD/$T"
scratch=$(mktemp -d)
"$K" -B "$R/compose_vbus.py" "$base" "$E/phy-power-parallel/layout-eth-cfg-ext.json" \
  "$usb_variant" "$scratch/native"
"$K" -B "$E/usb-current-selector/verify_layout_delta.py" "$scratch/native/checkpoint.json" \
  --output "$scratch/native/usb.json"
"$K" -B "$T/route_open_join.py" "$scratch/native/phy-joint.kicad_pcb" "$scratch/unused.kicad_pcb" \
  --a J2.SHIELD0 --b J2.SHIELD1 --width .2 --layers B --grid .025 --margin 3.5 --dry \
  > "$scratch/route.json"
"$K" -B "$R/shield_geometry.py" "$scratch/native/phy-joint.kicad_pcb" "$scratch/route.json"
```

Le prove non aggiornano i PCB sorgenti. Nessuna delle copie è adottata.
