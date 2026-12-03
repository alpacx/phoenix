# DQS0_B · soglia del diametro via a fanout fisso

Per aprire la sezione locale fra DQ5 e DQ6 con i centri attuali e via di uguale diametro, ciascuna via può avere un **raggio d'esclusione per la mezzeria di 0,450 mm al massimo**, equivalente a **Ø 0,900 mm** per il centro pista. Escludendo il raggio della pista, la zona intorno alla via è **Ø 0,700 mm**. Con le piste e i margini dello studio, servono land **Ø 0,300 mm** e fori **Ø 0,200 mm** al massimo. Al limite la luce è 0,400 mm, senza tolleranza geometrica. Il passaggio di una coppia deve inoltre essere verificato dal lancio alla sezione e oltre.

Il calcolo parte da PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. Mantiene centri, pad, raccordi F.Cu, rail e GND. Le varianti cambiano soltanto l'impronta di ostacolo proiettata su In3 per UUID di vie segnale indicati. Nessun oggetto KiCad viene modificato. [Collo misurato](DQS-ALTERNATE-GATES.md) · [Dati e UUID](dqs-via-keepout.json)

## Come si ottiene la soglia

I centri DQ5 e DQ6 sono (28,400, 12,900) e (28,400, 14,200) mm, a 1,300 mm. Per la mezzeria di una pista larga 0,200 mm, il raggio d'esclusione di una via è il maggiore fra raggio del land + 0,100 + 0,200 mm e raggio del foro + 0,100 + 0,250 mm. I due valori rappresentano rispettivamente il margine da rame e da foro. Le mezzerie della coppia devono distare almeno 0,400 mm, cioè 0,200 mm di pista e 0,200 mm di gap fra bordi.

| Caso | Raggio d'esclusione per via | Diametro land | Diametro foro |
| --- | ---: | ---: | ---: |
| Hanno entrambe le dimensioni attuali | 0,525 mm ciascuna | 0,450 mm | 0,200 mm |
| Si riducono entrambe allo stesso modo | ≤0,450 mm ciascuna | ≤0,300 mm | ≤0,200 mm |
| Una rimane attuale | ≤0,375 mm per l'altra | ≤0,150 mm | ≤0,050 mm |

Il bilancio vale anche con due dimensioni diverse. La somma dei raggi deve essere al massimo 0,900 mm. Le due vie attuali sommano invece 1,050 mm e lasciano luce di 0,250 mm lungo la sezione. Se si mantengono entrambe Ø 0,450/0,200 mm, un margine rame di **0,125 mm** darebbe lo stesso raggio di 0,450 mm. È un confronto geometrico documentale. Il margine di 0,200 mm rimane quello dell'analisi di progetto e nessuna regola viene modificata.

A ovest, la sezione x = 27,000 mm taglia l'ombra di DQ1/DQ2 a 0,200 mm dalla colonna delle vie. Con entrambi i centri fissi, il raggio simmetrico ammesso è 0,492443 mm, quindi il diametro land al massimo 0,384886 mm con margine rame di 0,200 mm. Anche questo limite è locale alla sezione.

## Confronto con il progetto salvato

Il progetto dichiara minimi **Ø 0,450 mm** per via ordinaria e **Ø 0,200 mm** per foro passante, un anello minimo di **0,100 mm** e margini da 0,250 mm fra fori e per la distanza dal foro. Per confronto dimensionale, Ø 0,300/0,200 mm lascia solo 0,050 mm di anello. Il caso Ø 0,250/0,100 mm lascia 0,075 mm. Il preset Ø 0,300/0,100 mm raggiunge 0,100 mm di anello. I parametri separati per microvia sono minimo Ø 0,200/0,100 mm e preset Ø 0,300/0,100 mm. Le 714 vie inventariate nel PCB salvato sono tutte passanti da F.Cu a B.Cu. In3 è il quarto strato rame. Il preset microvia indica un valore configurato, senza validare una realizzazione che arrivi a In3 né la transizione DQS, il ritorno o i disaccoppiamenti. Una variante HDI richiederebbe stackup, tecnologia delle transizioni, verifica CAM e qualificazione proprie. [Regole e stackup del checkpoint](../../experiments/phy-power-parallel/runs/eth-cfg-ext/phy-joint.kicad_pro) · [Revisione stackup](../stack-high-speed.md)

## Percorso locale con raccordi sfalsati

È possibile superare la colonna DQ5/DQ6 a **Ø 0,300 mm** con i centri dei fanout fissi nel modello. I vertici delle due polarità non coincidono nella stessa sezione X. N sale dopo P e raggiunge la sezione orizzontale più a est, così la coppia mantiene la distanza minima anche nell'accostamento.

| Caso | DQS0N_B · vertici (mm) | DQS0P_B · vertici (mm) | Gap minimo fra bordi | Riserva minima oltre i margini verso oggetti |
| --- | --- | --- | ---: | ---: |
| Land Ø 0,300, foro Ø 0,200 o Ø 0,100 mm | (27,600, 12,900) → (27,950, 13,100) → (28,100, 13,350) → (29,250, 13,350) | (27,600, 13,550) → (27,925, 13,750) → (29,250, 13,750) | 0,200 mm | 0,000 mm |
| Land Ø 0,250, foro Ø 0,100 mm | (27,600, 12,900) → (27,950, 13,100) → (28,100, 13,3375) → (29,250, 13,3375) | (27,600, 13,550) → (27,925, 13,7625) → (29,250, 13,7625) | 0,225 mm | 0,011218 mm |

Con Ø 0,300 mm le lunghezze N/P sono 1,844660 / 1,706608 mm. I punti critici coincidono con le vie DQ5 `8965c486-2c6a-4514-8720-8f056b39cb2e` e DQ6 `ebd15138-8aec-41d1-b09e-d1e5ce876f36`. Per ciascuna la distanza dal rame è 0,200 mm e quella dal foro con Ø 0,200 è 0,250 mm. Con Ø 0,250/0,100 mm le lunghezze sono 1,834015 / 1,713306 mm. Il limite N diventa il barilotto esistente DQS0P, con 0,011218 mm di riserva. Per P il limite è DQ6, con 0,012500 mm di riserva. Le stesse polilinee della variante limite, confrontate con le vie attuali, entrano nel margine di DQ5 e DQ6 di 0,075 mm ciascuna.

Il controllo calcola separazione fra tutte le coppie di segmenti, distanza esatta dagli ostacoli estratti di In3 e dalla via DQS opposta. Il grafo a passo 0,025 mm con centro e direzione comuni alle polarità serve come confronto del varco. Nelle varianti ridotte, il grafo raggiunge il tetto dichiarato di 22.000 stati senza restituire un percorso di coppia. La verifica distinta delle polilinee sfalsate fornisce la geometria positiva per il tratto finito a x = 29,250 mm. Sul riempimento In4 già salvato, il massimo vuoto di mezzeria nel caso Ø 0,300 mm è 0,345525 mm su N e 0,343448 mm su P. Il dato riguarda il piano attuale e viene ricalcolato dopo una variazione degli antipad. Il risultato resta una prova locale di geometria. Il tronco fino al SoC e le transizioni fisiche del nuovo stack richiedono altre verifiche.

## Riproduzione

Dalla root del worktree, KiCad 10.0.7 su macOS con NumPy 2.0.2 nel Python di KiCad.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dqs_via_keepout.py" > "$scratch"
cmp "$scratch" "$d/dqs-via-keepout.json"
```

Zero collegamenti chiusi. Il checkpoint del PCB conserva il proprio hash.
