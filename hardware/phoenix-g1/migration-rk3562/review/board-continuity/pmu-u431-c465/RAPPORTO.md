# LDO6 di U4 fino al banco +3V3_PMU

**167 aperture su 148 reti.** PCB SHA-256 `52856daef15fbbba074c008ce0f0e8abd67582c92276285305fe7ca3198b2885` dal padre sd-c469-uscita, commit `bf0154669d3508a739b7f76bf0ecb31e39c047e9`. Manifest `layout-auto-168-a0e88779.json` SHA-256 `a775dc21a0d30b40b627e2e67c979125f5ad1850b36d08b83364efec266e6000`, PCB padre `a0e88779331a4febafc5902842986f03174f233441191b001cab75ede1f709ef`.

Dalla root con TMPDIR impostata e il percorso del registro in PHOENIX_REGISTRY eseguire

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-pmu-u431-c465.sh

## Continuità

U4.31 raggiunge i restanti 13 pad di +3V3_PMU, inclusi U1.1L11 e 1L12, R1002.1, C1625, C1626 e TP5. C465 da 1 µF passa dal punto di prova al retro di U4, accanto a C482. I due fori presso TP5 restano uniti sul fronte. Il nuovo tratto al pin misura 0,538 mm e quello per C465 misura 1,161 mm, esclusa la via a (61,910 · 13,350) mm. Il tronco da 0,40 mm su In3 scende a (59,844 · 16,513) e prosegue sul retro con una curva da 0,30 prima di tornare a 0,40 fino a (65,5 · 17,2). Conservato il corridoio In3 della diagonale MAC. Anche estendendo l'ingombro da 1,40 mm a tutta la diagonale, il margine aggiuntivo minimo è 0,173 mm al foro GND esistente e 0,956 mm alla nuova via PMU.

Il replay su copia ricarica PCB e selettore. Passano 1.042 coppie pregresse, quella nuova, 741 controlli locali e quattro USB. Unica fusione sui 2.008 pad, da 453 a 452 gruppi. Due tagli distinti alla sorgente ripristinano esattamente i gruppi del padre. Altri tre isolano solo il pin con C465 e un quarto separa solo il condensatore. La rimozione del raccordo supplementare conserva la continuità del tratto da 0,20 mm. Le 121 firme via_dangling coincidono per UUID, posizione, tipo e gravità. Delta dei marcatori aperti in drc-delta.json. Invariati progetto, regole, librerie, impostazioni e riserve di terzi.

## Ritorni e margini dopo il riempimento

* La prima curva di SYS su In4 toglieva riferimento a C465 e a tratti del ramo DDR. Il ponte definitivo da 0,60 mm usa In2 per 1,935 mm tra le due vie SYS esistenti, riposizionate. Su In4 i raccordi da 0,45 mm sono interni alle estremità del rame da 0,60 e agli anelli. Raggio di erosione di 299 µm sul ponte e 224 µm ai due terminali. Lo scarto fra 0,15 e 0,127 mm su U4.30 è ammesso dalle regole correnti. Il gomito IO conserva almeno 0,85 mm sul ramo principale e 0,25 sul secondario. Non si aggiungono passaggi di corrente attraverso fori al ramo IO.
* Ogni piano resta in un pezzo. Su In1 perdite e recuperi misurano 0,731285 e 0,458953 mm², su In4 0,524372 e 0,453751 mm². Nessuna proiezione scoperta fuori dagli antipad propri fra gli oggetti modificati e quelli toccati dalla perdita di massa. Conservati i 303 ritorni GND comuni e i nove fori di U4.69. Una nuova via GND sulla massa di U25 a (58,5 · 15,7) porta il conteggio a 304. C465 e C482 condividono un ritorno da 0,40 mm con due accessi al foro del pad termico a (61 · 10).
* Distanze delle due nuove vie PMU dalla massa comune più vicina di 2,395 e 0,818 mm. L'unico aumento è quello della via SYS di U4.30 da 2,902 a 3,048 mm. U4.33 passa da 1,850 a 1,777 mm. Includendo anche il pad termico, DDR passa da 3,290 a 2,896 mm e audio da 3,201 a 3,176 mm. I fori di massa preesistenti restano fermi. A (64,3 · 13,2) sono rimossi solo gli anelli inutilizzati, conservando B, In1 e In4. Anche sulle quattro vie di alimentazione spostate restano gli anelli degli strati collegati.
* Gerber ed Excellon danno almeno 1,224 µm in più dei 200 µm fra piste e rame di altre reti fuori dai piani, 1,932 sul raccordo di U4.31 e 0,498 ai riempimenti. Raggio di erosione al pin da 49 a 73 µm col raccordo. Raggi di 124 µm verso C465, 199 sul tronco e 149 nella curva posteriore. Courtyard liberi per 165 µm. Quattro fori riposizionati, tre nuovi. Anelli di almeno 125 µm, residuo fra fori 204,18 µm e dal foro DDR al pad di C463 10 µm oltre 250. Fra foro PMU e pista SYS su In2 restano 4,18 µm oltre 250.

La somma geometrica lunghezza/larghezza dei segmenti SYS sostituiti su In4 passa da 5,150 a 3,460 più 3,225 su In2, con due transizioni di strato aggiuntive per la corrente passante. Sul fronte SYS passa da 12,236 a 12,901. Sull'intervento IO passa da 33,207 a 33,410. Il collegamento audio si allunga di 0,123 mm. Questi sono dati geometrici. Restano da qualificare corrente delle vie e delle strozzature, cadute e risposta transitoria dei rail, ritorni, interazione con i convertitori, CAM e assemblaggio. Nessuna qualifica di produzione.

[Manifest](manifest.json) · [Connettività](verifica.json) · [Delta DRC](drc-delta.json) · [Selettore](selector.json) · [Gerber, fori, ritorni ed erosione](margini.json)
