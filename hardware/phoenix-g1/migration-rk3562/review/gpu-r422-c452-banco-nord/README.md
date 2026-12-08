# GPU-R422-C452-BANCO-NORD — sospeso

**Saldo del lotto: zero chiusure ammissibili.** Nelle due copie di prova, R422.1 e C452.1 raggiungono C432.1 e C442.1 sul segmento `b587ba7d-91f5-4aaa-8ab1-4cd392a63a49`. Entrambe le coppie della compensazione risultano continue. Il conteggio grezzo scende da 289 a 288 aperture su 189 reti. Entrambe le pose sono respinte per corti VDD_GPU–VDD_GPU_COM e interferenze dei courtyard di R422 e C452 con C442.

Il commit padre della prenotazione è `8894f646dd60b08faecc04e5af59b19eda833a2b`. Il manifest LCSC e il PCB padre concordano sullo SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il controllo nativo ripete il refill sul padre e riproduce lo stesso hash, 289 aperture e 121 firme DRC.

| Posa | R422 / C452, coordinate in mm | DRC dopo refill, salvataggio e reload | SHA-256 della copia respinta |
|---|---|---|---|
| Est, pad 1 a est | x 73,68; y 5,19 / 6,37; 180° | 121 firme conservate e 5 nuove violazioni | `f7c9f422a486380971b5068089eb8fe9d8c3ede4a43a3e89d807debc45d93cb0` |
| Ovest, pad 1 a ovest | x 73,72; y 5,19 / 6,37; 0° | 121 firme conservate e 7 nuove violazioni | `a7dfac300b623d1bfda38b7a982eabd042417edad67fa39630cb825396e03c3c` |

Per entrambe le pose il [delta verificato](verification.json) inventaria 33 segmenti e 4 vie rimossi. Sul padre, le due isole interessate includono esattamente i pad della compensazione sulle rispettive reti. La ricostruzione aggiunge tre segmenti su F.Cu, senza fori. Le due piste tra i pad omologhi misurano circa 1,180 mm ciascuna a 0,25 mm di larghezza. La derivazione al tronco misura 0,280 mm a 0,50 mm. Il confronto testuale del PCB ricaricato consente soltanto le due impronte spostate, le primitive inventariate e il riempimento delle zone.

- **Continuità.** Ogni copia conserva le 917 coppie del padre e supera le due nuove verifiche verso il banco. La copia combinata con il selettore supera 919 verifiche del layout e quattro verifiche USB. Le firme DRC sono confrontate per tipo, severità, UUID e XY. L'esito USB riguarda il delta rispetto alla copia di prova, che conserva i propri errori DRC.
- **Ritorni e J3.** I gruppi GND di C432.2 e C442.2 coincidono con quelli del padre. In1 e In4 guadagnano ciascuno circa 2,289 mm² al refill, con perdite calcolate inferiori a 1 µm². Le due pose restano fuori dal courtyard fisso di J3, che è più ampio della proiezione del corpo riportata nello [studio degli ingombri](../mech-connector-envelopes/README.md).
- **Aperture residue.** VDD_GPU_COM verso U4.8 e VDD_GPU verso L402.2 restano aperte nelle due copie. Il corto sul tronco impedisce di qualificare un accesso da questa posa verso U4.8. La qualifica elettrica e produttiva rimane aperta.

## Vincolo di piazzamento

La finestra x72,7–76,4 e y4,65–7,25 mm è stata trattata come limite dei courtyard dei due componenti. Il courtyard rettangolare di C442 occupa la finestra da x74,30 verso est fra y5,02 e 6,98 mm. [packing.py](packing.py) verifica se i due courtyard possono essere contenuti nel resto della finestra anche con rotazioni arbitrarie. Arrotonda l'angolo a passi di 2° e la quota y a passi di 0,02 mm, lasciando x continuo. Per rendere il test conservativo, riduce ogni semilato di 0,030 mm. Il margine supera la somma del massimo spostamento di arrotondamento in y e della rotazione del vertice più lontano. Ogni posa reale valida conterrebbe quindi una delle pose arrotondate ridotte. Per ciascuna coppia di angoli e quote y, il test considera gli estremi della distanza orizzontale ammessa e confronta le proiezioni sui quattro assi di separazione. Nessuna delle 904.488 coppie dei rettangoli ridotti è separabile. La ripresa richiede una finestra di piazzamento diversa o il coordinamento del vincolo su C442.

## Riproduzione

Dalla radice del checkout, estrarre gli input in una copia privata con KiCad 10.0.7 e il relativo Python disponibili. Lo script usa il progetto, le regole e le librerie del padre e dell'esperimento USB. Il launcher chroot ARM64 già disponibile sul server può mappare la copia privata su `/tmp` nel runtime.

```sh
umask 077
T=$(mktemp -d /tmp/phoenix-gpu-replay.XXXXXX)
H=hardware/phoenix-g1/migration-rk3562
E=$H/experiments
L=$E/phy-power-parallel
O=$H/review/gpu-r422-c452-banco-nord
git archive 7d06a6a5397ad04a7eed64411acede54d2eedd53 \
  "$L/runs/eth-cfg-ext-lcsc" "$L/layout-eth-cfg-ext-lcsc.json" \
  "$L/hanrun-reviewed.pretty" "$L/layout-pmic-image-c468.json" \
  "$L/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb" \
  "$E/phy-compact-inductor/Phoenix_Compact.pretty" "$E/emmc-system/system/kicad" \
  "$E/usb-current-selector" hardware/phoenix-g1/tools/drc_regression.py \
  hardware/phoenix-g1/tools/test_drc_regression.py | tar -x -C "$T"
mkdir -p "$T/$E/phy-compact-inductor/pcb"
cp "$O/"*.py "$T/"
# Con il Python nativo di KiCad e kicad-cli nel PATH
python3 -B "$T/replay.py" "$T" "$T/verification.json"
cmp "$O/verification.json" "$T/verification.json"
```

Per il launcher chroot, eseguire il comando Python con gli argomenti `/tmp/replay.py /tmp /tmp/verification.json` nel runtime. Il replay verifica gli hash attesi delle due copie e include i tre test del comparatore DRC.
