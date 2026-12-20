# Ponte DQ1_A da C2 a B8

Il padre è [layout-auto-88-6d7f00b2.json](../../../experiments/phy-power-parallel/layout-auto-88-6d7f00b2.json)
del registro hardware a `6d5b0d813a555b0cd0fe16e749ab112c1e7a7c90`.

| Oggetto | SHA-256 |
| --- | --- |
| Manifest adottato | `8448b3282ebc510a7ab87586b13b10e7d3c4db3319f83872627d2886cb2dc08a` |
| PCB padre | `6d7f00b2ddf7deee752eed038fc2da721c8d67914fa9bea4116fc93b581d0bd4` |
| [PCB su copia](phy-joint.kicad_pcb) | `e04d56913190e270a437cce84299d48f3af5e2507e2274b9368da88ae5591ef9` |

Dalla radice del repository con il runtime KiCad Linux e TMPDIR impostato,
eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq1-ponte.sh`.
L'estrazione usa il commit del padre, le librerie da fp-lib-table e le versioni
storiche dei controlli. [Azioni](actions.json) e [percorso](route.json)
sono il delta completo. Nessun input proviene da un percorso privato.

## Rame e continuità

DQ0_A era già nel padre. Il delta di DQ1_A mantiene la via A2_A
66d3bd13 e la via DQ12_B d940b99d. Il lancio U2.C2 rimane su F.Cu.
Due nuove vie passanti da 0,45/0,20 mm raccordano il retro a In3
in 29,703 / 3,539 mm e In3 al fronte in 41,629 / 11,860 mm. Le tratte
aggiunte sono da 76,2 µm. Lunghezza totale di pista 27,007156 mm.
Gli innesti vicini a D5 e C5 e lo spostamento di C2306 di 70 µm
liberano il passaggio fra alimentazioni e ritorni. A est cambiano
anche gli ingressi di A0_A, A1_A e DQ2_A presso B8.

Unica fusione di isole fra U2.C2 e U1.B8. Su copia le aperture passano
da 88 a 87 e le reti aperte da 82 a 81. [Verifica](verifica.json)
su 1 122 coppie precedenti, una nuova, 131 controlli locali e 2 132
del banco. Le stesse firme sono controllate sul [selettore](selector.json)
con le quattro coppie USB aggiuntive.

Unico avviso risolto `via_dangling` per
`32cd8aa3-c7b4-490c-bd92-6b1ace5f1e00`, LPDDR4_DQ1_A,
centro 26,8 / 3,8 mm, diametro 450 µm, foro 200 µm. Invariati
UUID, rete, posizione, geometria e anelli. KiCad vedeva solo U2.C2
su F.Cu. Ora collega anche U1.B8 e vede i contatti diretti fa21a7df
su F.Cu e 5cc9100e su B.Cu. Le 65 altre firme conservano coordinate
e molteplicità. [Delta per oggetto](drc-delta.json).

## Margini misurati rispetto ai limiti del progetto

| Controllo | Residuo minimo in µm |
| --- | ---: |
| Rame su piste modificate | 0,040388 |
| Rame su anelli | 0,267048 |
| Foro Excellon verso rame | 0,124334 |
| Foro verso piazzola | 0,052853 |
| Foro verso foro | 8,864904 |
| Corona oltre i 100 µm | 24,999 |
| Courtyard | 400 |
| Ritorno della nuova via a ovest rispetto a 1,80 mm | 969,846 |
| Ritorno della nuova via a est rispetto a 1,80 mm | 724,016 |

[CAM](cam.json), [misure per oggetto](margini.json), [ritorni](return.json)
e [vincoli](guard.json). Le due vie di ritorno più vicine sono
281d4f37 e 3a3b9432. Inalterati o più vicini i riferimenti di tutte
le 673 vie preesistenti di reti diverse dalla massa. I due piani
hanno 354 ritorni comuni. Nessuna nuova area scoperta oltre gli
antipad locali. [Proiezioni](projection.json) su 5 567 oggetti per
configurazione. [Sezioni](sections.json) con 6 826 prove di larghezza.
Scostamento minimo dalle riserve G9 e T9 rispettivamente 525 e 1 375 µm.

[Percorsi elettrici](electrical.json) e [bilanci](budget.json).
Nessun allungamento delle altre reti. Restano 594,385 µm di crescita
ammessa per +1V1_LPDDR4 e margini incrementali di 691,388 µm
per +1V8_SYS, 1 168,572 µm per GND, 30,454 µm per A1_A e
217,224 µm per EXP_GPIO3. La via e346a588 mantiene gli anelli
esterni e il contatto su F e In2. Su B il rame dell'anello resta
incluso nella misura delle distanze anche senza contatto elettrico
su quello strato.

I residui submicrometrici sono differenze geometriche nel progetto
e nei file CAM. Rimangono da qualificare processo di fabbricazione,
integrità dei segnali, impedenze e temporizzazioni DDR. Scheda
90 × 40 mm a sei strati, ancora incompleta.

## Prove di interruzione

[Storico](inherited.json) e [controlli locali](local.json). Sul PCB
ricaricato vengono riprodotti 7 409 casi ereditati, con 4 723 insiemi
distinti di oggetti. Verificati anche 318 oggetti conservati e modificati
e le suddivisioni, con confronto della partizione di tutti i pad.
Ogni interruzione di una delle 59 nuove piste di DQ1_A e ciascun
taglio singolo delle tre vie del [percorso](percorso.json) ripristina
le isole del padre. Verifica separata dei due capi di DQ0_B, ancora
aperta, e dei [recuperi precedenti](continuita.json).
