# Phoenix 90 × 40 mm · base HDI di sviluppo

Il progetto adotta il rame di A/Rcomune78 per proseguire il routing. Stato di sviluppo con 77 collegamenti aperti su 74 reti. Non ordinare. Il riferimento convenzionale resta [dq1-ponte](../dq1-ponte/phy-joint.kicad_pcb) al commit 4e2927a30f297eaad3f07017a9ea60f0cb84c613, con 87 aperture. I due file conservano le stesse regole di progetto.

## Evidenza sul PCB ricaricato

Il SHA-256 del candidato è b94666c714f55c2fc270ae981f0c3ce378c55e97874a0b453e25ff984c1b5fd4. La ricostruzione deriva da Rcentro76, Rponte77 e Rcomune78. Per i replay successivi è sufficiente il delta Git archiviato con questa versione. Il controllo verifica la corrispondenza byte per byte e la ricostruzione inversa del padre.

- [Dieci unioni su sette reti](studio.json), compresi C8001.1–U8001.C2, tre pad di massa eMMC e sei unioni LPDDR4. Il controllo ricarica 1.133 coppie comprese le 1.123 storiche, confronta i gruppi di pad e verifica separatamente il selettore USB. Entrambe le configurazioni danno zero errori di regola, 60 avvisi via_dangling e nessuna nuova firma.
- Tre via precedentemente pendenti su DQ12_B e DQ13_B confluiscono in pile controllate. [Il manifest](manifest.json) riporta i singoli UUID, le coordinate e i pad. Una transizione DQ12_B si sposta da (31,6 12,25) a (31,655 12,259) mm. Il controllo verifica tutti gli intervalli, diametri, metallizzazioni indicate nel file e appartenenza ai gruppi di pad. Le due vie risolte ordinarie conservano la geometria.
- Le 368 distanze di ritorno comuni non peggiorano nel controllo geometrico del laboratorio. La proiezione di riferimento sotto U8001.C2 perde circa 0,0491 mm² rispetto al padre. Verificare il disaccoppiamento VDDI e il ritorno locale. Ricontrollare ritardi, skew LPDDR4, continuità dei piani, alimentazioni, meccanica e termica dopo l'assegnazione dello stack. Nessuna simulazione SI/PI o misura fisica dichiarata.

## Verifiche di fabbrica mancanti

Le [regole HDI pubblicate da JLCPCB](https://jlcpcb.com/help/article/hdi-pcb-capabilities-faq), consultate il 21 dicembre 2026, specificano la distanza da bordo foro a bordo foro. Le 56 coppie aggiuntive segnalate dal filtro fra dischi di rame restano indicazioni conservative. Non sono 56 violazioni certificate dal produttore.

Il [controllo offline](check-process.py) legge i fori delle vie e i segmenti rettilinei del PCB. [Risultati in millimetri](process.json). Fra fori non coassiali con almeno una microvia ed uno strato in comune i minimi sono 0,334166 sulla stessa rete e 0,350983 fra reti diverse. Distanza minima da foro laser a segmento di altra rete 0,249799 mm. Restano due coppie di assi con strati disgiunti da sottoporre a CAM, con separazioni proiettate di 0,078676 e 0,125801 mm. Verificare LPDDR4_RESETN/A2_B ed EMMC_VDDI/DQ13_B. Questa misura omette le pile coassiali di una stessa rete, i fori dei componenti e le regioni di rame non costituite da segmenti. Non sostituisce DRC e DFM.

Il CAD riporta 1,6 mm e sei strati senza uno stack HDI specifico del fabbricante. Sono presenti 226 intervalli laser da 0,10 mm con disco da 0,30 mm, su 127 assi, di cui due con cinque intervalli. In ordine da L1 a L6 sono 50, 47, 66, 38 e 25. Ci sono inoltre 1.001 vie passanti. Il vincolo laser profondità/diametro ≤ 1 implica al massimo 0,10 mm di dielettrico per intervallo, quindi 0,50 mm totali sui cinque intervalli se tutti laser. Non assumere compatibilità con il nominale 1,6 mm. Verificare in particolare le 66 transizioni L3–L4. Valutare in privato una struttura 2+2+2 con nucleo forato meccanicamente, rispettando corone, ritorni, allineamento e distanze. Qualsiasi variazione richiede nuovo replay.

## Richiesta economica da sottoporre a revisione

Richiedere due alternative a parità di quantità (5, 100 e 1.000 unità), dimensioni, finitura, rame, impedenze e test. Confrontare lo stack attuale e quello a nucleo meccanico, con numero di pressature, riempimento, planarità e costo attrezzaggio separato. Ottenere spessori pressati e tolleranze, diametri e registrazione garantiti, conferma delle pile e costo unitario prima di congelare l'architettura. Il [servizio HDI](https://jlcpcb.com/pcb-fabrication/hdi-pcb) richiede revisione tecnica per lo stack effettivo. Il prezzo rimane da quotare. Nessun file inviato al fabbricante.
