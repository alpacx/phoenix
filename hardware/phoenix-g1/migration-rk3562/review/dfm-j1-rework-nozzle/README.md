# DFM-J1-REWORK-NOZZLE

**SOSPESO per l’estrazione.** La dissaldatura delle quattro J1.SH ha una configurazione candidata dal retro. La schermatura e il riscaldamento dei 24 pad J1.A1–A12 e B1–B12 hanno una configurazione candidata sul fronte, con verifica termica da eseguire. Finché le alette attraversano le asole, il gioco residuo stimato è 0,10 mm contro 0,25 mm richiesti. Saldo elettrico 0.

## Riferimento e perimetro

Prenotazione phoenix-server sul ramo `feature/dfm-j1-rework-nozzle`, padre Git `f0752431b5f09b56bdeff8aa7162fefe062ad929`. Riga coincidente tra branch, riferimento locale `origin/hardware` e worktree `hardware`. Proprietario, padre, perimetro e worktree coincidono nel lock. Finestra x0–16 / y12–28 mm. Il perimetro autorizza soltanto la variazione di utensili, schermo e traiettoria nel modello. PCB, rame, net, pose, regole, registro e lock conservati.

Manifest LCSC SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. PCB SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. PCB PHY_CFG_EXT padre SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`.

La [consegna della saldatura selettiva](https://github.com/alpacx/phoenix/tree/41be680fd68d4857dc320895c1ff40cccea00b5a/hardware/phoenix-g1/migration-rk3562/review/dfm-j1-selective-access) documenta asole, maschera, ostacoli sul retro e deficit di pasta ≥1,181 mm³. Il replay legge la consegna dal commit Git e verifica gli hash comuni. Lo scenario rework usa una punta sospesa senza appoggio sulla maschera e una riserva totale di 0,35 mm verso gli ostacoli, composta da 0,10 mm di errore radiale relativo e 0,25 mm di gioco residuo.

## 1. Liberare le alette dal retro

Presentare la punta lungo la normale al PCB. La cavità copre l’intera asola anche al limite dello spostamento XY. Il profilo esterno proposto lascia un labbro radiale di 0,10 mm. Trattare le alette nell’ordine della tabella e verificare lo svuotamento prima di applicare qualsiasi trazione. Le quote riguardano il profilo attivo in prossimità del PCB. Il fusto, la quota di lavoro e la capacità di aspirazione richiedono un utensile reale.

| J1.SH XY mm | Asola | Ø circolare interno min. / esterno max. centrato | Ostacolo per il cerchio | Capsula interna / esterna proposta | Esterno max. capsula a interasse fisso | Gioco residuo min. capsula |
| --- | --- | --- | --- | --- | --- | --- |
| 1,770 / 15,380 | 2,10 × 0,60 | 2,300 / 2,840 | Edge.Cuts x0 | 2,30 × 0,80 / 2,50 × 1,00 | 2,835 × 1,335 | 0,4175 |
| 1,770 / 24,620 | 2,10 × 0,60 | 2,300 / 2,740 | C466 B.CrtYd x1,59–3,41, y26,34–27,26 | 2,30 × 0,80 / 2,50 × 1,00 | 2,835 × 1,335 | 0,4175 |
| 7,130 / 15,680 | 1,60 × 0,60 | 1,800 / 1,740 | Foro via GND x7,15 y17,00 | 1,80 × 0,80 / 2,00 × 1,00 | 2,735 × 1,735 | 0,6175 |
| 7,130 / 24,320 | 1,60 × 0,60 | 1,800 / 1,740 | Foro via GND x7,15 y23,00 | 1,80 × 0,80 / 2,00 × 1,00 | 2,735 × 1,735 | 0,6175 |

La capsula è orientata lungo X, con interasse dei centri dei semicerchi di 1,50 mm o 1,00 mm rispettivamente. Limitano il bordo x0 nelle prime due posizioni e i due fori GND nelle ultime. Il replay sottrae mezzo passo di campionamento per limitare conservativamente il gioco della capsula. L’alternativa circolare centrata fallisce sulle alette a x7,13. Traslando il centro rispettivamente a (7,13 / 15,305) e (7,13 / 25,070), la ricerca con passo 0,025 mm trova 0,220 e 0,319 mm di spazio per la parete circolare. Sono alternative geometriche con un ingombro diverso. La capsula centrata consente di mantenere la stessa posa rispetto a tutte le asole e riduce l’estensione trasversale. Il modello include le forature dei via schermati dalla maschera.

## 2. Schermare e riscaldare le due file

I pad A occupano x7,59–8,29 / y16,85–23,15 mm e i pad B x5,89–6,59 / y16,50–23,50 mm. Entrambe le proiezioni ricadono nell’ingombro F.Fab del connettore x0–8,30 / y15,305–24,695. L’ipotesi di una bocca complanare sopra ciascuna fila ha gioco nullo contro J1 e ingombro utile ammesso nullo.

Provare in modello uno schermo a U aperto verso x negativo, con pareti spesse 0,15 mm. Le due pareti lungo X vanno da x0 a x8,90, nelle fasce y14,705–14,855 e y25,145–25,295 mm. La parete interna va da x8,75 a x8,90 e da y14,705 a y25,295. Il gioco residuo verso J1 è 0,350 mm per parete. Verso R604, U8 e R602 il minimo è 0,570 mm. I rettangoli degli ostacoli e i margini di espansione per parete sono nel JSON.

- Bocca sopraelevata larga, proiezione x−0,30–8,60 / y15,005–24,995 mm. Gioco residuo 0,870 mm verso R602, che inizia a x9,57, y22,03–22,97. La bocca alla stessa quota dello schermo lascia soltanto 0,050 mm di gioco residuo rispetto alla U. Tenere il suo punto inferiore almeno 0,35 mm sopra il punto più alto dello schermo e di J1 nello scenario con lo stesso budget relativo applicato in Z.
- Bocca stretta, proiezione x−0,05–8,35 / y15,255–24,745 mm. Gioco residuo 0,300 mm verso la U e 1,120 mm verso R602. L’espansione uniforme della bocca nel piano, con schermo alla stessa quota, è limitata a 0,050 mm dalle facce interne della U, a x8,75 e y14,855 / 25,145. La proiezione stretta da sola non garantisce copertura della fila A alla massima traslazione verso il bordo.

La proiezione della bocca larga include i pad e il corpo. Occorre verificare con termocoppie che il calore raggiunga entrambe le file sotto il guscio e resta entro i limiti dei vicini. Le quote CAD planari non forniscono temperature, tempi o altezze as-built.

## 3. Estrarre il corpo

Con le quattro alette libere dalla lega e le file in fase liquida, il moto con la migliore guida geometrica è lungo +Z, senza inclinazione. Il tratto guidato termina solo dopo un sollevamento superiore a 1,60 mm di spessore PCB più la sporgenza effettiva delle alette sotto la scheda. Per il successivo spostamento verso x negativo, mantenere altri 0,35 mm nominali sopra i solidi sottostanti lungo la traiettoria, includendo eventuale attrezzaggio. La proiezione di J1 traslata fino a −10 mm lascia 1,170 mm residui rispetto a R602. Nel modello senza schermo, l’ingombro della presa può crescere uniformemente fino a 0,920 mm per lato rispetto a F.Fab. In presenza dello schermo, il massimo si riduce a 0,100 mm per lato finché i volumi si sovrappongono in Z.

La guida nelle asole blocca il corridoio. Su tutti e quattro gli XY in tabella, le pareti metallizzate in Y distano nominalmente 0,30 mm dall’asse di ciascuna asola. Con alette spesse 0,20 mm stimate nello studio volume, il gioco centrato è 0,20 mm, ridotto a 0,10 mm dopo l’errore. Per trattenere 0,25 mm di gioco dopo l’errore, servirebbe una semilarghezza ≥0,35 mm anche con aletta idealmente priva di spessore. Con la lamiera stimata servirebbe una larghezza di almeno 0,90 mm. Nessun ingombro positivo di aletta è compatibile con 0,60 mm e il budget richiesto. Uno scorrimento verso il bordo a quota d’innesto spreca ulteriore gioco lungo X. Il limite longitudinale ottimistico con la riserva è 0,000 mm a x1,77 e −0,050 mm a x7,13, prima di considerare gli angoli e il vincolo trasversale. Un percorso inclinato deve comunque partire dalla geometria innestata e non supera il limite all’avvio.

Punto di ripresa per l’assemblatore o il responsabile DFM. Misurare asola finita, lamiera, sporgenza e residui di lega, quindi specificare il budget ammissibile durante la guida separatamente dal gioco libero dopo il disinnesto. Confermare in prova quote Z, riscaldamento e aspirazione con la configurazione reale. Il corridoio corrente autorizza solo verifiche sul checkpoint fisso.

## Riproduzione

Dalla root del repository:

```sh
r=hardware/phoenix-g1/migration-rk3562/review/dfm-j1-rework-nozzle
scratch=$(mktemp -d)
python3 -B "$r/replay.py" "$scratch/verification.json"
cmp "$r/verification.json" "$scratch/verification.json"
```

[Inventario e misure](verification.json) per 28 pad, 39 ingombri F.Fab / B.Fab / F.CrtYd / B.CrtYd, 355 oggetti di rame di superficie e 42 forature che intersecano la finestra con gli inviluppi usati dal replay. Il perimetro Edge.Cuts è verificato come rettangolo 90 × 40 mm. I courtyard sono inviluppi conservativi. Le piste sotto maschera sono inventariate come rame fisso. Il replay ha verificato l’hash prima e dopo l’analisi della copia privata e letto dal DRC archiviato 289 unioni aperte e 121 `via_dangling`. Il manifest attribuisce al checkpoint 917 verifiche di connettività più quattro USB. KiCad CLI e pcbnew assenti sul server. L’evidenza di questo lotto è geometrica.
