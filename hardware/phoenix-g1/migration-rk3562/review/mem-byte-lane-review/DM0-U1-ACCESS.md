# DM0_A · prova di accesso U1 al corpo In3

La via standard di DM0_A presso U1 dista meno dal corpo In3 delle due polarità DQS. Il calcolo prova lo spostamento contemporaneo dei lanci DQ12_A e DQ15_A, mantenendo ciascun raccordo alla propria sfera e ricalcolando DM per ogni coppia di siti. La scheda è letta da PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. L'area U1 resta in sola lettura. [Corridoio del byte 0 A](CHANNEL-A-IN3.md) · [Dati e UUID](dm0-u1-access.json)

| Gruppo U1 | Sfera · centro (mm) | Via (mm) | Raccordo F.Cu già connesso |
| --- | --- | --- | --- |
| DM0_A | B7 · (39,500, 14,000) | (39,500, 13,850) | 1 tratto · 0,150000 mm |
| DQ12_A | A4 · (38,000, 13,500) | (37,950, 13,300) | 1 tratto · 0,206155 mm |
| DQ15_A | B3 · (37,500, 14,000) | (37,250, 13,050) | 18 tratti · 1,055222 mm |

I tre gruppi sono stati ricavati dalla connettività KiCad. Le vie passanti conservano Ø 0,450/0,200 mm e i raccordi F.Cu mantengono 0,0762 mm di larghezza. Restano fissi DM lato U1, rail, GND, pad e gruppi remoti U2. La sezione di arrivo di DM sul corpo già misurato è (37,500, 12,050) mm.

## Isolamento dei due ostacoli

I raccordi DM da 0,200 mm sono verificati su In3 a 0,200 mm da rame estraneo e 0,250 mm dai fori. Di ogni via estranea si usa la forma su In3, mantenendo il foro anche se il layer di rame non è presente. La ricerca usa griglia 0,025 mm con otto direzioni e verifica esatta di ogni segmento. I raccorciamenti fra vertici vengono accettati solo se conservano la clearance.

| Ipotesi a ostacoli fissi, salvo omissione virtuale | Raccordo DM In3 | Vuoto continuo massimo In4 salvato |
| --- | ---: | ---: |
| Nessuna omissione | Nessun raccordo. Rimangono 1,475212 mm | — |
| Solo via DQ12 omessa | 3,385273 mm | 0,695262 mm |
| Solo via DQ15 omessa | 3,717450 mm | 0,600000 mm |
| Entrambe omesse | 3,384389 mm | 0,672590 mm |

Le omissioni sono esperimenti di geometria. Le vie vanno ripristinate prima che un raccordo possa diventare un candidato. Il caso con entrambe omesse traccia (39,500, 13,850) → (38,650, 14,025) → (38,350, 14,025) → (38,200, 13,950) → (38,050, 13,800) → (37,975, 13,650) → (37,500, 12,050) mm. Il riferimento In4 è quello già salvato, con gli antipad attuali. Da ricalcolare dopo una variazione delle vie.

La corda residua dal punto raggiungibile (37,475, 13,525) mm incontra DQ12 `66b8b933-35aa-4972-b9c5-30928affb3bf`, con margine mancante di 0,053881 mm, e DQ15 `2d3b4f85-e890-4c7d-b493-e26bcb5a19e1`, con margine mancante di 0,291983 mm.

## Riposizionamento congiunto DQ12/DQ15

I siti sostitutivi sono cercati su griglia da 0,025 mm, entro ±1,000 mm per asse dalle vie correnti. Per ciascun sito è richiesto un nuovo fanout F.Cu dalla stessa sfera. Il modello prova raccordi diretti, raccordi a più svolte e sostituzione dei tratti terminali del ramo esistente. Per DQ15 misura i margini già presenti sui 18 tratti reali. Consente di ripetere una distanza preesistente inferiore al margine di screening soltanto verso lo stesso oggetto. I nuovi avvicinamenti verso altri oggetti mantengono i margini dello studio. I pad B.Cu e i piani da riempire restano verifiche successive.

La prova restituisce **9 siti per DQ12 e 3 per DQ15** con fanout frontali. Tutte le **27 coppie di siti** sono compatibili fra loro nel modello F.Cu. Ciascuna comincia da rame e fori fissi e ricalcola da zero l'accesso DM su In3 a 0,200 mm dal rame. **Nessuna** permette a DM di arrivare alla sezione. La distanza massima fra i centri via nelle 27 configurazioni è 0,745822 mm. Un percorso diretto fra i loro inviluppi circolari richiede 1,050 mm con le due vie standard, quindi mancano 0,304178 mm. La ricerca ha provato anche le svolte attorno a entrambi gli inviluppi.

Il miglior avvicinamento porta DQ12 a (37,975, 13,225) e conserva DQ15 a (37,250, 13,050) mm. Il punto DM più vicino diventa (37,525, 13,500) mm. Rimangono **1,450216 mm** e la corda manca del margine di 0,070326 mm presso DQ12 e 0,257798 mm presso DQ15. Anche ripartire dalle tre traiettorie DM ottenute con omissioni e ripristinare i fanout attorno a quelle non produce una soluzione completa.

## Alternativa positiva a vie fisse con la soglia sperimentale DDR

Le regole del PCB prevedono una soglia sperimentale da 0,0762 mm per la distanza rame DDR. Ho ripetuto l'accesso U1 limitando quella soglia agli oggetti LPDDR4. Il margine di 0,200 mm verso gli altri oggetti, il rail e GND e quello di 0,250 mm verso tutti i fori restano fissi. Le due linee DQS del corpo precedente sono riservate, con almeno 0,200 mm dal bordo della pista DM. [Regole CAD del checkpoint](../../experiments/phy-power-parallel/runs/eth-cfg-ext/phy-joint.kicad_dru)

La geometria con minore lunghezza raggiunge direttamente la bocca ovest del corpo in **5,763773 mm**. Usa le vie attuali, senza ripiazzare DQ12 o DQ15. I vertici sono (39,500, 13,850) → (38,625, 13,950) → (38,350, 13,950) → (36,450, 13,425) → (34,200, 12,050) mm. La svolta finale rispetto alla direzione verso ovest è 31,43°. Il percorso resta esattamente sul margine minimo del foro vicino a DQ0_A.

| Riscontro sul percorso proposto | Minimo o massimo misurato |
| --- | ---: |
| Rame DDR estraneo, via DQ0_A `d4c5f20b-cf27-4183-8f2e-0eb16146e219` | 0,125000 mm |
| Foro più vicino, stessa via DQ0_A | 0,250000 mm |
| Rame GND, via `3b25ac06-d4e8-4719-b80a-2b4a8b690011` | 0,662855 mm |
| Rame +1V1_LPDDR4 `f7b8a71e-b1d9-42e4-a9e3-688a397fe0f8` | 2,127040 mm |
| Minimo gap con la riserva DQS | 0,200000 mm |
| Massimo vuoto continuo In4 salvato alla mezzeria | 0,342493 mm |

Per usare una porzione del corpo già riservato, l'ingresso a (34,800, 12,050) mm richiede un raccordo di 5,273821 mm seguito da 0,600 mm rettilinei. Il totale è **5,873821 mm**, con svolta all'ingresso di **39,805571°**. L'ingresso all'estremità precedente a x = 37,500 mm impone invece una svolta di 156,037511°, e viene scartato dal criterio di continuità del percorso.

Quattro vie DDR sono sotto il margine di screening originario da 0,200 mm lungo il raccordo più corto, DQ0_A, DM1_A, DQ12_A e DQ11_A. La riserva verso alcuni fori è nulla rispetto a 0,250 mm. Questa è la geometria da verificare in un futuro candidato su U1 dopo il rilascio del lock, usando le regole del progetto e confrontando ritorni e fabbricabilità. Non è stato eseguito DRC su una scheda con quel raccordo.

Sul lato U2, la via DM0_A a (27,600, 3,800) non raggiunge l'ingresso ovest con i margini di screening originari. Il punto più vicino è (35,750, 8,175) mm, a **4,173503 mm** dalla bocca. Interferisce la connessione CA1_A già chiusa, fra cui il tratto `6eb41ca6-eb52-47ee-b571-7752ca8a8046`. L'accesso U1 locale lascia quindi aperta la rete da U1 a U2 e richiede una prova separata del ramo memoria.

## Riproduzione

Dalla root del worktree, KiCad 10.0.7 su macOS con NumPy nel Python di KiCad.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dm0_u1_access.py" > "$scratch"
cmp "$scratch" "$d/dm0-u1-access.json"
```

Zero collegamenti chiusi. Il checkpoint del PCB conserva il proprio hash.
