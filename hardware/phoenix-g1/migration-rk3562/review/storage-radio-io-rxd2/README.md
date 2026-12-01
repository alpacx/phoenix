# Studio del riassetto eMMC e Wi-Fi dopo ETH RXD2

Il checkpoint `layout-eth-rxd2-strap.json` ha SHA-256
`0e53e2d6db129e6a80131e5e06d34a22ea74e3e25eb4090569c2e4f655907cd1`.
Le prove usano copie temporanee. Restano 292 unioni aperte su 190 reti,
con 914 coppie verificate nel PCB e quattro nel selettore USB. Il DRC
nativo sul checkpoint ricaricato conserva le 121 firme `via_dangling`.
Il PCB verificato conserva per hash anche il riempimento In1/In4 e le
geometrie esistenti. Nessun riposizionamento o percorso è stato adottato.

| Prova | Esito |
|---|---|
| eMMC, rilascio congiunto | Esclusi temporaneamente R8002, R8004, C8001 e tratti locali VCCQ/RESET_N. Con la mappa delle sfere invariata e piste da 0,20 mm, M5 raggiunge 1,8195 mm dal centro e M6 1,7454 mm. Nessun sito per via ordinaria 0,45/0,20 mm. C2, N2, N5 e C4 raggiungono solo 0,1061 mm. Il raccordo STRB verso U1.L26 resta fuori dal perimetro di queste prove. |
| SDIO, D2 e D3 | Provate insieme le pose posteriori di R2012 e R2013 con la derivazione +3V3_IO esistente. Sedici pose trovano entrambi i rami di R2012 e convalidano la geometria di controllo D2. Nessuna delle 37 pose con land liberi per R2013 raggiunge U25.15, neppure nella ricerca su griglia da 25 µm. |
| Oscillatore, circuito sul retro | Nessuno dei 644 piazzamenti con land liberi per Y2002 e dei 7.706 per R2004 ha un raccordo a 45° entro 6,5 mm al proprio pin, anche liberando insieme C2002, C2008, C2009, R2012 e il ramo posteriore VBAT. Restano da collegare le capacità di carico e da ripristinare il ramo VBAT in qualunque nuova geometria. |
| Oscillatore, transizioni | La rimozione temporanea del ramo VBAT lascia 201 siti geometrici XOUT con guardia 0,50 mm e zero XIN. Con guardia 0,35 mm compaiono 14 siti XIN nello stesso intorno a (65,8625; 21,525) mm. I siti sono da verificare insieme a XOUT, alla disposizione dei componenti sull'altra faccia e ai ritorni. La guardia è un filtro della ricerca, non una modifica alle regole. |

I filtri geometrici conservano gli ostacoli delle zone U1, U5 e USB.
Nessun coupon è arrivato alla fase di validazione di un nuovo circuito
completo. La verifica allegata riguarda il checkpoint di partenza.
Restano aperte la qualifica elettrica e le geometrie fuori dalle
finestre esaminate.

Per riprodurre dalla root che contiene questo pacchetto, indicare
la directory `phy-power-parallel` del workspace con il checkpoint
RXD2 verificato. Usare Python di KiCad 10 con `pcbnew` e NumPy.

```sh
KICAD_PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
review=hardware/phoenix-g1/migration-rk3562/review/storage-radio-io-rxd2
layout=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
pcb="$layout/runs/eth-rxd2-strap/phy-joint.kicad_pcb"
"$KICAD_PY" "$review/launch_screen.py" "$pcb" "$review/launches.json"
"$KICAD_PY" "$review/clock_cluster.py" "$pcb" "$review/clock.json"
"$KICAD_PY" "$review/sdio_cluster.py" "$pcb" "$review/sdio.json"
"$KICAD_PY" "$review/verify_parent.py" "$layout/layout-eth-rxd2-strap.json" "$review/verification.json"
```
