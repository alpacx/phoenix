# Pull-up di WIFI_CMD dal SoC

Padre ufficiale `layout-auto-193-1a960f81.json` al commit `d7fcf5e99df1`. SHA-256 manifest `2164679dcd7bff7b55644441ee9881f93331deb0cb29fc1560143f6330f9b7f7`, PCB `1a960f8106eb83ab74136a82d32b3f7fb9f5c4ae07cfb0b0e082e7552ead3885`. Candidato `d5a4d2ebc63e38a9d3add42ade6e5cabd4111a008928816776c9f4676b6a472f`.

U1.T27 raggiunge R2014.1 con 2,731 mm da 200 µm su F.Cu. Resta il lato U25.16. Il pull-up da 47 kΩ si alimenta da Y2001.4 con 250 µm. Il ramo IO liberato termina sulla giunzione In2 a x 30,8 mm. Tolta la PTH dedicata a (25,1 / 9,5). U1.P26 e M27 raggiungono una nuova massa comune da 450/200 µm a (49,966 / 19,820). Per evitare il foro, i due rami di +1V1_LPDDR4 su In2 e la dorsale +3V58_WIFI su In3 cambiano asse conservando larghezze e terminali esterni. Sulla via di massa di J2001 si conservano gli anelli connessi. Nessun movimento di U1, U2, U25 o del connettore RF. Nessun intervento sulle riserve di terzi.

Per ricavare il varco di R2014, FB2001 sale di 55 µm, Y2001 e R530 scendono rispettivamente di 235 e 120 µm. La presa di WIFI_VBAT da 800 µm si allinea alla ferrite mantenendo i due ingressi PTH. Il rame di WIFI_LPO_SRC resta di 2,549 mm, con il pad di uscita ancora connesso a R2003.1.

## Riscontri nominali

- Ricarica e refill, unica fusione dichiarata. 192 aperture su 167 reti. Restano tutte le 121 firme DRC per UUID e XY senza aggiunte. 1.018 coppie di layout inclusa la nuova, 131 controlli locali e 110 di banco, 1.259 in totale, poi quattro USB. DRC del combinato equivalente. Regole, progetto e tabella delle librerie invariati.
- Nessun rame toccato fuori riferimento oltre gli antipad locali della propria rete. In1 e In4 guadagnano ciascuno circa 0,580 mm² senza perdita sotto rame. 299 vie comuni contro 298, nessun peggioramento della distanza alla massa più vicina per le 487 vie non GND rimaste. La via +3V58_WIFI a (50,3 / 18,6) passa da 1,280 a 1,265 mm.
- Gerber X2 ed Excellon. Minimi sulle piste riposate 220 µm verso rame e 261,860 µm verso fori, residui 20 e 11,860 µm. Sui pad mossi 205 µm verso rame e 332 µm verso fori, residui 5 e 82 µm. Minimo tra i cortili 5 µm. Nuova via GND verso U1.P27 con 149,556 µm di rame (73,356 µm oltre la regola locale 76,2) e 274,556 µm dal foro. Anelli radiali 125 e 150 µm. Il foro di massa presso J2001 mantiene 120,048 µm dalla land omonima oltre la guardia di 100 µm.
- Erosione del rame locale alla risoluzione di 1 µm. I due rami DDR sopportano raggi 449 e 299 µm, la dorsale Wi-Fi 499 µm e l'attacco a C2001 399 µm. Per il ponticello sul lato PHY il test fra centro pad e ultima via arriva a 270 µm. CMD e il suo bias superano 99 µm. Prove geometriche senza qualifica di corrente, SI/PI, tolleranze CAM, clock o radio.

Riproduzione dalla root con `TMPDIR` impostata e accesso ai commit storici tramite `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-sdio-cmd-soc.sh`. I delta per UUID con geometrie iniziali e finali, i punti di prova e i residui sono in `margini.json`. Le ordinate Excellon e Gerber hanno segno inverso rispetto alla scheda.
