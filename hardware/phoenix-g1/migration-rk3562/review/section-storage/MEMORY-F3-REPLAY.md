# SECTION-MEMORY · riscontro F3 separato

La riga corrente di SECTION-MEMORY nel BACKLOG concorda con `origin/hardware` a `4c57f0727fc0b2a9f20855304f8521a96aeb2f62` ed è sospesa. Per il riscontro è stata usata la consegna `eda94c19589648c39ef9d42df59e2fc9bce5ac43`, estratta da Git in una directory privata nuova. Il suo script ha rigenerato per prima la variante con la sola via di U2.F3. PCB, delta e rapporto di verifica F3 coincidono byte per byte con gli archivi. Il replay ha richiesto circa 0,06 ore di tempo trascorso. La revisione indipendente del combinato è registrata in `0c3262e89f03c7a06e5e65ed87339e4f61a7fd26`.

| Variante | Continuità aggiunta in copia | Aperture | Margine nominale sul minimo CAD | Adottate |
| --- | --- | ---: | --- | ---: |
| Solo F3, replay corrente | U2.F3–L403.2 | 286 | 15,389 µm verso U2.G3 | 0 |
| F3 + U3, combinato già revisionato | U2.F3 e U2.U3–L403.2 | 285 | 3,892 µm per U3 | 0 |

Il replay F3 conserva 121 firme DRC, 921 coppie pregresse, 897 gruppi conteggiati dall'audit MEMORY e otto verifiche d'interfaccia. F3 continua a L403.2 dopo il refill e il reload, anche nel controllo con le quattro coppie USB. U2.U3 rimane aperto sulla copia F3. La PTH a (27,525; 5,675) mm da Ø0,200 mm è l'unico foro aggiunto nel confronto Excellon. La distanza nominale foro–pad verso U2.G3 è 265,389 µm per un minimo CAD di 250 µm. Con un budget radiale complessivo di 25 µm il limite inferiore scende a 240,389 µm. Per garantire il minimo serve conferma CAM con diametro effettivo e budget radiale complessivo entro 15,389 µm. SHA-256 PCB F3 `2376c702da0a756e5c397ba2f0ccbd1a75678740cee61992eadf53dc48379387`.

Il confronto dei riempimenti In1/In4 sull'impronta delle piste preesistenti non rileva perdite sopra 1 µm² alle erosioni simulate di 0, 15 e 25 µm. Il piano In1 perde localmente 0,070832 mm² sotto F3 a geometria nominale. Sotto G3 la perdita misurata è 0,000060 mm² con 15 µm di erosione e 0,000743 mm² con 25 µm. Combinato e revisione CAM rimangono nei rispettivi archivi. I riferimenti per la riproduzione F3 e il combinato si trovano nella [ripresa precedente](RESUME.md#section-memory--evidenza-distinta).
