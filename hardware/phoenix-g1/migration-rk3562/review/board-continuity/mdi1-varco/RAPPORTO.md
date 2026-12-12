# MDI0 e MDI1 P da U22 a J2

Dal padre mdi3-jack 498a0f5046521862f3a6420c1bced5cf2d298117. Dalla radice con TMPDIR impostata eseguire

```bash
PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-mdi1-varco.sh
```

U22 sul retro a (72,58 / 26,52), C2002 ruotato a (69,82 / 27,54). GND e WIFI_REG_ON spostate con raccordo di WIFI_HOST_WAKE su In3. MDI0 su B.Cu da 0,20 mm. Nessuna modifica al pinout. Le tre fusioni lasciano 195 aperture su 167 reti. Ricarica con 1012 coppie precedenti, tre nuove, 1219 controlli e quattro USB. Progetto, regole, librerie e 121 firme DRC invariati. Hash del padre e del PCB in verifica.json.

Residui minimi in µm sul Gerber rispetto a 200 di rame e 250 verso foro estraneo.

| Rete | Rame | Foro |
|---|---:|---:|
| MDI0 P | 8 | 162,045 |
| MDI0 N | 0 | 260,261 |
| MDI1 P | 0 | 671,438 |
| GND | 15 | 90 |
| WIFI_VBAT | 48,145 | 123,145 |
| WIFI_REG_ON | 55,595 | 155,595 |
| WIFI_HOST_WAKE | 213,178 | 288,178 |

Anelli con almeno 15 µm residui, fori verso rame estraneo 90 µm residui, fori verso land 287,5 µm residui. In1 e In4 perdono localmente 0,391618 mm² ciascuno al nuovo antipad WIFI_REG_ON. Solo la stessa rete interseca la perdita. Ritorno comune a 0,856 mm, nessuna distanza pregressa peggiora. Piste modificate coperte fuori dagli antipad propri e pad riposati coperti.

MDI0 P 7,209178 mm, N 6,956123 mm. Scarto planare 0,253055 mm. Resta da qualificare la tolleranza al lancio N al limite, l'accoppiamento del tratto ripiegato, l'impedenza, il ritardo dopo i raccordi U5, il bypass Wi-Fi e la protezione ESD. MDI1 P misura 5,427925 mm. MDI1 N e i rami PHY restano aperti. Il passaggio fra MDI0 N e MDI1 P conserva 2,589 µm residui sul diagonale. Entrambi i lanci hanno un punto a margine nullo. Nessuna qualifica produttiva.
