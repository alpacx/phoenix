# Replay KiCad

Dal root di Phoenix, usa la directory del lotto come sorgente e una directory
temporanea scrivibile per gli output. Il container monta il repository in sola
lettura e usa le librerie footprint già presenti nel checkout.

```sh
lot="$PWD/hardware/phoenix-g1/migration-rk3562/review/gnd-chassis-p10"
replay="$(mktemp -d)"
mkdir "$replay/coupon" "$replay/native"
python3 -B "$lot/screen_p10.py" "$PWD" "$replay/coupon/chassis-p10-coupon.kicad_pcb" \
  > "$replay/chassis-p10-screen.txt"
cp "$lot/native/"*.py "$lot/native/verify.sh" "$replay/native/"
docker run --rm --platform linux/amd64 --network none --entrypoint /bin/bash \
  -v "$PWD:/repo:ro" -v "$replay/coupon:/coupon:ro" -v "$replay/native:/work" \
  kicad/kicad:10.0.7 /work/verify.sh
cat "$replay/native/native-verification.json"
```

Il replay è stato eseguito con il digest OCI
`sha256:3224d1bf143185ecc1bd3a1082a36f37f0f4e59d707983a16515a845e3737fc6`.
Produce i DRC, il confronto della partizione delle piazzole e i due PCB
temporanei con selettore USB. La selezione degli archi minimi del DRC può
cambiare a parità di partizione. Il riepilogo conserva il delta delle firme
per oggetto e coordinate e identifica separatamente le isole modificate.
