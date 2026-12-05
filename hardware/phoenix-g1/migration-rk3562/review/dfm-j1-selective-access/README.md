# DFM-J1-SELECTIVE-ACCESS

Per le quattro alette PTH J1.SH su USB_SHIELD serve un passaggio separato dopo rifusione nello scenario di volume studiato. La riproduzione del calcolo precedente conferma un deficit complessivo di almeno **1,181 mm³** anche accreditando tutta la finestra libera alla sovrastampa. I deficit locali sono 0,979 mm³ per ciascuna aletta a x = 1,770 mm e 0,747 mm³ per ciascuna a x = 7,130 mm.

**A x = 1,770 mm occorre un processo senza appoggio anulare completo sulla scheda.** Con 0,25 mm di disallineamento radiale, i 0,470 mm tra l’apertura B.Mask e il bordo lasciano −0,030 mm per il labbro anche con un profilo sagomato. A x = 7,130 mm un profilo oblungo dedicato ha spazio per un labbro radiale di 0,167 mm su entrambe le alette, nel modello conservativo che esclude i fori GND anche se coperti dalla maschera. Rimangono da confermare gli ingombri reali e i requisiti del processo.

## Limiti per aletta

Tutte le grandezze sono in mm. L’inviluppo è la capsula minima che copre l’asola con lo scostamento di studio. Il diametro esterno massimo è riferito al centro del foro e include lo stesso scostamento. Il margine radiale usa il diametro minimo del getto circolare che copre l’asola, prima di aggiungere un labbro. Un margine negativo indica sovrapposizione con l’ostacolo.

| Centro foro X / Y | Asola nominale | Inviluppo con XY | Getto circolare minimo | Ø esterno massimo | Primo ostacolo, distanza nominale dal centro | Margine radiale |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 1,770 / 15,380 | 2,10 × 0,60 | 2,60 × 1,10 | 2,600 | 3,040 | Edge.Cuts x = 0, 1,770 | +0,220 |
| 1,770 / 24,620 | 2,10 × 0,60 | 2,60 × 1,10 | 2,600 | 2,940 | B.CrtYd C466, 1,720 | +0,170 |
| 7,130 / 15,680 | 1,60 × 0,60 | 2,10 × 1,10 | 2,100 | 1,940 | Foro GND 0e836e39, 1,220 | −0,080 |
| 7,130 / 24,320 | 1,60 × 0,60 | 2,10 × 1,10 | 2,100 | 1,940 | Foro GND 2dd1fceb, 1,220 | −0,080 |

### Appoggio sulla maschera

| Centro foro X / Y | B.Mask nominale | Ø interno minimo / Ø esterno massimo centrati su B.Mask | Miglior labbro circolare nella ricerca | Esito geometrico |
| --- | ---: | ---: | ---: | --- |
| 1,770 / 15,380 | 3,60 × 1,10 | 4,100 / 4,040 | −0,030 | Bordo. Per un getto senza appoggio, finestra centrata 2,600–3,040 |
| 1,770 / 24,620 | 3,60 × 1,10 | 4,100 / 2,940 | −0,146 | Bordo e C466. Per un getto senza appoggio, finestra centrata 2,600–2,940 |
| 7,130 / 15,680 | 2,10 × 1,10 | 2,600 / 1,940 | −0,080 | Via GND. Profilo oblungo con apertura interna 2,60 × 1,60 |
| 7,130 / 24,320 | 2,10 × 1,10 | 2,600 / 1,940 | +0,019 | Via GND. Profilo oblungo con apertura interna 2,60 × 1,60 |

- Per le alette a x = 1,770 mm, l’apertura è traslata di +0,50 mm in X. Il suo bordo sinistro è a x = 0,470 mm. Un appoggio completo con 0,25 mm disponibili per ciascuna direzione di errore richiederebbe almeno 0,500 mm di maschera verso il bordo anche con labbro nullo. Il deficit di 0,030 mm vale per qualunque centro dell’ugello. Le finestre del getto in tabella valgono solo se l’assemblatore può garantire il profilo bagnato, l’ingombro esterno e il posizionamento senza appoggio anulare.
- La ricerca circolare ha saggiato 6.561 centri per aletta su ±1,00 mm in X e Y con passo 0,025 mm, massimizzando il margine del labbro. A (7,130 / 25,070) la quarta aletta ammette Ø interno ≥3,403 e Ø esterno ≤3,440 mm. Lo spazio radiale di 0,019 mm precede ogni tolleranza propria dell’ugello. Sulla prima aletta a x = 7,130 mm, il risultato campionato resta negativo. Un limite di Lipschitz pari a 2 per il margine consente al massimo 0,036 mm di guadagno tra campioni della finestra.
- Il profilo oblungo con apertura interna 2,60 × 1,60 mm lascia un labbro radiale teorico massimo tra 0,1675 e 0,1700 mm su entrambe le alette a x = 7,130 mm. All’assemblatore si può sottoporre, come esempio geometrico, un labbro da 0,10–0,15 mm, con inviluppo esterno 2,80–2,90 × 1,80–1,90 mm. Il limite conservativo lascia rispettivamente 0,0675–0,0175 mm per ulteriori scostamenti radiali. Il minimo di processo del labbro va confermato.
- Se l’assemblatore conferma che la maschera sopra i via resta integra e può sostenere il labbro senza esporre rame o fori, il modello centrato lascia Ø esterni fino a 4,420 e 3,220 mm sulle due alette a x = 7,130 mm, con Ø interno minimo di 2,600 mm. Limitano C601 e C603. Questa ipotesi va verificata in fabbricazione. Il modello di base mantiene l’esclusione attorno alle forature.

## Metodo e verifiche

Finestra x0–12 e y12–28 mm. Il replay inventaria 40 geometrie di accesso e 50 oggetti di rame su B.Cu che intersecano la finestra. Misura pad, aperture, piste e fori con la geometria nominale. Usa il rettangolo d’inviluppo per i courtyard posteriori come stima conservativa. Le piste B.Cu di USB_SHIELD raggiungono le alette già collegate secondo il checkpoint. Le piste coperte sono inventariate come rame sottostante. Le aperture estranee B.Mask, i courtyard, i fori e il bordo limitano il contatto. Il gioco sulla capsula sagomata usa campioni a 0,005 mm e sottrae mezzo passo per fornire il limite inferiore.

Lo scostamento di 0,25 mm è il modulo massimo dello spostamento XY, in qualunque direzione. La copertura richiesta cresce di 0,25 mm sul raggio e il raggio esterno disponibile diminuisce di 0,25 mm. L’appoggio richiede che l’intero labbro resti su maschera nominalmente continua. I margini geometrici precedono tolleranze di fresatura, registrazione, montaggio, planarità e utensile. Bagnatura, riflusso sui vicini, sporgenza reale delle alette, attrezzaggio e riempimento dei fori richiedono la prova di assemblaggio.

Prenotazione phoenix-server coerente nel BACKLOG del branch, nel riferimento locale origin/hardware, nel worktree hardware e nel lock del lotto. Padre Git `65ad637bc59ea67129abd46e4733c59612512535`. Manifest LCSC SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. PCB SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il manifest riconcilia anche il PCB del checkpoint PHY_CFG_EXT padre.

Il replay Python legge una copia temporanea privata e controlla gli hash prima e dopo. Due replay del lotto e un replay del volume precedente dal commit di consegna `093193665ee11469447ffc98b60cdf3363dd741b` hanno riprodotto i rispettivi JSON byte per byte. Il DRC archiviato del checkpoint contiene 121 firme `via_dangling` e 289 unioni aperte. Le 917 coppie CAD e le quattro del selettore USB appartengono alla verifica archiviata. KiCad CLI e pcbnew assenti sul server, quindi la misura usa il PCB nativo e le verifiche di geometria del replay. **0 chiusure elettriche** nel lotto in sola lettura.

Dalla root del repository:

```sh
r=hardware/phoenix-g1/migration-rk3562/review/dfm-j1-selective-access
scratch=$(mktemp -d)
python3 -B "$r/replay.py" "$scratch/verification.json"
cmp "$r/verification.json" "$scratch/verification.json"
```
