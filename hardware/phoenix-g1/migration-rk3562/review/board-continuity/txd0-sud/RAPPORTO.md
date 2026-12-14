# PHY_TXD0 da R501.2 a U5.18

Padre ufficiale `4567476c7f46b4ed84c411d7367d16fb1d6c05ed`, manifest `layout-auto-147-b7a16f39.json` con SHA-256 `a7ec45477ad867881a3b7e1b389ca5741fffc8bae6f8f96c4d08927c387c5750`. La copia di partenza coincide con `txd2-pmu`, SHA-256 `b7a16f390b64143f3309177e377ed757a0e3bda0c3d8113f1528bea2c4651430`.

PCB ottenuto `3ed0bd1999417bcafab4996d3fa08a3ad4883c48a2b1b25f3383fc4b1742eb78`. Dalla radice del worktree, con TMPDIR impostata e il registro Git del server disponibile, eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-txd0-sud.sh`. Il replay estrae padre e librerie dal commit indicato, applica in un passaggio route.json in µm, riempie le zone, riapre e confronta i risultati. Non occorrono i PCB parziali.

## Percorso e dipendenze

Il lancio di R501 aggira R504, supera a est la via TXD1 e scende a ovest di RESET_N. Il cambio di direzione di RESET_N fra le masse lascia il varco su In2. Il percorso prosegue sulla faccia posteriore tra VDD_LOGIC e il ramo WiFi. La nuova PTH GND a (48,090 · 31,915) congiunge i due piani al raccordo di U26. Il tronco GND da 0,8 mm devia a sud di C2007 e conserva la via IO fuori dal deposito di pasta. Ripresi l'uscita sul fronte e il tratto In3 davanti al PHY. R514 si sposta di (+93, 0) µm, C514 di (−5, −247), R525 di (0, −90), C2204 di (0, +235). Conservate le due vie da 0,60/0,30 su +1V0_PHY e quelle su +3V3_PHY.

Pista TXD0 da 0,20 mm e cinque PTH da 0,45/0,20 mm. Lunghezza planare 55,320958 mm, di cui 16,5914 sul fronte, 17,5617 su In2, 6,7288 sul retro e 14,4390 su In3. TXD1 misura 47,644819 mm e TXD2 62,775037 mm. Il dato esclude la profondità dei fori e i tratti lato SoC a monte delle resistenze. Il ramo NPU passa da 44,745 a 46,133 mm di rame aggregato. WIFI_D0 e D1 passano a 18,181 e 16,753 mm.

## Verifiche e margini residui

KiCad 10.0.7 ricarica 431 gruppi contro 432. L'unica fusione è quella dichiarata. Ciascuna delle cinque prove di taglio ripristina la partizione del padre. Verificate 1.063 coppie precedenti, una nuova e 990 controlli locali e di banco. Restano 146 aperture su 133 reti. Le 121 firme via_dangling coincidono per tipo, severità, UUID e posizione anche sulla copia con le quattro connessioni USB. Il delta dei marcatori di apertura è in drc-delta.json. Invariati progetto, regole, librerie, assegnazioni dei pad e UUID riservati. Distanza minima del rame modificato dal disco di H8105 con raggio 2,711 mm pari a 0,613 mm. Vincoli e prova di erosione di 99 µm su ciascuno dei sei tratti in vincoli.json.

Minimi in µm oltre le rispettive regole nelle esportazioni Gerber ed Excellon. Pista–rame 0, pista–foro 8,44467, pad spostato–rame 3,327154, pad spostato–foro 3, anello–rame 0, foro–rame 0,499396, foro spostato o nuovo–pad 5,269146, foro–foro 12. Anello minimo 125. Distanza minima fra courtyard 15,336 per C514 e J2. Passo di U5 e anello GND a limite nominale. La prima chiusura lasciava −0,433 µm verso TXD1 sul Gerber. Il vertice a x 65,833 si trova ora a y 29,972.

In1 e In4 mantengono un poligono di massa ciascuno. Le vie comuni passano da 315 a 316. Per piano si perdono localmente 4,34146 mm² e se ne recuperano 1,72636. Le intersezioni con le perdite sono 51 e 35. Nessuna area TXD0 scoperta oltre gli antipad propri. Distanze delle cinque transizioni dalla massa comune in ordine da R501, in mm, 1,726 · 1,108 · 0,733 · 0,743 · 1,727. Dodici distanze pregresse aumentano, con il caso maggiore su 177913e7 da 0,779 a 1,526 mm. I dettagli per oggetto sono in margini.json, inclusi i vuoti oltre gli antipad sui tratti modificati +1V0_PHY fino a 1.771,70 µm² e WIFI_D1 fino a 828,65 µm².

Rimangono da qualificare tempi e skew RGMII e SDIO, ritorni ad alta frequenza, deriva dei rail, anello NPU, convivenza con il convertitore WiFi, maschera e tolleranze CAM. Nessuna qualifica di produzione o prova fisica.
