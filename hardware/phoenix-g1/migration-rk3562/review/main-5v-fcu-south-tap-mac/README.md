# MAIN-5V-FCU-SOUTH-TAP-MAC

Su copia del checkpoint LCSC, il tratto verticale di +5V_MAIN su F.Cu
`d4b9ec69-6bdd-4d7b-b930-0e6786b40318` passa da 0,35 a 0,39 mm.
Le estremità restano a (52,50; 32,25) e (52,50; 33,25) mm. L'inviluppo
del nuovo rame è x52,305–52,695 e y32,055–33,445 mm. Il confronto dei
PCB ricaricati dopo refill, escluso il record della pista, è identico
byte per byte.

Il ramo conserva le connessioni a U15.5, U17.10/11/12 e TP3.1.
Il modello del tratto rettilineo con rame esterno da 35 µm a 20 °C
stima 1,407347 → 1,263004 mΩ (−10,26%). La stima riguarda il solo
tratto. Restano da qualificare corrente, temperatura e fabbricazione.

- 121 firme DRC conservate per tipo, severità, UUID e XY, zero nuove.
- 917 coppie del checkpoint e quattro del selettore USB verificate.
- In1/In4 identici dopo refill, gruppi delle quattro vie GND vicine conservati.
- 289 → 289 aperture su 189 reti, stessi gruppi aperti. Zero chiusure
  candidate e adottate.

## Riproduzione

Eseguire dal worktree privato con KiCad 10.0.7 ARM64 e il suo Python,
passando un percorso di output che ancora non esiste.

```sh
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 \
  hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-south-tap-mac/replay.py \
  /tmp/phoenix-south-tap-replay
```

Il replay riusa pcbnew, kicad-cli e il verificatore USB del progetto.
Il PCB è in `refill-candidate/phy-joint.kicad_pcb`. Due esecuzioni
indipendenti riproducono il PCB e `evidence.json` byte per byte.

- SHA-256 padre `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`
- SHA-256 candidato `1817b11059c30fc83dd40cb6a202c106a2cfc1fee0a5791f318606966f0f369d`
