SOSPESO  
J3.34–U1.AG17–R2103.1 ripristinati su entrambe le pose. Verificate 921 coppie pregresse e 4 USB. Nuove chiusure su copia **0**, adottate **0**. Restano 287 aperture su 189 reti.

| Misura sul Gerber In3 | Posa prescritta | Seconda posa | Requisito |
|---|---:|---:|---:|
| Distacco minimo sui 4,500 mm centrali | 528,579 µm | 535,938 µm | ≥530 µm |
| Lunghezza con distacco ≤205 µm | 0,531225 mm | 0,531225 mm | ≤0,520 mm |

La seconda posa supera il requisito centrale. Il punto obbligato a **(67,240; 0,800) mm** e la coda fissa impongono però **11,225 µm** di lunghezza in eccesso su entrambe le copie. Un’altra riposa a monte conserva questo limite. [Misure e dimostrazione geometrica](./hardware/phoenix-g1/migration-rk3562/review/section-peripherals/cs0-clock/README.md)

Dopo refill e reload, entrambe le copie conservano le 123 firme DRC del combinato, il clock J3.31–U1.AE16 e gli accessi UART TX/RX su B.Cu. In4 copre l’intera larghezza del nuovo CS0 con 109,5 µm di margine. La distanza da Edge.Cuts è 0,360 mm. Excellon identico byte per byte. [DRC e continuità](./hardware/phoenix-g1/migration-rk3562/review/section-peripherals/cs0-clock/evidenze/checks.json) · [Gerber ed Excellon](./hardware/phoenix-g1/migration-rk3562/review/section-peripherals/cs0-clock/evidenze/cam.zip)

Il replay da directory vuota ha riprodotto i due coupon e i due inversi byte per byte in **76 s**. Tempo dal primo DRC alla verifica finale **0,1189 h**. Il rapporto riporta gli SHA-256 e classifica tutte le 41 aperture di sezione e d’interfaccia. Consegna locale su copia privata, senza modifiche al PCB condiviso. [Replay](./hardware/phoenix-g1/migration-rk3562/review/section-peripherals/cs0-clock/replay.sh) · [Posa prescritta](./hardware/phoenix-g1/migration-rk3562/review/section-peripherals/cs0-clock/candidate/phy-joint.kicad_pcb) · [Seconda posa](./hardware/phoenix-g1/migration-rk3562/review/section-peripherals/cs0-clock/shoulders/phy-joint.kicad_pcb)