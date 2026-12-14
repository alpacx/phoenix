# Reset Ethernet fra U1.T2 e R515.1

**128 aperture su 117 reti**. Unita ETH_RESET_GPIO_N fra U1.T2 e R515.1. PCB `56a6e1f22706ca9dfe16362235c1a8c41b8a48991286c1206a081160daca05dc`. Il collegamento non si estende oltre la resistenza.

Padre gpio2-tangenza, origin/hardware `7222ce2a05a2ccbaed751df822842a3eae43860a`. Controllati i 20 file, il PCB `5b95dc2f02cad89d8f6b55284c91dc35dbc5f6d2f2a05eb882e2b60462b459a3` e layout-auto-129-5b95dc2f.json, SHA-256 `adc105fae4a792a1f33db435458ac237123db4d015b1827beac07c83b1f50754`.

Per riprodurre dalla radice con TMPDIR impostata eseguire

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-reset-ponente.sh

Il replay estrae padre, librerie, regole e strumenti dai riferimenti storici del registro, applica actions.json in µm a una copia, riempie i piani e ricarica con KiCad 10.0.7. Confronta il PCB, le impronte delle violazioni e i risultati numerici, inclusa la partizione di tutti i pad a ogni prova di interruzione.

## Percorso di 81,552958 mm a 200 µm

| Rame | Arrivo in mm o pad | Sviluppo in mm | Via GND comune più vicina in mm |
|---|---|---:|---:|
| F | 22,050 · 25,775 | 18,348388 | 1,041933 |
| In2 | 35,290 · 38,340 | 20,954504 | 1,660476 |
| F | 66,510 · 37,855 | 33,016480 | 0,598206 |
| B | 67,940 · 36,080 | 2,337886 | 1,843179 |
| F | R515.1 | 6,895700 | — |

Quattro vie passanti da 450/200 µm con anelli sulle facce collegate. La cucitura GND (35,360 · 36,681) riunisce In1 e In4 accanto alla seconda transizione. Le vie di massa comuni passano da 332 a 333. Sulle 600 transizioni di altre reti già presenti aumentano tre distanze minime alla massa comune. Su WIFI_REG_ON da 1,555197 a 1,794725 mm, su CS1 da 0,651842 a 1,068106 mm e su +3V3_IO da 0,654551 a 0,658927 mm. Sono distanze geometriche. L'impedenza di ritorno resta da verificare.

- All'uscita ovest R506 trasla di −310 e −20 µm. ETH_TXCLK passa da 2,397056 a 2,819268 mm. Il contatto da U1.Y2 a R506.1 regge un'erosione di 99 µm contro 97 sul padre. PHY_TXCLK oltre R506.2 resta aperto. +1V1_LPDDR4 conserva la larghezza e aggiunge 0,030181 mm.
- A sud R2202 e R2203 traslano verso nord di 105 e 300 µm. WIFI_REG_ON aggiunge 0,486168 mm. CS1 passa da 94,958014 a 94,895995 mm con via (50,741 · 38,128). Sono invariati i percorsi GPIO2, GPIO3, MISO, TX UART e le quattro coppie MDI, compresi i rami alle protezioni.
- Il ramo In4 di +3V3_SYS scende di 144 µm conservando 800 µm. Su +3V3_IO la via (52,295 · 38,377) conserva gli anelli connessi F e B. La pista 994946ee si prolunga di (184 · −32) µm senza cambiare asse. La sua estremità dista ora 111,364 µm dal centro del foro contro 141,421 µm. Resta collegata anche rimuovendo il raccordo finale. La finestra senza riferimento esterna all'antipad proprio scende da 976.278,921215 a 764.084,708934 µm². L'area aggiunta è zero sul tratto originario, sul prolungamento e sulla pista intera, su entrambe le configurazioni.
- A est C516 passa da (66,900 · 33,200) a (66,800202 · 33,344511) mm e da −90° a −102°. Sul lato componenti il tratto largo da 1.050 µm è sostituito da un ingresso da 970 µm e un raccordo da 610 µm centrati sulla via e sul pad. Il raggio di erosione misurato dal centro della via 11f16c28 al centro del pad sale da 152 a 274 µm escludendo il rame della via, da 280 a 299 µm includendolo. Sul collegamento alla via d4db1853 passa da 129 a 130 µm, verso massa da 149 a 150 µm, verso U5.11 resta 99 µm. Le due vie da 600/300 µm e il tronco da 1.050 µm su In2 sono invariati. Inserita la deviazione locale di PHY_CFG_LDO1. H8105 resta fermo.

## Prove e margini residui

- Partizione nativa di 2.008 pad da 414 a 413 gruppi. Ripristino della partizione precedente in 40 prove di interruzione del reset. Conservate 1.081 coppie pregresse, 1.082 con la nuova, 2.617 controlli e quattro coppie USB sul selettore.
- DRC nativo e con selettore a 121 violazioni via_dangling. Conservate tutte le firme per UUID, posizione e severità, zero aggiunte e zero rimosse. Fra le aperture cambiano 30 marcatori in uscita e 29 in ingresso, con una sola fusione nelle partizioni. Regole, severità e controlli esclusi invariati.
- 947 proiezioni per configurazione, incluse le verifiche precedenti e le serie sostitutive. Nessuna nuova lacuna esterna agli antipad propri. Confrontate le finestre pregresse di WIFI_D1, WIFI_VBAT_PG e +3V3_IO. Su In1 le variazioni di piano per l'intera scheda sono 1,776251 mm² persi e 0,397794 recuperati, su In4 rispettivamente 1,673154 e 1,045772 mm². Entrambi i piani di massa conservano un solo contorno.
- 391 sezioni verificate, incluse le 351 del padre con cinque serie aggiornate allo stesso raggio. In tagli.json ci sono 16 prove mirate, tre confronti dei rami PHY e 210 confronti di partizione, 166 ereditati. Ripetuti anche i tagli distinti dei due ingressi di C516 e del ramo di ritorno.
- Oltre le regole, in µm, restano 0,500 pista–rame su +3V3_SYS rispetto al piano, 3,288554 sul reset verso +3V3_PHY, 4,626783 pista–foro, 3,288554 pad–rame, 97,707496 pad–foro, 3,900498 anello–rame e 0,499203 foro–rame su In1 per 8f440928. Sul tracciato Excellon sono confermati 0,499203 foro–rame, 65 foro–pad, 147,415266 fra fori e anello minimo di 125 µm. Il minimo fra i courtyard mossi e i vicini è 120 µm.
- Riserve di terzi e assi di allargamento ricontrollati. Margine di 31 µm sulla riserva +5V_MAIN da 2 mm, 15 µm oltre i 250 µm dal bordo, 4,004622 µm oltre il raggio di 2,711 mm di H8105 per le piste e 452,193312 µm per i pad spostati. Sonda TP11 invariata, incluso il limite già segnalato per C432.

Le verifiche riguardano il CAD. I margini minimi richiedono riesame CAM. Restano aperti la verifica temporale del clock, il comportamento del reset lungo la tratta parallela a CS1, cadute e transitori sulle alimentazioni, accoppiamento, accessibilità e tolleranze di montaggio. Scheda non pronta per produzione.
