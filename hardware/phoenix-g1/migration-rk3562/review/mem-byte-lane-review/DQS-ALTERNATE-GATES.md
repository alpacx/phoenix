# DQS0_B · uscite alternative a vie U2 fisse

**Esito:** nelle geometrie provate, la coppia non raggiunge nessuna delle cinque sezioni alternative su In3 o In2. Il limite comune è il reticolo delle vie passanti attorno ai due lanci. In2 aggiunge restrizioni dovute a +1V1_LPDDR4 e +3V3_IO nelle sezioni più a est.

Il calcolo parte da PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. Mantiene entrambe le vie DQS e tutte le vie DQ4, DQ5, CS0N, CKE0 e CLKP. La nuova ricerca consente inversioni di marcia, cambi di direzione e variazioni di apertura della coppia sull'intera finestra x = 23,50–35,25 mm e y = 7,00–18,00 mm. Le sezioni originali e i tentativi precedenti forniscono il confronto, mentre il calcolo usa un nuovo grafo di geometrie. [Studio delle cinque vie](DQS-NEIGHBOR-VIAS.md) · [Dati 25 µm](dqs-alt-gate.json) · [Dati 12,5 µm](dqs-alt-gate-fine.json)

| Sezione cercata | Coordinate PCB (mm) | Su In3, polari singole / coppia | Su In2, polari singole / coppia |
| --- | --- | --- | --- |
| Ovest | x 24,50, y 9,00–16,75 | 2 / 0 | 0 / 0 |
| Sud | y 16,75, x 24,50–34,00 | 2 / 0 | 2 / 0 |
| Nord | y 8,00, x 24,50–34,00 | 2 / 0 | 2 / 0 |
| Est, Y maggiore | x 33,75, y 13,50–16,75 | 2 / 0 | 0 / 0 |
| Est, Y minore | x 33,75, y 8,25–11,50 | 0 / 0 | 0 / 0 |

Il conteggio per polarità indica raggiungibilità indipendente dalla rispettiva via, con la via dell'altra polarità trattata come ostacolo. È un controllo ottimistico sui nodi di griglia e serve a distinguere il transito di un solo conduttore dalle vie di uscita con margine per entrambi.

Nel grafo di coppia, gli stati contengono il centro, una direzione fra otto e uno dei passi fra i conduttori 0,450 / 0,550 / 0,650 / 0,800 / 1,000 mm. I lanci iniziano a (27,600, 12,900) e (27,600, 13,550). Le due piste da 0,200 mm si muovono insieme, con transizioni di posizione, direzione e apertura. Ogni mossa verifica analiticamente almeno 0,200 mm fra bordi delle due piste, 0,200 mm dal rame estraneo e 0,250 mm dai fori. Le sezioni terminali richiedono che entrambe le mezzerie attraversino la stessa finestra. Sul grafo a passo 0,025 mm, **2.556 stati** per strato sono raggiungibili. A passo 0,0125 mm, gli stati crescono a **10.006** e il centro rimane entro x 27,000–28,200 e y 12,9125–13,475 mm su entrambi gli strati. In entrambe le risoluzioni la ricerca esaurisce gli stati raggiungibili.

## Misure delle sezioni critiche

La luce riportata è la lunghezza libera per le **mezzerie** dopo aver applicato i margini pista–rame e pista–foro. Una coppia allineata alla sezione richiede almeno 0,400 mm fra mezzerie per due piste da 0,200 mm con gap di 0,200 mm. Il calcolo interseca la sezione con gli inviluppi di pad delle vie, fori e segmenti, senza usare i campioni della griglia per determinare gli estremi degli intervalli.

| Sezione prossima al lancio | Massima luce su In3 e In2 | Carenza rispetto a 0,400 mm | Oggetti a bordo |
| --- | ---: | ---: | --- |
| Est, x 28,400 e y 11,750–14,550 | 0,250000 mm | 0,150000 mm | DQ5_B `8965c486-2c6a-4514-8720-8f056b39cb2e`, DQ6_B `ebd15138-8aec-41d1-b09e-d1e5ce876f36` |
| Ovest, x 27,000 e y 11,750–14,550 | 0,329176 mm | 0,070824 mm | DQ2_B `ec504dc0-5033-40b1-be72-99bce42b1e94`, DQ1_B `34c47fed-acae-410b-a697-dfdfbdfb08cc` |
| Sud, y 14,200 e x 26,400–29,700 | 0,144158 mm | 0,255842 mm | DQ6_B `ebd15138-8aec-41d1-b09e-d1e5ce876f36`, GND `147af999-50a5-478d-8973-8ad91b8bfe9a` |

La sezione x = 28,000 mm ha 0,619926 mm tra DQ5_B e DM0_B. Si riduce a 0,250000 mm alla colonna successiva. A nord, y = 12,200 mm, esiste una luce locale di 0,554773 mm fra DQ3_B e DQ4_B. Il percorso della coppia richiede anche spazio per la svolta fra la sezione e le vie originali. Nel grafo i centri non arrivano a quella quota. Non si può dedurre un passaggio continuo dalla singola misura trasversale.

## Confronto dei rail su In2

Nel riquadro con il margine di estrazione, In2 presenta 22 oggetti +1V1_LPDDR4 e 24 +3V3_IO, rispetto a 25 e uno su In3. I numeri includono le vie e i segmenti considerati. La coppia resta intrappolata prima di quei rail, quindi questi ultimi costituiscono un secondo vincolo per un eventuale rilancio. Le ombre dei soli rail, con UUID, sono riportate accanto alle sezioni complete nel JSON.

- A x = 30,600 mm, y = 8,750–11,250, l'apertura massima passa da **1,064588 mm su In3 a 0,464588 mm su In2**. Su In2 il rail da 1,1 V arriva a y = 9,729129 mm e CLKP_B inizia a bloccare a y = 9,814588 mm. Il primo intervallo utile è quindi largo 0,085459 mm. Gli oggetti +1V1 coinvolti hanno UUID `2fbaaffa-b387-4259-b056-aa44e8b0b3a1` e `b638ef53-5a07-436c-ac4a-932f14e55ecf`.
- A est con Y maggiore, l'apertura scende da **2,829584 mm su In3 a 0,301766 mm su In2**. L'intervallo su In2 è fra il tratto +3V3_IO `6b15f2ed-5481-4bf4-aa8d-f1cda5cac7e8` e il ramo eMMC D0 `d7baf347-468c-4a15-8a04-e4e06c162af4`.
- A est con Y minore, l'apertura scende da **1,493004 mm su In3 a 0,180871 mm su In2**. La finestra maggiore su In2 è racchiusa tra +1V1_LPDDR4 `f7b8a71e-b1d9-42e4-a9e3-688a397fe0f8` e +3V3_IO `a2072636-08a9-4e74-8978-40f57eac3333`.

Il grafo dei nodi usa NumPy per rasterizzare gli inviluppi e riusa le misure KiCad di piste e vie del confronto DQS. La priorità resta trovare un'apertura locale della coppia e poi scegliere lo strato del tronco. L'uscita su In2 richiede anche un percorso compatibile con i rail e con In1 come riferimento. Nessun tracciato completo ha raggiunto una sezione terminale, quindi lo screening non attribuisce copertura del piano né skew a queste alternative. Il risultato riguarda i passi, le direzioni, le aperture e gli strati provati. Una soluzione con lanci riposizionati, coppia su strati diversi o geometrie di via differenti richiederebbe un altro modello e un nuovo controllo di ritorni e impedenza.

## Riproduzione

Dalla root del worktree, KiCad 10.0.7 su macOS con NumPy 2.0.2 disponibile nel Python di KiCad.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp -d)
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dqs_alt_gate.py" > "$scratch/25um.json"
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dqs_alt_gate.py" 0.0125 > "$scratch/12p5um.json"
cmp "$scratch/25um.json" "$d/dqs-alt-gate.json"
cmp "$scratch/12p5um.json" "$d/dqs-alt-gate-fine.json"
```

Zero collegamenti chiusi. Il checkpoint del PCB conserva il proprio hash.
