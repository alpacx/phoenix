# DQ2-first · uscita nord con controllo delle piazzole posteriori

Sul PCB PHY_CFG_EXT la ricerca geometrica trova coppie DQ2_A/DQ1_A con vie standard a nord di U1 e con spazio per deviare EXP_GPIO1. Il filtro corretto scarta tutte le terne che comprendono anche DM0_A. Il risultato vale per il reticolo, i raccordi frontali e il tratto EXP studiati. [Dati e UUID](dq2-first-north.json) · [Studio precedente DQ1/DQ2/DM0](DQ1-U1-FANOUT-RESTORE.md)

## Controllo sul replay nativo

Il PCB ha SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. In ETH, `review/dq2-first-north-native/evidence.json` registra le tre varianti della prima ricerca. KiCad ha rilevato un cortocircuito e un ponte di maschera nella prima, oltre a violazioni rame o foro in tutte e tre. Il modello ora esamina le 611 piazzole effettivamente presenti su B.Cu, incluse quelle prive di net. Le piazzole eMMC circolari U8001.A13 e A14 hanno diametro 0,250 mm.

| Piazzola | Centro (mm) | UUID |
| --- | --- | --- |
| U8001.A13 | (40,750; 12,250) | `77f701cb-52a9-4c46-bb86-4dd5fd173ddc` |
| U8001.A14 | (41,250; 12,250) | `aa2a7ce3-04c8-49ba-ab5d-94b9c75fac8f` |

| Centro storico via DQ2 (mm) | Gap rame firmato verso A13 | Gap foro verso A13 / A14 |
| --- | ---: | ---: |
| (40,975; 12,475) | −0,0318 mm | 0,0932 / 0,1303 mm |
| (41,000; 12,500) | 0,0036 mm | 0,1286 / 0,1286 mm |
| (41,025; 12,525) | 0,0389 mm | 0,1639 / 0,1303 mm |

Lo script controlla le sei distanze foro alle quattro cifre del replay. Per via standard Ø 0,450/0,200 mm e pad Ø 0,250 mm, il vincolo rame KiCad di 0,0762 mm richiede 0,4262 mm fra centri. Quello foro di 0,250 mm richiede **0,4750 mm**. Con riserva posteriore di 0,025 mm, la soglia aumenta a **0,5000 mm**. Per le geometrie non circolari il filtro usa la forma rame effettiva di KiCad e una stima conservativa al nanometro nella fascia di interesse.

## Ricerca con vie standard

Il reticolo è di 0,025 mm con estensione di ±1,800 mm per asse per ogni lancio e con Y ≤ 13,100 mm per DQ2 verso nord. Le regole frontali e interne della ricerca precedente restano applicate, compresi 0,0762 mm fra rame dei segnali DDR su F.Cu, 0,200 mm per gli altri oggetti del profilo e 0,250 mm per i fori. Lo script verifica tutti i raccordi generati entro questo modello. Il margine da 0,025 mm nella terza riga riguarda B.Cu.

| Geometria EXP | Siti DQ2 nord | Siti DQ1 / DQ2 / DM0 | Coppie DQ2/DQ1 | Terne DQ2/DQ1/DM0 |
| --- | ---: | ---: | ---: | ---: |
| Tratto originale e filtro nominale | 88 | 56 / 208 / 62 | 0 | 0 |
| Omissione virtuale e filtro nominale | 246 | 214 / 366 / 225 | 170 | 0 |
| Omissione virtuale e riserva B.Cu di 0,025 mm | 229 | 197 / 349 / 208 | 117 | 0 |

Il tratto sperimentale di EXP_GPIO1 è a larghezza 0,200 mm su In2, UUID `58877b57-bd40-4857-90e0-ca1e703fd44f`. Il ripristino sostituisce solo (38,875; 12,450)–(42,250; 12,450) mm e conserva la coda fino a (47,700; 12,450) mm. Sei coppie con riserva B.Cu e sito DQ2 distinto ammettono una guida EXP a nord con copertura In1 campionata sul riempimento originale. La prima usa DQ2 (40,025; 13,100) e DQ1 (39,500; 12,825) con gap foro posteriori rispettivamente 0,654275 e 0,401997 mm, verso A12 e A10. La guida EXP ha lunghezza 8,881067 mm rispetto a 8,825000 mm originali. Nel test a sud il residuo parte da (39,125; 12,450) mm e incontra la nuova via DQ1 con deficit di 0,150 mm.

Nessuna delle 170 coppie nominali è compatibile con il fanout F.Cu DM0 originale. Le sei deviazioni EXP misurano quindi uno spazio disponibile in una prova in cui il fanout DM0 era omesso virtualmente. Per mantenere il ramo, serve un'altra geometria frontale.

### Limite della terna

La ricerca massimizza il minore dei tre gap foro–piazzola posteriore fra le terne geometricamente compatibili sul fronte, mentre EXP è ancora omessa. Il massimo nel reticolo è **0,187311 mm**, con deficit di **0,062689 mm** rispetto alla soglia nativa. È un limite superiore anche per qualsiasi sottoinsieme capace di ripristinare EXP. La configurazione che raggiunge quel massimo ha anche 0,062311 mm di gap rame DQ2–A14, ossia 0,013889 mm sotto il minimo nativo.

| Segnale | Centro via al massimo (mm) | Pad posteriore più vicino | Gap foro |
| --- | --- | --- | ---: |
| DQ2_A | (41,150; 12,650) | U8001.A14 | 0,187311 mm |
| DQ1_A | (39,900; 13,000) | U8001.A11 | 0,539853 mm |
| DM0_A | (39,375; 12,750) | U8001.A10 | 0,290388 mm |

Il limite riguarda questa famiglia di lanci, con PCB e geometria dei pad fissi. Una nuova prova su una geometria diversa richiede DRC nativo per rame, fori e maschera, più connettività e continuità dei riferimenti dopo il refill. Il replay ETH ha già rilevato una perdita locale di riferimento In4 sotto il precedente raccordo DM0.

## Alternativa fuori dalla finestra nord

La proiezione delle piazzole rame B.Cu della eMMC U8001 occupa x = 34,625–41,375 mm e y = 5,625–12,375 mm. Il reticolo DQ2 si arresta a x = 38,100 mm. Dal centro della sfera A8 a x = 40,000 mm, raggiungere il bordo ovest della proiezione richiederebbe almeno 5,375 mm, contro il limite sfera–via di 2,400 mm. Il settore ovest della ricerca è pertanto una variante a sud-ovest della via DQ2 originale, lungo il bordo sud della proiezione, con x < 39,750 mm. Il settore sud complementare usa x ≥ 39,750 mm. Entrambi usano y > 13,100 mm e contano tutte le combinazioni dei raccordi frontali DQ2/DQ1/DM0 generati.

| Settore e profilo EXP | Siti DQ2 | Coppie DQ2/DQ1 | Terne DQ2/DQ1/DM0 |
| --- | ---: | ---: | ---: |
| Sud, EXP originale | 116 | 0 | 0 |
| Sud, EXP omessa | 116 | 212 | 0 |
| Sud, EXP omessa e riserva B.Cu di 0,025 mm | 116 | 166 | 0 |
| Sud-ovest, ciascuno dei tre profili | 4 | 0 | 0 |

La coppia sud con spostamento minimo usa DQ2 a (39,900; 13,350) mm e DQ1 a (39,500; 12,825) mm. Il sito sud-ovest più vicino alla via DQ2 originale è (39,725; 13,550) mm. Nessuna delle 212 coppie a sud conserva il lancio frontale originale di DM0. Anche prima di applicare il filtro posteriore, l'enumerazione con EXP omessa trova zero terne in entrambi i settori. Il blocco fuori nord si manifesta già nella convivenza dei fanout generati, a distanza minima 0,5750 mm fra i centri via, 0,3881 mm fra via e mezzeria della pista opposta e 0,0762 mm fra bordi delle piste frontali. Il filtro B.Cu rimane applicato alla ricerca nominale.

## Riproduzione

Dalla root del worktree, KiCad 10.0.7 su macOS con NumPy nel Python di KiCad.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dq2_first_north.py" > "$scratch"
cmp "$scratch" "$d/dq2-first-north.json"
```
