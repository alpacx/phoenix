# DFM-J2-INSERTION-FIT

Il checkpoint LCSC può accogliere J2 in un campo di posa comune **solo sotto condizioni dimensionali esplicite**. Con i massimi d’ingombro e le tolleranze strette dello studio, tutti i 18 fori hanno gioco radiale positivo. Con gli stessi ingombri e 0,075 mm di errore radiale del foro, già senza errore di posizione dei terminali, i dieci fori P1–P10 sono limitanti. Il montaggio reale resta da confermare sui limiti di fornitura.

## Base e geometria

La riga prenotata da phoenix-server è in sola lettura. Il suo lock e la riga presente nel worktree `hardware` coincidono con il branch di consegna e il commit base `623178985795b0a6ddf7ad4a7e93855f1137c6bc`. Il commit di prenotazione `43106ce5160e6f7ca143b3223f87cb89e11b50a0` coincide con il riferimento locale `origin/hardware`. Il PCB LCSC ha SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il modello legge una copia temporanea e riscontra UUID, posizioni, placcatura e diametri con l’[estrazione KiCad del checkpoint](../mech-connector-envelopes/envelopes.json).

Nel rettangolo x68–90, y10–30 mm attorno a (76,700; 20,000), il rilievo comprende P1–P10, 11–14, SHIELD0/1 e i due NPTH. I diametri CAD sono rispettivamente 0,909980, 1,100024, 1,700022 e 3,250000 mm. Le piazzole PTH sono presenti su F.Cu e B.Cu, con diametri 1,524, 1,700 e 2,159 mm. Per P1 quadrato si usa il lato da 1,524 mm come diametro inscritto. I NPTH sono privi di anello PTH. Il bordo più vicino a un foro J2 è x90 mm, a 6,410 mm dai centri dei pin LED. Il minimo legamento foro–bordo rimane 5,540 mm anche con i diametri ipotetici del caso più severo, prima della tolleranza di fresatura. Il riferimento nominale della faccia del jack è x89,590 mm. La verifica riguarda l’inserzione nei fori con accesso perpendicolare alla scheda. L’accoppiamento con pannello e case dipende dalla posizione reale della faccia e dalle relative tolleranze.

La [rev. A HanRun, p. 2](../../../reference/HR911130A.pdf) quota il pattern raccomandato ∅0,89/1,02/1,63/3,25 mm, il passo intrafila 2,54 mm, l’offset 0,64 mm, la luce tra i riscontri 11,43 mm e la separazione fra le alette 15,49 mm. I centri del modello sono riferiti alla mezzeria tra i riscontri con il passo e gli offset del disegno. La nota generale ±0,25 mm è una tolleranza dimensionale. Manca una specifica di posizione dei singoli terminali rispetto a un datum, così come mancano le sezioni massime dei terminali, dei riscontri e delle alette lungo la corsa d’inserzione. Le quattro quote di foratura sono usate come proxy solo in uno scenario.

## Bilancio congiunto

Il modello valuta una sola trasformazione XY e rotazione per tutti i terminali. Le sezioni rettangolari di studio sono racchiuse nella circonferenza della loro diagonale, anche se ruotate. Per un foro di diametro finito minimo D, un inviluppo terminale di diametro E e un disassamento nominale d alla posa scelta, il gioco radiale garantito è `(D−E)/2−d−ePCB−eJ2`. Gli errori di posizione sono dischi radiali indipendenti, cumulati nella direzione peggiore. I diametri finiti minimi derivano dai nominali CAD meno la perdita diametrale di studio. Si usano −0,08/+0,13 mm PTH, ±0,05 mm NPTH e, dove indicato, 0,075 mm radiali di posizione foro. Sono ipotesi di studio da confermare per stack e processo del lotto. [Capacità PCB JLCPCB](https://jlcpcb.com/capabilities/Capab) · [FAQ HDI JLCPCB per NPTH](https://jlcpcb.com/help/article/hdi-pcb-capabilities-faq)

| Ipotesi | Esito su tutti i fori |
|---|---|
| Diametri consigliati HanRun come proxy d’ingombro, geometria nominale | Traslazione (0; +0,005) mm e rotazione 0°. I due NPTH sono a gioco zero. Il gioco minimo PTH è 0,004990 mm. |
| Sezioni massime di studio P 0,50 × 0,50, LED 0,50 × 0,50, alette 1,20 × 0,50 e riscontri ∅3,00 mm. Posizione radiale 0,025 mm PCB + 0,025 mm J2 | Posa nominale con margine minimo +0,011437 mm sui dieci segnali. È garantito l’intero intervallo simultaneo `abs(dx), abs(dy) ≤ 0,00285 mm` e `abs(θ) ≤ 0,0163°`. |
| Stesse sezioni, posizione radiale 0,075 mm PCB + 0 mm J2 | P1–P10 limitanti, gioco −0,013563 mm. Minimo finito ∅0,857107 mm invece di ∅0,829980 mm nel caso peggiore. |
| Stesse sezioni, posizione radiale 0,075 mm PCB + 0,25 mm J2 | Sensibilità all’uso della cifra della nota generale come errore radiale indipendente ipotetico. P1–P10 limitanti, gioco −0,263563 mm. Minimo finito ∅1,357107 mm. Anche LED, alette e riscontri risultano in deficit. |

L’intervallo positivo è conservativo. Lo spostamento addizionale di qualunque terminale è al più `hypot(dx,dy)+10 mm × abs(θ in radianti)`, inferiore al margine minimo nel campo indicato. Nei due casi negativi già il limite superiore con centratura ideale dei fori di segnale è negativo. Per gli stessi inviluppi circolari, un caso avverso sui due terminali P6/P7 mostra anche che una posa scelta dopo aver misurato il pezzo potrebbe fallire. Si fanno divergere i due interassi lungo le rispettive congiungenti, con errori opposti alle estremità. La differenza fra gli interassi supera la somma dei giochi radiali disponibili di 0,027127 mm nel caso di sola fabbricazione e 0,527127 mm nel caso severo. Una trasformazione rigida conserva l’interasse del connettore.

## Anelli e limiti di fornitura

L’anello riportato è il minimo garantibile dalla piazzola geometrica su **ciascuna** delle due facce, senza accreditare le piste in arrivo. Si calcola come `(diametro inscritto rame − diametro finito massimo)/2 − errore radiale di registrazione`, assumendo per la registrazione lo stesso limite PCB dello scenario. Per la quota fisica di fabbricazione occorre sottrarre anche la differenza radiale fra foro prima della metallizzazione e foro finito, oltre all’eventuale perdita di rame per incisione. Entrambe restano da confermare.

Sui dieci segnali l’anello nominale è 0,307010 mm per faccia. Con posizione PCB 0,075 mm e il diametro massimo del processo ipotizzato, scende a 0,167010 mm. Portando solo la specifica finita minima a ∅0,857107 mm, la quota nominale teorica sarebbe almeno ∅0,937107 mm con la stessa perdita di 0,08 mm, e l’anello scenderebbe a **0,153447 mm** per faccia al diametro finito massimo. Nel caso severo la quota nominale teorica ∅1,437107 mm lascerebbe **−0,096553 mm** per faccia al diametro massimo. Questi diametri sono limiti di studio. L’eventuale modifica richiederebbe un lotto CAD con controllo delle distanze dal rame vicino.

Alla posa nominale, con le tolleranze dello scenario stretto, HanRun deve confermare gli inviluppi massimi indicati sotto. I valori sono arrotondati per difetto a 0,001 mm. Per un terminale rettangolare il limite si applica alla diagonale massima, includendo pieghe, bave e sporgenze durante l’inserzione. Per il riscontro vale il diametro massimo lungo il profilo impegnato. Con il processo da 0,075 mm, le sezioni di studio dei segnali richiederebbero complessivamente errore radiale foro + terminale ≤0,061436 mm a diametro finito minimo invariato.

| Gruppo | Diametro finito minimo PCB, mm | Inviluppo massimo HanRun a eJ2 ≤0,025 mm, mm | Inviluppo massimo con ePCB=0,075 mm e eJ2=0, mm |
|---|---:|---:|---:|
| P1–P10 | 0,829980 | 0,729 | 0,679 |
| 11–14 | 1,020024 | 0,897 | 0,847 |
| SHIELD0 e SHIELD1 | 1,620022 | 1,497 | 1,447 |
| Entrambi i NPTH | 3,200000 | 3,090 | 3,040 |

HanRun deve confermare il datum dei riscontri, la posizione radiale dei terminali rispetto a quel datum e i profili massimi delle alette e dei riscontri, compresa l’eventuale interferenza intenzionale. Il fabbricante deve confermare diametri finiti minimi e massimi, posizione relativa dei fori e registrazione foro–rame su entrambe le facce.

## Riproduzione

Dalla radice del repository, con Python 3 e libreria standard:

```sh
D=hardware/phoenix-g1/migration-rk3562/review/dfm-j2-insertion-fit
python3 "$D/check.py" | diff -u "$D/fit.json" -
```

[Inventario e bilancio per foro](fit.json) includono XY, UUID, placcatura, diametri, gioco, specifica finita minima, inviluppo massimo e anello sulle due facce. Lo script valida gli hash, le 18 geometrie e i risultati archiviati del checkpoint. DRC nativo, 917 coppie e quattro verifiche USB provengono dal checkpoint KiCad 10.0.7. Il replay numerico gira con Python standard. KiCad e pcbnew non erano disponibili in questo ambiente per un nuovo run nativo. Il confronto d’identità conferma zero modifiche al PCB, 289 aperture prima e dopo e zero connessioni chiuse da questo lotto.
