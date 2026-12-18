# Phoenix RK3562 · Ricerca congiunta LPDDR4

Esperimento della fase 2 sul checkpoint `7cf1e0c7`, 17 dicembre 2026. Lo strumento legge il PCB e le estrazioni della fase 1, studia conflitti e genera soltanto dati diagnostici in `results/`. Nessuna integrazione nel worker, modifica al layout, prenotazione o variazione delle regole. [Metodo e alternative open source](SCELTE.md).

## Cosa determina

La domanda è quali tratti già presenti servirebbe riesaminare per far convivere due linee dati. I casi a confronto sono DQ10_A e DQ11_A (E56/E57), DQ0_A e DQ4_A (E59/E68), DM1_B e DQ13_B (E51/E67). Le vie e i loro centri restano fissi. Le direzioni di uscita, il lato da cui aggirare l'ostacolo e il numero di pieghe possono cambiare.

1. `model.py` controlla revisione, estrazione, hash di PCB, progetto, regole e verificatore. Legge il registro locale e le protezioni del checkpoint. Distingue la presenza del foro dalla presenza di un anello di rame su ogni strato. Registra le masse comuni a In1/In4 più vicine alle quattro vie, le coppie di pad da tutelare e i limiti di crescita disponibili.
2. `search.py` confronta separatamente In2, In3 e retro per ciascuna linea, fra gli stessi due centri. Sul fronte le vie hanno già i raccordi ai pad. Un ponte solo sul fronte lascerebbe le due vie senza cambio di strato. I test congiunti qui sono su In3 con riferimento In4. Nessuna via aggiunta o traslata.
3. `regions.py` raggruppa le celle a otto vicini con identico insieme di ostacoli. Per ogni estremità scarta i rami che richiedono di tornare sullo stesso vertice di articolazione. Identifica le reti necessarie su ogni percorso del grafo e visita le alternative in ordine di cardinalità, eliminando i sovrainsiemi già dominati. Distingue una rete dai singoli oggetti che la compongono. La minimalità vale per il problema discreto della singola linea entro la finestra, quando `truncated` è falso. Il limite è 50.000 stati per chiamata. Il grafo campiona i punti, quindi occorre comunque ricontrollare i segmenti interi.
4. `joint.py` confronta i due ordini, fino a due insiemi iniziali di reti e fino a due insiemi di UUID per ciascuno, provando l'asse centrale e i due lati. La seconda linea deve evitare la prima. Reti e UUID già coinvolti vengono conteggiati una volta sola. Dopo la semplificazione delle pieghe si verificano gli assi continui e si possono alternare altri due passaggi di miglioramento. La graduatoria minimizza in ordine reti distinte, oggetti distinti, somma delle lunghezze e pieghe. La ricerca di coppia è euristica.
5. `verify_native.py` riapre il padre con KiCad. Sui JSON salvati verifica i pad collegati alle vie di partenza e arrivo, gli anelli presenti, gli UUID dei tratti e delle vie in interferenza su In3, la minima distanza fra assi e la proiezione su In4. Usa primitive intere di KiCad e le sole eccezioni locali per gli antipad delle vie della stessa linea. Nessun salvataggio del PCB o ricalcolo dei piani.
6. `draw.py` controlla gli hash dei risultati rispetto al verbale nativo prima di produrre grafico e tabella. Eseguirlo sui confronti completi con almeno un risultato per caso a 12,5 µm.

## Interpretazione

- I campioni ereditati hanno due segmenti per linea e quattro combinazioni su In3. Il confronto rivaluta gli stessi estremi e controlla gli UUID rispetto alla fase 1. I campioni possono incrociarsi fra loro. La ricerca nuova esclude incroci e richiede 152,4 µm tra gli assi delle due piste da 76,2 µm. Il filtro dei cambi di direzione è di 45°. Il reticolo ha un piccolo margine numerico addizionale, seguito dal controllo continuo.
- `layers` conserva la lettura con le finestre attuali. Su DQ10_A/DQ11_A, G9 esclude entrambi i lanci. La vista `G9-conditional` misura separatamente le dipendenze in ipotesi di coordinamento futuro. Mantiene tutti gli UUID congelati, le altre finestre e le distanze. Riporta l'anello mancante. Non può essere integrata. Un percorso che incontra tratti esistenti comporta la loro riposa e il ripristino delle connessioni.
- Anche con `failures: []`, restano da leggere `hits`, `missing`, `windows` e `required_review`. I limiti di crescita riguardano il ripristino e non vengono accreditati come verificati senza una nuova geometria. I risultati sono sempre `diagnostic_only` con `integrable` falso. Nessuna valutazione di impedenza, temporizzazione, integrità del segnale o producibilità.
- La ricerca usa le due configurazioni software già presenti sul Mac. Non aggiornare alla cieca `GUARD_HASH` o gli ID locali su un nuovo padre. Prima estrarre nuovamente le isole, verificare gli estremi per nome e rivedere finestre, strati, distanze e regole ereditate.

## Riproduzione

Dalla radice del repository sul checkpoint adottato indicato sopra, con i dati locali della fase 1 in `results/phase1-89/` e gli hash originali. Se manca l'estrazione, il pacchetto della fase 2 include il sottoinsieme di input necessario nella stessa struttura. Usare una copia separata per i file d'archivio. I sette test di base funzionano senza il dataset e i cinque test sul padre richiedono i dati locali.

```sh
tool=hardware/phoenix-g1/tools/lpddr_search
python3 -B -m unittest discover -s "$tool" -v
python3 -B "$tool/joint.py" --output phase2-89/nuovo
kp=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
"$kp" -B "$tool/verify_native.py" phase2-89/nuovo
python3 -B "$tool/draw.py" phase2-89/nuovo
```

Per ripetere soltanto il primo caso aggiungere `--case dq10-dq11 --step-um 12.5` alla ricerca e usare una cartella vuota. Eseguire la verifica nativa senza il grafico aggregato. I dati dei tre confronti nella sessione locale sono in `results/phase2-89/verified/`. I tempi in secondi misurano il singolo caso dopo il caricamento dei dati, esclusi il controllo KiCad e il disegno dei grafici.
