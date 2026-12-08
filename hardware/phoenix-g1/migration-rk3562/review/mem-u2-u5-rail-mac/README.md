# MEM-U2-U5-RAIL-MAC

Il checkpoint LCSC `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`
ha 289 aperture e 121 firme DRC. Il lotto prova il raccordo del pad U2.U5
al segmento alimentato `052d3ba4-e242-490e-bbc3-e619a9710126` presso
(28,902164; 11,295710) mm. Il riferimento locale è U2.R5 sul rail
+1V1_LPDDR4. U2.T5 è su GND. Le pose aggiungono soltanto piste F.Cu da
0,20 mm nel perimetro x27,60–29,08 e y10,95–13,10 mm.

| Posa | Nuove firme DRC | Esito |
|---|---:|---|
| Diretta | 2 | Il foro della via DQ4_B dista 0,2246 mm dal rame aggiunto, contro 0,2500 mm richiesti. Il DRC segnala anche un ponte di maschera con U2.T5. |
| Deviazione ovest | 3 | Corto con la via DQ4_B, clearance insufficiente dalla pista DQ4_B e dal ramo GND di T5. |
| Deviazione ovest con lancio sfalsato | 4 | Corto e clearance foro sulla via DQ4_B, due clearance insufficienti dal ramo GND di T5. |

La via DQ4_B è `b1c08b49-54db-4267-b902-9c080b700536` a
(28,400; 12,250) mm. Il ramo GND coinvolto è
`e9d384b5-e15b-4a53-867f-30e94b31cba9`. Il [replay](evidence.json)
riporta gli UUID e le coordinate di ogni firma nuova.

Dopo il salvataggio e la ricarica, ogni posa conserva le 121 firme DRC
del padre per tipo, gravità, UUID e posizione, le 917 coppie pregresse
e i quattro controlli del selettore USB. U2.U5 raggiunge L403.2 e il
collegamento preesistente U2.R5–L403.2 è conservato. Le aperture scendono
da 289 a 288 nel conteggio grezzo di ciascuna copia. Tutte le pose sono
respinte per DRC. Il saldo è di 0 chiusure idonee e 0 adottate.

I poligoni salvati dei piani GND In1 e In4 sono identici al padre.
L'evidenza riporta i campioni sull'asse del nuovo rame rispetto a In1
e la resistenza geometrica del solo raccordo assumendo rame da 35 µm
a 20 °C. Caduta sotto carico, risposta transitoria e fabbricazione
restano da qualificare. Per proseguire occorre concordare la riposa
della via DQ4_B o del ritorno di T5 con i titolari del fanout e dei
ritorni.

## Riproduzione

Dalla radice del feature branch con KiCad 10.0.7 ARM64 e il Python
incluso. Il replay riusa `verify_layout_delta.py`,
`make_join_checkpoint.py` e la procedura del lotto Mac precedente.
Genera i PCB in una directory temporanea e registra i relativi SHA-256.

```sh
p=hardware/phoenix-g1/migration-rk3562
r="$p/review/mem-u2-u5-rail-mac"
out=$(mktemp -d /tmp/phoenix-u5.XXXXXX)
ki_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$ki_python" "$r/trials.py" \
  "$p/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc" "$out" > "$out/evidence.json"
cmp "$r/evidence.json" "$out/evidence.json"
```
