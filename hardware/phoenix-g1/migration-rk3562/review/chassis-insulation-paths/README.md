# CHASSIS-INSULATION-PATHS

**Sospeso per la decisione sull'isolamento dell'assieme.** Analisi geometrica in sola lettura su x68–90 e y9–30 mm. Il padre, il raccordo P10–SHIELD0 e il raccordo a entrambe le alette hanno rispettivamente 0, 1 e 2 chiusure CAD nel replay dell'integratore. Il saldo di questo lotto è zero. [Registro del replay](../../BACKLOG.md)

## Percorsi comuni e raccordo verificabile

| Superficie o mezzo | Testimone nel CAD, mm | Oggetti e posizione |
| --- | ---: | --- |
| Aperture J2 su F.Mask/B.Mask | 1,016000 | P10 (72,350; 14,280) e P8 ETH_MDI3_P (72,350; 16,820). Distanza bordo–bordo dei due pad circolari con margine maschera CAD zero. |
| Rame F.Cu, piano esterno | 0,230500 | SHIELD1 (75,640; 27,740) verso ETH_CENTER_TAP `af25e182-bfc5-4867-8af4-927e607fd531`, asse y29,200. Estremi del gap (75,640; 28,8195) e (75,640; 29,0500). |
| Rame B.Cu, piano esterno | 0,407440 | SHIELD0 verso C431.2 GND, centro (75,450; 9,900). Screening con disco circoscritto al pad. |
| Rame verso parete NPTH | 0,962106 | SHIELD1 e NPTH J2 (78,700; 25,720), foro Ø3,250. |
| Rame verso parete fresata esterna | 11,180500 | SHIELD0/1 verso y0/y40. Le due pareti sono esterne alla finestra ma sono incluse nel controllo dei percorsi attorno al bordo. |
| Solido, antipad sul piano | 0,200499 | SHIELD0 verso In1.Cu e In4.Cu GND, punto di contorno (76,675544; 11,507639). UUID di pad e zone nel JSON. |
| Solido, raccordo P10–SHIELD0 F.Cu verso In1.Cu GND | Spessore L1–L2 | Sovrapposizione verificata a (73,995; 13,270). Tratto `6bc68fe4-e283-54a9-b34f-20f3f3868d60`, piano `76add5bd-c490-4774-adbf-7fefea59ade0`. La proiezione incontra anche In4.Cu e le piste EXP_I2C_SDA/In3.Cu e PMIC_SCL/B.Cu. |

Le distanze planari sono testimoni di percorsi o limiti del modello. Per un percorso in aria occorre conoscere le parti effettivamente esposte. Per il percorso superficiale occorre seguire la superficie accessibile, comprese le pareti e la zona coperta dal jack. In particolare 0,230500 mm è un gap rame–rame a una pista frontale e il dato CAD da solo non identifica una coppia di superfici esposte. Tenting e aperture locali fanno parte del modello di esposizione. L'estrazione conserva le aperture nominali dei pad J2 e i fori PTH/NPTH. Resta da ricostruire la superficie effettiva di maschera e saldatura attorno ai pad estranei a J2. Il modello tratta i tratti come capsule e i pad non circolari come dischi circoscritti nello screening. [Estrazione riproducibile](evidence.json)

### Effetto delle tolleranze

- Una fresatura spostata verso CHASSIS di `f` lascia almeno `max(0, 0,962106−f)` mm di legamento al NPTH limitante e `max(0, 11,180500−f)` mm al bordo esterno limitante. Questi sono contributi verso la parete. Un percorso via foro o via bordo richiede anche il tratto lungo la parete e quello fino al secondo conduttore. Con rame fisso la fresatura non si sottrae al gap planare rame–rame.
- La posa rigida non varia i gap fra due geometrie fisse del PCB, né fra due elementi dello stesso connettore. Per un percorso fra metallo mobile e rame fisso, uno spostamento massimo `p` può ridurre qualunque distanza nominale certificata di al più `p`. Per una traslazione di norma `t` e una rotazione `θ` attorno al datum (76,700; 20,000), si può usare `p=t+2R sin(|θ|/2)` con `R` raggio massimo del metallo in esame. Il PDF e l'inviluppo meccanico non quotano uno standoff metallico minimo né le superfici metalliche inferiori rispetto ai terminali e al PCB. La proiezione del solo corpo comprende i terminali interni al suo ingombro. Senza il profilo metallico l'ipotesi di una separazione positiva in aria o in superficie non è garantita, anche a posa nominale. L'inviluppo di sola inserzione nei fori non risolve questo dato. [Inviluppo J2](../mech-connector-envelopes/README.md)
- Il limite del percorso verticale verificato è `max(0, h12−Δh12)`, dove `h12` è lo spessore dielettrico nominale F.Cu–In1 e `Δh12` la perdita di spessore pressato ammessa. Per il 3313 nominale 0,0994 mm, le perdite di studio del 10% e 20% danno 0,08946 e 0,07952 mm. Per il 7628 nominale 0,2104 mm danno 0,18936 e 0,16832 mm. Il testimone verticale supera quello dell'antipad del padre solo quando `h12−Δh12 > 0,200499` mm. Il PCB dichiara 1,6 mm finiti e non contiene uno stackup dielettrico. Le percentuali dello studio sono ipotesi sul singolo dielettrico. [Costruzioni candidate](../stack-high-speed.md)

## Inviluppi delle tre configurazioni

| Configurazione | Aria e superficie sull'assieme | Limiti geometrici sul solido già individuati | Margine laterale della pista aggiunta |
| --- | --- | --- | ---: |
| Padre | Limite inferiore garantibile dal materiale disponibile 0 mm per ciascuna metrica. | Antipad SHIELD0 → In1/In4 ≤0,200499 mm. Spessori locali da definire. | — |
| Una aletta | Stesso limite in assenza del profilo metallico. La pista frontale richiede la mappa di esposizione sotto J2. | Minimo dei testimoni ≤ min(0,200499; h12−Δh12) mm nello scenario di spessore minimo. | 0,680052 mm |
| Due alette | Stesso limite in assenza del profilo metallico. Serve anche la geometria del raccordo SHIELD1 per localizzare il percorso. | Eredita i testimoni della configurazione a una aletta. La seconda pista può introdurre un percorso più corto. | 0,225001 mm |

Anche sul solido, il limite inferiore garantibile senza un minimo di spessore locale è 0 mm. Lo zero indica assenza di un limite positivo dimostrato. Le quote della tabella sono tetti ai requisiti ammissibili nei modelli indicati, e il rispetto dei tetti va verificato su tutti i percorsi. A geometrie fisse, includendo tutte le isole CHASSIS in ogni caso, aggiungere conduttori può soltanto conservare o restringere l'inviluppo delle separazioni geometriche. Il padre offre quindi l'inviluppo geometrico maggiore o a pari merito. L'equipotenzialità dello schermo, la gestione del modo comune e la necessità di unire i pad sono criteri separati da sottoporre al responsabile.

Se `C` è il limite più basso degli altri percorsi rilevanti e il requisito si applica al rame laterale delle tracce, la doppia aletta supera lo screening per `L ≤ min(C, 0,225001)`. La sola SHIELD0 supera lo stesso screening per `L ≤ min(C, 0,680052)`. La fascia che distingue le due è quindi `0,225001 < L ≤ min(C, 0,680052)` e scompare se `C ≤ 0,225001`. Per esempio, con il gap frontale comune di 0,230500 mm come tetto, la fascia può estendersi al massimo fino a 0,230500 mm. Se la metrica applicabile è aria o superficie, occorre prima localizzare le aperture e definire il percorso. Il dato laterale consegnato per SHIELD1, da solo, non identifica lo strato, il testimone XY o l'altra estremità del percorso. Entrambi i valori laterali sono usati come dati di ingresso del registro. Lo screening analitico del primo restituisce 0,68005147 mm.

## Riproduzione e dati mancanti

Dalla radice del progetto, con Python 3 e libreria standard:

```sh
D=hardware/phoenix-g1/migration-rk3562/review/chassis-insulation-paths
python3 -B "$D/check.py" | diff -u "$D/evidence.json" -
```

La prenotazione `60b062d94b0c9ec75fd87aa08c4d6b37126c5716` coincide con il riferimento locale `origin/hardware`. Il lock del lotto identifica il padre Git `cbca28c77d478d68e15a9e4c92eb44c4395fb5ee`, il proprietario e il worktree corrente. Il replay legge una copia temporanea, verifica lo SHA-256 LCSC e usa le routine geometriche del progetto. Il registro conserva il DRC KiCad 10.0.7 con 121 firme e 917+4, 918+4 e 919+4 coppie per le tre configurazioni. In questo ambiente KiCad non è disponibile per rieseguirlo. I commit con la geometria del solo delta CHASSIS a due alette sono assenti dagli oggetti Git locali. Il tentativo di lettura esterna ha incontrato un errore DNS e la richiesta di esecuzione fuori sandbox è stata respinta dall'ambiente. Per completare i percorsi limitanti servono quel delta, la geometria quotata dello schermo e dei terminali montati, la mappa delle superfici esposte e i minimi dielettrici per strato. Le soglie d'isolamento applicabili restano da fissare prima dell'integrazione.
