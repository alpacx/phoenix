# MEM-U2-D8-F8-MAC

Due isole del rail +1V1_LPDDR4 su U2.D8 (31,200 / 4,125 mm) e U2.F8
(31,200 / 5,425 mm), sul checkpoint LCSC `8718a38e…`.
Perimetro F.Cu x30,75–31,70 e y3,85–5,80 mm. Land, componenti,
fori, piste preesistenti e regole mantenuti nelle tre prove.

| Posa | Rame aggiunto | Esito |
|---|---|---|
| Diretta | 1,300 mm × 0,35 mm | Attraversa la dorsale GND e il land E8. Distanza dal foro DQ12_A 0,2404 mm a fronte di 0,2500 mm richiesti. |
| Ovest | 1,590 mm × 0,20 mm | Incrocia il ritorno GND di E8 e la dorsale GND. |
| Est | 1,598 mm × 0,20 mm | Corti con la via e il lancio DQ13_A e con la dorsale GND. |

Le pose diretta, ovest ed est aggiungono rispettivamente 8, 10 e 9
firme DRC per UUID e posizione.

L'ostacolo che accomuna le tre pose è la pista GND da 0,20 mm
`328e3acf-2d34-4ba2-b7bb-2d7340570f3f`. Va da (31,725 / 4,250) a
(30,800 / 5,175) mm, dove prosegue con cinque raccordi fino a x30,725
(`936cb2ad-90ea-4aec-843c-0a4072789945`). La catena attraversa la
finestra da bordo a bordo e separa D8 da F8. Una riposa che conservi il
passaggio GND fra gli stessi due bordi continua a separare i pad.
Per riaprire il lotto occorre coordinare un allargamento oltre un'estremità
del ritorno oppure valutare un passaggio su un altro strato con
transizioni, continuità GND e impatto sul fanout DDR verificati.

KiCad 10.0.7 ricarica ciascun PCB e misura 288 aperture grezze contro 289
sul padre. Le tre geometrie uniscono D8 e F8 a livello topologico e tutte
sono respinte dal DRC. Il saldo sul checkpoint adottato è di zero
chiusure. Le distanze geometriche non qualificano il rail sotto carico,
il timing DDR o la fabbricazione. Ogni prova conserva 917 coppie
pregresse e le 4 del selettore USB. D8 resta isolato da L403.2.
La differenza geometrica nei riempimenti GND salvati In1/In4
è di 0 mm². Tempo osservato dal push della
prenotazione al completamento del primo replay circa 3 minuti.

Dalla root del feature branch, eseguire con il Python di KiCad.
Il replay riusa `make_join_checkpoint.py` per confrontare il rame
preesistente e `verify_layout_delta.py` per applicare il delta alla copia
del selettore USB e verificarne la continuità dopo ricarica.
`evidence.json` raccoglie hash, UUID, coordinate, DRC differenziale e
conteggi. I PCB delle prove vengono generati nella directory temporanea.

```sh
p=hardware/phoenix-g1/migration-rk3562
out=$(mktemp -d)
ki_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$ki_python" "$p/review/mem-u2-d8-f8-mac/trials.py" \
  "$p/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc" "$out" > "$out/evidence.json"
```
