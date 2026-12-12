# C1609 sul banco VDD_LOGIC di U1

Padre 09f18b446ee5ffa3335f8e503ad7f6ac9ad5d35a, layout-auto-220-b13a7a96.json. SHA-256 aa4bbf2458629c359cfe0b79fc7de8ec921b1e6b87c4c39591877f8a060554f3. Dalla root eseguire bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-logic-c1609-ovest.sh con TMPDIR impostata.

U1.1G10 raggiunge C1609.1 dal banco 1J10 attraverso la PTH 0,45/0,20 in (44,55 / 20,35). Il ramo da 0,20 mm misura 5,277 mm e passa a ovest di C1618. Restano quattro aperture VDD_LOGIC incluso L401. Il ramo serve il condensatore, la portata del collegamento al regolatore resta da progettare.

C1618 ruota a 0° in (45,29 / 19,01), C1609 passa a (45,42 / 17,46). Il ritorno posteriore passa per C1634.2 verso GND (45,198 / 21,077). La via GPU in (45,235 / 19,135) riduce la distanza dal ritorno comune da 1,961 a 1,942 mm. La via LOGIC dista 0,974 mm dalla stessa massa. Nessun aumento sulle vie precedenti. Deviazioni CPU da 0,8 mm, GPU da 0,4 e 0,3 mm, SDA e +3V3_IO da 0,2 mm. Perdita per piano 0,734908 mm² solo sotto VDD_LOGIC e VDD_GPU. Nessun tratto modificato fuori riferimento oltre gli antipad propri.

| Residuo minimo sui film | µm |
|---|---:|
| Pista–rame | 10,000 |
| Pista–foro estraneo su PMIC_SDA | 2,134 |
| Anello–rame | 80,000 |
| Foro nuovo o mosso–land | 32,001 |
| Foro–rame estraneo | 27,446 |
| Foro–foro | 523,875 |
| Land riposato–foro | 155,000 |

Una fusione, 219 aperture su 172 reti. Passano 1195 controlli incluse 990 coppie pregresse, quattro USB e confronto delle 121 firme per oggetto. Regole, progetto e tabella invariati. Margini nominali, da qualificare tolleranze CAM, disaccoppiamento, SI e comportamento sotto carico.
