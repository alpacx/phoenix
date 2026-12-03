# DM0_A e CA1_A · instradamento indipendente attraverso due sezioni In3

La ricerca simultanea prova percorsi indipendenti e adiacenti per DM0_A e CA1_A, senza imporre guide a una sola net. Su due sezioni centrali trova **1.414 coppie di ingressi distanziati** di almeno 0,400 mm. Nessuna mantiene questa separazione lungo i due percorsi. Entrambi gli ordini relativi rimangono bloccati nelle revisioni locali attorno alle coppie meno interferenti.

Il calcolo parte da PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La sezione CA1 in studio va da (29,600, 6,400) a (39,100, 12,100) mm. DM va dalla sua via U2 a (27,600, 3,800) al vertice (36,450, 13,425) del [raccordo U1 pubblicato](DM0-U1-ACCESS.md). I segmenti CA1 fuori dalla finestra di sostituzione, le geometrie F.Cu, le vie, le riserve DQS, il rail e GND rimangono fissi. [Studio delle deviazioni precedenti](DM0-U2-CA1.md) · [Dati e coordinate](dm-ca1-disjoint.json)

## Portali e ricerca

Ciascuna sezione divide l'area x = 25,000–40,500 e y = 2,000–17,750 mm in due metà. Su griglia 0,050 mm, per ogni net si calcola una traiettoria minima esatta nel grafo dall'estremità a ogni portale disponibile a passo 0,200 mm lungo Y, su entrambi i lati. Il segmento nel grafo è verificato contro gli inviluppi degli ostacoli. Dopo aver unito le due metà, ogni coppia conserva almeno 0,400 mm fra portali per entrare nel confronto. Si misura analiticamente la distanza fra tutti i segmenti delle due tratte, comprese le svolte fuori dalla sezione. La larghezza è 0,200 mm e il gap reciproco richiesto è 0,200 mm. Il rame DDR usa la soglia sperimentale di 0,0762 mm, gli altri oggetti 0,200 mm e i fori 0,250 mm. I tratti DQS virtuali e il raccordo DM pubblicato usano la propria riserva.

| Sezione | Portali CA1 / DM raggiungibili dai rispettivi estremi | Coppie totali | Coppie con portali separati | Coppie di traiettorie disgiunte |
| --- | ---: | ---: | ---: | ---: |
| x = 34,000 mm | 26 / 26 | 676 | 600 | 0 |
| x = 35,500 mm | 30 / 30 | 900 | 814 | 0 |

A x = 34,000, la coppia meno interferente entra a y = 3,000 e 7,800 mm. Le traiettorie CA e DM si incrociano comunque presso (30,150, 4,950) mm e tornano a meno di 0,071 mm fra mezzerie più a est. A x = 35,500, i portali meno interferenti sono a y = 8,600 per CA e y = 4,400 per DM. Nonostante la separazione da 4,200 mm, entrambe le traiettorie percorrono la stessa diagonale da (35,800, 8,900) a (37,900, 11,000) mm.

La ricerca riprova CA e DM a turno dopo aver protetto l'altra traiettoria con il suo inviluppo completo, per entrambi gli ordini dei portali e per entrambe le sezioni. Nessuna delle otto riprese raggiunge il proprio punto di arrivo. Il miglior residuo CA è 2,295240 mm. Per DM è 3,074289 mm alla sezione x = 34,000. Il JSON conserva le polilinee, le interferenze e gli oggetti che si incontrerebbero sulla corda residua.

## Sezioni normali della diagonale condivisa

| Centro della sezione normale | Massimo intervallo per le mezzerie con la guardia DDR applicata |
| --- | ---: |
| (35,800, 8,900) mm | 0,793445 mm, limitato da eMMC STRB |
| (36,850, 9,950) mm | 1,074880 mm, limitato da una via GND |
| (37,900, 11,000) mm | 0,823938 mm, limitato dalla riserva DQS0P_A |

Ogni misura analitica considera una finestra di 1,500 mm nella direzione normale alla diagonale. Le tre sezioni sono sufficientemente larghe in isolamento. Il conflitto emerge quando occorre raggiungerle dai due estremi mantenendo simultaneamente margini, ordine e raccordi. Lo screening conserva soltanto una traiettoria minima per metà e per portale, più le riprese dopo conflitto. I risultati delimitano questo modello a due sezioni e non dimostrano l'impossibilità di una coppia di geometrie arbitrarie. Nessun candidato trovato permette di sostituire CA1 preservando anche il percorso DM e le riserve DQS.

## Riproduzione

Dalla root del worktree, KiCad 10.0.7 su macOS con NumPy nel Python di KiCad.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dm_ca1_disjoint.py" > "$scratch"
cmp "$scratch" "$d/dm-ca1-disjoint.json"
```

Zero collegamenti chiusi. Il checkpoint del PCB conserva il proprio hash. [Studio successivo DQ1_A](DQ1-U1-ESCAPE.md)
