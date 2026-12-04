# U2 · uscita congiunta del byte B0B

**Zero geometrie da integrare e zero chiusure U2–U1.** La portata è x24,25–28,85 e y11,75–16,95 mm, F.Cu/In2.Cu/In3.Cu. La base LCSC è `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il PCB comune resta in sola lettura. I due testimoni completi su copie private dimostrano continuità U2→sezione locale con nove linee a 0,10 mm, ma lasciano tratti DQS senza accoppiamento e perdite di riferimento dopo refill.

## Verifica di gruppo

Il precedente [studio del byte](../mem-byte-lane-review/MEM-BYTE-LANE-REVIEW.md) e l'[inventario delle contese](../u1-coexistence/README.md) fissano i terminali e i vincoli del tronco. Qui si tolgono simultaneamente dal modello gli undici segmenti F.Cu e le undici vie U2, identificati con la connettività nativa e gli UUID, e si ricostruiscono insieme le uscite. Restano fissi i land, gli altri oggetti, il lato B.Cu e il campo eMMC. Posizioni originali e mobili sono disponibili. Le nuove vie passanti conservano Ø0,45/0,20 mm e una proiezione di raggio 0,425 mm, esclusa da TP9, C8001 e dal rame dei segnali fissi. Le maschere di land, rame, foro e regole locali riusano il router di progetto.

| Sezione | Piste interne da 0,20/0,20 | 0,15/0,125 | 0,10/0,10 | DQS instradato per primo con tronco nominale |
| --- | ---: | ---: | ---: | --- |
| Ovest, x24,40 | 7/11 | 9/11 | 11/11 | 10/11 con 0,60 e 1,00 mm a 0,20/0,20 |
| Sud, y16,80 | 7/11 | 10/11 | 10/11 | 10/11 con 0,60 e 1,00 mm a 0,20/0,20 |
| Est, x28,70 | 8/11 | — | 11/11 | 0,440 mm di coppia nominale al terminale in una variante verificata |
| Nord, y11,90 | 9/11 | — | 10/11 | — |

I primi tre dati per riga sono risultati della ricerca discreta. Solo i due layout completi indicati sotto sono stati verificati come testimoni nativi. A 0,20/0,20 il reticolo delle vecchie vie ha varchi bordo–bordo di 0,200 mm a passo 0,650 mm e 0,350 mm a passo 0,800 mm, contro un inviluppo pista più due franchi di 0,600 mm. Il raggio via, il foro e i rail fissi riducono la scelta dei nuovi lanci. La sola linea di sezione a 0,20/0,20 ha capacità discreta campionata di 11+12 centri a ovest e 6+9 a sud su In2+In3. La strozzatura osservata riguarda l'accesso e la coesistenza prima dell'uscita.

La prova DQS-first impone un tratto di coppia su un solo layer, separazione 0,20 mm, pista 0,20 mm e tronco comune di 0,60 o 1,00 mm prima di instradare le altre nove piste a 0,10/0,10. Per ogni lunghezza, sono state esplorate 20 sezioni e 40 ordini di lancio N/P per direzione. La coppia è stata collegata in 20 casi a ovest e 26 a sud, con 100 e 130 ordini DQ/DM. La tabella riporta l’ordine fisico delle uscite nelle migliori geometrie parziali con tronco da 1,00 mm.

| Direzione | In2.Cu | In3.Cu | Mancante e conflitto |
| --- | --- | --- | --- |
| Ovest, Y crescente | DM0, DQ0 | DQ5, DQ4, DQ2, DQ6, DQS0P, DQS0N, DQ1, DQ7 | DQ3. Nessuna singola rimozione fra DQ/DM apre un percorso. Lo aprono DQ2 o DQ4 abbinato a DQ5 o DQ6. Togliere solo DQS± non basta. |
| Sud, X crescente | DM0, DQ0, DQ7, DQ4 | DQ2, DQ3, DQS0N, DQS0P, DQ5, DQ6 | DQ1. Liberare la sola DQ7 apre l'accesso su In2. Togliere solo DQS± non basta. |

Lo screening nei due sensi misura ostacoli condivisi. La griglia da 0,05 mm e la ricerca sequenziale a priorità variabile non esauriscono le topologie continue, nè i cambi di strato ulteriori, altre sezioni o larghezze variabili. I conteggi per sezione usano una griglia da 0,025 mm, filtrano rame/fori a lanci tolti e separano la copertura GND del PCB originale. I rilievi sul riferimento dopo il refill seguono il centro delle tracce a passi ≤0,025 mm, con la sezione accoppiata verificata a parte. Restano da validare la sezione d'impedenza, il ritorno alle transizioni e le regole del fabbricante.

Con DQ3 forzata per prima tra le nove a ovest, 744 ordini hanno mantenuto il massimo a 10/11, con DQ5 assente nella migliore soluzione salvata. Con DQ1 per prima a sud, 720 ordini hanno raggiunto ancora 10/11, con DQ7 assente. I risultati e gli ordini sono in [search-results.json](search-results.json) e la sensibilità alle rimozioni in [coexistence.json](coexistence.json).

## Replay nativo dei due testimoni completi

- **Ovest, In2 2 piste e In3 9.** Undici contatti nativi. DQS± su In3 è parallela per circa 0,75 mm al passo 0,30 mm, interamente a larghezza 0,10 mm. Tratti senza riferimento 0,706/0,710 mm su 2,907/3,052 mm. Il refill toglie circa 0,00836/0,00832 mm² di In1 sotto U2.V3/W3.
- **Est, In2 9 piste e In3 2.** Undici contatti nativi. Dopo una sonda intermedia, il terminale su In2 permette tratti DQS a 0,20/0,20 con sovrapposizione rettilinea nominale da x28,260 a x28,700, quindi 0,440 mm. Lo skew geometrico locale è 0,107 mm. Il resto del lancio è disaccoppiato. Dopo refill mancano 0,764/0,731 mm di riferimento su 1,836/1,730 mm complessivi. Si perde 0,007995 mm² sotto U2.Y4 e 0,000047 mm² sotto il segmento GND `aed57847`. Su entrambi i testimoni tutte le lacune DQS campionate ricadono nell’inviluppo da 0,425 mm della via rispettiva. Il margine foro–pista limitante della prima sonda era 0,225 su 0,250 mm presso la via DQ5 `8965c486`; traslare il terminale di +0,035 mm in Y elimina quel marker all'interno della finestra.
- Entrambi i testimoni conservano 917 coppie CAD e quattro del selettore USB, 2008 pad e 141 gruppi di pad connessi. Conservano 289 aperture e il conteggio per rete. Gli 11 `via_dangling` U2 scompaiono e compaiono 11 `track_dangling` sui terminali locali. Restano 110 `via_dangling` con firme immutate. Non compaiono altri marker di DRC. I rail fissi conservano rame e gruppi di pad. Le perdite di proiezione GND sono registrate separatamente dal DRC.
- Est è l'altro corridoio fisico locale riprodotto per tutte le undici uscite entro il lotto. La geometria si ferma a x28,70. Oltre quella sezione occorre una verifica del tronco e dei titolari interessati, già delimitata nello [studio di convivenza](../u1-coexistence/README.md).

## Riproduzione

Dalla radice del worktree, KiCad 10.0.7 con il proprio Python. I replay generano copie PCB e progetti in una directory temporanea. I file di consegna contengono analisi, geometria ricostruibile e misure. Le verifiche native e le geometrie sono archiviate per [ovest](west-witness-verification.json) e [est](east-witness-verification.json).

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/3.9/bin/python3"
r=hardware/phoenix-g1/migration-rk3562/review/mem-b0b-u2-bundle
d=$(mktemp -d)
for face in west south east north
do
  "$p" -B "$r/bundle.py" "$d/$face-floor.json" --face "$face" \
      --width .10 --clearance .10 --trials 96
done
"$p" -B "$r/pair-terminal.py" "$d/east-floor.json" "$d/east-pair-lift.json" .035
"$p" -B "$r/replay.py" "$d/east-pair-lift.json" "$d/east-native"
"$p" -B "$r/replay.py" "$d/west-floor.json" "$d/west-native"
for face in west south
do
  for length in 0.6 1.0
  do
    "$p" -B "$r/coupled.py" "$face" "$d/$face-coupled-$length.json" \
        --sites 20 --orders 5 --length "$length"
  done
done
"$p" -B "$r/coexistence.py" "$d/coexistence.json" \
    "$d/west-coupled-1.0.json" "$d/south-coupled-1.0.json"
```

La stessa ricerca si può ripetere a 0,20/0,20 con `--trials 112` per
ovest/sud e 24 per est/nord, o a 0,15/0,125 con `--trials 96` per
ovest/sud. I tentativi con priorità locale usano
`--length .6 --sites 50 --orders 12 --prioritize DQ3` a ovest e
`--prioritize DQ1` a sud. `sections.py` accetta il percorso di uscita
del JSON seguito dalle geometrie di cui misurare la proiezione GND sul PCB
iniziale.

Attività osservata dalle 11:27:28 alle 11:39:15 CET, circa 11 min 47 s,
inclusi i replay KiCad e il selettore USB. Il secondo replay est
ha riprodotto esattamente il JSON di geometria e di verifica.

## Verifica successiva del riferimento a est

L'est nativo precedente aveva 0,440 mm nominali di coppia e sede entro x28,70. La nuova preselezione richiede piste e separazione da 0,20 mm e controlla cinque punti trasversali sulla larghezza di ciascuna pista, a passi longitudinali di 0,0125 mm, sul riempimento GND esistente. Su In2→In1 e In3→In4 la miglior sezione orizzontale è di 0,250 mm. Le sezioni oblique di ±45° hanno al massimo 0,1375 mm sostenuti per corsia, senza sovrapposizione appaiata nello screening. Nessuna sezione da 0,60 mm del riempimento esistente è passata alla riconnessione del gruppo.

I primi due vuoti a y13,35/13,75 sono gli antipad DQ5 e DQ6. Senza entrambi, il refill virtuale apre 0,7625 mm su In2 e In3. La sezione y15,30/15,70 dipende invece dalla via DQ7. La sua assenza virtuale porta la fascia a 1,225 mm su In2 e 1,850 mm su In3. Le maschere controllano i raccordi prima di provare i nove DQ/DM. Le lacune sul raccordo sono ammesse solo nel raggio da 0,425 mm della sua via. L'audit finale campiona la larghezza e distingue i vuoti al di fuori di quel raggio o in prossimità di altre vie. [Sezioni e refill virtuali](east-reference-sections.json) · [Esiti del gruppo](east-search-results.json)

### Testimone In2 con DQ6 riposizionata

Il tratto da x27,95 a x28,70, y13,50/13,90, è parallelo a 0,20/0,20 mm per **0,750 mm continui**, con GND su tutta la larghezza campionata dopo il refill definitivo. I raccordi DQS misurano 0,857388 e 0,982107 mm oltre il tronco. Il loro skew XY è 0,124719 mm. Le lacune sulle larghezze campionate sono 0,709760 e 0,776673 mm, interamente nei rispettivi antipad di lancio, senza vuoti attribuibili ad altre vie. Le undici continuità pad–via–sezione sono native. DQ5 mantiene il foro (28,40;12,90), DQ6 è ristabilita a (28,35;14,80). Senza il solo antipad iniziale DQ6 la sezione effettiva sale da zero a 0,7375 mm nel reticolo di preselezione e il gruppo raggiunge 11/11 anche nello screen mirato.

Il DRC conserva 289 aperture, 110 via_dangling preesistenti e gli 11 track_dangling attesi agli stub, con le 917+4 coppie verificate. Dopo refill si perde tuttavia proiezione In1 sotto U2.V3/W3, U2.Y3/Y4 e U2.U4 (0,007995–0,008506 mm² per land), più 0,000047 mm² sotto il ramo GND frontale UUID aed57847-194e-4157-8803-5d2d97a5de9d a x27,30 e y15,925–17,000. Il ramo resta fermo e connesso. [Geometria](east-in2-geometry.json) · [DRC e continuità](east-in2-verification.json) · [Accoppiamento e riferimento](east-in2-reference.json)

### Ramo indipendente In3 dopo riposizionamento DQ7

Il secondo replay nativo usa la coppia a y15,15/15,55, x27,70–28,70. Mantiene **1,000 mm** a 0,20/0,20 con riferimento continuo In4 sul tratto accoppiato. I raccordi DQS conservano il riferimento fuori dai propri antipad. Lo skew XY è 1,498528 mm. DQ7 è connessa via (26,80;16,45). L'uscita resta a 11/11, con 289 aperture e 917+4 coppie. Restano 0,008506 mm² di perdita sotto W3 e 0,000047 mm² sotto il medesimo ramo GND.

Sei marker hole_clearance identificano due coppie uniche, DQ1–DM0 e DQ1–DQ0. La via DQ1 (24,70;16,00) dista 0,565685 mm da DM0 (25,10;15,60) e DQ0 (25,10;16,40). Con foro Ø0,20 e land Ø0,45, rimangono 0,240685 mm tra foro e rame contro 0,250000 mm richiesti. Il minimo teorico è 0,575000 mm tra centri. [Geometria](east-in3-geometry.json) · [DRC e continuità](east-in3-verification.json) · [Accoppiamento e riferimento](east-in3-reference.json)

Il perimetro di redesign osservato coinvolge la scelta delle vie sotto i cinque land citati per In2, oppure la spaziatura dei fori a x24,70–25,10 e y15,60–16,40 e il bilanciamento DQS per In3. Entrambe le opzioni devono conservare la proiezione sotto il ramo GND fisso, con verifica presso la via a (26,80;16,45). Le misure non richiedono lo spostamento del ramo e non dimostrano l'esistenza di una geometria integrabile. Ogni geometria si ferma a x28,70, con zero chiusure U2–U1.

Per riprodurre le due analisi dall'ambiente definito sopra:

    "$p" -B "$r/east-sections.py" "$d/east-reference-sections.json" --relief-directory "$d/relief"
    "$p" -B "$r/east-reference.py" "$d/east-in2-search.json" \
        --reference-board "$d/relief/DQ5+DQ6/phy-joint.kicad_pcb" \
        --sites 50 --vias 36 --orders 16 --layer In2.Cu --halt
    "$p" -B "$r/east-reference.py" "$d/east-in3-search.json" \
        --reference-board "$d/relief/DQ7/phy-joint.kicad_pcb" --sites 50 --vias 36 --orders 16
    for layer in in2 in3
    do
      "$p" -B "$r/replay.py" "$r/east-$layer-geometry.json" "$d/east-$layer-native"
      "$p" -B "$r/east-witness-audit.py" "$r/east-$layer-geometry.json" \
          "$d/east-$layer-native/phy-joint.kicad_pcb" "$d/east-$layer-reference.json"
    done

Tempo incrementale osservato 9 min 52 s (11:40:43–11:50:35 CET).
