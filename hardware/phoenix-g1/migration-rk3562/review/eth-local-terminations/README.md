# Terminazioni locali PHY con rail e Wi-Fi fissi

Base `layout-eth-cfg-ext.json`, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`.

La prima prova misura la regione continua raggiungibile da U5.39, U5.25, U5.26 e R511.2 senza spostare oggetti o modificare le regole del progetto. Le 16 combinazioni di maglie da 25 e 12,5 µm e guardie via da 0 e 0,35 mm trovano zero centri di via passante da 0,45/0,20 mm. U5.39 raggiunge solo una linea frontale da x 60,350 a 60,900 mm alla quota del pad. Le regioni frontali di U5.25 e U5.26 restano entro 0,40 mm dal centro del pad. R511.2 raggiunge una regione posteriore fino a x 63,100 e y 30,775 mm fuori dalla tasca Wi‑Fi. La regione di R511.2 motiva un tentativo senza nuove vie.

La seconda prova valuta R523 sul retro, verso ovest e a sud della tasca Wi‑Fi, senza spostare R511, PHY_RXD1, i clock o i rail. Sono state campionate 127.664 pose su maglia da 50 µm e 16 orientamenti. Delle 89.882 pose con courtyard fuori dalla tasca Wi‑Fi, 3.139 evitano gli altri courtyard e zero rispettano la distanza da rame estraneo. +1V0_PHY interferisce in 3.049 delle 3.139 pose. Altre interferenze coinvolgono rame GND, il clock PHY_XIN e gli strap CFG. Il test usa le forme KiCad del rame e 0,201 mm di soglia per includere 1 µm di margine numerico. I conteggi per rete si sovrappongono.

Il PCB padre resta invariato. Le geometrie fuori dalle finestre esplorate restano da verificare.

## Riproduzione

Dalla radice del progetto, con `$K` impostato al Python di KiCad:

```sh
export PYTHONPATH="$PWD/hardware/phoenix-g1/tools"
D=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
R=hardware/phoenix-g1/migration-rk3562/review/eth-local-terminations
"$K" -B "$R/reach.py" "$D/runs/eth-cfg-ext/phy-joint.kicad_pcb"
"$K" -B "$R/scan.py" "$D/runs/eth-cfg-ext/phy-joint.kicad_pcb"
```
