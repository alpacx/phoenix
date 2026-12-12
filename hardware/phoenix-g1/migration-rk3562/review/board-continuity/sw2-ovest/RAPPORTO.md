# U4.9 verso L402.1 su F.Cu

Padre 98979db4c848, layout-auto-208-c22a9882.json. Riprodurre dalla radice con PHOENIX_REGISTRY sul registro e bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-sw2-ovest.sh. SHA-256 eb803e2746bcea2633fe38a59001cee42e5a6d6c352fe2db541d28d8d1119b83.

Una fusione dopo refill e ricarica, 207 aperture su 169 reti. Conservate 1002 coppie, 1207 controlli compresa la nuova coppia, più quattro USB. Nessuna differenza fra le 121 firme DRC per UUID e posizione. Progetto, regole e librerie invariati.

C421 e C422 scendono di 0,17 e 0,18 mm. C445 ruotato preleva +1V8_SYS dal ramo occidentale, R8006 scende di 0,35 mm. VCCA_1V8 passa sul retro senza la transizione a (55,6 / 8,69). La via RECOVERY_ADC a (51,18 / 11,38) ha ritorno comune a 1,2732 mm. Nessun ritorno comune più lontano. Perdita di piano solo sotto i due lanci ADC nella propria apertura, 0,08504 mm² per lato. SW2 interamente riferito a In1.

Residui in margini.json, in µm. Piste verso rame almeno 10, verso fori estranei 90, anelli modificati 5,13, foro verso land sulle vie cambiate 190,09. Sui land spostati, distanza conservativa dal foro al rettangolo del pad meno 100 µm sulla stessa rete o 250 µm su reti diverse, minimo 30 µm a C421.1.

SW2 largo 0,20 mm per 10,035 mm, senza via. Qualificare corrente, perdite, emissioni e accoppiamento con ADC, impedenza del nuovo ramo C445, CAM e assemblaggio. Il banco C432 resta separato.
