# Replay nativo SHIELD1 su PWR/P10/VBUS

Su una copia del candidato triplo `caa47a4070fc4df3a657b366643086547f7de85ae94e68b13e292a3d28040ffc` sono stati riprodotti il percorso originario e la variante con due prolungamenti al centro dei pad. La variante centrata ha SHA-256 `0f6004c53a047ae39e5df2c68e03867f7bf0424a16459dd9e2980273672aa1e1`. I prolungamenti mantengono lo strato B.Cu, la larghezza di 0,20 mm e tutti i segmenti esistenti. Il percorso usa i barilotti dei pad PTH senza nuove vie.

| Prova | Lunghezza | Contatto annulo P10 | Contatto annulo SHIELD1 | Distanza minima da rame MDI |
| --- | ---: | ---: | ---: | ---: |
| Attacco al bordo | 12,809 mm | 0,001621 mm² | 0,001632 mm² | 0,203001 mm |
| Attacco al centro | 14,810 mm | 0,061605 mm² | 0,045888 mm² | 0,203001 mm |

L'intersezione esclude le superfici dei fori. La clearance minima rispetto alle piazzole MDI è di 3,001 µm sopra la soglia nominale di 0,20 mm. La modifica dell'attacco migliora i contatti e lascia quel margine geometrico stretto. Il risultato non qualifica tolleranze di incisione o interferenza con l'instradamento futuro MDI.

Su entrambe le copie rifillate il DRC nativo mantiene le 121 firme per tipo, severità, oggetto e coordinate. Restano 286 aperture. Le 919 coppie ereditate sono presenti e il solo cambiamento di partizione fonde SHIELD1 con il gruppo P10–SHIELD0. La copia centrata combinata col selettore USB verifica 920 coppie layout e quattro proprie. La rimozione in memoria dei nuovi segmenti riapre SHIELD1 e mantiene tutte le coppie ereditate.

I piani GND In1 e In4 sono poligonalmente identici al padre. La proiezione della pista centrata intercetta 2,507608 mm² di ciascun piano. La prova geometrica alternativa tiene la zona a ovest di x 75,2 mm tra y 13,55 e 26,8 mm fuori dalla ricerca per evitare il corridoio MDI. A 0,20 mm e passo di 25 µm non trova percorso né sul fronte né sul retro nella finestra di 3 mm centrata sui due SHIELD.

Entrambe le geometrie sono coupon sperimentali. Il checkpoint adottato rimane PHY_CFG_EXT. Il lavoro non modifica la zona RJ45 nei checkout condivisi.

## Riproduzione

Prima ricreare la composizione tripla con le istruzioni in `chassis-p10-pwr-vbus/README.md`. Impostare `$triple` alla relativa directory di scratch e `$K` al Python di KiCad.

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
H=hardware/phoenix-g1/migration-rk3562/review
R="$H/chassis-shield1-native"
export PYTHONPATH="$PWD/hardware/phoenix-g1/tools"
scratch=$(mktemp -d)
for mode in edge center; do
  "$K" -B "$R/replay.py" "$triple" "$H/chassis-p10-pwr-vbus/evidence.json" "$scratch/$mode" "$mode"
done
"$K" -B "$E/usb-current-selector/verify_layout_delta.py" "$scratch/center/checkpoint.json" \
  --output "$scratch/center/usb.json"
```

Per ripetere la prova est, usare `route_open_join.py` sul PCB triplo con gli estremi J2.SHIELD0 e J2.SHIELD1, larghezza 0,20 mm, maglia 25 µm, margine 3 mm e `--keepout 70,13.55,75.2,26.8 --dry`. Le due prove impostano separatamente `--layers F` e `--layers B`.
