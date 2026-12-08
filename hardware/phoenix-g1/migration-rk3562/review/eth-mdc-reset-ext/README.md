# ETH-MDC-RESET-EXT

**Sospeso.** U1.AC1–U5.13 resta aperto. Saldo 0, con 289 aperture su 189 reti. La variante di controllo ripristina PHY_RESET_N tra U5.12 e R515.2 e conserva R514.2–C515.1.

## Base e perimetro

Prenotazione `9bfe7d9f37bcb0f95521eba35e021ef817f4b1ab`, padre Git `bc5598ccb95c84e083bf2a5ef2b7e04964943d9b`. Il manifest LCSC e il PCB coincidono per SHA-256 con la consegna storica `f2e6610`. I lock del lotto e di zona concordano con il BACKLOG. La delega `2466200` conserva le riserve ETH, zona-U1-escape e zona-U5-PHY. La sola estensione F.Cu riguarda il segmento `d07609f3-aed3-43c6-b085-263dfb28f009` del reset e i raccordi strettamente necessari nella fascia prenotata.

- Manifest SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`.
- PCB padre SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.

## Verifiche sulle copie

| Prova | Nuove firme DRC | Esito |
|---|---:|---|
| Reset a x66,300 con raccordi orizzontali e stub MDC a x65,900 | 4 | Corti con +3V3_PHY e clearance insufficiente sul raccordo |
| Reset a x66,300 con raccordi a 45°, stub PHY e riposa TXD3 con stub MAC | 9 | Corti contro +3V3_PHY e TXD3, clearance fino a 0,0915 mm |
| Reset a x66,070 e stub PHY limitato a x65,750 | 1 | Clearance MDC–reset 0,1200 mm su 0,2000 mm richiesti |
| Reset a x66,070 con raccordi a 45° e senza stub | 0 | Reset continuo, nessuna chiusura MDC |

Dopo ricarica KiCad 10.0.7, tutte le prove conservano le 917 coppie pregresse, il conteggio delle aperture per rete, le 121 firme storiche per tipo, severità, UUID e posizione e i record GND su In1/In4. La copia combinata con il selettore USB conferma le 917 coppie e le quattro proprie sia sul padre sia sul reset ripristinato. Le prove sono CAD. Restano aperte le qualifiche elettrica e produttiva.

- [Hash ricaricati, DRC e continuità](verification.json)
- [Screening U1.AC1 a 25 e 10 µm](launch.json)
- [Replay del selettore USB](usb.json)

## Limite geometrico

La pista fissa +3V3_PHY su F.Cu, UUID `f8340131-9a64-4b0a-b9f7-ebd0bf201f6f`, termina a (66,900; 32,000) mm con larghezza 1,05 mm. La sua calotta esclude la mezzeria del reset entro un raggio di 0,825 mm per mantenere la clearance di 0,20 mm. La riposa del reset in F.Cu deve attraversare ogni ordinata tra 31,800 e 32,200 mm. In quella fascia la mezzeria resta al più a x66,099609 mm. U5.41 e U5.13 impediscono di portare quel passaggio a ovest di x65,600 mm entro la finestra autorizzata.

Sul bordo est del rettangolo x65,000–65,750 e y31,800–32,200 mm, la distanza dal rame del reset è sempre al più 0,249609 mm, sotto gli 0,300 mm richiesti tra il centro della pista MDC e il rame estraneo. Gli altri lati sono chiusi dai land fissi U5.41, U5.12 e U5.14. In tutto il rettangolo, la distanza dal più vicino tra U5.12 e U5.14 è al più 0,316228 mm, contro 0,425 mm richiesti per una passante Ø0,45 mm. Questo esclude il primo cambio verso In2 o In3 per la geometria PTH prevista. La strozzatura lato PHY resta anche se si libera il lancio MAC.

Sul lato U1, il padre produce zero uscite e zero siti PTH sui due passi di griglia. Rimuovendo nel solo modello i sei segmenti TXD3 già studiati, il fronte raggiunge il bordo ovest con 10 e 24 punti rispettivamente, sempre con zero siti PTH. Questa prova misura quanto si guadagna rimuovendo l'ostacolo. Il provino con TXD3 ripristinato e stub MAC verso ovest incontra corto e violazioni di clearance. Per riprendere il corridoio serve una decisione sul rame fisso +3V3_PHY presso U5 e un nuovo lancio verificato da U1.AC1.

## Riproduzione

Dalla root del repository, predisporre la copia privata. Usare KiCad 10.0.7 e il relativo Python, con `kicad-cli` nel PATH del runtime. Se KiCad gira in un ambiente isolato, usare all'interno di quell'ambiente i percorsi equivalenti alla copia privata.

```sh
E=hardware/phoenix-g1/migration-rk3562
O="$E/review/eth-mdc-reset-ext"
L="$E/experiments/phy-power-parallel"
P="$(mktemp -d)"
git archive HEAD "$L/layout-eth-cfg-ext-lcsc.json" "$L/layout-pmic-image-c468.json" \
  "$L/runs/eth-cfg-ext-lcsc" "$L/runs/pmic-image-ldo-c468" "$L/hanrun-reviewed.pretty" \
  "$E/experiments/emmc-system/system/kicad" \
  "$E/experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
  "$E/experiments/usb-current-selector" hardware/phoenix-g1/tools/drc_regression.py |
  tar -xf - -C "$P"
mkdir -p "$P/$O" "$P/$E/experiments/phy-compact-inductor/pcb"
cp "$O/"*.py "$P/$O/"
git show "f2e6610:$E/review/eth-mdc-ac1-u513-server/study.py" > "$P/$O/prior.py"
git show "db5823a:$E/review/eth-mdio-turnaround-route/study.py" > "$P/$O/historical.py"
B="$P/$L/runs/eth-cfg-ext-lcsc/phy-joint.kicad_pcb"
"$KICAD_PYTHON" "$P/$O/study.py" "$B" "$P/$L/layout-eth-cfg-ext-lcsc.json" "$P/verification.json"
"$KICAD_PYTHON" "$P/$O/launch_screen.py" "$P/$O/historical.py" "$B" "$P/launch.json"
"$KICAD_PYTHON" "$P/$O/usb_replay.py" "$P/$L" "$P/usb.json"
```
