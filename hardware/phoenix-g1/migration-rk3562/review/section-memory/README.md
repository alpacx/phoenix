# SECTION-MEMORY · LPDDR4 Phoenix RK3562

Il combinato sulla copia privata collega **U2.F3 e U2.U3 a L403.2** su `+1V1_LPDDR4`. Il DRC sul PCB ricaricato passa da **287 a 285 aperture su 189 reti**. Il PCB adottato rimane a **287 aperture, zero chiusure adottate**. Rimangono 78 aperture nel perimetro principale MEM e 15 aperture sulle interfacce controllate. [Inventario del padre per rete, pad, isola, UUID e XY](inventory.json) · [Delta quotato e oggetti presenti prima della posa](delta.json) · [Verifiche](verification.json)

La riga `SECTION-MEMORY` risulta «In lavorazione» per `phoenix-server`, `feature/section-memory` nel registro operativo e in `origin/hardware` a `2cdcb88ec1bcbc9d7b2154f05b0f9634ffe8fa52`. I lock `SECTION-MEMORY` e `zona-sezione-MEMORY` indicano lo stesso titolare, worktree e padre `6b7bf5c6a7ca83f98c8bd3e9731925170b4dae65`. In questo checkout HEAD include la riga di prenotazione, mentre il suo genitore è il padre indicato nel lock. Il commit di prenotazione modifica soltanto il registro. Il manifest C1612+R1503 e il PCB estratto dal commit padre concordano sullo SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. [Checkpoint padre](../../experiments/phy-power-parallel/layout-c1612-r1503.json)

## Delta U2 e prove

Ho iniziato dalle fughe U2 con i pad e i passivi fissi, mantenendo distinte le riserve concorrenti. Lo screening conserva il rame preesistente, esclude le finestre B5/D5, D8, G9, T9, U8/R8, N3 e W5/W8, e prova il fronte sulle griglie da 25 e 12,5 µm e le transizioni passanti con guardie crescenti. Le proiezioni usano gli ingombri quotati delle riserve. Per le vie la guardia comprende rame, foro e antipad. Le celle forniscono candidati, con accettazione tramite DRC nativo e confronto dei piani riempiti. Tutti i componenti, i passivi, i land, i fori e i raccordi preesistenti restano fissi. [Esiti dello screening](screen.json)

| Pad | Centro pad XY mm | Centro nuova PTH XY mm | Pista da 0,20 mm | Arrivo sul rail |
| --- | --- | --- | --- | --- |
| U2.F3 | (27,200; 5,425) | (27,525; 5,675) | F.Cu 0,460 mm, In3.Cu 1,920 mm | (26,050; 5,650) |
| U2.U3 | (27,200; 12,575) | (27,550; 12,2875) | F.Cu 0,490 mm, In2.Cu 4,458 mm | (29,7625; 9,525) |

Le PTH da 0,45/0,20 mm mantengono le corone esterne e la corona sullo strato interno usato. Il drill resta esterno al land di partenza. La distanza foro–pad estraneo più bassa è 0,265389 mm per F3 e 0,253892 mm per U3, con minimo CAD 0,250 mm. Lo screening al nord trova F3 con guardia extra di 15 µm e lo esclude con 25 µm nella griglia provata. U3 mantiene 3,892 µm di margine nominale sul minimo CAD. [Distanze native dopo reload](barrels.json) · [Guardia 15 µm](north-screen-15.json) · [Guardia 25 µm](north-screen-25.json)

- Le prime pose separate chiudono un'apertura ciascuna e il primo combinato ne chiude due. Le proiezioni sui piani riempiti mostrano però perdite sotto A0_A, DQ4_A, DQ4_B e sotto un tratto preesistente del rail. Il solo DRC avrebbe ammesso quelle pose.
- La ricerca con l'ombra del rame già referenziato trova un percorso F3 su In3 a singola via. Con le corone interne inutilizzate rimosse, la perdita sotto DQ4_A scompare. Per U3 la stessa soluzione a (27,600; 12,225), e poi a (27,600; 12,275), conserva ancora la perdita di circa 0,020464 mm² sotto DQ4_B. Una guardia proiettata di 0,55 mm esclude tutte le soluzioni campionate. Limitando il lancio sud a x ≤ 27,550 mm si trova il sito finale, con zero perdita di riferimento sul rame preesistente.
- Sul combinato ricaricato, nessuna regressione nelle **121 firme DRC** per tipo, severità, UUID e XY, **921** coppie conservate (917 pregresse più quattro C1612/R1503), **897** gruppi di pad conservati e nuovi raccordi verificati separatamente. La copia combinata con il selettore conserva lo stesso saldo ed esegue **921 pregresse + 2 nuove + 4 USB**. Verifiche aggiuntive includono il rail verso B5, G2, T2 e R8 e i ritorni T8 e Y8 verso U4.69.
- Il confronto geometrico usa In1 per F.Cu/In2 e In4 per In3/B.Cu. Riporta anche la proiezione scoperta sul nuovo rame e distingue la continuità del rail dalla qualifica della sua risposta dinamica. Restano da qualificare tolleranze di produzione, risposta ai transitori, impedenza e timing DDR sul circuito completo.

## Gruppi residui e punto di ripresa

La tabella copre tutte le aperture del perimetro MEM nel DRC del padre, più le 15 di interfaccia censite. I gruppi di segnale attraversano due BGA. I risultati storici delimitano le ipotesi e restano distinti dai conteggi misurati sul padre corrente. I confini da concordare sono nelle riserve U1/FLASH/IO/PWR, in particolare `zona-U1-escape`, `FLASH`, `IO` e `PWR`. Le aperture GND proprie di U8001 rimangono nel gruppo FLASH. [Studio quotato di coesistenza](../u1-coexistence/README.md)

| Gruppo | Aperture padre → copia | Stato e causa |
| --- | ---: | --- |
| Byte A0 | 11 → 11 | Bloccato. Per DQ2_A/DQ1_A/DM0_A la transizione presso U8001.A13/A14 arriva storicamente a soli 0,187311 mm foro–piazzola rispetto a 0,250 mm. Per un bundle serve un corridoio alternativo concordato con FLASH, fanout U1 e ritorni. |
| Byte A1 | 11 → 11 | Bloccato. Sullo studio di DQS1_A i rami separati su In3 raggiungono i capi solo a margine ridotto, con 0 combinazioni compatibili su 16. Il collo coinvolge A1_A, DQ6_A, DQ0_A e GND. I due DQS vanno ripensati congiuntamente a DQ e DM. |
| Byte B0 | 11 → 11 | Bloccato. In2 interferisce con EMMC_D0 (`53535aa0…`, `77b081d0…`), EXP_GPIO1 e i rail. Il retro intercetta il campo pad U8001. Le alternative In3 conservano conflitti DDR e di riferimento. Manca l'accordo sugli UUID mobili e sul confine verso U1. |
| Byte B1 | 11 → 11 | Bloccato. Lanci U2.U9/W10/Y9/Y10/AA9/AA11 e settore U1.A25/A26/B24/C26 attraversano il corridoio sud condiviso con i ritorni U2 e con U8001. Serve una finestra di uscita accoppiata DQS1± con fanout e fori autorizzati, preservando il banco W5/W8. |
| Clock A | 2 → 2 | Bloccato. Entrambi i terminali U2.J8/J9 richiedono un lancio abbinato verso U1. La coppia e i suoi ritorni occupano il campo G9/1,1 V. Ripresa dopo accordo sulla finestra libera da G9 con riferimento continuo e budget di skew P/N. |
| Clock B | 2 → 2 | Bloccato. Lo studio storico a 16 uscite da ripristinare introduce nove estremità libere e 1,884 mm di scarto P/N. La strozzatura C14–C15 di U1 richiede fanout e ritorno quotati. |
| Comando A | 7 → 7 | Bloccato. L'accesso U2.H9 riprende la zona G9. Le altre linee richiedono una via di uscita verso U1 con clock A come riferimento e conservazione di CA1 già continuo U2.J2–U1.A10. |
| Comando B | 8 → 8 | Bloccato. Gli accessi U2.R9/R10/R11/P11 confinano con T9, U8–U10 e il ritorno del clock B. Serve accordo sul settore U1 e posa congiunta rispetto alla coppia B. |
| Calibrazione ZQ | 1 → 1 | Bloccato. R1503.1 (33,180; 25,990) e U1.1D4 (40,400; 17,400) richiedono un accesso nel fanout riservato. R1503.2 conserva il collegamento al rail adottato. |
| Distribuzione 1V1 | 16 → 14 | Verificati F3 e U3. Le altre aperture sono bloccate come indicato sotto. |
| Interfaccia 1V8 | 6 → 6 | Bloccata per modifica. G9 e T9 hanno riserve proprie, U1/T4/G4 e l'isola U12 richiedono accordo con PWR. Conservate la geometria e le partizioni dell'interfaccia. |
| Interfaccia feedback PMIC | 2 → 2 | Bloccata per modifica. U4.27 verso R431/R432 attraversa la riserva U4/PWR. Occorrono presa in carico del ritorno di sensing e riposa autorizzata nella zona PMIC. |
| Interfaccia ritorni | 7 → 7 | Bloccata per modifica. Le aperture sono su U1 (C3/D2, C15/A16, C24/C25/D25, AG15). Occorre coordinare fanout e piano GND con i titolari U1. Verificati i ritorni U2 toccati dalle prove e le proiezioni delle piste preesistenti. |

Dettaglio delle **14 aperture 1V1 residue**:

- **D5 e D8 (2)**. D5 ha già una prova con DQ6/DQ7 mobili: a ovest le corone fisse lasciano 0,200 mm su 0,3524 mm richiesti e a est GND C5 chiude il varco. D8 è nella finestra separata: le prove PTH introducono violazioni fino a C2307.1 e al GND frontale. Restano validi i lock B5/D5 e D8.
- **F8, F10 (2)**. F8 ha una regione frontale chiusa con rame fisso. Il raccordo verso F10 attraversa G9. Serve un'unica posa coordinata con la riserva G9 e con mantenimento dei ritorni DDR.
- **F5, K3, N3 (3)**. Nessun accesso al rail o sito PTH nello screening con riserve. Le prove pregresse indicano rispettivamente DQ4_A e G5, GND e K2/A1_A, e i varchi N3 da 0,194/0,229 mm contro 0,352 mm richiesti. La ripresa richiede l'identificazione dei raccordi mobili e il ripristino delle connessioni e dei ritorni nello stesso delta.
- **U5, U8, U10, isola W5/W8 (4)**. U5 è prigioniero del fanout DQ4_B e del ritorno T5. U8–U10 coinvolge le riserve U8/R8 e T9, e la prova U8/R8 interrompe il ritorno T8 o introduce violazioni. La fuga verso l'isola W5/W8 incontra Y8 e le vie DQ14_B/DQ15_B presso il confine FLASH. Nessun sito PTH raggiungibile per W5 entro le finestre consentite.
- **Banco U1, U1.1D11, U4.26 (3)**. Il rail sotto U1 e l'accesso a 1D11 ricadono nell'area fanout/ritorni condivisa. U4.26 richiede ingresso nella riserva PMIC. Gli estremi del rail e le connessioni già adottate sono stati conservati. [Registro e prove pregresse](../../BACKLOG.md)

## Riproduzione

Dalla radice del repository con KiCad CLI e Python pcbnew **10.0.7**, librerie KiCad standard disponibili e directory temporanea vuota:

```sh
r=hardware/phoenix-g1/migration-rk3562/review/section-memory
scratch=$(mktemp -d)
KICAD_CLI=kicad-cli KICAD_PYTHON=python3 bash "$r/run.sh" "$scratch"
cmp "$scratch/inventory.json" "$r/inventory.json"
cmp "$scratch/screen.json" "$r/screen.json"
cmp "$scratch/north-screen-15.json" "$r/north-screen-15.json"
cmp "$scratch/north-screen-25.json" "$r/north-screen-25.json"
cmp "$scratch/combined/phy-joint.plan.json" "$r/delta.json"
cmp "$scratch/verification.json" "$r/verification.json"
cmp "$scratch/barrels.json" "$r/barrels.json"
cmp "$scratch/combined/phy-joint.kicad_pcb" "$r/combined.kicad_pcb"
```

Per l'installazione ARM64 isolata il wrapper di ciascun binario mappa la directory temporanea su `/work`, con `CAD_MOUNT=/work`. Il replay genera due volte il combinato e confronta i file byte per byte. Il PCB del replay è `combined/phy-joint.kicad_pcb`. La consegna include la [copia privata combinata](combined.kicad_pcb). SHA-256 atteso `0bd3043f89dd124fe561e7b259caf5ca0e585854c6e2d65ecab9db559b806ca6`. Il combinato USB si genera a parte. Nel worktree si conserva la sola consegna riproducibile. I report CAD intermedi restano nella directory temporanea. Nessuna modifica al registro o ai lock, nessun commit o push.
