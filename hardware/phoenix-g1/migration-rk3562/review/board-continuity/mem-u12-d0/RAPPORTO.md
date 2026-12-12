# Alimentazione di U2.U12 sul lato eMMC

U2.U12 raggiunge L405.2 con una sola nuova PTH da 0,45/0,20 mm in (34,800; 12,860) mm. Il raccordo frontale da 0,20 mm misura 0,440 mm. La pista su In2, larga 0,35 mm e lunga 17,065 mm, raggiunge il rail esistente in (50,900; 8,300) mm. U2.K12 resta connesso a L403.2. Delle sei aperture iniziali di +1V8_SYS restano quelle di U2.G9 e U2.T9, nelle finestre di terzi.

Il PCB ricaricato conta 234 aperture su 173 reti e conserva le 121 firme DRC per oggetto. Il confronto integrale delle isole trova la sola fusione attesa. Passano 976 coppie cumulative, i controlli locali e le quattro coppie del selettore USB. Padre layout-auto-235-399d3c64.json al commit 5b72519d72c40bb8ce2587712579f5fe92b4e0ac. SHA-256 del candidato 5d47a901857350614d59a40999550d6d25992992ab62d386610d5084ec18d4d0. [Continuità](verifica.json) · [Delta DRC](drc-delta.json) · [USB](selector.json) · [Replay](../replay-mem-u12-d0.sh)

EMMC_D0 mantiene U8001.A3–R8001.2. Il tratto modificato resta su In2 a 0,20 mm e passa da 5,09424175 a 5,09424196 mm. Conserva l'uscita dalla via di origine e il confronto poligonale dà zero superficie aggiuntiva fuori riferimento alla risoluzione del controllo. Il ramo host verso U1.J25 resta aperto. LCD_BL_PWM conserva U1.L1–R1801.1. La deviazione frontale da 0,20 mm misura 4,806 mm contro 4,701 mm del padre e mantiene il riferimento. L'apertura della nuova via sottrae 0,388165 mm² su ciascun piano e interessa esclusivamente rame +1V8_SYS. La massa comune più vicina è a 1,730 mm. Per le 471 vie di segnale e alimentazione pregresse la distanza dal ritorno comune conserva o migliora il valore del padre. [Misure Gerber e forature](margini.json)

| Misura nominale | Margine residuo |
| --- | ---: |
| LCD_BL_PWM verso la corona della nuova PTH sul fronte, 205,000 µm | 5,000 µm oltre 200 |
| EMMC_D0 verso la corona nuova su In2, 212,401 µm | 12,401 µm oltre 200 |
| Pista modificata verso foro estraneo, minimo 271,604 µm | 21,604 µm oltre 250 |
| Foro nuovo verso land estraneo, minimo 291,503 µm | 41,503 µm oltre 250 |

Per i soli 17,065 mm su In2, con resistività del rame assunta pari a 0,01724 Ω·mm²/m, la resistenza stimata è 24 mΩ con rame da 35 µm o 48 mΩ con rame da 17,5 µm. Il calcolo esclude via, raccordo frontale, rail a monte e variazioni di temperatura. Corrente disponibile, risposta al transitorio e margini di fabbricazione restano da qualificare.
