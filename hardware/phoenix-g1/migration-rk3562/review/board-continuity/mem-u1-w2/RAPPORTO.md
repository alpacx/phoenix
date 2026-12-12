# Alimentazione di U2.U1 e ritorno di U2.V1/W2

La catena dal padre recovery-d26 chiude U2.T4 e U2.U1 verso L405.2. Restano 236 aperture su 173 reti. Il confronto integrale delle isole conferma entrambe le fusioni, 974 coppie cumulative, i controlli locali e quattro coppie USB dopo ricarica. Le 121 firme DRC coincidono per gravità, UUID e posizione. Padre ufficiale layout-auto-238-85099056.json. SHA-256 del candidato 2754cf33a84dcd2c4d6fd788742170ce6f5284a720ef66ba3a2bfb1b6666b923. [Primo raccordo e margini](../mem-t4-rail/RAPPORTO.md) · [Verifica cumulativa](verifica.json) · [Delta DRC](drc-delta.json) · [USB](selector.json)

U2.U1 raggiunge il sito della precedente via GND in (24,950; 12,775) mm con 0,680 mm sul fronte. Una PTH da 0,45/0,20 mm porta +1V8_SYS su In3. La pista interna da 0,20 mm raggiunge la via di T4 dopo 3,644 mm. U2.V1 conserva il ritorno attraverso W2 e una nuova via GND da 0,45/0,20 mm in (26,750; 13,610) mm. Il raccordo frontale GND mantiene 0,30 mm di larghezza.

| Misura sul secondo raccordo | Margine residuo |
| --- | ---: |
| Foro GND verso il land DQ2_B, 270,312 µm | 20,312 µm oltre 250 |
| Foro GND verso rame estraneo, 267,115 µm | 17,115 µm oltre 250 |
| Foro +1V8_SYS verso land estraneo, 386,199 µm | 136,199 µm oltre 250 |
| Pista modificata verso foro estraneo, 260,846 µm | 10,846 µm oltre 250 |
| Piste verso rame estraneo | almeno 59,646 µm oltre la regola |

La nuova apertura interessa soltanto il rame +1V8_SYS che raggiunge la propria via. Tutte le vie pregresse di segnale e alimentazione conservano o riducono la distanza dalla massa comune. Le sette riduzioni comprendono entrambi i conduttori DQS0_B. Il margine foro–land più stretto dell'intera catena resta 10,882 µm presso T4. La registrazione CAM, il comportamento transitorio delle alimentazioni e il timing DDR restano da qualificare. [Misure Gerber e forature](margini.json) · [Replay](../replay-mem-u1-w2.sh)
