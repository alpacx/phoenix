# MAIN-5V-FCU-MID-DIAGONAL-MAC

Su copia del checkpoint LCSC, la diagonale +5V_MAIN su F.Cu
`480aad89-6de8-4468-8acb-074eedf5336d` passa da 0,40 a 0,44 mm.
Gli estremi restano a (62,55; 21,65) e (63,40; 20,80) mm.
Al di fuori del record della pista, le copie dopo refill sono identiche
byte per byte, compresi i piani In1/In4, i componenti e i fori.

Le pose a 0,48 e 0,55 mm introducono una violazione di clearance verso
L1001.1 (CPU_SW) con regola da 0,20 mm. La posa a 0,44 mm conserva
le 121 firme DRC per tipo, severità, UUID e posizione. Conserva anche
i 574 gruppi fisici, le 289 coppie aperte su 189 reti, le connessioni
alle quattro vie GND vicine e le 917 coppie del checkpoint più quattro
del selettore USB. Zero chiusure candidate e adottate.

Per il solo tratto da 1,202 mm, il modello a 20 °C con rame esterno
da 35 µm stima 1,480278 → 1,345707 mΩ (−9,09%). Corrente sotto
carico, temperatura e fabbricazione restano da qualificare.

## Riproduzione

Il replay adatta quello di `95e0a2b5` e riusa KiCad 10.0.7 ARM64,
pcbnew e il verificatore USB del progetto. Usare un percorso di output
che non esiste ancora.

```sh
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 \
  hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-mid-diagonal-mac/replay.py \
  /tmp/phoenix-mid-diagonal-replay
```

Il replay salva il candidato in `refill-candidate/phy-joint.kicad_pcb`.
L'argomento opzionale `0.48` o `0.55` salva il rispettivo coupon e il
rapporto DRC prima di interrompersi alla verifica differenziale.

- SHA-256 padre `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`
- SHA-256 candidato `ab1a60cba38103f95178e1f594fe816882f50b39f0c0dd8ebb6675d7cc45a52f`
