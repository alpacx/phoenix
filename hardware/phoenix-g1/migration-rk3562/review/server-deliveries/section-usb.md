SOSPESO  
J1.A6–U9.1 ripristinato su In2. Il combinato conserva 121 firme DRC e supera 921 verifiche pregresse e 4 USB. Saldo cumulativo sulla copia **+1 chiusura** rispetto al padre adottato, **0 nuove** rispetto al combinato U9, **0 adottate**.

| Misura sul Gerber | Combinato U9 | Candidato | Limite |
|---|---:|---:|---:|
| Lunghezza D+ su In2 | 5,538427 mm | **5,308803 mm** | ≤ 5,310 mm |
| Lunghezza J1.A6–U9.1, esclusi i barilotti | 8,534998 mm | **8,305374 mm** | ≤ 8,310 mm |
| Distacco dalla corona CC1 | 276,041 µm | **333,850 µm** | ≥ 330 µm |
| Distacco dalla corona GND | 295,000 µm | **367,539 µm** | ≥ 360 µm |
| Distacco dalla dorsale VBUS_RAW | 400,000 µm | **437,766 µm** | ≥ 430 µm |

Il taglio dei cinque segmenti ha separato soltanto J1.A6 da U9.1. La riposa ha ripristinato tutte le **571 isole** del combinato U9. Dopo refill e reload restano **286 aperture su 189 reti**. Il ponte J1.A7–B7, le catene CC1/CC2 e i ritorni U9.3/8 sono rimasti continui. In1 copre tutta la nuova pista fuori dai due antipad terminali. La perdita aggiuntiva di riferimento sotto le piste fisse è **0 µm²**. Le forature PTH/NPTH coincidono e i due distacchi frontali da +3V3_AON misurano entrambi 300 µm. [Misure e verifiche](hardware/phoenix-g1/migration-rk3562/review/section-usb/dp-in2/summary.json)

La sezione resta sospesa con **31 aperture USB-C e 2 add-on**. Nessuna delle 23 reti aperte presenta due isole distinte nella finestra autorizzata. Il rapporto identifica i pad e l’ostacolo per ciascun gruppo. Restano da qualificare impedenza, simmetria con D− e tolleranze CAM combinate. [Classificazione dei gruppi e prove di riproduzione](hardware/phoenix-g1/migration-rk3562/review/section-usb/dp-in2/README.md)

Dopo un primo avvio interrotto durante il confezionamento, due esecuzioni complete hanno riprodotto byte per byte PCB ed evidenze. Il rollback ha restituito lo SHA del combinato U9. Tempo CAD osservato **0,089 h**. La consegna è locale e il PCB condiviso conserva lo SHA del padre.

| PCB | SHA-256 |
|---|---|
| Padre adottato | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| Combinato U9 di partenza e rollback | `b99245862512c2e25f7e32904253a050ab024dd3ceb3d263148818bb1a0b21d2` |
| Candidato | `47de204f5e6ca6e6c11c8bb92ddea3fd2e7c18edb9c5cf764a73bf07e5844bcb` |

CANDIDATO_PARZIALE hardware/phoenix-g1/migration-rk3562/review/section-usb/dp-in2/combined/phy-joint.kicad_pcb