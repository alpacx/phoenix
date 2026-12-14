# UART dal processore al connettore di espansione

**EXP_UART_TX, U1.Y26 → J3.25.** La nuova pista porta da 134 a 133 le aperture e da 123 a 122 le reti ancora da completare. Padre mdi1-sud su origin/hardware `00acdd3ea7c46d1c51e2a0795f601192b28088cd`, PCB `32f74f069f29b3c697a6c8a29ca16feda705aee571819bdadc885128c8610f1c`. Manifest layout-auto-134-32f74f06.json con SHA-256 `5ceac91c6e742ca6648a8f251e8a51244b6bb1322aab1a49973d4d5d55d7a1af`.

Candidato `7509768221fb9f0860b9ae5828c53cf2029997ded0fc807391e280f3c374d849`. Dalla radice del worktree, con TMPDIR impostata, eseguire

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-uart-tx-varco.sh

Il replay estrae scheda, progetto, librerie, regole e strumenti dai riferimenti storici del registro. Applica actions.json in µm su copia, riempie, ricarica e ricostruisce le misure e i controlli in KiCad 10.0.7. Le violazioni sono confrontate per tipo, severità e multinsieme degli oggetti con UUID e posizione.

## Percorso e dipendenze

Il lancio passa fra Y27 e AA27, entra su In2 fra le transizioni Wi-Fi e raggiunge il lato nord di C423. Attraversa sul retro fra le masse di U25.44 e U25.1. Da In2 torna in superficie a est di J3, aggira su In3 il fascio di espansione e raggiunge il contatto sul fronte. Il percorso ricostruito senza rami misura 45,707762 mm fra i centri dei pad, escluse le profondità dei sei fori PTH da 0,45/0,20 mm.

| Larghezza in µm | Lunghezza geometrica in mm | Impiego |
|---:|---:|---|
| 85 | 2,056076 | Fronte presso U1 |
| 78 | 2,032773 | Uscita su In2 |
| 145 | 2,376042 | Retro a nord di C423 |
| 100 | 3,195966 | Retro fra i pad di U25 |
| 125 | 2,297900 | In3 presso J3 |
| 180 | 1,097651 | Ingresso a J3.25 |
| 200 | 32,651355 | Restanti segmenti |

C423 si sposta di (−470 · +380) µm, FB2001 di (+131 · −2) µm. Invariati i rami RF WIFI_ANT e WIFI_RF. Raccordi di U1.AA26 e AA27 da 300 µm, analogica USB sul retro da 300 µm, alimentazione LPDDR4 su In2 da 940 µm, +3V58_WIFI e WIFI_VBAT su In3 da 1.000 µm, VDD_CPU da 400 µm e VDD_LOGIC da 600 µm. Su C423 l'arrivo da 500 µm e il ritorno da 300 µm raggiungono il ramo di distribuzione e la via di massa. Piccoli tratti su EXP_I2C_SCL da 79 e 102 µm, su EXP_SPI_MOSI da 127 µm. Si applica il limite di 76,2 µm sulle reti EXP. Nessuna modifica alle regole. Rimozione degli anelli inutilizzati di cinque vie preesistenti, con controllo degli strati collegati.

Delta geometrici aggregati in mm sulle piste di rete, esclusi i fori. VDD_CPU +1,359, +3V3_SYS +0,747, +1V1_LPDDR4 +0,174, +3V58_WIFI +0,185, USB_AVDD_1V8 +0,022, PHY_TXD1 −0,302. Sul bus Wi-Fi, CLK −0,053, CMD −0,088, D0 −0,038, D1 +0,384, D3 −0,037. Tutte le differenze e i movimenti sono registrati in margini.json.

## Verifiche e margini residui

- 2.008 pad, 419 → 418 gruppi. Unica fusione U1.Y26 con J3.25. Tredici interruzioni indipendenti ripristinano l'intera partizione di partenza, una per ciascun via e per ciascuna delle sette tratte. Verificate le 1.076 coppie precedenti, la nuova, 1.442 controlli di banco e locali e le quattro coppie del selettore alternativo USB. Invariati progetto, librerie, regole e tutte le 121 firme via_dangling. Sulle aperture 32 marcatori rimossi e 31 aggiunti per il ricalcolo delle linee d'aria, conteggi invariati per ogni altra rete. Delta per oggetto in drc-delta.json.
- In tagli.json sedici prove sui rami di alimentazione e sui clamp delle MDI, tre confronti delle partizioni sui doppi rami da 1 V e altri 26 confronti puntuali col padre. Questi ultimi comprendono ogni via riposizionata, i ritorni di U25 anche in gruppo, C423, VDD_CPU, VDD_LOGIC, WIFI_VBAT, USB_AVDD_1V8, +1V1_LPDDR4, +3V58_WIFI e il ritorno di J3.37. I risultati coincidono per tutti i pad a meno della sola chiusura UART. In vincoli.json 168 prove di erosione e ricostruzione delle otto linee MDI, invariate.
- Un solo contorno di massa per piano, 324 → 326 vie comuni con le due cuciture a (50,036765 · 22,361283) e (73,200 · 3,060) mm. In1 con 2,739156 mm² di perdite locali e 0,845761 mm² di recuperi, In4 con 2,738735 e 0,847573 mm². Controllate le 24 e 18 intersezioni del rame con le perdite. Nessuna nuova lacuna esterna agli antipad propri. Per WIFI_D1 su R2011.1 il tratto finale ripercorre il 49,4% di 61d85a59. L'intersezione con la finestra di +3V3_SYS su In4 misura 71.108,882472 µm² sul padre e sul candidato, differenza geometrica nulla in entrambe le direzioni. Sui due assemblaggi coincidono 578 proiezioni comprese tutte le MDI, l'UART e le modifiche locali.
- Distanze dal ritorno comune più vicino in mm, nell'ordine da U1 a J3, 1,246377 · 0,726570 · 0,833741 · 1,173936 · 0,938736 · 1,361324. WIFI_CLK presso FB2001 passa da 2,670 a 1,494 mm, WIFI_D0 da 2,441 a 0,854, WIFI_HOST_WAKE da 1,907 a 0,576, PHY_TXD1 da 0,843 a 0,727. Due sole distanze peggiorate, RESET_N da 1,236 a 1,258 e +3V3_IO da 1,261 a 1,386 mm.
- Margini minimi oltre regola in µm sulle modifiche dopo esportazione Gerber ed Excellon. Pista–rame 0,166, pista–foro 0,387, pad–rame 1,833, pad–foro 7, anello–rame 0,174. Ai centri CAD foro–rame 0,181, foro–pad 1 e foro–foro 2,118. Ai centri di foratura arrotondati foro–rame 0,108, foro–pad 1 e foro–foro 2,351. Anello minimo nominale 125 µm, residuo geometrico dopo l'arrotondamento 124,632 µm. Courtyard minimi 35 µm fra FB2001 e J2001 e 660 µm fra C423 e L1001.
- Invariati gli UUID riservati e gli inviluppi AON, G9, T9, F10 e H8105. Vicino a J3 il margine per il rame cambiato resta di 11,021 µm simulando +5V_ADDON e9ab9573 a 1,20 mm. Sul +5V_MAIN la riserva a683aaed è verificata a 1,25 mm sull'intero asse, compresa la sezione locale da 1,20 mm. Per 0fc2156a sono stati verificati 1,40 mm su tutto l'asse all'interno del riquadro di prenotazione, con estremità tonde. Compresa la foratura esportata restano rispettivamente 6,000 e 7,362 µm oltre regola. Gli allargamenti sono solo simulati.

I margini più stretti sono submicrometrici. Restano aperte la qualifica CAM e delle tolleranze di montaggio, le verifiche di corrente, rumore, disaccoppiamento, ritorni ad alta frequenza, ritardi SDIO e RGMII, accoppiamento e compatibilità elettromagnetica. Questa è una prova geometrica e di continuità, senza qualifica di produzione.
