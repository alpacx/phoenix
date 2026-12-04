# U1 · proposta di convivenza ETH, MEM-B0B e FLASH

**Proposta per i titolari, in sola lettura.** Base LCSC `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il DRC KiCad 10.0.7 su copia privata ritrova 289 unioni aperte su 189 reti e le stesse 121 firme `via_dangling` per tipo, severità, UUID e XY. MEM-B0B conta un'apertura per ciascuna delle undici reti. [Inventario](inventory.json) · [Checkpoint LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json)

## Finestre quotate

Coordinate PCB assolute in mm dentro x 24–67, y 1–35. Ogni riga indica il rettangolo con vertici (xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax). Le finestre sono inviluppi di verifica sovrapponibili. Il JSON esplicita poligoni, strati e UUID di rame, piazzole e vie il cui ingombro interseca la finestra. Per le vie distingue gli strati attraversati dagli strati con land presente.

| Strati | Finestra | x | y |
| --- | --- | ---: | ---: |
| Tutti e sei | ETH, uscita U1 lato sud-ovest | 35,50–39,25 | 20,25–25,50 |
| Tutti e sei | ETH, area da controllare tra U1 e U5 | 39,25–58,00 | 19,75–35,00 |
| Tutti e sei | ETH, fanout U5 | 58,00–67,00 | 25,50–35,00 |
| Tutti e sei | MEM, impronta U2 | 24,675–35,325 | 1,175–16,825 |
| Tutti e sei | MEM, lanci e tronco verso U1 | 26,35–48,45 | 9,42–16,55 |
| Tutti e sei | FLASH, campo rame U8001 | 34,625–41,375 | 5,625–12,375 |
| Tutti e sei | FLASH, lanci CMD/RESET U8001 M5/K5 | 36,40–38,775 | 6,425–8,05 |
| Tutti e sei | FLASH, uscita U1 est | 46,00–50,275 | 16,50–19,75 |
| Tutti e sei | MEM/FLASH, intorno a U8001.A13/A14 | 40,25–41,75 | 11,75–13,10 |
| In1/In2 | MEM/FLASH, incroci DQ verso U1 | 33,00–48,25 | 12,20–15,50 |
| In4/B.Cu | MEM, tronco posteriore storico | 34,00–40,00 | 10,95–15,95 |
| In4/B.Cu | FLASH, fascia nord per pull-up già studiata | 34,00–47,15 | 1,00–4,65 |
| In4/B.Cu | ETH/Wi-Fi, tasca presso U5 | 61,80–64,57 | 26,55–27,73 |

F.Cu serve i lanci U1/U2/U5, B.Cu il campo U8001 e i pull-up, In2 è l'opzione DQ condizionata e In3 il primo strato da studiare per DQS. In1 e In4 sono da verificare come riferimenti sotto i rispettivi tratti e nelle transizioni. Gli inviluppi trasversali includono i fori passanti e i loro antipad. L'inventario usa ingombri rettangolari come filtro conservativo e poligoni di finestra come coordinate di lavoro. La distanza effettiva va controllata sulle forme native KiCad.

## Contese misurate

- **ETH e MEM-B0B.** I 445 UUID ETH selezionati per net `ETH_*`, `PHY_*` e `+1V0_PHY` sono distinti dai 102 UUID delle undici reti MEM-B0B. Le quattro geometrie MEM già misurate riportano zero riscontri con questi UUID ETH. L'uscita ETH di U1 è presso x 36,5–37,5 e y 21–24,5, mentre i lanci B0B di U1 sono presso x 45,5–48 e y 13,35–16,10. Per estendere una deviazione ETH verso nord o una via MEM verso sud serve rifare il confronto locale, comprese le net condivise GND e alimentazione. Il ramo CHASSIS di `199ff507` opera sul lato RJ45, fuori dalla finestra di questo lotto. [ETH e coupon DDR nativo](https://github.com/alpacx/phoenix/tree/199ff50782c050fd7e444bb275f52cee5428c790/hardware/phoenix-g1/migration-rk3562/review)
- **MEM-B0B e FLASH su In2.** Otto DQ su In2 producono 12 riscontri fra rete e oggetto su due segmenti `EMMC_D0`, UUID `53535aa0-ff55-4a98-9cc7-bad4ee403056` e `77b081d0-83f8-431d-8176-1eb988f066b3`, oltre a 39 riscontri `EXP_GPIO1`, 22 su `+3V3_IO` e sei su `+1V1_LPDDR4` nella stessa opzione con DQS/DM su In3. L'opzione tutta In3 evita questi due oggetti eMMC e conserva i conflitti DQS, DDR e di riferimento già rilevati.
- **MEM-B0B e FLASH su B.Cu.** Entrambi gli ordini del tronco posteriore colpiscono 20 UUID FLASH, con 37 riscontri per ordine. Tra questi ci sono U8001.C2 `be9f26c8-8890-4a72-95f2-15bddcb60cd2` a (35,250; 11,250) su VDDI e U8001.A3 `b1acf1fb-6be2-45bc-909e-c7dd2d2ba85e` a (35,750; 12,250) su D0. Il solo spostamento del ramo D0 lascia le piazzole nel corridoio. Il precedente DQ2_A/DQ1_A/DM0_A, distinto dal byte B0B, dimostra il rischio delle vie passanti anche verso le piazzole senza net A13 `77f701cb-52a9-4c46-bb86-4dd5fd173ddc` e A14 `aa2a7ce3-04c8-49ba-ab5d-94b9c75fac8f`. Nel reticolo nord il migliore gap foro–piazzola è 0,187311 mm su 0,250 mm richiesti. [Studio MEM](https://github.com/alpacx/phoenix/tree/07d2c2a45dfce961fff4b188c8480e9bc2d680a7/hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review)
- **Uscita FLASH.** M5 CMD (36,750; 6,750), UUID `3e09f84a-d1d8-4f1b-83ba-5dce4ec00860`, contende K5 RESET (36,750; 7,750), UUID `32f85dd3-5cfd-4c00-9880-65133911c438`. Lo studio nord ha trovato 12 coppie di siti con guardia di 0,35 mm e zero lanci congiunti nei due ordini, anche dopo aver rimosso virtualmente nove oggetti. Tutti e nove gli UUID, inclusi i due footprint dei pull-up, sono presenti sulla base LCSC. Le aperture CLK, STRB e VDDI restano da trattare con il medesimo inventario. [Studio FLASH](https://github.com/alpacx/phoenix/tree/13232d7fd50ab6eab031a55c65882d58424aabb8/hardware/phoenix-g1/migration-rk3562/review/emmc-north-eth-cfg-ext)

## Verifiche e accordi

| Titolare | Verifica proponibile sulla propria copia | Confine da concordare prima di cambiare geometria |
| --- | --- | --- |
| ETH | Mappare accessi RGMII, MDIO e reset nel proprio settore U1/U5 con terminazioni, ritorni e tasca Wi-Fi visibili. | ETH/MEM/FLASH se si estende oltre le finestre U1/U5 verso le uscite nord o est. ETH/PWR e titolare Wi-Fi per rail, vie GND o tasca vicino a U5. |
| MEM-B0B | Cercare In3 per DQS± insieme, controllare undici lanci e valutare In2 per singoli DQ. Misurare lunghezza, scarti rispetto a DQS e riferimenti dopo refill. | MEM/FLASH per In2, retro e fori presso U8001. Coinvolgere PWR per `+1V1_LPDDR4` e `+3V3_IO`, il titolare IO per `EXP_GPIO1` e STACK per piani, antipad e impedenza. |
| FLASH | Ripetere insieme i lanci CMD/RESET e verificare separatamente gli accessi a CLK, STRB, VDDI e i ritorni del package. | FLASH/MEM per D0, campo pad B.Cu e nuove vie. FLASH/PWR per `EMMC_IO_1V8`. Ogni cambio di posizione di U8001 o dei passivi richiede una geometria condivisa. |

La proposta registra occupazione e contese. La prenotazione U1-COEXISTENCE copre solo la verifica in lettura. Per confrontare un futuro candidato autorizzato, registrare in comune UUID e delta ammessi, ripetere il DRC nativo dopo refill, controllare le partizioni delle piazzole e le 917 coppie ereditate più quattro USB, e verificare la copertura dei riferimenti sui tratti toccati. I 226 UUID FLASH includono rame e piazzole `EMMC_*`, i terminali fisici senza net selezionati e gli oggetti dei pull-up; non sono un elenco di oggetti mobili. Le misure tratte dai precedenti usano la loro geometria congelata. Lo script ricontrolla i relativi UUID e le net sul checkpoint LCSC.

## Riproduzione

Dalla radice del worktree, con l'installazione macOS di KiCad 10.0.7. Il DRC e l'inventario si scrivono nella directory temporanea.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/3.9/bin/python3"
m=hardware/phoenix-g1/migration-rk3562
r="$m/review/u1-coexistence"
l="$PWD/$m/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc"
scratch=$(mktemp -d)
cp "$l"/phy-joint.kicad_pcb "$l"/phy-joint.kicad_pro "$l"/phy-joint.kicad_dru "$scratch/"
sed "s|\${KIPRJMOD}|$l|g" "$l/fp-lib-table" > "$scratch/fp-lib-table"
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
"$k/MacOS/kicad-cli" pcb drc --format json -o "$scratch/drc.json" "$scratch/phy-joint.kicad_pcb"
"$p" -B "$r/inventory.py" "$scratch/drc.json" "$scratch/inventory.json"
cmp "$scratch/inventory.json" "$r/inventory.json"
```
