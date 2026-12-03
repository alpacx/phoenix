# DQ1_A · uscita U1.B8 con via passante standard

U1.B8 a (40,000, 14,000) mm è una piazzola isolata su DQ1_A. Lo screening di **20.406 centri** non restituisce un'uscita Ø 0,450/0,200 mm compatibile con il rame esistente. Limitando il calcolo a F.Cu, **2.499 centri** per il barilotto superano il filtro locale. Nessuno è raggiungibile con una pista dalla sfera B8. Il blocco riguarda quindi sia il raccordo frontale sia l'ingombro della via negli altri strati.

La verifica usa PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La connettività KiCad identifica U1.B8 con UUID `7bdb94d8-cb18-4122-bc1a-8b6929fd640b`. Il ramo opposto U2.C2 possiede già la via passante a (26,800, 3,800) mm, UUID `32cd8aa3-c7b4-490c-bd92-6b1ace5f1e00`. [Rilievo del byte 0 A](CHANNEL-A-IN3.md) · [Dati e UUID](dq1-u1-escape.json)

## Geometria provata

Il lancio usa una pista F.Cu da 0,0762 mm e una via passante standard, con centro a distanza compresa fra 0,300 e 2,400 mm dalla piazzola. La griglia da 0,025 mm si estende per ±1,800 mm lungo X e Y. Il raccordo viene provato diritto, con una svolta o con più svolte entro 3,200 mm. Il calcolo usa 0,0762 mm verso il rame DDR sul fronte, 0,200 mm verso gli altri oggetti e quanto rilevato su In2, In3 e B.Cu, e 0,250 mm verso i fori e fra fori. Le forme sono lette da KiCad. I pad B.Cu e i riempimenti non sono inclusi nella prova di nuovo barilotto.

Il sito a (39,500, 12,825) mm supera tutti i controlli del barilotto tranne il tratto EXP_GPIO1 su In2 da (38,875, 12,450) a (47,700, 12,450) mm, UUID `58877b57-bd40-4857-90e0-ca1e703fd44f`. Manca 0,150 mm dal margine richiesto. Per un barilotto ammesso sul solo fronte a (40,600, 12,925), il raccordo diretto incontra la via di CA0_A a (40,500, 13,500) mm, UUID `e8e760e8-7d0d-46d1-9b51-54267f50433b`. La distanza centro via–mezzeria è 0,192916 mm contro 0,388100 mm richiesti. La ricerca a più svolte non fornisce un altro accesso a quel gruppo di siti.

## Perimetro del raccordo senza via

Nel riquadro di 1,200 mm di lato centrato sulla sfera, la sola pista F.Cu raggiunge 303 punti di griglia, compresa la piazzola. L'inviluppo è x = 39,725–40,225 e y = 13,700–14,300 mm. Il punto più distante in linea d'aria è (39,825, 14,300) mm, a 0,347311 mm dalla sfera, con due segmenti via (40,000, 14,125). La corona distante 1,500 mm per lato rimane irraggiungibile lungo tutti e quattro i lati.

| Direzione dal centro B8 | Ultimo tratto rettilineo libero alla griglia | Primo ostacolo |
| --- | ---: | --- |
| Nord | 0,250 mm | Raccordo DQ2_A `181e2e1b-8e45-47eb-b7bb-3333f69c94ec` |
| Sud | 0,250 mm | Via e raccordo DQ3_A `5bbc61c5-9bf8-475e-9c74-ffa76a832d7d`, `6c215ef7-be39-447f-998a-1c8064778a18` |
| Ovest | 0,125 mm | Via DM0_A `16e15de3-48a3-4595-9dc8-ee3f5b10897d` |
| Est | 0,125 mm | Pad senza net `324100a6-d600-43b4-a9ef-a6b9992e58cd` |
| Sud-ovest | 0,318198 mm | GND `563c52a8-9ad2-4a3c-be3f-5fcee713ded2` |

La prova delimita un'area di riassetto che coinvolge DQ2/DQ3 e l'uscita DM sul fronte, oltre a EXP_GPIO1 su In2. Un eventuale nuovo fanout deve prima garantire un raccordo fino a un sito, poi verificare tutti gli strati e i ritorni della transizione. Una via centrata sulla sfera e tecnologie di foro diverse sono fuori dalla geometria provata.

## Riproduzione

Dalla root del worktree, KiCad 10.0.7 su macOS con NumPy nel Python di KiCad.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dq1_u1_escape.py" > "$scratch"
cmp "$scratch" "$d/dq1-u1-escape.json"
```

Zero collegamenti chiusi. Il checkpoint del PCB conserva il proprio hash.
