# Due coppie Ethernet da U23 a J2

Replay cumulativo dal padre j2-schermi 308996ba7e0606a737073d6e96da8ace9228ec5d con TMPDIR impostata e PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-mdi3-jack.sh dalla radice. Hash del padre e del risultato nel manifest.

43 segmenti sul retro da 0,20 mm. Nessuna via aggiunta. Margini residui in µm sul Gerber rispetto a 200 di rame e 250 sui fori estranei.

| Ramo | Lunghezza mm | Rame | Foro |
|---|---:|---:|---:|
| MDI2 P | 9,315929 | 36,396 | 136,396 |
| MDI2 N | 9,676539 | 0 | 104,649 |
| MDI3 P | 14,937877 | 0 | 104,649 |
| MDI3 N | 14,937880 | 36,396 | 136,396 |

MDI2 N e MDI3 P al limite presso la massa di U23. Nessun vuoto di In4 sotto le piste fuori dagli antipad propri. Piani e distanze di ritorno conservati. Il tratto compensato di MDI3 P resta su B.Cu con In4 interposto verso le piste interne. Scarti geometrici 0,360610 e 0,000003 mm. Restano da qualificare tolleranze CAM, impedenza, accoppiamento della serpentina e ritardo complessivo dopo i lanci U5.

1008 coppie precedenti e quattro nuove, 1216 controlli, 198 aperture su 167 reti. Nessuna variazione delle 121 firme e quattro controlli USB superati. Entrambe le coppie ancora aperte lato PHY.
