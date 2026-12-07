# ETH-MDC-AC1-U513-SERVER

**Sospeso.** U1.AC1 (36,500; 24,500) e U5.13 (65,400; 32,000) restano separati sulla rete ETH_MDC. Saldo 0, con 289 aperture su 189 reti. Il collo di bottiglia decisivo è il lancio da U5.13.

## Base e autorizzazione

Il branch `feature/eth-mdc-ac1-u513-server` parte dalla prenotazione `bd3a19e7c5a85cc544036a2b6a0b12f789ebbace`, figlia di `469f5eb371e6e63d8582e24f98a7687534e94902`. La riga in lavorazione, il lock del lotto e la delega `2466200` concordano sul perimetro. I lock ETH, zona-U1-escape e zona-U5-PHY restano ai titolari. Lo studio storico `db5823a` e l'inventario storico delle isole MDC sono stati riletti prima delle prove.

Il [manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) ha SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. Il PCB in copia e quello adottato hanno SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il DRC nativo KiCad 10.0.7 sul padre ricaricato riproduce 121 firme per tipo, severità, UUID e XY e lo stesso conteggio di aperture per rete. L'elenco delle coppie selezionate dal DRC per rappresentare le aperture può variare anche a parità di conteggio per rete.

## Prove su copie

| Prova | Esito |
|---|---|
| Riposa TXD3 sul lato U1, sei segmenti identificati in `study.py` | 917 coppie conservate, zero nuove firme. A 25 µm l'area campionata raggiungibile da AC1 passa da 134 a 119 punti, zero uscite e zero siti PTH in entrambe le pose. |
| Riposa reset sul lato U5, segmento `08d07ba9-5b43-4aff-8e6d-6ffa95e5f7de`, raccordi conservati agli estremi | 917 coppie conservate, zero nuove firme. I 23 punti raggiungibili a 25 µm restano confinati, zero siti PTH. |
| Ripose congiunte e lancio frontale verso (65,900; 32,000) | Corto con il tratto fisso PHY_RESET_N. |
| Ripose congiunte e via passante Ø0,45/0,20 mm a (65,775; 32,000) per accedere a In2/In3, con refill | Quattro violazioni di clearance, due di clearance foro e due corti, con +3V3_PHY su In2 e +1V0_PHY su In3. Il foro conserva 0,2092 mm da ciascuno dei pad 12 e 14 rispetto a 0,2500 mm richiesti. |

Tutte le prove ricaricate conservano le 917 coppie, inclusa R514.2–C515.1, e lo stesso inventario di aperture per rete. I record GND su In1/In4 sono identici nelle ripose e nel provino frontale. Il provino PTH respinto modifica il riempimento, senza geometria di pista aggiunta sui due piani. Il selettore USB è stato rigenerato in copia sul padre e verificato con 917 coppie del layout e quattro proprie. [DRC e continuità](verification.json) · [Screening a 50 e 25 µm](launch.json) · [USB](usb.json)

## Vincolo che chiude il corridoio

La piazzola U5.13 è interamente nel rettangolo x65,000–65,750 e y31,800–32,200 mm. Il rame fisso dista dai lati del rettangolo al più 0,200 mm a ovest (U5.41) e a est (PHY_RESET_N) e 0,141422 mm a nord e a sud (U5.14 e U5.12). Una pista da 0,20 mm richiede 0,300 mm fra la sua mezzeria e il rame estraneo. Il tratto PHY_RESET_N che chiude il lato est è `d07609f3-aed3-43c6-b085-263dfb28f009` a x66,050, con estremi y31,625 e y32,375. La sua mezzeria è fuori dalla finestra autorizzata U5.

In tutto il rettangolo il centro di una via dista al massimo 0,316228 mm dal più vicino fra i due land U5.12 e U5.14. Una passante da 0,45 mm richiede 0,425 mm al rame estraneo. Il deficit è quindi almeno 0,108772 mm anche ignorando il reset, i fori e il rame interno. Il blocco è geometrico e vale anche fra i punti della griglia. Un nuovo lotto dovrebbe rivalutare il confine del reset adiacente con il titolare ETH. Per il lancio frontale provato, se il tratto restasse verticale, la sua x dovrebbe essere almeno 66,300 mm per ottenere 0,20 mm di clearance. Questa quota descrive il solo ostacolo misurato e richiederebbe una verifica di tutto il nuovo percorso.

## Riproduzione

Preparare una copia privata con la stessa struttura di `experiments/`. Copiare il run LCSC con progetto, regole, `drc.json`, tabella e librerie footprint risolte. I file assenti dal checkout sono estraibili da `HEAD` con `git show` o `git archive`. I comandi creano i provini accanto al PCB passato, quindi il percorso deve puntare alla copia privata. Usare KiCad 10.0.7 e il relativo Python.

```sh
E=hardware/phoenix-g1/migration-rk3562
O="$E/review/eth-mdc-ac1-u513-server"
P=/percorso/copia-privata/experiments/phy-power-parallel
B="$P/runs/eth-cfg-ext-lcsc/phy-joint.kicad_pcb"
git show "db5823a:$E/review/eth-mdio-turnaround-route/study.py" > /tmp/eth-mdc-historical.py
"$KICAD_PYTHON" "$O/study.py" "$B" "$P/layout-eth-cfg-ext-lcsc.json" /tmp/eth-mdc-verification.json
python3 "$O/launch_screen.py" /tmp/eth-mdc-historical.py "$B" /tmp/eth-mdc-launch.json
```

Per USB usare `experiments/usb-current-selector/verify_layout_delta.py` sulla copia del manifest LCSC. Nella copia privata del selettore rendere disponibili le librerie del run LCSC sostituendo la tabella del selettore con quella LCSC e risolvendo `${KIPRJMOD}` rispetto alla directory del run. Il replay usa anche il padre storico `runs/pmic-image-ldo-c468/phy-joint.kicad_pcb`. Le evidenze consegnate descrivono verifiche CAD. Resta aperta la qualifica elettrica e produttiva.
