# Pull-up MDIO al PHY

Padre sw2-ovest in db0a5dfc9b561eccb9270ea439dc27d0fcd5c9f7, layout-auto-207-eb803e27.json. SHA-256 del candidato d49d2cce912f8176b04b25c2d16249249507cbb16275d6665455bf026cb953f3. Dalla radice eseguire bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-mdio-est.sh.

Unica fusione U5.14–R514.1. Restano 206 aperture su 169 reti, incluso il tratto verso U1.AC2. Dopo refill e ricarica 1003 coppie pregresse, 1208 controlli totali e quattro USB aggiuntivi. Delta nullo sulle 121 firme per oggetto e coordinate. Progetto, librerie e regole invariati. R514 a (66,94 / 31,05) sul fronte. Rimossa la derivazione verso la vecchia via a (63,6 / 37,8), ripristinata la continuità del ramo U5.40 su In2. Il reset passa su In3 a nord della riserva H8105.

## Margini da Gerber ed Excellon

| Rete | Tratti cambiati mm | Residuo rame µm | Residuo foro estraneo µm |
|---|---:|---:|---:|
| ETH_MDIO | 1,326 | 0 | 400,407 |
| PHY_RESET_N | 6,197 | 0 | 100 |
| +3V3_PHY | 8,097 | 0 | 87,081 |

I colli al passo del PHY sono al limite nominale. Distanza conservativa bordo foro–rettangolo R514 di almeno 505 µm sul pad 1 e 380 µm sul pad 2. Via reset 0,45/0,20 mm con residui minimi anello–rame 10 µm e foro–rame estraneo 85 µm. Ritorni comuni a 2,095 e 1,014 mm. Nessun ritorno pregresso più distante. Perdita di 1,154 mm² su ciascun piano. Su In1 coinvolge anche 0,00191 mm² della pista di alimentazione e 0,00000836 mm² del pad di alimentazione. Su In4 interessa il reset. Nessuna area delle piste cambiate fuori riferimento oltre gli antipad propri secondo margini.json. Da qualificare tolleranze CAM, transizioni del reset, caduta e corrente sul ramo PHY e integrità del bus completo.
