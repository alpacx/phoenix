# U2.G4 · accesso al rail 1,8 V e rimando al fanout DDR

**Zero chiusure adottabili nella finestra assegnata.** I coupon F.Cu/B.Cu raggiungono il gruppo fisicamente collegato a U4.59, ma il nuovo antipad sottrae riferimento al fanout LPDDR4. Il PCB LCSC conserva 289 aperture su 189 reti. [Risultati native/USB](verification.json) · [Reticolo, siti e impronte](screen.json)

## Gruppo alimentato e alternative

U2.G4 si trova a (28,000; 6,075) mm. Il raccordo esistente F.Cu da 0,500 mm, UUID `e5024c05-aa6f-4eed-b827-88a06a340c41`, collega U2.F1 (25,600; 5,425) alla via (25,000; 5,325), UUID `ad7f54af-9864-4a45-86fe-c632f47fefa8`. Il gruppo raggiunge U4.59 e le piazzole positive di C2304/C2306/C2308. Il ramo B.Cu usato dai coupon appartiene a questo gruppo. Prima del replay G4 è isolata. La continuità del modello individua il terminale di alimentazione. Le prove sotto carico del nuovo ramo restano da qualificare.

- In x 24,2–31,1 e y 3,9–7,8 mm, le prove a larghezza 0,200 e 0,127 mm su maglie 25 e 12,5 µm e due fasi fini trovano **zero contatti frontali** col gruppo U2.F1. Lo screening supplementare a 0,0762 mm sui land di segnale DDR dà lo stesso esito.
- I siti passanti Ø 0,450/0,200 mm raggiungibili da G4 sono **5** a 25 µm e **22** per fase a 12,5 µm. Ogni disco nominale d'antipad di raggio 0,425 mm intercetta rame GND già usato come riferimento DDR in proiezione. Il migliore sito proiettato è (27,650; 5,825), con 0,005435 mm² di sovrapposizione a In1 sotto U2.F4 prima del refill. L'area effettivamente sottratta va misurata dopo il refill.
- La rilocazione è stata schermata prima di ripiazzare. Togliendo virtualmente le piazzole dei soli C2304/C2306/C2308 dalla maschera B.Cu e tenendo i rami e i ritorni come vincoli, restano gli stessi siti passanti, zero contatti F-only e zero siti senza sovrapposizione DDR. Il collo di bottiglia è sul fronte presso G4, prima di raggiungere il banco sul retro. I replay conservano posizione, orientamento, continuità del rail e ritorno GND di tutti e tre i condensatori.

## Oggetti vincolanti

| Oggetto | Rete e coordinate PCB | UUID |
| --- | --- | --- |
| U2.F3 | Alimentazione `+1V1_LPDDR4`, (27,200; 5,425) | `eee90ac6-8ba8-4a93-9dbb-cc9a9cbb52c1` |
| U2.F4 | Segnale `LPDDR4_DQ4_A`, (28,000; 5,425) | `93d1c3e7-5ccb-4600-a08a-cf53929a61c2` |
| Pista F.Cu DQ4_A | (28,000; 5,425) → (28,400; 5,750), larghezza 0,100 mm | `b3cc0c4b-d712-460b-8729-b77915f1f058` |
| Via DQ4_A | (28,400; 5,750), Ø0,450 mm | `c326dc36-c790-4cb1-be04-918f5ce42317` |
| U2.F2 e pista DQ3_A | (26,400; 5,425) → (26,800; 5,750), larghezza 0,100 mm | `130c0ef4-aa63-4cbd-9637-524269c6244f`, `56e35d49-820f-4fac-b715-5ea77a2bcbc5` |
| Via DQ3_A | (26,800; 5,750), Ø0,450 mm | `74317f14-1783-411f-a21e-62a1a2da173a` |
| U2.G3 | GND, (27,200; 6,075) | `08529fcc-0f16-494a-83c0-42a341704673` |
| U2.H4 | Segnale `LPDDR4_CS0N_A`, (28,000; 6,725) | `40965ce0-0ff2-4201-bd11-78afc59cc8bb` |

## Estensione minima da discutere

Il sondaggio F.Cu a 0,127 mm, con sola maschera degli ostacoli e land fissi, misura fra le due regioni raggiungibili **1,001249 mm** sulla base e lo stesso distacco omettendo virtualmente i due oggetti DQ4_A. Omettere solo la via DQ3_A riduce il distacco a 0,750417 mm. Omettere la via e la pista DQ3_A lo porta a **0,254951 mm** tra (26,475; 5,750) e (26,225; 5,700), ancora senza continuità. Anche omettendo insieme gli oggetti DQ3_A e DQ4_A il fronte resta aperto. Il raccordo rettilineo fra i fronti ha 0,090481 mm dal land fisso U2.F2/DQ3_A, contro 0,100 mm nel modello, e 0,192956 mm dalla pista fissa +1V1_LPDDR4 f978a1c4-01c9-4f4c-9c67-69e8a257f7e1, contro 0,200 mm. Il land del rail è U2.G2 (d8b93f71-54d3-4786-afed-fe0c084f4ed3). Applicando 0,0762 mm ai soli land DDR, il gap fra i fronti a 25 µm scende a 0,103078 mm. [Testimone frontale e combinazioni](front-witness.json)

Anche la sola rilocalizzazione coordinata di pista/via DQ4_A e via G4 non dà un sito verificato con i land fissi. Senza i due oggetti DQ4_A nella maschera, 45 e 46 siti raggiungono il retro nelle due fasi fini, ma tutti intaccano il riferimento sotto F4 già nel modello nominale. Il sito più lontano dal centro di F4 è (28,35625; 5,83125), a 0,540327 mm, con 0,003868 mm² di sovrapposizione proiettata. Per evitare un land circolare da Ø0,300 mm, il modello nominale richiede almeno 0,575000 mm tra i centri, quindi mancano **0,034673 mm**. Con il raggio equivalente 0,506753 mm ricavato dall'area del refill nativo, il deficit sale a 0,116426 mm e la classifica migliore torna vicino a F3. Il disco equivalente è un indicatore geometrico, il refill è il controllo conclusivo.

Per tentare un'estensione serve prima dimostrare un corridoio F-only continuo oppure raggiungere un nuovo centro via oltre il limite di riferimento dei land fissi. Nell'alternativa con via serve ripristinare insieme tutta la continuità DQ4_A e verificare zero perdita anche sotto il nuovo percorso DQ4_A, con i piani rifillati. Lo spostamento dei soli tre condensatori o dei soli due oggetti DQ4_A non supera il vincolo misurato. Le varianti con maschere virtuali sono studi in lettura. [Sensibilità DQ4_A](dq4-sensitivity.json)

## Esito dopo l'estensione del perimetro

La revisione f8d0523b autorizza nello stesso corridoio i fanout DQ3_A/DQ4_A e il solo tratto f978a1c4 del rail a 1,1 V, con land fissi. Alla maglia 6,25 µm e con distanza 0,0762 mm dai land DDR, una guida G4 su F.Cu da 0,127 mm emerge mascherando **solo DQ3_A**, con DQ4_A fisso. I tre segmenti semplificati chiudono G4 verso U4.59 nel replay nativo incompleto, senza nuove firme DRC. Scompare la firma della via DQ3_A volontariamente omessa. Il replay serve da testimone della chiusura parziale.

Dopo aver posato la guida G4, lo screening DQ3_A trova **zero via ordinarie raggiungibili**. Il sito originale (26,800; 5,750) collide con il nuovo G4. Il sito libero più vicino con lo screening permissivo è (26,7875; 4,450), a **0,712610 mm** dal punto raggiungibile (26,125; 4,7125). Il ramo DQ2_A, pista 58bd6a10-4df4-4e29-b786-ec905b05b5b0 e via 84443181-31d0-43d3-8a9a-3d81e859bf17, e il rame fisso GND/alimentazione delimitano il settore nord. La via DQ3_A non è stata rilocata.

L'esito resta a zero siti DQ3_A anche mascherando DQ4_A, il segmento f978a1c4, oppure entrambi. Nel caso del segmento rail, la ricostruzione geometrica a 0,350 mm trova un percorso verso G2 sulle due maglie provate. DQ3_A resta bloccata già prima di imporre quel percorso, quindi la nuova geometria 1,1 V non è stata introdotta nei coupon finali. La condizione minima da soddisfare rimane un sito DQ3_A utile e raggiungibile mentre G4 è chiusa, con land e piani verificati in un singolo replay. Questi risultati escludono le geometrie campionate. [Guida DQ3 omessa](front-dq3-only.json) · [Replay parziale](joint-verification.json) · [Composizioni schermate](expanded-verification.json)

## Replay nativi

I coupon standard e a minore sovrapposizione chiudono solo G4. Il replay nativo ricaricato passa da 289 a 288 aperture, resta a 189 reti e conserva le 121 firme per tipo, severità, UUID e XY. Supera 918 coppie layout, di cui 917 ereditate, più quattro del selettore USB. Le altre reti e le partizioni originali sono conservate. La via ottima comune dei profili a 0,200 e 0,127 mm toglie **0,806756 mm² a ciascun piano In1/In4**, inclusi **0,020400 mm²** sotto il tratto frontale DQ4_A e **0,070396 mm²** sotto ciascuno dei land U2.F4 e U2.F3. Le lunghezze e gli hash dei coupon ricaricati, incluso il sito a fase fine, sono nel report.

La perdita è di area GND nel modello geometrico KiCad, non una misura di impedenza o deriva di timing. Il DRC e la continuità del rail da soli non verificano il riferimento del fanout.

## Riproduzione

Dalla radice del worktree, KiCad 10.0.7 macOS con NumPy nel suo Python. Il router e la verifica riusano le procedure del progetto. Ogni replay, refill e export USB resta in una copia temporanea.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/3.9/bin/python3"
r=hardware/phoenix-g1/migration-rk3562/review/u2-g4-1v8
scratch=$(mktemp -d)
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
"$p" -B "$r/screen.py" "$scratch/screen.json"
"$p" -B "$r/front-witness.py" "$scratch/front-witness.json"
"$p" -B "$r/front-witness.py" --profile dq3-only "$scratch/front-dq3-only.json"
"$p" -B "$r/front-witness.py" --profile rail "$scratch/front-with-rail-mask.json"
"$p" -B "$r/joint.py" "$scratch/front-dq3-only.json" "$scratch/joint"
"$p" -B "$r/expanded.py" "$scratch/front-witness.json" "$scratch/front-with-rail-mask.json" "$scratch/expanded"
"$p" -B "$r/dq4-sensitivity.py" "$scratch/dq4-sensitivity.json"
"$p" -B "$r/replay.py" "$scratch/screen.json" "$scratch/native"
cmp "$scratch/screen.json" "$r/screen.json"
cmp "$scratch/front-witness.json" "$r/front-witness.json"
cmp "$scratch/dq4-sensitivity.json" "$r/dq4-sensitivity.json"
cmp "$scratch/native/verification.json" "$r/verification.json"
cmp "$scratch/joint/verification.json" "$r/joint-verification.json"
cmp "$scratch/expanded/verification.json" "$r/expanded-verification.json"
```

[Precedente barriera via G4](../../experiments/phy-power-parallel/ddr-359-vdd1-local-vias-u2-g4.json) · [Checkpoint LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json)
