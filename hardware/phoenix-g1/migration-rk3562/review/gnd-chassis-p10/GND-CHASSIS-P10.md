# GND-CHASSIS-P10

Il coupon aggiunge **una pista F.Cu da 0,40 mm** fra J2.P10 e J2.SHIELD0. La lunghezza d’asse è **3,860635 mm**. Il riavvicinamento più stretto sullo stesso strato è 0,680051 mm da una via di EXP_I2C_SDA. La proiezione della pista nuova incontra circa **0,651 mm² di GND per piano**, su In1.Cu e In4.Cu. J2.SHIELD1 resta un’isola CHASSIS. La pista è un candidato CAD per la revisione dell’integratore e la decisione elettrica rimane aperta.

## Candidato e alternative

Checkpoint di partenza `layout-eth-cfg-ext.json` nella directory `hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel`, revisione sorgente `51e8af1`. Il PCB padre è `runs/eth-cfg-ext/phy-joint.kicad_pcb`, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. Coupon `chassis-p10-coupon.kicad_pcb`, SHA-256 `7d997ef992278bea65184404c62c781164b73146ec4f90c9f4bf5aaa6c5c1cee`.

| Nuovo oggetto | Coordinate XY assolute, mm |
| --- | --- |
| Segmento `6bc68fe4-e283-54a9-b34f-20f3f3868d60`, CHASSIS, F.Cu, 0,40 mm | (72,350; 14,280) → (75,640; 12,260) |

Il segmento resta interamente entro X70–80 mm e Y9–16 mm. Termina al centro delle due piazzole PTH e attraversa i relativi anelli sulla stessa net. Nel confronto S-expression dopo la riapertura, il solo oggetto aggiunto è questo segmento. Footprint, rame preesistente, piani riempiti, regole e librerie del padre restano invariati. I file `.kicad_pro` e `.kicad_dru` del coupon sono copie byte per byte.

Le tre famiglie sono state provate su entrambe le facce a 0,20, 0,40 e 1,00 mm. La tabella riporta le prove a 0,40 mm. Le coordinate delle deviazioni sono nel file d’uscita.

| Famiglia | Faccia | Asse, mm | Minima distanza sullo stesso strato | Area di pista proiettata su ogni piano GND, mm² |
| --- | --- | ---: | --- | ---: |
| Diretto | F.Cu | 3,860635 | 0,680051 mm, via EXP_I2C_SDA | 0,651 |
| Deviazione nord | F.Cu | 7,146158 | 0,251469 mm, pista VDD_LOGIC | 1,962 |
| Deviazione est a 45° | F.Cu | 4,642203 | 1,020000 mm, via GND | 0,924 |
| Diretto, nord, est | B.Cu | — | Incrocio di **PMIC_SCL** `b3e86b5b-dbd5-44cb-a8f3-4e3552f35965` in tutti e tre i casi | — |

La deviazione nord incontra anche la proiezione di +5V_MAIN su In3.Cu. A 1,00 mm la stessa deviazione incontra VDD_LOGIC sul proprio strato. La deviazione est aumenta la distanza da EXP_I2C_SDA sul fronte da 0,680 a 1,455 mm, con più area sovrapposta ai piani e meno distanza dalla via GND e dal foro meccanico J2. Il segmento diretto ha la lunghezza e l’area proiettata minori fra questi tre percorsi a pari larghezza. La larghezza 0,40 mm è una scelta CAD intermedia. Le proiezioni dirette per piano passano da 0,324 mm² a 0,20 mm di larghezza a 1,693 mm² a 1,00 mm. La scelta finale di larghezza richiede la valutazione del percorso di corrente di modo comune e della risposta a transitori dell’assieme.

## Geometria elettrica e limiti

Distanze nominali bordo–bordo dalla **sola pista nuova**. Il lotto precedente GND-CHASSIS-AUDIT rilevava già circa 0,2005 mm dalle piazzole CHASSIS ai piani GND interni.

| Oggetto o proiezione della pista diretta | Risultato, mm |
| --- | ---: |
| Via EXP_I2C_SDA `e2f50664-92e5-4511-ac18-e5e2bc5ac1bd`, rame su F.Cu | 0,680051 |
| Foro più vicino di altra net, stessa via | 0,805051 |
| Via GND `9958413c-f933-4eb7-81d5-a92f00558990`, rame su F.Cu | 1,669125 |
| J2.P8 ETH_MDI3_P, rame passante | 1,578000 |
| J2.P9 ETH_MDI3_N, rame passante | 1,882293 |
| Foro NPTH J2, centro (78,700; 14,290) | 1,847125 |
| ETH_CENTER_TAP, minimo conservativo al rame sul fronte, presso J2.P1 | ≥ 10,440953 |
| EXP_I2C_SDA su In3.Cu e PMIC_SCL su B.Cu | Incrocio in proiezione XY, separazione verticale fra strati |

Il segmento nuovo incrocia in proiezione EXP_I2C_SDA/In3.Cu a (73,726194; 13,435042) e PMIC_SCL/B.Cu a (73,541345; 13,548536). Le larghezze delle piste incrociate sono 0,20 mm. Le aree di intersezione in XY risultano rispettivamente **0,081035 mm²** e **0,080970 mm²**, calcolate dal prodotto delle larghezze diviso il seno dell’angolo tra gli assi. Le intersezioni cadono interamente nei tratti rettilinei, a distanza dalle calotte.

Per il rame rettilineo il modello usa capsule. I pad circolari e i fori sono dischi. Per le altre forme di pad usa il disco circoscritto, quindi fornisce un limite inferiore per la distanza. Lo screening sullo stesso strato impiega 0,20 mm per il rame, coerente con la clearance del netclass di default, e 0,25 mm dal bordo di altri fori, coerente con la soglia del progetto. Il file di regole mantiene la larghezza minima applicabile, 0,20 mm. La proiezione in XY tra strati è un indicatore geometrico di adiacenza. Il modello non stima la capacità di accoppiamento, la distanza lungo la superficie o il comportamento nel dielettrico.

L’area comprende la capsula del segmento lungo tutta la sua estensione, comprese le calotte. Le intersezioni con i poligoni GND salvati sono stimate con griglia regolare e parità di attraversamento. Con passo 0,025 / 0,010 / 0,005 mm si ottengono rispettivamente 0,651875 / 0,651200 / 0,650950 mm² per ciascun piano. La superficie geometrica della pista è circa 1,670 mm², quindi lo shadow GND è circa il 39% su ciascun piano. L’area sovrapposta è oltre gli antipad esistenti dei terminali e riguarda il rame aggiunto. I valori dei due piani sono riportati singolarmente perché descrivono due stratificazioni diverse.

La prova storica `chassis-batch4-clearance.json` trovava lo stesso incrocio in proiezione con entrambi i piani per il collegamento rettilineo da 1 mm. `chassis-projected-routing.json` e `ethernet-chassis-perimeter.json` applicavano uno screening proiettato a sei strati e a rame fisso. I 2 mm appartenevano allo screening esplorativo, mentre qui si distingue tra spaziatura sul proprio strato e accoppiamento tra strati. Un criterio d’integrazione che richieda una regione priva di rame GND sotto CHASSIS esclude tutte e tre le geometrie esaminate con i piani attuali. In quel caso serve una decisione sulla separazione e sul percorso verso il contenitore prima di rivedere la regione dei piani, che è fuori dal perimetro di questo lotto.

Il PDF HanRun HR911130A, p. 1, identifica P10 come ritorno del condensatore interno da 1000 pF / 2 kV della terminazione lato cavo. C531 è il condensatore lato chip fra il center tap P1 e GND. La pista di questo lotto modifica soltanto il percorso CHASSIS fra due terminali del jack. L’effetto di modo comune, surge o ESD va valutato assieme al collegamento della schermatura e del contenitore. Il lavoro ha misurato e confrontato CAD. Simulazioni e prove fisiche restano da eseguire.

## Verifiche e riproduzione

[Replay KiCad](native/README.md) · [Esito delle verifiche native](native-verification.json)

Lo script usa Python e la libreria standard. Dalla directory del lotto:

```sh
python3 -B screen_p10.py /Users/francesco/workspace/hw/phoenix chassis-p10-coupon.kicad_pcb > chassis-p10-screen.txt
shasum -a 256 chassis-p10-coupon.kicad_pcb
```

Per il confronto geometrico, le fonti sono il PCB indicato dal checkpoint, i suoi contorni GND riempiti, i file di progetto e regole affiancati e i report storici citati sopra, nella stessa directory esperimenti. Il PDF è in `hardware/phoenix-g1/reference/HR911130A.pdf`. Le evidenze CAD di apertura e connettività del padre sono in `runs/eth-cfg-ext/{drc,verification,usb}.json`.

La verifica nativa con KiCad 10.0.7 ricarica padre e coupon e conferma P10–SHIELD0 da aperto a chiuso, con SHIELD1 ancora aperto. Le **917 coppie ereditate** sono presenti su entrambi i PCB. Sulle due copie con il selettore USB, la routine del repository verifica le **917 coppie ereditate più le quattro coppie del selettore** e conferma la nuova connessione P10–SHIELD0 sul combinato candidato.

| Confronto padre → coupon | Violazioni DRC | Firme aggiunte / rimosse | Aperture | Archi di apertura aggiunti / rimossi | Net confrontate per gruppi di piazzole |
| --- | ---: | ---: | ---: | ---: | ---: |
| PCB ricaricati | 121 → 121 | 0 / 0 | 289 → 288 | 39 / 40 | 285 |
| PCB combinati col selettore | 121 → 121 | 0 / 0 | 289 → 288 | 36 / 37 | 286 |

Le firme includono tipo, severità, UUID e coordinate. Gli archi di apertura sono scelte di unione minima delle isole. In entrambi i confronti la partizione fisica delle piazzole cambia esclusivamente per la fusione di J2.P10 e J2.SHIELD0. Il risultato sintetico è in `native-verification.json`.

La prima serializzazione del nuovo segmento su una riga era leggibile in KiCad. Il selettore importa i blocchi multilinea canonici, quindi la consegna usa tale formato. Il replay risolve i percorsi delle librerie usando la tabella `fp-lib-table` del checkpoint esclusivamente nelle copie temporanee con il selettore. Le due copie combinate sono rifillate dalla routine di verifica USB in KiCad. Il coupon consegnato conserva i riempimenti del padre.
