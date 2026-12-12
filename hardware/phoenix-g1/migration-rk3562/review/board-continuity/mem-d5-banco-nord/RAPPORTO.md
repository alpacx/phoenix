# U2.D5 sul banco LPDDR4 a 1,1 V

U2.D5 raggiunge L403.2 con una pista frontale da 0,20 mm lunga 0,511 mm, una PTH da 0,45/0,20 mm a (29,210; 3,820) mm e un raccordo In2 da 0,25 mm lungo 1,090 mm. Le due piste totalizzano 6,92 quadrati di rame. Con rame ideale da 35 µm su F.Cu e 18 µm su In2, a 20 °C, la resistenza stimata delle sole piste è 5,4 mΩ. Distribuzione delle correnti, impedenza del banco e transitori richiedono qualifica elettrica.

Il confronto fra le isole dei pad dopo refill e ricarica trova la sola fusione D5–L403.2. Restano 223 aperture su 172 reti. Passano 987 coppie cumulative, 200 controlli locali e di banco e quattro coppie del selettore USB. Le 121 firme DRC coincidono per tipo, gravità, UUID e coordinate. I file di progetto e regole coincidono con il padre. [Verifica](verifica.json) · [Delta DRC per oggetto](drc-delta.json) · [Selettore](selector.json)

La via GND del banco passa a (29,350; 4,550) mm e resta a 0,743 mm dalla nuova PTH di alimentazione. Una seconda PTH GND da 0,45/0,20 mm a (31,600; 4,450) mm serve U2.E8. Per tutte le vie preesistenti di segnale e alimentazione la distanza dalla più vicina via GND comune a In1/In4 si conserva o diminuisce. Le piste modificate rimangono riferite fuori dagli antipad propri. Il refill sottrae 0,589668 mm² per piano. Su In1 la proiezione interessa soltanto +1V1_LPDDR4 e GND, su In4 nessun oggetto dei due strati adiacenti.

C2306 trasla di 0,250 mm. C2307 ruota sul retro e si collega direttamente al rame +1V8_SYS del banco nord. Il suo ritorno da 0,46 mm misura 0,882 mm fino alla via GND esistente. Tutti e quattro i land conservano il riferimento. Il nodo +1V8_SYS che alimentava la posa precedente mantiene il raccordo da 0,60 mm e i due rami da 0,50 mm.

| Margine residuo nominale | Minimo |
| --- | ---: |
| Pista modificata verso rame estraneo oltre la regola locale | 6,123 µm |
| Pista modificata verso foro estraneo oltre 250 µm | 24,782 µm |
| Corona di via modificata verso rame estraneo oltre la regola locale | 7,014 µm |
| Foro di via modificata verso land oltre la soglia per la rispettiva rete | 10,000 µm |
| Foro di via modificata verso altro foro oltre 250 µm | 200,000 µm |
| Distanza tra courtyard dei passivi riposati e i componenti confinanti | 0,470 mm |

Il minimo foro–land è su C2306.2 verso GND, con distanza nominale di 110 µm. I minimi sono misure di layout e artwork nominali. Tolleranze di foratura e registrazione, resa di fabbricazione e comportamento sul banco restano aperti. [Gerber, forature, ritorni e margini per oggetto](margini.json)

Padre ufficiale `layout-auto-224-d71c7a3a.json`, commit `30d6ffa1853fab4f1839bb77d2014c56304775a4`. SHA-256 del candidato `a1b4965d2e0ba95f2895911b8bc8edd33f913e2d6dfd2cfc3b80adc38bab1dde`. Dalla root del worktree, con TMPDIR impostata, eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-mem-d5-banco-nord.sh`.
