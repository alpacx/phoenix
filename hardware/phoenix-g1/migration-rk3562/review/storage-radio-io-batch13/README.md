# eMMC, Wi-Fi e I/O periferici sul checkpoint batch13

Lo studio parte da `layout-batch13.json`, SHA-256
`c0f5cbd0d09839608ac64f4faee5bc33324c5e2d9c1dd30c5398b45004ef4d90`.
Il checkpoint conserva 295 unioni aperte su 192 reti. Nessun percorso è
stato adottato.

| Area | Esito |
|---|---|
| eMMC CMD, VDDI, CLK | Nessun percorso a posa fissa per U8001.M5–R8002.2, U8001.C2–C8001.1 o U8001.M6–R8004.2 con pista e separazione nominale di 0,20 mm. I tratti VCCQ verso N4 e C6 e GND verso N2, C4 e N5 restano aperti nelle geometrie provate. |
| eMMC STRB | Il PCB conserva l'uscita da U8001.H5 verso il ramo anteriore. L'unica unione aperta termina a U1.L26, nell'area assegnata al lavoro sul SoC. |
| SDIO | Le prove fra U25 e i pull-up D0, D1, D3 e CMD a posa fissa non trovano un percorso. Il tratto D2 fra modulo e pull-up è già presente. Le ricerche a griglia per i quattro pull-up e C2008 sul retro non trovano un ramo corto con la geometria esistente. L'unione CLK e i terminali SDIO sul SoC restano aperti. |
| Oscillatore Wi-Fi | L'unico risultato del router a posa fissa unisce Y2002.3 e R2004.2 con 13,397 mm e due vie. Il ramo verso C2009 e le due connessioni verso U25 restano aperti. Il frammento è escluso dal PCB per la lunghezza e le due transizioni senza una disposizione completa dell'oscillatore. Sul coupon ricaricato restano 294 unioni aperte e le stesse 121 firme DRC. Tre campioni sul bordo di una pista +3V3_IO esistente sul retro perdono il riferimento In4. |
| I/O periferici | Le due diramazioni I2C0 da U10 verso le isole di bias non si chiudono a posa fissa. I raccordi EXP ancora aperti terminano a U1. |

La finestra all'estremità eMMC conserva le piazzole originali e le vie
passanti ordinarie. Per VDDI le piazzole fisiche C1, C3, D2 e B2
circondano C2. Il passo di 0,50 mm e i land da 0,25 mm lasciano circa
0,129 mm al centro del varco diagonale dopo due distanze da 0,20 mm.
Per CMD il campo locale di M5 comprende M4, M6, N5 e il fanout RESET_N.
Questi risultati non autorizzano vie in piazzola o modifiche alle regole.

Per riprodurre dalla root, con KiCad 10 e il suo Python comprensivo di
`pcbnew` e NumPy:

```sh
KICAD_PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$KICAD_PY" hardware/phoenix-g1/migration-rk3562/review/storage-radio-io-batch13/reproduce.py
```

Per verificare se la distanza dalle piste preesistenti consente di
evitare le perdite di riferimento nel coupon, lo stesso tentativo è
stato ripetuto con guardie di 0,65 e 0,75 mm. Entrambi restituiscono
`no_path`.

```sh
cd hardware/phoenix-g1
base=migration-rk3562/experiments/phy-power-parallel/runs/batch13
scratch=$(mktemp -d)
for guard in .65 .75; do
  "$KICAD_PY" tools/route_open_join.py "$base/phy-joint.kicad_pcb" "$scratch/guard-$guard.kicad_pcb" \
    --a Y2002.3 --b R2004.2 --layers F,B --guard "$guard" --grid .025 --margin 4
done
```

Il report `screen.json` registra gli argomenti di ogni tentativo a guardia di 0,50 mm e i
risultati nativi sul PCB ricaricato. Il selettore USB viene verificato in
una copia temporanea, con 911 coppie del PCB e quattro del selettore. Le prove del router non costituiscono una ricerca
esaustiva delle pose congiunte, dei percorsi spostando rame o di stack
alternativi. La qualifica SI, l'oscillatore completo e le prove fisiche
restano aperti.
