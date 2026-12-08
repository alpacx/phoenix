# Raccordi diretti GND su U1

Padre eth-cfg-ext-lcsc, SHA-256 8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255. Tutti e sette i marker del DRC fra due pad GND di U1 sono stati confrontati con le forme rame di piste, via e pad su F.Cu, usando una corda centro-centro larga 0,200 mm. Tutte le corde intersecano oggetti estranei anche imponendo clearance zero nel solo calcolo delle intersezioni. Regole e PCB invariati. Oggetti e UUID in overlaps.txt. Sei corde intercettano segnali LPDDR4. Per AG15–AE14 studiare prima il fanout EXP_SPI_CLK e il pad senza net elencato: una deviazione resta da dimostrare. Il test esclude soltanto questi tratti rettilinei; nessuna conclusione su altri strati, continuità effettiva o integrità dei segnali. Zero chiusure.

Riprodurre con Python di KiCad: screen.py seguito dal percorso della cartella runs/eth-cfg-ext-lcsc. Output standard confrontabile con overlaps.txt.
