# VDD_GPU da C432 a L402

Il banco di quattro pad C432, C442, C452 e R422 passa a ovest di U4, su F.Cu, e si unisce ai dodici pad del gruppo di L402.2 e U1. Tutti i 16 pad VDD_GPU sono continui. Il feedback fra C452.2 e R422.2 resta separato da U4.8.

Padre del registro `c08d8a08ec542c4c8dc35e7380d06902a6d3d41f`, manifest `layout-auto-175-ff26d4a0.json` SHA-256 `5c9c468b66a572c6d52823ad4006bc5576294b6293a50676f328790c638ec0d7`. PCB padre `ff26d4a06833d490e5d0914cc4bf79c9249452bebe60003ee2c8ee0330964e63`. PCB candidato `78145b9380b30c5098c023c1685eace44ba07099fb4e7e29a2043836b1098b50`. Dalla root con TMPDIR impostata e il registro in PHOENIX_REGISTRY

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-gpu-banco-l402.sh

KiCad 10.0.7 con refill e ricarica. **174 aperture su 154 reti**. Un solo accorpamento sui 2.008 pad, da 460 a 459 gruppi. Quattro tagli separati ripristinano il padre. Verificate 1.035 coppie pregresse e la nuova, 543 controlli locali e quattro controlli USB aggiuntivi. Le 121 firme via_dangling coincidono per UUID, posizione, tipo e gravità. Invariati progetto, librerie, regole, impostazioni, tracce e vie LPDDR4.

## Ritorni e margini

- Su ciascun piano di massa resta un solo poligono con le stesse 302 vie comuni. I tre ritorni del banco usano le vie esistenti a x 46,8 mm. La via di RECOVERY_ADC passa a (50,28 10,48) mm e il ritorno più vicino passa da 1,273 a 0,936 mm. Nessuna distanza peggiora. Persi 0,388 e recuperati 0,399 mm² per piano. Nessun rame modificato fuori massa oltre gli antipad propri. Sul retro, sotto RECOVERY_ADC, resta identica l’interruzione di In4 per +3V3_SYS, 0,317864 mm² fuori dall’antipad della via, verificata anche per sottrazione di poligoni. Cambia l’angolo d’uscita dentro l’antipad.
- L402 si sposta di 0,11 mm a est. Il ramo GPU usa 0,40 mm, poi 0,50 e 0,65 mm sul banco. Erosione continua di 199 µm fra tutti e quattro i pad e l’induttore e 324 fra i due condensatori maggiori. PMIC_SW2 conserva l’uscita originale da U4.9 e cresce di 0,046 mm. RECOVERY_ADC cresce di 1,989 mm. Entrambe le piste restano larghe 0,20 mm nei raccordi. Feedback accorciato di 0,039 mm.
- Minimi su sei Gerber ed Excellon, in µm oltre i limiti. Pista–rame ordinario 10, pista–foro 29,418, land–rame 25, land–foro 12,941. Nel fanout con DQ9_B la nuova pista ADC dista 189,782 µm dall’anello, 9,782 oltre la soglia supplementare di 180 µm e 113,582 oltre la regola DDR da 76,2 µm. Anello spostato–rame 55, foro spostato–land 130, foro–foro 436,483 e foro–rame 0,499 sui piani riempiti. Anello radiale 125 e minimo fra courtyard 110.

Restano da qualificare la tolleranza CAM, la portata del collo preesistente su U4.9, la regolazione, l’accoppiamento di SW2 e ADC e i ritorni in frequenza. Nessuna dichiarazione di montabilità.
