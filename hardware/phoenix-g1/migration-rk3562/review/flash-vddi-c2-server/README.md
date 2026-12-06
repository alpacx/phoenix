# FLASH-VDDI-C2-SERVER

**Sospeso.** Sul checkpoint LCSC restano aperti C8001.1–U8001.C2 e i ritorni di U8001.C4/N2/N5. C8001.2 conserva i suoi otto collegamenti GND alla eMMC. Saldo del lotto **0 chiusure accettate**.

## Base e perimetro

La prenotazione `ddc0b952f5dc` su `feature/flash-vddi-c2-server` ha padre Git `246620013f67d3baab3c46683687639369c4bdd6`. I lock del lotto e di `zona-FLASH-C2-C4-coesecuzione` riportano lo stesso proprietario, padre e worktree. Il lock storico FLASH conserva il suo titolare. Le prove sono circoscritte a x29–39 / y5–15 mm, con posa su B.Cu e In3.Cu e solo riempimento per i piani In1/In4. Le vie passanti sono state verificate anche contro gli strati attraversati. La sola pista preesistente riposata sulle copie di prova è il raccordo C8001.2 `4f8427f4-8385-4701-aae6-fa62d09d4ee2`.

Il [manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) ha SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. Il PCB adottato e il suo padre CAD hanno rispettivamente SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` e `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. KiCad 10.0.7 riproduce 289 aperture e le 121 firme `via_dangling` per tipo, severità, UUID e coordinate. Sono verificate tutte le 917 coppie del layout e, nella copia combinata, quattro coppie del selettore USB con zero nuove segnalazioni e 289 aperture. [Verifiche dei piani e USB](pose-verification.json)

## Uscita da C2 e ritorni

| Pad | Centro in mm | Quattro land adiacenti su B.Cu |
|---|---|---|
| U8001.C2 | 35,25 / 11,25 | C1, C3, B2, D2 |
| U8001.C4 | 36,25 / 11,25 | C3, C5, B4, D4 |
| U8001.N2 | 35,25 / 6,25 | N1, N3, M2, P2 |
| U8001.N5 | 36,75 / 6,25 | N4, N6, M5, P5 |

I centri dei quattro land adiacenti formano un rombo chiuso. I land, tutti tondi da Ø0,25 mm, appartengono a reti diverse da quella del pad bersaglio o sono privi di rete. Sui lati del rombo, al centro del varco più largo ci sono 0,353553 mm dal centro del land più vicino. Con clearance da 0,20 mm restano 0,057107 mm di larghezza complessiva per attraversare il varco. La regola richiede 0,20 mm per VDDI e GND in quest'area. Il rame mobile intorno al rombo aggiunge ostacoli a questo limite geometrico.

Per una via ordinaria centrata, la clearance migliore è 0,150 mm, contro 0,200 mm. Un centro spostato entro 0,445 mm dal pad bersaglio ha ancora un land adiacente a distanza ≤0,500 mm, mentre la via Ø0,45 mm richiede 0,550 mm. Questo disco di ricerca comprende il contatto diretto via–pad e anche il contatto con un raccordo locale da 0,20 mm. La mezzeria di quel raccordo resta entro 0,12 mm dal bersaglio, perché su quel raggio il land più vicino dista al massimo 0,424 mm contro 0,425 mm richiesti. Il limite di 0,445 mm somma tale raggio, la semilarghezza della pista e il raggio della via. Una via di diametro maggiore contiene un disco da Ø0,45 mm traslabile verso il bersaglio, con la stessa impossibilità di contatto libero. Entrambi i limiti valgono anche per C4, N2 e N5. La transizione laser adiacente dal retro terminerebbe su In4, riservato al piano. Una tecnologia che salti In4 richiederebbe una costruzione e una qualifica al di fuori della delega attuale.

I tratti LCD_BL_PWM su F.Cu `fdaf45ab-9972-436e-b992-3f9c4457618e`, `0288652c-5ce2-4233-a366-f32302b5f76c` e `7aa3cff4-dac5-4612-a6f0-a547e9eb32a9` interferiscono con la via passante di C2. Su In3 interferisce anche LPDDR4_RESETN `9e53c49a-4dfe-4d63-8e45-27f2b9b46992`. La via GND esistente `0f67d6b0-1283-4386-b811-b62392c16220` interferisce con la prima posa di C8001. Presso N5 il ramo 1,8 V `55a234c6-d18f-45b3-8c72-333fced6ac30` e il tratto 3,3 V `e7f71361-6406-4f83-bf0b-b65a14f01414` interferiscono con il barile di ritorno. Gli UUID e le coordinate di tutte le coppie segnalate sono nel [risultato](native.json). Riposare questi ostacoli non libera il passaggio fra i land e non giustifica interventi sulle connessioni pregresse presso N2/N5.

## Prove su copie ricaricate

| Ipotesi | Firme DRC aggiunte / rimosse | Aperture diagnostiche |
|---|---:|---:|
| Pista B.Cu da 0,20 mm verso C1/B2, posa originale | 8 / 3 | 288 |
| Via PTH centrata Ø0,45/0,20 mm e collegamento In3.Cu | 10 / 3 | 288 |
| C8001 a 30,45 / 13,35 mm con C8001.2 ripristinato | 2 / 0 | 289 |
| C8001 a 30,45 / 13,35 mm, via C2 sfalsata e collegamento In3.Cu | 23 / 3 | 288 |
| C8001 a 30,45 / 13,55 mm con C8001.2 ripristinato | 0 / 0 | 289 |
| Vie PTH GND centrate su C4/N2/N5 | 8 / 0 | 286 |

La posa a y13,55 mm conserva le 917 coppie, gli otto ritorni verificati da C8001.2 e il selettore USB. È una prova di fattibilità della posa, con VDDI e i tre pad di ritorno ancora aperti. Tutti i coupon con un tentativo di chiusura riportano nuove violazioni, inclusi corti. Le differenze di aperture del ratsnest contano solo come diagnostica. Nelle ripetizioni, la prova GND ha conservato i conteggi e KiCad ha alternato i land equivalenti indicati per tre violazioni alla stessa distanza. Il JSON conserva le firme di una riesecuzione.

Per la parte elettrica lo studio `fb17154` indica un margine modellato di appena 0,41 mV per una posa vicina su 7628, con 1 µF efficace e il transitorio ipotetico di 50 mA con salita di 10 ns. Quella posa e i parametri del modello sono distinti dai coupon qui provati. Senza un'andata e un ritorno accettati sul PCB, il margine del lotto resta indeterminato. La misura fisica prevista dallo studio è la tensione differenziale C8001.1–C8001.2 durante il carico eMMC. Zero misure fisiche in questa consegna.

## Riproduzione

Preparare una copia privata dell'albero `hardware` con i riferimenti libreria risolvibili. Con KiCad CLI e Python KiCad 10.0.7 sul PATH, dalla radice del repository:

```sh
R=hardware/phoenix-g1/migration-rk3562/review/flash-vddi-c2-server
python3 -B "$R/probe.py" "$COPIA_PRIVATA/hardware/phoenix-g1/migration-rk3562" "$OUTPUT_PRIVATO" > "$OUTPUT_PRIVATO/native.json"
python3 -B "$R/check_pose.py" "$COPIA_PRIVATA/hardware/phoenix-g1/migration-rk3562" "$OUTPUT_PRIVATO" > "$OUTPUT_PRIVATO/pose-verification.json"
cmp "$R/pose-verification.json" "$OUTPUT_PRIVATO/pose-verification.json"
```

Usare una cartella di output vuota fuori dal checkout. Lo script salva, riempie le zone, ricarica e verifica ogni copia. `check_pose.py` rimappa gli URI storici nella copia privata ed esegue il verificatore USB del [checkpoint LCSC](../../experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/README.md) per padre e posa isolata. I conteggi DRC dei coupon sono diagnostici. Il confronto include tutte le firme aggiunte e rimosse e le verifiche di continuità non equivalgono a un'accettazione elettrica in presenza di corti.
