# Phoenix 5A · Quali blocchi dipendono davvero dallo spazio?

**Manteniamo i 90 × 40 mm.** Sul PMIC il limite misurato è tra i terminali del componente. Sotto l’eMMC una connessione diventa possibile cambiando il tipo di foro. Nessuna delle due osservazioni giustifica, da sola, più spazio ai bordi. La possibilità di completare contemporaneamente tutte le reti resta da dimostrare.

![Geometria dell'eMMC e esempio di uscita dal PMIC](confronto.png)

## Stato del progetto

| Riferimento | Collegamenti aperti | Reti aperte | SHA-256 del PCB |
|---|---:|---:|---|
| Adottato, invariato | 89 | 83 | `7cf1e0c7716d24986377555542fb01fb8774e7c554a7d93fa5a6b53baa58f8b1` |
| [Copia precedente, fase 4L](../README.md) | 87 | 81 | `2a5c53a33a4a930a0797dc812887ef4fafe25f8e2410fe0718c4e24f81dd86f8` |
| [Prova separata 5A con foro cieco](studio-hdi/phy-joint.kicad_pcb) | 86 | 81 | `cca3238b500557bf3fa5a9c28efe936b6f984757dbc1f8c6c2cfce62adc03ca3` |

La fase 5A chiude **un solo collegamento sulla copia sperimentale**. E59 ed E60 erano già presenti. E04 unisce U8001.N5 al gruppo di C441.2. Restano altre isole GND da collegare. Zero nuove chiusure adottate. Il nome 4L identifica la fase di lavoro. La scheda ha sei strati di rame.

## PMIC U4 · Dove si perde lo spazio

Con il passo di 350 µm, ciascuna pista da 200 µm centrata su un pin lascia 150 µm di spazio rispetto a quella del vicino. Ne servono 200. Abbiamo quindi verificato se si potesse sfalsare il punto di contatto oppure partire verso l’interno.

La [prova sui pin](pin.json) usa piazzole ovali da 150 × 740 µm, pad centrale da 5,5 mm e le regole del progetto. Comprende solo coppie sullo stesso lato, con vicini su reti diverse, escluse le eccezioni locali per piste più sottili. Per 13 coppie la singola partenza nominale tocca il proprio pad e rispetta la distanza dai pad vicini, mentre le due partenze insieme interferiscono. In 12 coppie c’è almeno un pin aperto. La coppia 2–3 è un controllo con rame sagomato preesistente. I pin coinvolti nelle aperture sono **10**, con 11 riferimenti distinti nella tabella 4L.

| Pin U4 ancora isolati | Aperture corrispondenti | Gruppo da considerare insieme |
|---|---|---|
| 5, 7, 8 | E32, E19, E08 | 5–9, tra alimentazioni e PMIC_INT_N |
| 13 | E15 | 12–13, SW1 e VDD_LOGIC_COM |
| 21 | E17, E18 | 20–21 e distribuzione 0,9 V |
| 25, 27, 29 | E13, E01, E09 | 25–29, SW3, +1V1_LPDDR4, DDR_FB, VCCIO_ACODEC e VCCIO_SD |
| 49, 64 | E53, E87 | 48–49 e 64–65, separatamente |

### Perché le estremità tonde non bastano

Si consideri il centro di un disco di rame di raggio 100 µm al contatto con una punta di pad di raggio 75 µm. Il centro deve trovarsi entro 175 µm dalla punta del proprio pad e ad almeno 375 µm dalla punta di ciascun vicino. Lungo il tratto rettilineo il passo è già inferiore a 375 µm. Alle estremità valgono i limiti seguenti, in µm.

- Avanzamento minimo oltre il centro della punta pari a `√(375² − 350²) = 134,63`. Verso il pad centrale ne restano solo 65.
- Scostamento laterale massimo per lato pari a `350 − √(375² − 175²) = 18,34`.
- Distanza massima fra due centri al contatto limitata superiormente da `√((350 + 2 × 18,338)² + (175 − 134,629)²) ≈ 388,78`. Occorrono 400. È un limite favorevole, perché tratta come simultanei estremi che potrebbero essere incompatibili.
- Una via passante da 450 µm appoggiata direttamente all’estremità richiederebbe 357,07 µm di avanzamento contro 300 disponibili.

Il [calcolo e il controllo con le forme di KiCad](tools/pin5a.py) escludono due terminazioni circolari simultanee standard per quelle coppie. Altre geometrie richiedono una verifica dedicata. U4.20 ha già rame sagomato. Il vincolo sulla coppia 20–21 da solo non esclude un’uscita su 21. Non si autorizzano strozzature, disegni di rame per aggirare le regole o modifiche alle impronte.

### Prova di riorganizzazione locale

Le [36 prove](pmic.json) confrontano nove insiemi di ostacoli a due risoluzioni per entrambi i pin. Sono calcoli geometrici su oggetti virtualmente rimossi. Non è stato scollegato il rame del progetto. La verifica precedente usava distanze volutamente favorevoli. Qui si applicano 200 µm fra i conduttori ordinari pertinenti.

| Oggetti ignorati nel modello | U4.21 | U4.29 |
|---|---|---|
| Nessuno, oppure tratti +3V3_SYS locali anche rimuovendo le due vie esaminate per pin | Nessuna partenza | Nessuna partenza |
| Tutte le piste, vie ferme | Nessuna partenza | Nessuna partenza |
| Tutte le piste più la via indicata | Si apre lo spazio locale togliendo 5b58fb2b | Togliendo 51fcd7f0 rimangono circa 0,00478 mm² candidati per il centro del primo foro |

L’area residua è una stima ottimistica. Non dimostra che si possa ripristinare il resto del circuito. Spostare solo C464 lascerebbe invariato il problema delle uscite vicine. Prima di riposizionarlo, studiare insieme 25–29, comprese le due vie 51fcd7f0 e f80f7854, con ripristino di alimentazioni, ritorni e feedback. Sulla coppia 20–21 partire dalla sagoma esistente e dalla via 5b58fb2b.

## eMMC U8001 · Cosa chiude davvero il foro cieco

Sul retro della copia il centro di N5 è a (36,760581 · 6,225238) mm. La microvia GND collega solo B.Cu e In4.Cu, ossia L6 e L5. Il foro da 0,100 mm ha rame di diametro 0,300 mm, riempimento e copertura. L’apertura del pad resta 0,250 mm. La differenza radiale nominale è 25 µm. L’alternativa decentrata lasciava circa 3 µm sul lato sfavorevole.

Con la microvia centrata e tutto il rame fermo la distanza dalla pista EMMC_IO_1V8 è 190,54 µm. Sulla copia è cambiato soltanto l’estremo della pista `bded5af3-3225-4c00-bbc4-65f413d9eed6` da (36,25336 · 6,317497) a (36,243 · 6,376) mm. Larghezza invariata a 350 µm. Restano **214,09 µm** verso la pista e il contatto fra N4 e M4 è conservato. Le [distanze per oggetto in nm](distanze-nm.txt) comprendono il bordo e le altre vie. Sul lato B la via di altra rete più vicina dista 594,19 µm tra i bordi del rame.

Dopo il riempimento delle zone e la ricarica, la [verifica comparativa](verifica-hdi.json) conserva i gruppi di pad preesistenti. Solo due gruppi si uniscono, da 372 a 371. Passano 3.382 coppie e quattro verifiche sul selettore USB sovrapposto. Restano le stesse 65 segnalazioni DRC per tipo, oggetti e posizione. I due piani di massa, i file di progetto e le regole coincidono. Le quattro uscite Gerber di maschera e pasta e il file dei fori passanti coincidono normalizzando le date. L’unico nuovo file di foratura è `phy-joint-in4-back.drl`.

### Perché non estenderla automaticamente a N2 e C4

- **N2** introduce sette violazioni con DM1_A. Sul retro il percorso geometrico favorevole scompare preservando il margine locale rispetto alla maschera.
- **C4** introduce cinque violazioni con DQ9_A e DQ12_A. Sul retro rimane una possibilità per DQ9_A da sola. DQ12_A resta separata.
- Su In2 e In3 lo [screening a estremi e riferimento fissi](strati.json) non trova un passaggio per i tre segnali. Gli [altri confronti](passaggi.json) includono anche ETH_TXD1, per cui la possibilità preliminare scompare con i vincoli affinati. I test su aree libere non qualificano piste LPDDR4. Alcune ipotesi più severe scartano anche il percorso originale. Le [violazioni delle tre prove iniziali](respinte.json) sono conservate per oggetto e coordinate.

### Condizione di fabbricabilità

Secondo le [specifiche HDI di JLCPCB](https://jlcpcb.com/pcb-fabrication/hdi-pcb), il foro laser da 0,10 mm rientra nell’intervallo pubblicato. Il rapporto profondità/diametro massimo di 1 richiede un dielettrico L5–L6 non superiore a 0,10 mm. Nel [confronto preliminare degli strati](../../stack-high-speed.md), 0,2104 mm supera il limite e 0,0994 mm lascia solo 0,6 µm nominali. Sono esempi di stack convenzionali. Nessuno dei due è stato confermato per questa costruzione HDI.

Prima di adottare il foro servono stack reale con tolleranze, conferma delle dimensioni di cattura e arrivo, riempimento, copertura e planarità sotto la sfera, registrazione della maschera, controllo delle impedenze e preventivo. Il CAD è rimasto a sei strati. Nessun cambio del processo produttivo è stato approvato. Mancano qualifica SI/PI, verifica termica e prove fisiche.

## Riproduzione

Preparare la [directory di prova con gli input delle fasi precedenti](../README.md#riproduzione-in-un-ambiente-separato). Dalla radice della directory di prova eseguire il [replay](verifica.sh).

```bash
bash results/phase5a-87/verifica.sh
```

La prova lavora in una directory temporanea e ricontrolla gli hash prima e dopo. Confronta sei report JSON, il PCB byte per byte, i file di progetto e le distanze. Verifica anche la generazione della figura. Le violazioni sono ordinate per identità degli oggetti e posizione per rendere il confronto indipendente dall’ordine di restituzione di KiCad. [Metodo e riuso degli strumenti](METODO.md).
