# TX1 da J1 alle protezioni

**165 aperture su 148 reti.** Il PCB SHA-256 `9f18f0c2f3c543e36de91117718ed7bb16ad4ce53f9f9e124be5394d3526334b` deriva da pmu-u431-c465 in `018b05772ca52f524b2c564485d7252187a78733`. Manifest `layout-auto-167-52856dae.json` SHA-256 `1cd095cb781d49e2ed61f5308adfbe3ea40bb505ae3cc56c6ee5938ba776d836`, PCB padre `52856daef15fbbba074c008ce0f0e8abd67582c92276285305fe7ca3198b2885`.

Riprodurre dalla root con TMPDIR impostata e il percorso del registro in PHOENIX_REGISTRY.

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-tx1-u7-fronte.sh

## Geometria e continuità

U7 e U9 si scambiano le aree sul fronte. U7 passa a (10,625 · 17,395) mm e U9 a (11,720 · 20,490), entrambi a −90°. J1 e U6 restano fermi. La coppia **J1.A2–U7.1 e J1.A3–U7.2** misura 2,742706 mm per polarità, con zero vie e riferimento continuo su In1 per l'intera impronta delle piste. Gap minimo 0,250 mm. Il tratto da 0,30 mm sulla diagonale misura 0,714 mm su entrambe le polarità. All'ingresso e all'uscita le larghezze sono 0,25 e 0,20 mm. La ripartizione delle due larghezze differisce di 0,278 mm fra P e N. Lo skew geometrico nullo non stabilisce lo skew elettrico.

Sui due PCB ricaricati cambiano solo i due gruppi previsti, da 452 a 450. Verificati 2.008 pad, 1.043 coppie ereditate, due nuove, 796 controlli locali e quattro USB sul selettore. Tre tagli di coppia e due singoli riproducono le partizioni attese. Coincidono le 121 firme via_dangling per UUID, XY, tipo e gravità. I cambi di marcatori aperti sono nel delta. Identici regole, progetto, librerie, impostazioni e rame riservato. Restano aperti i due rami da U7 a C601/C602, i contatti RX1 e le uscite dati USB2 verso il SoC. Il lato mux dei condensatori e le protezioni di TX2/RX2 conservano le coppie già verificate.

## Protezioni e ritorni

Lunghezze degli assi delle piste in mm, escluse estensioni interne ai pad e barilotti. I conteggi di via sono quelli lungo ciascun percorso.

| Tratto | Padre | Candidato | Transizioni |
| --- | ---: | ---: | --- |
| A6 a U9.1 | 8,305 | 3,407 | 2 → 0 |
| A7 a U9.2 | 7,226 | 3,624 | 3 → 0 |
| B7 a U9.2 | 5,471 | 5,443 | 2 → 2 |
| A5 a U9.4 | 3,791 | 5,685 | 0 → 2 |
| B5 a U9.5 | 12,208 | 11,745 | 2 → 2 |
| U7.3 e U7.8 alla massa | 2,650 / 3,450 | 1,297 / 0,497 | 1 |
| U9.3 e U9.8 alla massa | 3,374 / 2,574 | 0,499 / 1,299 | 1 |

La riposa comporta un percorso più lungo e due passaggi di strato aggiuntivi per CC1 verso il clamp, da verificare in qualifica ESD. I ritorni più vicini alle due transizioni distano 1,542 e 0,656 mm. CC2 cambia strato vicino alla nuova cucitura a (13,685 · 19,270), distante 0,747 mm. Le altre due nuove vie GND sono accanto a U7.8 e U9.3. Restano ferme tutte le 304 masse comuni pregresse, ora 307. Nessuna via superstite si allontana dal ritorno più vicino. In1 e In4 restano ciascuno in un pezzo, recuperano 4,152689 mm² e ne cedono 1,726497. Nessuna scopertura oltre gli antipad propri fra gli oggetti modificati e quelli toccati dalla perdita. Risolto sul candidato anche il piccolo delta remoto di riempimento visto su una variante intermedia.

## Margini misurati sul disegno

* I due fori VBUS_RAW da 0,30 con anello da 0,15 mm si spostano a (7,110 · 18,690) e (9,263 · 18,360). Sul primo il raccordo da 0,62 porta a 309 µm il raggio di erosione sul collettore. VBUS_PROTECTED resta largo 1,50 mm e si allunga di 0,018 mm. Raggio 749 µm. USB_MAIN_ENABLE si allunga di 0,029 mm. Sul dispositivo USB e su CC il raggio minimo è 99 µm.
* Nei Gerber l'inviluppo da 0,35 mm lungo tutta la verticale AON su In3 conserva almeno 12 µm oltre il minimo. Verificati anche la spalla sud, la diagonale, il tratto nord e il collegamento su F.Cu con le riserve di spostamento. Nessuno di questi oggetti è modificato.
* Margine nullo oltre i 200 µm sul raccordo VBUS verso la piazzola A3, vicino ai pad di massa per N e CC1 e fra pad a passo fisso. Il tratto D− verso la massa più vicina conserva 2 µm, D+ verso CC1 2,575 µm. Dai file Excellon residui fra fori da 206,44 µm, verso i pad della stessa rete da 14,5 µm oltre i 100 di studio, verso i piani da circa 0,499 µm. Anelli di almeno 125 µm. Courtyard liberi per 345 µm. Otto fori rimossi e otto aggiunti, compresi gli spostamenti.

Restano aperte impedenza con stack effettivo, carico e prosecuzione del clamp, skew elettrico, ESD inclusi i percorsi CC, capacità di corrente, CAM e assemblaggio sotto J1. Nessuna qualifica di produzione.

[Manifest](manifest.json) · [Connettività](verifica.json) · [Delta DRC](drc-delta.json) · [Selettore](selector.json) · [Gerber, fori, ritorni ed erosione](margini.json)
