# AON-3V3-FCU-SW-DROP-MAC

Sul checkpoint LCSC 8718a38e, la pista +3V3_AON F.Cu
2a7f7ec5-60ee-4f52-9a23-90776b2284b3 mantiene l'asse x = 6,05 mm e
gli estremi y = 27,60 e 26,85 mm. La sezione fra y = 27,27 e
27,23 mm passa da 0,20 a 0,24 mm. Le spalle conservano 0,20 mm.
Rame circostante, componenti, fori, regole e geometria dei piani
sono identici dopo refill.

La prima prova a 0,28 mm fra y = 27,38 e 27,25 mm è stata respinta.
Il DRC ha misurato una distanza di 0,1605 mm dalle piste VBUS_PROTECTED
32c68242-bbe9-48ef-92a5-9e563ca79bff e
1e5653ec-fbf0-422d-81c0-7b7b65fb0678 contro il minimo di 0,20 mm.

La variante consegnata conserva 121 firme DRC per tipo, severità,
UUID e XY, 289 aperture su 189 reti e 574 gruppi elettrici.
Passano 917 verifiche di continuità e quattro del selettore USB.
I nuovi segmenti sono continui con i 21 pad del ramo originale.
Le quattro vie GND vicine conservano la connettività e il riferimento
copre 2121/2121 campioni su ciascuno dei piani In1 e In4.

Il modello a 20 °C con rame uniforme da 35 µm stima una riduzione
da 1,847 a 1,831 mΩ per la sola pista da 0,75 mm, circa 0,9%.
La qualifica elettrica su prototipo resta aperta. Chiusure sul candidato 0,
chiusure adottate 0.

## Riproduzione

Dal checkout completo del feature, eseguire con KiCad 10 su macOS.
Il replay deriva da AON-3V3-FCU-WEST-MIDDLE-MAC (ca98e60f) e usa
pcbnew, DRC KiCad e gli strumenti Phoenix di continuità e merge USB.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-sw-drop-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il candidato ricaricato si trova in `run/refill-candidate/phy-joint.kicad_pcb`.
Hash del padre, del candidato e conteggi sono in [evidence.json](evidence.json).
