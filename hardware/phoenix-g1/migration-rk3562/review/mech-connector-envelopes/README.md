# Phoenix LCSC · ingombri 3D J1, J2 e J3

[Apri il modello 3D GLB](envelopes.glb) · [Anteprima quotata](preview.png) · [Coordinate, quote e fonti](envelopes.json) · [Verifica dell'export](verification.json)

Il modello separato registra gli ingombri dei tre connettori sulla **base effettiva LCSC da 90 × 40 mm**, con 1,60 mm di spessore nominale. Il piano di appoggio sul fronte PCB è **Z = 0** e il retro è a Z = −1,60 mm. Il contorno e le 36 forature dei footprint, incluse le asole J1, vengono dal checkpoint. Il modello include gli assi dei fissaggi H8101/H8102 e gli ancoraggi J1/J2/J3. Rappresenta i corpi con scatole d'ingombro, le quote superiori a datum fisso con telai e le sporgenze sotto scheda con testimoni. Le geometrie di accoppiamento, terminali e saldature richiedono i modelli delle parti.

## Quote e riferimenti

Tutte le quote sono in millimetri. XY segue il PCB KiCad, con Y verso il basso nella vista frontale. In GLB l'asse verticale è Y e le unità sono metri. Le quote superiori usano le tolleranze dimensionali del disegno con il riferimento di montaggio fermo. Restano escluse le tolleranze di montaggio e di registrazione del case.

| Rif. | Ancoraggio PCB XY, rotazione | Ingombro nominale X × Y × Z | Quote superiori a datum fisso | Corpo nominale XY |
| --- | --- | --- | --- | --- |
| J1, Molex 2012670005 | (7,130; 20,000), −90° | 8,30 × 9,39 × 3,71 | 8,55 × 9,54 × 3,86 | x −0,180…8,120, y 15,305…24,695 |
| J2, Hanrun HR911130A | (76,700; 20,000), −90° | 21,30 × 16,04 × 13,50 | 21,55 × 16,29 × 13,75 | x 68,290…89,590, y 11,980…28,020 |
| J3, Hirose DF40C-40DP-0.4V(51) | (67,500; 2,500), 0° | 9,52 × 2,97 × 1,14 | 9,72 × 3,17 × 1,29 | x 62,740…72,260, y 1,015…3,985 |

- **J1.** La bocca è a X −0,180 mm nella posizione di riferimento del foglio 2, con il centro trasversale a Y 20,000 mm. La sporgenza 0,180 è una quota di riferimento e la tolleranza di montaggio al bordo resta da fissare. I quattro assi delle asole arrivano alla profondità nominale delle alette di 2,30 mm sotto Z = 0, cioè 0,70 mm oltre il retro nominale della scheda. Il disegno C4 specifica 3,71 ±0,15 in Z, 9,39 ±0,15 in larghezza e tolleranza generale ±0,25 per le quote a due decimali senza tolleranza specifica. [Molex 2012670005 rev. C4, fogli 1–2](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/201/201267/2012670005_sd.pdf) · [Copia locale rev. C, viste di sezione e layout](../../../reference/usb-C565324-sales-drawing-mirror.pdf)
- **J2.** La faccia X 89,590 mm segue la linea frontale in serigrafia del footprint LCSC. È un riferimento per lo studio del case, da verificare sul connettore montato. La tolleranza generale rev. A vale ±0,25 mm sulle tre quote. I testimoni P9/P10 indicano D = **3,05 mm minimi** sotto il piano di appoggio, pari a 1,45 mm minimi oltre il retro nominale PCB. Il disegno non stabilisce un massimo per D. [Hanrun HR911130A rev. A, p. 2](../../../reference/HR911130A.pdf)
- **J3.** Il rettangolo è centrato sul footprint, concorde con il disegno F.Fab. Le tolleranze corpo sono ±0,20 mm lungo X/Y e ±0,15 mm in Z. La scheda ufficiale identifica il plug e il suo collegamento al disegno 2D. Il download diretto del disegno ha restituito HTTP 403 nell'ambiente. Le quote modellate vengono dalla tavola quotata del catalogo locale, p. 10. [Prodotto ufficiale Hirose](https://www.hirose.com/en/product/p/CL0684-4013-7-51) · [Disegno 2D ufficiale](https://www.hirose.com/en/product/p/CL0684-4013-7-51/documents?path=/api/v1/products/CL0684-4013-7-51/documents/drawing_2d/content?lang%3DEN) · [Catalogo DF40, pp. 7 e 10](../../experiments/stacked-expansion/hirose-df40-catalog.pdf)

## Confronto con il piano figlia

La coppia plug J3 e socket `DF40HC(3.5)-40DS-0.4V(51)` pone il piano inferiore nominale della figlia a **Z +3,50 mm**. H8101 (53,000; 4,000) e H8102 (83,000; 3,000) distano 30,017 mm. Il reticolo quota quel piano, senza spessore. Nel progetto la sagoma della figlia è ancora da definire, quindi le intersezioni XY restano condizionali alla sagoma effettiva. [Socket Hirose selezionato](https://www.hirose.com/en/product/p/CL0684-4209-9-51) · [Studio della configurazione impilata](../../experiments/stacked-expansion/README.md)

| Corpo | Quota superiore nominale rispetto a Z +3,50 | Con le quote dimensionali superiori del corpo |
| --- | --- | --- |
| J1 | +0,21 mm oltre il piano | +0,36 mm, se la figlia copre la proiezione J1 |
| J2 | +10,00 mm oltre il piano | +10,25 mm, se la figlia copre la proiezione J2 |
| J3 | −2,36 mm sotto il piano | −2,21 mm, valutazione del solo plug |

La verifica di assemblaggio richiede la sagoma della figlia, il socket accoppiato, le tolleranze dello stack, i distanziali, le bocche del case e i volumi dei cavi innestati. Il GLB serve a localizzare e confrontare questi inviluppi. La quota del piano non è una tolleranza di accoppiamento.

## Riproduzione

Base LCSC `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il programma legge il PCB con KiCad 10.0.7 e usa Blender 5.1.2 per le operazioni solide e l'export GLB. Verifica una sezione libera al centro di ogni foro del footprint. Sul Mac il rendering headless richiede accesso a Metal. Il PCB condiviso rimane in sola lettura.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/3.9/bin/python3"
blender=/Applications/Blender.app/Contents/MacOS/Blender
r=hardware/phoenix-g1/migration-rk3562/review/mech-connector-envelopes
scratch=$(mktemp -d)
"$p" -B "$r/extract.py" "$scratch/envelopes.json"
cmp "$scratch/envelopes.json" "$r/envelopes.json"
"$blender" -b --factory-startup --python-exit-code 1 --python "$r/build_blender.py" -- "$scratch/envelopes.json" "$scratch"
python3 "$r/verify_glb.py" "$scratch"
```
