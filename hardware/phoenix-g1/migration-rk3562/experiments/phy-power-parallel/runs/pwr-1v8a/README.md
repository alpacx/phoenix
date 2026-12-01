# Bypass analogico locale di U4

C414 si sposta sul fronte a (64,625 mm, 9,750 mm), ruotato di −90°. U4.44 raggiunge C414.1 con 1,007 mm di pista da 0,20 mm. C414.2 raggiunge U4.40 con 0,850 mm della stessa larghezza e prosegue sul collegamento GND esistente verso la piazzola esposta. Il ramo non introduce vie. Il contatto geometrico conservativo sul piedino U4.44 misura 0,001049 mm² e va verificato con le tolleranze di fabbricazione. [Geometria](geometry.json) · [Verifica](verification.json)

L403 trasla di +0,100 mm in X per liberare il cortile di C414. Il rame dell'uscita e il suo collegamento a C1646.1 restano in posizione. L'intersezione conservativa della piazzola L403.2 con la pista aumenta da 0,584 a 0,654 mm². C415 trasla di −0,090 mm in Y e conserva entrambi i collegamenti. La sua pista positiva passa da 1,101 a 1,139 mm.

Il raccordo a +3V3_SYS conserva il collo da 0,127 mm e allarga a 0,56 e 0,85 mm i due tratti verso C424. Il percorso modificato da U4.45 a C424.1 passa da 10,420 a 10,269 quadrati geometrici. Sul tratto comune fra U4.45 e il nodo della via verso la distribuzione, i quadrati passano da 6,958 a 7,504. La resistenza geometrica del tratto comune aumenta, quindi la misura a pieno carico e la risposta transitoria restano da verificare.

Il PCB ricaricato ha 288 unioni aperte su 188 reti e conserva le 121 firme `via_dangling`. Tutte le 917 coppie ereditate, il nuovo bypass e sei coppie locali passano. Il file temporaneo combinato con il selettore verifica 918 coppie di layout e quattro proprie. Il confronto poligonale non rileva variazioni di massa su In1 e In4. In1 copre le proiezioni di tutti i nuovi segmenti. [Checkpoint](../../layout-pwr-1v8a.json) · [DRC](drc.json) · [USB](usb.json)

PMIC_VREF, PMIC_VDC, DDR_FB e PMIC_SW3 rimangono aperti. Il bypass, l'alimentazione del PMIC e la fabbricazione richiedono ancora qualifica.

## Riproduzione

Dalla radice del repository con il Python di KiCad.

```sh
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
EXP=hardware/phoenix-g1/migration-rk3562/experiments
LAYOUT="$EXP/phy-power-parallel"
"$PY" "$LAYOUT/runs/pwr-1v8a/replay.py"
"$PY" "$EXP/usb-current-selector/verify_layout_delta.py" \
  "$LAYOUT/layout-pwr-1v8a.json" --output "$LAYOUT/runs/pwr-1v8a/usb.json"
```

Il replay riusa `apply_geometry` di `rebuild_eth_rxd2_local.py`. Riempe le zone in una copia temporanea, ricarica il PCB e confronta rame, connettività e firme DRC.
