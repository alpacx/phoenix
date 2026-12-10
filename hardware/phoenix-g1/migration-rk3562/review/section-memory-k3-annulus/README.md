# SECTION-MEMORY · foro e corone K3 sui sei strati

Il padre adottato ha 287 aperture su 189 reti. Entrambe le nuove copie collegano il solo U2.K3 a L403.2 e scendono a 286. L'allargamento aggiunge **zero chiusure rispetto al coupon K3 da 0,450 mm**. Il PCB adottato ha **zero chiusure di lotto**. F3 e U3 sono aperti nei due PCB K3. [Hash di tutte le copie](evidence/board-hashes.json)

## Presa in carico e perimetro

La riga ADAPT-37dd52a7a6bf71e7 del registro operativo coincide con il riferimento pubblicato `origin/hardware` a `9c4a9ac79d3c09929be18ecf7d85d9f1d5d59851`. I lock SECTION-MEMORY e zona-sezione-MEMORY assegnano il worktree e il padre `6b7bf5c6a7ca83f98c8bd3e9731925170b4dae65` a phoenix-server. La coda indica MEMORY come unico esecutore e le altre sei sezioni server come sospese. Le directory di lavoro e di replay sono private e create vuote. La verifica degli scrittori si basa su coda, lock, assenza di lock CAD nel checkout e disponibilità geometrica della finestra di ogni taglio. La lista processi visibile dal sandbox copre il namespace del comando. Manifest di padre e pubblicato e SHA del PCB coincidono. K3 ricade fra le riserve U2. Le finestre B5/D5, D8, G9, T9, U8/R8, N3 e W5/W8 sono escluse su tutti gli strati. I poligoni di differenza dei refill K3 hanno intersezione nulla con ciascuna riserva. Tutto il rame provato appartiene a copie private. [Registro di presa in carico](preflight.json) · [Delta e sovrapposizioni](evidence/k3.json) L'ambiente ARM64 esponeva due CPU e 4,9 GiB liberi sul volume temporaneo all'avvio. Il lettore KiCad e la CLI sono entrambi 10.0.7. I lock FLASH, PWR, zona-U1-escape e zona-U4-PMIC recano il titolare codex-root. G9 e T9 recano Astra/Sol. Il subentro server su IO/PERIPHERALS consente il coordinamento dei rami server e non trasferisce queste finestre. Le prove locali qui registrate precedono il rispettivo confine.

La prima prova ha rigenerato F3 in isolamento. Il confronto con la prova storica conferma la stessa PTH e lo stesso margine verso G3. Il replay del delta storico K3 ha poi ricostruito la riposa dei 17 segmenti GND e il collegamento J3–K4, riportando G3/J3/K4 a U4.69. Il PCB risultante coincide byte per byte con l'ingresso K3 in revisione CAM, SHA-256 `d2282f8049819cf93f9d485ba1f4fd2d726314c5a892a0be32273f4a3e2ac388`. Le due nuove ipotesi cambiano il diametro delle sei corone. Le precedenti variavano il centro o gli strati con corona e usavano sempre 0,450 mm. [Delta storico con gli UUID e le pose originali](../section-memory-f3-margin/evidence/k3-registered-delta.json) · [Ritorni ripristinati](../section-memory-f3-margin/evidence/k3-registered-returns.json)

## Risultati separati K3

Via `56799394-36fe-58ac-a2b1-992bf9d3c241` su `+1V1_LPDDR4`, centro (27,412; 8,350) mm, unico colpo Excellon aggiunto al padre `X27.412Y-8.35`, utensile Ø0,200 mm. Il confronto strutturale del PCB isola la dimensione della singola via e i poligoni di riempimento. Le piste, i land BGA, le pose, i fori, le regole e il contorno coincidono con l'ingresso K3. Ogni diametro ha due generazioni indipendenti e un DRC dopo reload anche sotto il nome di consegna. [Copia 0,470 mm](boards/k3-470.kicad_pcb) · [Copia 0,500 mm](boards/k3-500.kicad_pcb)

| Grandezza misurata o calcolata sui file di produzione | Ø0,450 controllo | Ø0,470 | Ø0,500 |
|---|---:|---:|---:|
| Anello nominale minimo sui sei strati, µm | 125 | 135 | 150 |
| Anello residuo a registrazione radiale 25 µm, µm | 100 | 110 | 125 |
| Budget per metà sovradimensionamento foro + arretramento rame da incisione, µm | 0 | 10 | 25 |
| Minimo corona–rame estraneo su F.Cu, pista GND K4, µm | 254,578 | 244,578 | 229,578 |
| Minimo corona–rame estraneo su In2, In3 e B.Cu, µm | 263,753 | 253,753 | 238,753 |
| Minimo corona–piano GND su In1 e In4, µm | 200,500 | 200,499 | 200,499 |
| Foro–piano dopo 25 µm di registrazione, µm | 300,500 | 310,499 | 325,499 |
| Foro–pad estraneo K4 dopo 25 µm, µm | 396,840 | 396,840 | 396,840 |

I Gerber X2 contengono il flash della via su tutti e sei gli strati. I minimi comprendono pad, corone, piste e contorni dei piani riempiti, distinti per tipo. Su F.Cu il ramo K4 va da (28,000; 8,125) a (28,870; 8,995) mm. Il valore esportato a Ø0,500 è a 0,001 µm dalla previsione quotata di 229,579 µm. Rispetto a 200 µm nominali di distanza rame–rame rimangono 44,578 µm e 29,578 µm verso la pista K4 e 0,499 µm sui piani riempiti dei due nuovi coupon. Il budget indicato vale con registrazione già consumata di 25 µm, per conservare un anello di almeno 100 µm. Utensile prima della metallizzazione, tolleranza del foro finito e incisione richiedono conferma CAM. Gli archivi contengono i sei Gerber rame e i due Excellon, con le sole righe data rimosse per il confronto byte per byte. [Misure per strato e per oggetto](evidence/k3.json) · [Export 0,450](evidence/control-fabrication.zip) · [Export 0,470](evidence/k3-470-fabrication.zip) · [Export 0,500](evidence/k3-500-fabrication.zip)

### Riferimenti e criterio di revisione

Sulle piste superstiti del **padre adottato**, a erosione di 25 µm, la perdita massima sotto una pista è **0 µm²** per entrambi i diametri. Il ramo K4 `6aa45a94-8edb-42eb-8dbb-54c0d346876c` e il nuovo raccordo J3–K4 `820f54c8-edd8-5a42-8b2c-7dfb918756db` danno entrambi 0 µm². In1 e In4 hanno ciascuno un contorno connesso. La misura interseca l'intera impronta delle 7.965 piste sui quattro strati riferiti con la differenza dei piani erosi.

Con **k3-only da 0,450 mm come ingresso del ridimensionamento**, quattro piste del rail già posate perdono ulteriore riferimento In1. La tabella riporta µm² per singola pista, dopo 25 µm di erosione di entrambi i piani confrontati. [Geometrie, UUID completi e perdite](evidence/k3.json)

| Pista del coupon da 0,450 | Strato | Δ a Ø0,470 | Δ a Ø0,500 |
|---|---|---:|---:|
| `371c87ef…` | F.Cu | 299,274 | 299,274 |
| `523ae184…` | F.Cu | 1.344,255 | 2.091,382 |
| `9805bf6a…` | F.Cu | 1.012,110 | 1.123,711 |
| `92fcd2a2…` | In2.Cu | 2.028,216 | 5.069,102 |

Il ramo GND riposato conserva copertura nominale completa. Sul nuovo ramo di alimentazione le aree nominali fuori riferimento a Ø0,470 sono 0,108412 mm² su F.Cu e 0,161095 mm² su In2. A Ø0,500 diventano 0,110909 e 0,164138 mm². Sono unioni dei poligoni delle piste per rete e strato, con le sovrapposizioni contate una volta. Anche la superficie del land K3 risente dell'antipad. L'area aggiuntiva persa sotto il land rispetto a Ø0,450 vale 2.844,199 e 6.419,465 µm² a 25 µm.

Ø0,470 è la taglia minima conforme sul rame del padre C1612+R1503. **Per la decisione sul ridimensionamento ho applicato la soglia anche alle quattro piste già presenti nel file di partenza K3 da 0,450 mm. Entrambi i diametri restano bloccati per la revisione automatica del nuovo delta.** La chiusura K3 verificata appartiene già al coupon precedente in attesa di CAM. Con centro, piste, dimensioni e regole fissati, un diverso ordine di posa porta agli stessi antipad. Il fabbricante deve inoltre confermare il budget radiale di produzione.

### DRC e continuità

Le 899 partizioni originarie di pad diventano 898 per la sola unione K3–L403.2. Tutti gli oggetti superstiti di ogni gruppo fisico del padre mantengono la loro connessione. Entrambe le taglie verificano le 921 coppie del manifest, otto connessioni adiacenti, G3/J3/K4–U4.69 e quattro connessioni del selettore USB. Le 121 firme `via_dangling` coincidono per tipo, severità, UUID e XY anche nelle copie USB. [Firme](evidence/drc-signatures.json) · [Partizioni, coppie e hash](evidence/k3.json)

## F3 e combinati protetti

| PCB verificato separatamente | Pad del rail collegati oltre al padre | Aperture / reti |
|---|---|---:|
| Padre adottato | — | 287 / 189 |
| [F3 isolato, senza via U3](../section-memory-f3/f3-only.kicad_pcb) | F3 | 286 / 189 |
| [Combinato storico in revisione CAM](../section-memory/combined.kicad_pcb) | F3, U3 | 285 / 189 |
| [Combinato della riapertura precedente](../section-memory-f3-margin/boards/f3-k3.kicad_pcb) | F3 nuovo, K3 Ø0,450 | 285 / 189 |
| [Copia di compatibilità storica](../section-memory-f3-margin/boards/cam-plus-k3.kicad_pcb) | F3 storico, U3, K3 Ø0,450 | 284 / 189 |

Per F3 isolato, il foro Ø0,200 a (27,525; 5,675) mm dista **265,389 µm** dal pad estraneo U2.G3. Il margine specifico sul minimo CAD di 250 µm è **15,389 µm**. A 15 µm di scostamento rimangono 250,389 µm, a 25 µm rimangono **240,389 µm**. La variante storica a griglia più fine usa lo stesso centro. La prima copia F3 e il suo replay coincidono con il file storico. I tre combinati sono stati ricaricati dai PCB protetti e verificati di nuovo con i rispettivi selettori USB. [F3 e colpo Excellon](evidence/f3.json) · [Combinati](evidence/followup.json)

## Raccordo F8 e ritorno G8

La prima ricerca sul combinato ha identificato un nuovo contatto F.Cu per F8. Il replay sul **padre adottato** ha tolto quattro tratti GND completamente compresi in x28,85–31,72 e y5,18–7,36 mm, con pad, fori e passivi fissi. Gli UUID completi, le larghezze e gli estremi sono registrati prima del taglio e prima di ciascuna posa. La diagonale di alimentazione va da (31,19375; 5,55000) a (30,33750; 6,40625) mm, larghezza 0,20 mm. [Piani dei delta](evidence/followup.json)

| Ordine sulla copia | F8–L403.2 | G8–U4.69 | Aperture | Firme / coppie del padre |
|---|---|---|---:|---|
| Rail prima del ritorno | chiuso | persa | 287 | 121 conservate + 1 `track_dangling`, 920/921 coppie |
| Ritorno prima del rail | aperto | ripristinata | 287 | 121 identiche, 921/921 coppie |
| Ricerca di PTH a est e ovest prima del rail | aperto | persa sul taglio | 288 | Due ricerche, stessa geometria di taglio |
| Ripristino esplicito dei due ordini | aperto | ripristinata | 287 | PCB identico byte per byte al padre |

G8 è l'unico pad separato dall'isola GND. Nel primo ordine l'estremità GND libera è `aac2fb46-9d98-40c3-9c2d-52bd4b4fa547` a (30,750; 5,375) mm. Con GND per primo il raccordo da (31,19375; 5,95000) a (30,73750; 5,49375) mm ripristina la massa. Dopo il reload tutte le prove F8 conservano i poligoni In1/In4 e i quattro controlli USB. Nessun saldo utile F8.

A passo 6,25 µm la ricerca allargata sul fronte nord visita 2.885 celle dal G8 rimasto isolato dopo il rail e 137 celle da F8 dopo il ripristino GND. In entrambi i casi conta zero contatti e zero PTH anche con la sola distanza nominale. Prima della posa del rail, omettere il rame posteriore nel modello fa apparire sedi teoriche. Dopo la posa della diagonale, anche omettendo tutti i pad SMD posteriori e le piste B.Cu/In2/In3, le sedi G8 restano zero. Con la griglia accoppiata da 12,5 µm e il ritorno richiesto all'estremità superstite, 27 prime pose GND e 50 prime pose rail non producono una coppia compatibile. Le 50 pose rail non raggiungono un sito PTH di ritorno neppure nel modello locale ottimistico dei soli vincoli frontali e dei fori. Le ricerche descrivono le griglie provate. [Finestra estesa](evidence/wide.json) · [Piazzamento e retro](evidence/back.json) · [Ricerca delle due piste](evidence/f8-paths.json)

### Riposa congiunta delle alimentazioni H5/H8

Rilasciando nel modello i sei tratti del ramo 1V1 a sud di G8, il ritorno può raggiungere il rame GND esistente a (29,56875; 7,10000) mm. La prova fisica sul PCB privato richiede la rimozione di **quattro** di quei tratti, identificati prima della posa. Il taglio interrompe l'alimentazione di H5 e H8 oltre al contatto sperimentale F8. Il nuovo raccordo su F.Cu ripristina G8–U4.69. Una pista da 0,30 mm riporta H8 a L403.2. In entrambi gli ordini H5 e F8 restano isolati. Il DRC ricaricato conta **288 aperture, 121 firme conservate e tre estremità libere**. Falliscono le sole coppie pregresse C1646.1–U2.H5 e L403.2–U2.H5. Le otto interfacce e i quattro controlli USB passano. Le due inversioni esplicite del delta ricostruiscono il padre per SHA-256 e recuperano tutte le 921 coppie.

Con i fori e i passivi in sede, la ricerca allargata da H5 a larghezza 0,35 mm visita 3.246 celle. Quella da F8 a 0,20 mm ne visita 16.386. Entrambe danno zero contatti al rail e zero sedi PTH anche con la sola distanza nominale. Le dieci ricerche aggiuntive dagli estremi superstiti dei due conduttori confermano il blocco sia verso L403.2 sia fra H5 e F8. Un allentamento dei soli vincoli di piazzamento sul retro non risolve il primo ordine F8/G8. [Corridoio del rail](evidence/rail-window.json) · [Due ordini e ripristini](evidence/followup.json) · [Celle e contatti](evidence/trunk-search.json) · [Estremi delle piste](evidence/tips.json)

## Classificazione dei gruppi del padre

Il DRC fresco censisce **80 aperture MEM e 15 di interfaccia**. Reti e coppie di isole fisiche coincidono con l'inventario iniziale. La colonna della copia si riferisce a K3 isolato. I limiti dei gruppi di segnale derivano dai coupon già verificati sullo stesso padre. [Conteggi per rete](evidence/groups.json) · [Inventario per pad, UUID e XY](../section-memory-f3-margin/evidence/parent-inventory.json) · [Prove precedenti per gruppo](../section-memory/README.md)

| Gruppo | Padre → K3 | Stato e causa |
|---|---:|---|
| Byte A0 | 11 → 11 | Bloccato. Il lancio DQ2/DQ1/DM0 al confine FLASH presso U8001.A13/A14 misurava 187,311 µm foro–pad contro 250 µm. |
| Byte A1 | 11 → 11 | Bloccato. Zero accoppiamenti DQS1± nelle 16 pose con A1_A, DQ6_A, DQ0_A e GND fissi. |
| Byte B0 | 11 → 11 | Bloccato. EMMC_D0 ed EXP_GPIO1 occupano In2, il retro attraversa il campo U8001. |
| Byte B1 | 11 → 11 | Bloccato. Il lancio DQS1± U2.U9/W10/Y9/Y10 verso U1.A25/A26 condivide i ritorni del campo W5/W8 e il limite FLASH. |
| Clock A | 2 → 2 | Bloccato. J8/J9 richiedono lanci accoppiati nel campo riservato G9. |
| Clock B | 2 → 2 | Bloccato. Nel collo U1.C14/C15 la riposa precedente lasciava nove estremità e 1,884 mm di scarto P/N. |
| Comando A | 7 → 7 | Bloccato. H9 entra in G9 e condivide il lancio clock A. CA1 J2–A10 è continuo. |
| Comando B | 8 → 8 | Bloccato. R9/R10/R11/P11 confinano con T9, U8/U10 e il ritorno del clock B. |
| ZQ | 1 → 1 | Bloccato. R1503.1–U1.1D4 richiede accesso al fanout U1 riservato. |
| Distribuzione 1V1 | 16 → 15 | Continuità CAD di K3 verificata. Sostituzione del coupon e CAM sospesi per i margini sopra. |
| Interfaccia 1V8 | 6 → 6 | Bloccata. G9/T9 hanno riserve attive. U1/T4/G4 e U12 richiedono finestra POWER. |
| Feedback PMIC | 2 → 2 | Bloccato. U4.27–R431/R432 attraversa la riserva U4/PWR. |
| Ritorni | 7 → 7 | Bloccati i lanci U1 C3/D2, C15/A16, C24/C25/D25 e AG15. I ritorni locali U2 sono verificati nei combinati. |

Sul rail, D5/D8, F10/N3, U8/U10 e W5/W8 ricadono nelle finestre dedicate o nelle strozzature già misurate. F5 rimane senza contatto o PTH anche omettendo nel modello 21 tratti locali GND e quattro DDR. F8 perde il ritorno G8 nella nuova prova. Per U5 è stata provata anche l'alimentazione dal combinato con U3 già continuo. A passo 6,25 µm il lancio U5 ha 1.599 celle e zero contatti anche omettendo il solo segmento DQ4_B. Il percorso frontale compare solo omettendo anche la via `b1c08b49-54db-4267-b902-9c080b700536`. Il suo spostamento cambierebbe la firma DRC vincolata a (28,400; 12,250) mm. Il banco U1, U1.1D11 e U4.26 richiedono accesso a U1/PMIC. Il dettaglio delle 15 aperture include F3 e U3, già chiusi sui rispettivi controlli distinti. [Esame F5/F8](evidence/north.json) · [Ostacolo mobile U5](evidence/south.json)

## Tempo CAD e controllo finale

La sessione ha richiesto **0.7172 ore trascorse**, dal 2026-12-10 17:00:42 UTC al 2026-12-10 17:43:44 UTC, dalla prima copia CAD al confronto finale. Il tempo include preparazione, analisi, refill, DRC, esportazioni e replay sovrapposti. Il terzo replay ha eseguito l'intero `run.sh` da directory vuota in un'unica invocazione con esito 0. I 23 confronti di PCB e i 17 file di evidenza coincidono byte per byte nelle tre directory, inclusi i Gerber ed Excellon normalizzati. Quattro rollback producono il file adottato identico per SHA-256. Registro, lock e due revisioni CAM protette hanno superato la verifica finale. La consegna è locale sul branch feature/section-memory. [Confronti e hash](replay.json) · [Tempo e riproduzione integrale](session.json)

## Riproduzione

Dalla radice del feature branch con KiCad CLI e Python pcbnew 10.0.7, librerie standard della stessa versione e directory privata vuota. Il replay estrae da Git i file storici del checkout sparso. I wrapper ARM64 possono impostare `CAD_MOUNT=/work`, `KICAD_CLI` e `KICAD_PYTHON`. Il runtime deve poter scrivere nella propria directory temporanea per il plot Gerber.

```sh
d=hardware/phoenix-g1/migration-rk3562/review/section-memory-k3-annulus
w=$(mktemp -d)
bash "$d/run.sh" "$w"
diff -rq "$d/evidence" "$w/delivery"
for v in k3-470 k3-500; do
    cmp "$d/boards/$v.kicad_pcb" "$w/$v/phy-joint.kicad_pcb"
done
```
