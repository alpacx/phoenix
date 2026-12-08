# MEM-U2-D8-IN2-FEED

## Presa in carico

Il controllo iniziale salvato in `6c575ec1b169befc72b921f3c0eeba1d0bc9bd3c` si era fermato prima della posa. Alla ripresa, la riga «In lavorazione» concorda fra il BACKLOG del worktree operativo `hardware` e il suo `origin/hardware` a `d2d9a08a91bfbc2fc86987d9968c7f6e5ba3e848`. Titolare `phoenix-server`, ramo `feature/mem-u2-d8-in2-feed`. I due lock, `MEM-U2-D8-IN2-FEED` e `zona-U2-D8-feed-In2`, indicano lo stesso worktree, perimetro e padre `3ac8008721cec0ce97996572baec3be3c37cfa69`. Le finestre B5–D5 e G9 restano esterne.

Il [manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) identifica il PCB di ingresso con SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il DRC nativo del padre ha 289 aperture e 121 firme coincidenti per UUID e XY con il risultato pubblicato.

## Esito

La finestra della PTH da 0,45/0,20 mm è ostruita anche lasciando libero di deviare il segmento posteriore mobile. Alla posa nominale, la PTH misura 0,1700 mm dal tratto GND frontale `fa60df48-8729-4788-951b-e39adcc40ccd` e 0,1254 mm da C2307.1 sul retro, a fronte di 0,2000 mm richiesti. Il raccordo In2 al tronco x30,30 mm raggiunge L403.2 nelle prove di continuità, con 288 aperture grezze. Le pose che chiudono D8 introducono tutte violazioni. Zero chiusure ammissibili e zero adottate. Il saldo del checkpoint resta 289 aperture su 189 reti.

La deviazione a x30,27 mm, provata anche separatamente, conserva gli estremi del percorso C2306.1–C2307.1 e la larghezza di 0,50 mm. Le code del tratto originale in corrispondenza degli estremi conservano la stessa geometria. La sola deviazione passa il DRC differenziale e lascia D8 aperto. U2.F8 rimane nel suo corridoio.

La ricerca sulla PTH copre i centri compatibili con l’antipad da 0,425 mm di raggio nella finestra autorizzata. Usa poligoni inscritti, esclude il tratto B.Cu mobile e i riempimenti, e ammette l’intersezione dell’anello con D8 purché il foro resti fuori dal land. Il minimo delle distanze con segno è limitato superiormente dal valore al centro di griglia più 3,536 µm, la massima distanza da un punto della maglia a 5 µm. Il [rapporto](evidence.json) registra il limite risultante, le firme DRC, i margini per strato, le verifiche di continuità e il confronto con i riempimenti GND dopo salvataggio, refill e reload. I margini verso rame discreto e i campioni dei riferimenti DDR sono verifiche geometriche CAD. Resta aperta la qualifica elettrica e produttiva.

| Prova | Aperture dopo refill e reload | Nuove violazioni DRC |
| --- | ---: | ---: |
| PTH nominale, retro originale | 288 | 2 |
| PTH nominale, deviazione a x30,25 mm | 288 | 6 |
| PTH nominale, deviazione a x30,27 mm | 288 | 5 |
| PTH a (30,86; 4,14), deviazione a x30,27 mm | 288 | 5 |
| PTH a (30,95; 4,10), deviazione a x30,27 mm | 288 | 3 |
| Sola deviazione a x30,27 mm | 289 | 0 |

Tutte le prove conservano le 121 firme e passano 917 coppie pregresse più quattro del selettore USB sulla copia combinata ricaricata. Il controllo dei collegamenti raggruppati per rete conferma C2306.1–C2307.1. L'isolamento geometrico va letto dai margini e dal DRC. In particolare, la posa diretta ha una sovrapposizione di 0,040 mm fra la proiezione del foro e il tratto B.Cu originale nel modello geometrico.

La scansione produce zero centri ammissibili su 26.887 e un limite superiore di −6,463 µm nel dominio continuo del modello. In1 e In4 mantengono un poligono con riempimento identico nella prova con la sola deviazione. Con la PTH, ogni piano mantiene un poligono e varia di 0,565–0,591 mm². Nei campioni locali sotto i tratti preesistenti, le perdite di copertura rilevate riguardano il tronco +1V1_LPDDR4 in prossimità del proprio antipad e, con il retro originale, il tratto +1V8_SYS. Nella posa (30,95; 4,10) quattro campioni del tronco sono oltre il raggio nominale dell’antipad. I risultati geometrici motivano lo scarto insieme alle violazioni DRC.

## Riproduzione

Dalla radice del worktree, in un ambiente con Python KiCad 10.0.7 e `kicad-cli` della stessa versione. Usare un albero privato completo dei file del progetto acceduti dal replay. `git archive` ripristina anche gli esperimenti storici eventualmente assenti dal checkout.

```sh
P=hardware/phoenix-g1/migration-rk3562
E="$P/experiments"
W=$(mktemp -d)
git archive HEAD "$E/emmc-system/system/kicad" "$E/phy-compact-inductor" \
  "$E/usb-current-selector" "$E/phy-power-parallel/hanrun-reviewed.pretty" \
  "$E/phy-power-parallel/layout-pmic-image-c468.json" \
  "$E/phy-power-parallel/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb" \
  hardware/phoenix-g1/tools | tar -xf - -C "$W"
mkdir -p "$W/$E/phy-power-parallel/runs"
cp -R "$E/phy-power-parallel/runs/eth-cfg-ext-lcsc" "$W/$E/phy-power-parallel/runs/"
cp "$E/phy-power-parallel/layout-eth-cfg-ext-lcsc.json" "$W/$E/phy-power-parallel/"
"$KICAD_PYTHON" -B "$P/review/mem-u2-d8-in2-feed/replay.py" \
  "$W/$E" "$W/replay" --cli "$KICAD_CLI"
```

Gli UUID aggiunti sono deterministici. Il replay scrive i PCB di prova, i DRC, le copie per il selettore USB e `evidence.json` nella directory di uscita privata.
