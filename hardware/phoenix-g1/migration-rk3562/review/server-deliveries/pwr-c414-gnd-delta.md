PRONTO  
Verificati C414.2–U4.40 e il contatto C414.1–U4.44 su copie private. Il ritorno GND è continuo, il contatto di alimentazione apre a 25 µm per contorno. Zero chiusure adottate, 289 aperture sul PCB LCSC.

- Spostando C414, il segmento GND `796c1f27-8d96-4a3d-8194-b3edae7f89b1` resta realmente pendente a (87,980; 33,000) mm. L’estensione minima da autorizzare è la rimozione di quel solo segmento F.Cu. La via resta collegata ai piani In1 e In4.
- L’ovale di U4.44 e la distanza da U4.43 e U4.45 limitano il lancio tondo da est a 20,185 µm di erosione per contorno. A 25 µm mancano 9,629 µm anche escludendo il rame +3V3_SYS dal calcolo.
- Hash del padre confermati e verifica KiCad 10.0.7 ripetuta con JSON identico byte per byte. PCB adottato, registro e lock intatti. Modifiche solo locali, senza commit o push.

[Rapporto e riproduzione](hardware/phoenix-g1/migration-rk3562/review/pwr-c414-gnd-delta/README.md) · [Misure e UUID](hardware/phoenix-g1/migration-rk3562/review/pwr-c414-gnd-delta/verification.json)