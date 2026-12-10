# SECTION-MEMORY · Ripresa F3 senza via U3

| PCB | Collegamenti 1,1 V verificati in aggiunta al padre | Aperture su 189 reti | Chiusure adottate |
| --- | --- | ---: | ---: |
| Checkpoint C1612 + R1503 | — | 287 | 0 |
| Copia privata F3 | U2.F3–L403.2 | 286 | 0 |
| Combinato già revisionato | U2.F3 e U2.U3–L403.2 | 285 | 0 |

Il registro operativo e la riga pubblicata in `origin/hardware` a `0b471cf8ca9e4d0ff4a245b0ad2b36cbd46b5147` concordavano con i lock `SECTION-MEMORY` e `zona-sezione-MEMORY` per titolare `phoenix-server`, worktree `feature/section-memory` e padre `6b7bf5c6a7ca83f98c8bd3e9731925170b4dae65`. Il manifest e il PCB del padre coincidono sullo SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. La prova ha usato il delta F3 della consegna `2a64f5d` e ha preservato le riserve concorrenti. Combinato, revisione CAM, registro, lock e checkpoint adottato restano intatti. [Consegna del combinato](../section-memory/README.md)

## F3 isolato

Centro U2.F3 (27,200; 5,425) mm. Via passante a (27,525; 5,675) mm con diametri 0,45/0,20 mm. Pista da 0,20 mm, 0,460 mm su F.Cu e 1,920 mm su In3.Cu fino al ramo esistente del rail. Il delta elenca gli oggetti e gli XY prima della posa. SHA-256 del PCB `2376c702da0a756e5c397ba2f0ccbd1a75678740cee61992eadf53dc48379387`. Due replay hanno prodotto PCB e piano identici byte per byte. [PCB](f3-only.kicad_pcb) · [Delta](delta.json)

Dopo refill e reload, la continuità conferma F3 verso L403.2 e U3 ancora aperto. Conservati 921 controlli di coppia, 897 gruppi fisici, otto connessioni di interfaccia e 121 firme DRC per tipo, severità, UUID e XY. Stesso saldo DRC sulla copia con il selettore USB, con 921 coppie pregresse, F3 e quattro coppie del selettore. Il confronto dei piani In1/In4 sull'impronta delle piste preesistenti dà zero perdite sopra 1 µm² con erosione simulata di 0, 15 e 25 µm. Nella finestra locale x26–29, y4–14 mm, In1 perde 0,070832 mm² sotto il pad di alimentazione F3 a erosione nominale. Sotto il pad GND G3 la perdita misurata sopra soglia è 0,000060 mm² con 15 µm di erosione e 0,000743 mm² con 25 µm. Il rapporto misura anche le aree scoperte sul nuovo raccordo. [Verifica](verification.json)

Il confronto Excellon conferma un solo nuovo foro PTH da 0,200 mm e tutti i fori NPTH invariati. Sul PCB ricaricato il pad estraneo limitante è U2.G3 a **265,389 µm** dal bordo del foro. Restano **15,389 µm** sopra il minimo CAD di 250 µm. Il foro dista 160,031 µm dal proprio land F3 e 379,871 µm dal foro più vicino. Con un budget radiale complessivo di 15 µm il limite inferiore foro–G3 è 250,389 µm. A 25 µm scende a 240,389 µm, con anello nominale residuo da 100 µm. A 50 µm scende a 215,389 µm. Per garantire 250 µm, la somma nel verso sfavorevole di registrazione, crescita del raggio del foro e crescita del rame del pad deve essere al massimo 15,389 µm. Serve conferma CAM con il diametro effettivo di foratura. Il combinato mantiene il margine U3 di 3,892 µm rilevato dalla revisione precedente. [Misure](verification.json)

## Alternative e resto del rail

La ricerca su griglie da 12,5 e 6,25 µm ha mantenuto fissi piazzamento, rame, fori, regole e tutte le riserve. Con guardia foro–pad aggiuntiva a nord di 25 µm, nessun pad raggiunge il rail su entrambe le griglie. A 6,25 µm, anche la guardia di 50 µm dà zero accessi. Con guardia di 15 µm, F3 trova un percorso diverso ma riusa il centro foro (27,525; 5,675) mm. Il replay di questo percorso conserva la chiusura, 121 firme e i riferimenti preesistenti dopo refill e reload. Accorcia il rame di circa 6 µm e lascia invariato il margine di fabbricazione. Rimane una prova separata dal candidato F3 con USB. [Ricerca](alternatives.json) · [Delta a griglia fine](fine-delta.json) · [Verifiche a griglia fine](fine-audit.json)

Con la griglia da 6,25 µm e guardia di 15 µm, i lanci D5, D8, F10, N3, U8, U10 e W8 ricadono nelle esclusioni. F5, F8, K3, U5 e W5 hanno regioni raggiungibili ma zero siti PTH e nessun percorso al rail nelle finestre esplorate. F5 richiede accordo su DQ4_A e G5, K3 sul ramo GND e K2/A1_A, U5 sulla via DQ4_B e sul ritorno T5. F8 confina con G9 e W5 con Y8 e le vie DQ14_B/DQ15_B al confine FLASH. La riapertura di SECTION-MEMORY mantiene le riserve delle prove separate e le richieste di coordinamento pendenti del registro operativo. Le ripose che le attraversano richiedono l'accesso circoscritto già richiesto nel registro.

## Gruppi del padre

Il DRC fresco conferma gli stessi 13 conteggi di gruppo dell'inventario iniziale. La copia F3 lascia 79 aperture del perimetro MEM e 15 di interfaccia. Le firme DRC delle violazioni sono identiche. Il DRC può scegliere estremi diversi fra oggetti appartenenti alle stesse isole per rappresentare un'apertura. I motivi puntuali e i riferimenti agli studi dei gruppi bloccati sono nel rapporto del lotto originario. [Inventario e cause](../section-memory/README.md#gruppi-residui-e-punto-di-ripresa)

| Gruppo | Padre → F3 | Esito |
| --- | ---: | --- |
| Byte A0 | 11 → 11 | Bloccato dal passaggio presso U8001.A13/A14 e dalla riserva FLASH. |
| Byte A1 | 11 → 11 | Bloccato dalla coesistenza DQS1± con A1_A, DQ6_A, DQ0_A e i ritorni. |
| Byte B0 | 11 → 11 | Bloccato dagli incroci EMMC_D0 e GPIO, dal campo pad U8001 e dai ritorni DDR. |
| Byte B1 | 11 → 11 | Bloccato dal fanout sud condiviso con U8001 e dalla finestra W5/W8 da preservare. |
| Clock A | 2 → 2 | Bloccato dai lanci J8/J9 accoppiati nel campo riservato G9. |
| Clock B | 2 → 2 | Bloccato dalla strozzatura C14–C15 di U1 e dal ripristino con skew P/N fuori obiettivo. |
| Comando A | 7 → 7 | Bloccato dal lancio H9 nella zona G9 e dall'uscita comune con clock A. |
| Comando B | 8 → 8 | Bloccato dalle riserve T9 / U8–U10 e dal corridoio comune con clock B. |
| Calibrazione ZQ | 1 → 1 | Bloccata dal fanout U1.1D4 in area riservata. |
| Distribuzione 1V1 | 16 → 15 | F3 verificato in CAD e sospeso per CAM. U3 escluso dalla ripresa e mantenuto nel combinato in attesa CAM. Altre 14 aperture bloccate come nel rapporto del lotto. |
| Interfaccia 1V8 | 6 → 6 | Bloccata dalle riserve G9/T9 e dai confini PWR presso U1, T4 e U12. |
| Interfaccia feedback PMIC | 2 → 2 | Bloccata dalla riserva U4/PWR per i rami da U4.27 a R431/R432. |
| Interfaccia ritorni | 7 → 7 | Bloccata dagli accessi condivisi nel campo U1. I ritorni adiacenti verificati restano continui. |

## Riproduzione

Dalla radice del repository, con KiCad CLI e Python pcbnew 10.0.7 e librerie KiCad standard. Per i wrapper ARM64 che montano la directory privata su `/work`, impostare `CAD_MOUNT=/work`, `KICAD_CLI` e `KICAD_PYTHON`.

```sh
r=hardware/phoenix-g1/migration-rk3562/review/section-memory-f3
scratch=$(mktemp -d)
bash "$r/run.sh" "$scratch"
cmp "$scratch/F3/phy-joint.kicad_pcb" "$r/f3-only.kicad_pcb"
cmp "$scratch/F3/phy-joint.plan.json" "$r/delta.json"
cmp "$scratch/verification.json" "$r/verification.json"
cmp "$scratch/alternatives.json" "$r/alternatives.json"
cmp "$scratch/F3-fine/phy-joint.plan.json" "$r/fine-delta.json"
cmp "$scratch/F3-fine/audit.json" "$r/fine-audit.json"
```
