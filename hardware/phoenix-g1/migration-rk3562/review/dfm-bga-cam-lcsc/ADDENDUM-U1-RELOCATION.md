# Vaglio geometrico dei vettori via U1

**Uno spostamento locale a rame fisso non risolve l'insieme dei 36 siti.** Con margine foro–aperture di 0,020 mm, 24 siti ammettono almeno un centro via e un raccordo diritto. Tredici conservano anche la copertura proiettata sui pad e tratti preesistenti nel modello. Negli altri dodici siti il vaglio continuo esclude un centro via entro 0,50 mm con le stesse regole geometriche. Le soluzioni degli altri siti sono individuali e almeno due dei primi vettori compatibili sono in conflitto tra loro.

Base LCSC `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il vaglio legge i 36 UUID dall'audit CAM e carica il checkpoint KiCad senza scriverlo. Per ogni prova sopprime nel modello una sola via, lascia ferme le altre e conserva le dimensioni Ø0,45/0,20 mm. I candidati sono centri entro un raggio di 0,50 mm, su reticolo di passo 0,0125 mm. Le coordinate del foro iniziale sono quelle native, mentre maschera e pasta F/B provengono dai Gerber in coordinate assolute. [Dati CAM](process-screen.json) · [Esiti per sito e coordinate](relocation-screen.json)

| Franco tra foro e aperture CAM | Centri via con raccordo diritto, siti su 36 | Siti con almeno un raccordo senza nuova perdita proiettata | Zero centri nel reticolo | Dominio continuo vuoto |
| --- | ---: | ---: | ---: | ---: |
| 0,000 mm | 27 | 20 | 9 | 8 |
| 0,020 mm | 24 | 13 | 12 | 12 |
| 0,075 mm | 21 | 11 | 15 | 14 |

I margini 0,020 e 0,075 mm sono scenari di sensibilità relativi al foro rispetto alle aperture, senza implicare una tolleranza garantita. Il vaglio usa 0,0762 mm tra rame di reti diverse, 0,250 mm tra foro e rame estraneo, 0,250 mm foro–foro e, per la proiezione dell'antipad, raggio 0,425 mm. Controlla pad, piste e vie su tutti e sei gli strati, esclusioni di progetto pertinenti e tutte le aperture mask/paste F/B. Le zone GND native riempite sono presenti su In1 e In4. Il nuovo antipad può ricavarvi uno spazio, come avviene al refill. L'area è sottratta alla proiezione GND iniziale per misurare la perdita sotto rame fisso. Non si accredita il GND che potrebbe ricrescere nel sito precedente.

Ogni raccordo va dalla via spostata al suo centro originario, con la larghezza minima del rame di lancio già presente e senza spostarne il tronco. Si conservano tutte le isole con cui la via originaria aveva contatto, collegate geometricamente sul rispettivo strato. Le proiezioni usano F.Cu/In2→In1 e In3/B.Cu→In4. Le misure di perdita riguardano il rame fisso, escludendo dal computo del riferimento il raccordo locale da ridisegnare. L'uscita resta da verificare dopo un refill nativo, con verifica delle partizioni, del riferimento continuo lungo il raccordo, del DRC completo e del timing. Anche quando nessuna proiezione esistente perde copertura, il nuovo antipad sottrae comunque rame al piano.

## Testimoni e ostacoli

- **U1.1A1, DQS1P_A.** Con margine 0,020 mm, il centro (38,5500; 15,2250) ammette un raccordo diritto al sito (38,3000; 15,4500) e non toglie proiezione da pad/piste preesistenti. L'antipad occupa 0,247106 mm² di riempimento preesistente su ciascuno dei due piani. Il candidato più vicino (38,2125; 15,5250) riduce invece la proiezione In1 sotto quattro piste GND. A margine 0,075 rimangono centri con raccordo e perdita di proiezione.
- **U1.A6, DQ6_A.** (39,1875; 13,2625) è un esempio che passa anche con margine 0,075 mm. Lo spostamento è (+0,0875; −0,0875), il raccordo arriva al tronco invariato e l'intersezione del nuovo antipad con il riempimento è 0,146664 mm² per piano, senza perdita di proiezione del rame preesistente misurata.
- **U1.1B13, DQS0N_B.** Con 0,020 mm rimangono 15 posizioni dopo maschera, annulus e foro–foro. Il filtro foro→rame estraneo le elimina tutte. Fra gli ostacoli del settore figurano VCCA_1V8 su B.Cu UUID `5fabd37f-ac0a-422e-b652-07a8778f5dff`, EXP_GPIO0 su In2 UUID `ac5ebbec-714d-4fd2-9efe-01841611518d` e il land U1.1B12 GND. Anche al nominale il dominio continuo del modello è vuoto.
- **U1.C5 e U1.B21.** C5 ha zero nodi utili al nominale, ma rimane un residuo continuo conservativo di 0,000032101 mm². Un reticolo più fine da 0,00625 mm non ha trovato un centro. A 0,020 mm il dominio è vuoto. B21 raggiunge il raccordo a 0,020 mm, ma in nessuna delle due griglie conserva tutta la proiezione. Il testimone (46,5125; 13,7500) perde 0,000056 mm² sotto U1.B22. A 0,075 mm il dominio esterno conserva un residuo di circa 0,000000067 mm² senza nodi utili. I residui sono limiti del filtro continuo conservativo, non prove di fattibilità.
- **Compatibilità simultanea.** I primi centri individuali senza perdita proiettata per U1.1A6 e U1.C12 a 0,020 mm hanno passo reciproco 0,530625 mm, sotto i 0,575000 mm del modello foro→anello. L'elenco dei testimoni è una base di studio, con scelte alternative da co-ottimizzare. [Conflitti e domini continui](relocation-bounds.json) · [Ricerca su reticolo più fine](relocation-fine.json)

Per distinguere mancato campionamento e impossibilità nel perimetro, il controllo continuo usa un dominio leggermente più ampio del disco di 0,50 mm e ostacoli erosi di 0,0015 mm rispetto alle soglie. Il dominio vuoto con ostacoli ridotti dimostra assenza di centro per quelle regole, con rame fisso, diametri fissi e nel raggio studiato. Il residuo di dominio lascia aperta la fattibilità. Percorsi curvi, ridisegno dei tronchi, posizione oltre 0,50 mm e un altro processo di via sono fuori da questa prova. Il profilo di sensibilità che conserva soltanto il franco foro→rame del proprio sito iniziale, se già sotto 0,250 mm, produce gli stessi conteggi per sito. Il limite di 0,250 mm qui è un filtro deliberato di studio, da verificare su un eventuale cambiamento nativo.

## Riproduzione

Usare le variabili e l'ambiente del [rapporto CAM](README.md) e i suoi Gerber, Excellon e native.json del checkpoint. Lo script KiCad estrae solidi dei pad, fori, tracce, padstack e poligoni di zona. L'analisi dei piani è una sottrazione geometrica sulla geometria originale e non esegue il refill.

    "$p" -B "$r/relocation-native.py" "$d/phy-joint.kicad_pcb" "$d/relocation-native.json"
    "$d/env/bin/python" -B "$r/relocation-screen.py" "$d" "$r/process-screen.json" \
        "$d/relocation-native.json" "$d/relocation-screen.json"
    "$d/env/bin/python" -B "$r/relocation-screen.py" "$d" "$r/process-screen.json" \
        "$d/relocation-native.json" "$d/relocation-fine.json" \
        --step .00625 --only U1.C5 U1.B21 U1.1A15
    "$d/env/bin/python" -B "$r/relocation-bounds.py" "$d" "$d/relocation-native.json" \
        "$d/relocation-screen.json" "$d/relocation-bounds.json"
    for file in relocation-screen.json relocation-fine.json relocation-bounds.json
    do
      cmp "$d/$file" "$r/$file"
    done
