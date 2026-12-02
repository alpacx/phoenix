# DQS0 del canale B · riordino dei lanci a U2 fermo

La deviazione In3 già misurata riduce il massimo tratto senza In4 sotto DQS0N da 2,550 a 0,622 mm. Tuttavia, i due percorsi storici occupano la stessa gola. Questa verifica separa i due raccordi locali del candidato, con il checkpoint PHY_CFG_EXT congelato e senza costruire una nuova pista o via nel file PCB. [Confronto precedente](MEM-BYTE-LANE-REVIEW.md) · [Dati e UUID](dqs-launch.json)

| Polarità | Piazzola U2 | Via adottata U2 (mm) | Piazzola U1 | Via adottata U1 (mm) |
| --- | --- | --- | --- | --- |
| N | V3 | (27,600, 12,900) | 1B13 | (46,100, 16,100) |
| P | W3 | (27,600, 13,550) | 1A13 | (46,100, 15,450) |

I piani di ingresso nel detour sono x = 30,600 e x = 45,400 mm, rispettivamente centrati su y = 9,875 e y = 14,240 mm. Sono ancore di confronto ricavate dai tratti condivisi della deviazione, con due coordinate Y separate di 0,400 o 0,800 mm. La verifica locale misura i segmenti via→ancora su In3 a 0,200 mm e le rette pad→via a 0,100 mm su F.Cu. Il corpo delle vie è da 0,450/0,200 mm nominali. Le distanze segmento–segmento e segmento–cerchio sono calcolate analiticamente in pianta, usando le larghezze e i diametri degli oggetti esistenti considerati. Lo screening usa 0,200 mm di distanza sul rame In3 e sulle piazzole delle vie, 0,0762 mm sul collo F.Cu e 0,250 mm verso i fori.

## Quanto devono spostarsi le vie

Se le due vie rimangono sulla stessa colonna, mantenere 0,200 mm fra i bordi dei land da 0,450 mm richiede una distanza fra centri di almeno 0,650 mm. Le posizioni attuali sono già distanti 0,650 mm, con ordine opposto fra i due package. L'inversione nella stessa colonna richiede **1,300 mm di moto complessivo**, con **almeno 0,650 mm per la via più spostata**. Il minimo teorico si ottiene permutando le due posizioni. Su entrambi i lati questa permutazione fa incrociare le rette F.Cu provenienti dalle piazzole.

Lasciando traslare anche X, il limite inferiore geometrico è 0,4596 mm di moto massimo per via, ottenuto come metà della distanza tra il vettore iniziale (0, 0,650) e il suo limite dopo inversione (0,650, 0). L'ordine strettamente invertito richiede più movimento. Limitando X a ±0,300 mm per ciascuna via, la separazione relativa orizzontale è al massimo 0,600 mm. Mantenere 0,650 mm fra i centri impone allora almeno 0,250 mm di separazione relativa Y invertita e un moto massimo ≥0,5408 mm. Questi limiti riguardano le posizioni dei centri, a prescindere dalle piste e dalla disponibilità reale di spazio.

La griglia esplora 25×73 siti per polarità, a passo 0,025 mm su ±0,300 mm in X e ±0,900 mm in Y intorno alla via originale. Le opzioni confrontano lo spostamento massimo e la somma degli spostamenti, escludendo dai candidati validi il rame o i fori del rail toccati dai nuovi raccordi. I segnali DQS esistenti sono esclusi dagli ostacoli fissi perché i loro raccordi ricadono nell'area di rifacimento. I piani GND, il corridoio completo e le zone riempite richiedono un test separato dopo la scelta di un candidato.

## Ipotesi A · riordino lato memoria

Si mantiene l'ordine U1, P a Y minore e N a Y maggiore. Sulla colonna U2, il minimo teorico posiziona P a (27,600, 12,900) e N a (27,600, 13,550). L'ancora larga dà 0,2391 mm fra le piste In3, ma i raccordi frontali si incrociano e la verifica trova tre interferenze con il rail. Con la porta da 0,400 mm, il raccordo N entra nel margine della via +1V1 a (29,875, 10,600), con penetrazione di 0,1193 mm nel suo rame e 0,0057 mm di distanza geometrica dal foro. Nessuno dei 1.825 siti per polarità, con i raccordi diretti di questa famiglia, rispetta il rail per ciascuna delle aperture provate. L'ipotesi a raccordi diretti si arresta sul 1,1 V.

## Ipotesi B · riordino lato SoC

Si mantiene l'ordine U2, N a Y minore e P a Y maggiore. Nell'area U1, tutti i siti con i raccordi diretti passano il filtro del 1,1 V, mentre ciascun sito incontra altro rame o fori. Con l'apertura a 0,400 mm, il maggior gap In3 trovato con le vie a distanza ammessa è 0,0612 mm. Allargando l'apertura a 0,800 mm, la prima soluzione secondo il criterio dello spostamento massimo che conserva il rail e raggiunge il gap fra tracce In3 è la seguente.

| Polarità | Nuovo centro via | Spostamento | Ancora In3 |
| --- | --- | ---: | --- |
| N | (46,400, 15,550) | 0,6265 mm | (45,400, 13,840) |
| P | (45,800, 15,800) | 0,4610 mm | (45,400, 14,640) |

Distanza fra i centri via 0,650 mm, gap fra i raccordi su In3 0,2038 mm, gap fra i raccordi su F.Cu 0,0803 mm. Il moto totale è 1,0875 mm. Questa coppia dà un inviluppo locale che evita l'incrocio ai margini scelti e conserva il rail nell'area U1. Restano 15 conflitti raccordo/oggetto, di cui 12 su GND e uno ciascuno su DQ1_B, DQ3_B e A2_B. I dettagli includono il segmento GND da (46,450, 15,050) a (46,750, 15,350), con 0,0639 mm di distanza fra bordi presso la nuova via N. Il minimo misurato di 0,6265 mm vale per questa griglia e per il sottoinsieme dei vincoli indicati.

A parità di moto massimo, la coppia meno interferente che rispetta entrambi i gap conserva N e sposta P a (45,875, 15,950). Scende a 12 riscontri su 11 oggetti distinti. Sul lato U2, le vie originali danno 0,2391 mm di gap fra i raccordi con la porta da 0,800 mm, ma entrambi toccano il rame della via +1V1 a (29,875, 10,600). Il raccordo N penetra nel rame di 0,1291 mm e nell'inviluppo del foro di 0,0041 mm secondo il modello dei cerchi. La conservazione del rail osservata in B riguarda quindi soltanto il lato U1.

## Conseguenza per il prossimo tentativo

Partire dall'ipotesi B se si apre una prova CAD locale. Il riordino U1 ha una soluzione geometrica di lancio su In3 a partire da 0,6265 mm di spostamento massimo, mentre il riordino con raccordi diretti U2 non supera il filtro del rail. B richiede ancora una deviazione su In3 lato U2 attorno alla via da 1,1 V e il riassetto delle piste DQ/CA e dei ritorni nell'area U1. Per mantenere il margine In3 senza consumare il 1,1 V, verificare prima la deviazione locale di entrambe le polarità, poi ricalcolare l'ingresso nella gola con una vera coppia accoppiata e due riferimenti continui.

Lo screening esamina piste rettilinee, pad BGA circolari di U1/U2 e vie sul checkpoint. Distanza dai lati, maschera, forme esterne a questo inventario, verifica completa pista–via fra i due nuovi rami, zone riempite e transizioni vanno inclusi in un candidato PCB. Le ancore sono sezioni di confronto indipendenti. Nessuna delle opzioni dimostra che la coppia entri nel tratto comune con la larghezza e la separazione richieste lungo l'intero percorso. Nessun sito supera tutti i criteri locali e il limite inferiore di movimento non è una garanzia di instradabilità.

Da root del worktree, KiCad 10.0.7 su macOS.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
"$p" "$d/dqs_launch.py" > "$scratch"
cmp "$scratch" "$d/dqs-launch.json"
```

Zero collegamenti chiusi. L'hash del checkpoint rimane `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`.
