# SECTION-ETHERNET

**SOSPESO.** Sul checkpoint C1612 + R1503 il DRC fresco trova 40 aperture su 30 reti Ethernet e due aperture CHASSIS su J2. Le aperture complessive restano 287 su 189 reti. Chiusure su copia privata **0**, adottate **0**. Il PCB privato dopo refill coincide byte per byte con il padre. Il replay con il selettore USB è un controllo separato. Il lotto consegna inventario e prove di blocco.

## Presa in carico

Il BACKLOG operativo e `origin/hardware` coincidono al commit pubblicato `d58ae00d82fba4075fb081b37c9e76901c53d155`. I lock `SECTION-ETHERNET` e `zona-sezione-ETHERNET` indicano `phoenix-server`, questo worktree e il padre `d59143dbc03ec164d9455e8d73c7e58e1ffa534e`. In questo checkout HEAD include già la riga di prenotazione. Il solo delta rispetto al padre Git riguarda il BACKLOG. Manifest SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. PCB SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`.

I lock `ETH`, `zona-U5-PHY` e `zona-U1-escape` restano a `codex-root` e coprono U1, U5, passivi, induttore e corridoio su tutti gli strati. L'assenza del worktree storico sul server lascia intatta la prenotazione. La delega di `2466200` copre MDC U1.AC1–U5.13 con fanout e strati circoscritti. L'estensione registrata copre il tratto di reset F.Cu fino a x66,300 mm. Le riserve IO, PWR, USB e meccaniche restano in vigore. Per i gruppi che richiedono modifiche ulteriori nelle zone U1/U5 serve coordinamento esplicito sul rame e sui fori coinvolti.

## Disposizione dei gruppi

| Gruppo | Aperture | Esito |
| --- | ---: | --- |
| RGMII TX | 9 | Bloccato. I lanci MAC coperti da `zona-U1-escape` coinvolgono U1.AA2, AA3 e AB3. I sei rami PHY arrivano a U5.15–20 nella sede riservata. La prova storica `rejected-304-phy-u5-escape.json` ha già escluso il recupero con deviazioni e passivi isolati nelle finestre esplorate. Serve una riposa coordinata di fanout, passivi e ritorni, seguita dalla verifica di skew del bus. |
| RGMII RX | 7 | Bloccato. Rami MAC verso U1.U2, V2, W1–W3, Y3 e ramo U5.22–R510.2 nelle riserve U1/U5. Serve un corridoio di gruppo che riagganci i resistori serie con riferimento continuo. |
| RGMII RX e strap | 3 | Bloccato. U5.25 verso il gruppo R507.2/R526.1 e U5.26 verso R511.2 e R523.1 richiedono accesso alla sede PHY protetta. Va preservata la polarizzazione al reset insieme a terminazione, vie e ritorni. |
| MDC/MDIO | 3 | Bloccato. Due passi di griglia e due ipotesi sul padre corrente documentati sotto. MDIO U1.AC2–R514.1–U5.14 richiede anche il coordinamento del pull-up e del turnaround. |
| Reset | 1 | Bloccato il ramo U1.T2–R515.1, che attraversa le riserve U1 e PHY. Verificata la continuità del ramo locale U5.12–R515.2. L'estensione MDC riguarda solo la riposa di quel ramo locale. |
| Polarizzazione RSET | 1 | Bloccato U5.39–R513.1. Lancio dal PHY verso il passivo nella zona riservata. Riapertura con autorizzazione alla disposizione locale e verifica del suo ritorno. |
| MDI0 | 4 | Bloccato. U5.1/2–U22.1/2–J2.P2/P3. Il modello storico preferisce il clamp in linea. Il ramo PHY ricade nella riserva e la geometria d'impedenza dipende dalla scelta dello stack. |
| MDI1 | 4 | Bloccato. U5.4/5–U22.4/5–J2.P4/P7. Nel modello, clamp in linea con corde minime dà circa 2,96 mm di disallineamento. La T bilanciata da 0,75 mm richiede siti di diramazione e riferimento da verificare. |
| MDI2 | 4 | Bloccato. U5.6/7–U23.1/2–J2.P5/P6. Serve una transizione con fori e antipad compatibili e una geometria differenziale qualificabile fino a J2. Lo stack resta aperto. |
| MDI3 | 4 | Bloccato. U5.9/10–U23.4/5–J2.P8/P9. Il coupon storico compensa la lunghezza entro 0,003 mm sul lato jack, con 2,179 mm quasi paralleli a SDA espansione. Serve risolvere quell'interfaccia e chiudere entrambi i lati della coppia. |
| CHASSIS | 2 | Bloccato. J2.P10–SHIELD0/1 richiede una decisione sulla separazione da GND e sul ritorno nel contenitore. Il provino storico diretto proietta 0,651 mm² su ciascun piano GND. Le deviazioni aumentano l'area o incrociano rame adiacente. |
| Clock locale, alimentazioni PHY, modalità strap e center tap | 0 | Verificati in continuità CAD sui pad campione elencati nell'audit. Risposta elettrica e isolamento EMC restano da qualificare. |

### Ipotesi MDC/MDIO

Nella finestra x36–39 mm e y24–27 mm il modello riprodotto sul padre corrente a 25 e 10 µm trova **0 uscite e 0 siti PTH** per U1.AC1 e U1.AC2 con geometria fissa. Omettendo nel solo modello sei oggetti TXD3 identificati per UUID, AC1 arriva al bordo con 10 e 24 punti rispettivamente, sempre con zero siti PTH. AC2 resta senza uscite. Sul lato U5 l'esperimento precedente `6f11283a` aveva ripristinato il reset ma lasciato MDC aperto. +3V3_PHY su F.Cu e i land U5.12/14/41 chiudono la finestra autorizzata. Questa prova individua il limite della riposa locale. Il ramo TXD3, il reset e R514.2–C515.1 conservano il rame del padre.

Fonti storiche riesaminate: `6f11283a` (reset e lancio MDC), `5d6d9739` (MDI0/1 in linea e su derivazione), `mdi-355-matched-reference-map.json` (MDI3), `review/gnd-chassis-p10/GND-CHASSIS-P10.md` (CHASSIS). I relativi esiti restano legati ai padri originali.

## Riproduzione

Dalla root, estrarre in una directory privata le sorgenti. I comandi KiCad successivi devono vedere la directory con lo stesso percorso assoluto usato per risolvere le librerie. Usare KiCad 10.0.7 e il relativo Python.

```sh
E=hardware/phoenix-g1/migration-rk3562
L="$E/experiments/phy-power-parallel"
O="$E/review/section-ethernet"
W="$(mktemp -d)"
git archive d59143dbc03e "$L/layout-c1612-r1503.json" "$L/runs/c1612-r1503" \
  "$L/layout-pmic-image-c468.json" "$L/runs/pmic-image-ldo-c468" \
  "$L/hanrun-reviewed.pretty" "$E/experiments/usb-current-selector" \
  "$E/experiments/emmc-system/system/kicad" \
  "$E/experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
  hardware/phoenix-g1/tools/drc_regression.py | tar -xf - -C "$W"
git show "db5823a:$E/review/eth-mdio-turnaround-route/study.py" > "$W/historical.py"
cp "$O/"*.py "$W/"
mkdir "$W/refill" "$W/usb"
cp "$W/$L/runs/c1612-r1503"/phy-joint.kicad_{pcb,pro,dru} "$W/"
cp "$W"/phy-joint.kicad_{pro,dru} "$W/refill/"
cp "$W/$E/experiments/usb-current-selector"/phy-joint.kicad_{pro,dru} "$W/usb/"
```

All'interno del runtime, impostare `W` al percorso assoluto visibile e `KICAD_PYTHON` all'interprete con `pcbnew`.

```sh
python3 "$W/prepare_libraries.py" "$W"
"$KICAD_PYTHON" -c 'import pcbnew,sys; b=pcbnew.LoadBoard(sys.argv[1]); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[2],b)' "$W/phy-joint.kicad_pcb" "$W/refill/phy-joint.kicad_pcb"
"$KICAD_PYTHON" "$W/audit.py" "$W" --prepare-usb
kicad-cli pcb drc --format json -o "$W/baseline-fresh.json" "$W/phy-joint.kicad_pcb"
for dir in refill usb; do
  kicad-cli pcb drc --format json -o "$W/$dir/drc.json" "$W/$dir/phy-joint.kicad_pcb"
done
"$KICAD_PYTHON" "$W/audit.py" "$W" > "$W/inventory-and-verification.json"
python3 "$W/screen_management.py" "$W/phy-joint.kicad_pcb" > "$W/management-launch.json"
```

Il DRC confronta tipo, severità, UUID e XY delle 121 violazioni storiche. Le coordinate e gli oggetti degli archi minimi di apertura sono quelli del DRC fresco, che può scegliere rappresentanti diversi dall'archivio a parità di conteggi per rete. Le 917 coppie pregresse, le quattro di C1612/R1503, le quattro USB e le coppie locali sono controllate dopo ricarica. Il refill conserva le sette zone serializzate.
