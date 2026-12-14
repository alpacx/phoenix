# SW4 fra U4.65 e L404.1

**126 aperture su 115 reti.** Sola fusione del ramo di commutazione PMIC_SW4. VDD_NPU è ancora divisa fra sorgente e carico. Resta da collegare il feedback VDD_NPU_COM a U4.64.

PCB `6b589501d0b1224073ce09e2a61de4c38e1c98f4263accf062690e8fbc7cfdc7`. Padre reset-traforo in `f7a37051a6f53e9db0a2dd803c0d1cfba6d9f648`, verificati i 20 file del registro. PCB di partenza `0813e5e544f4c39ee64372a7a43994f2d50588b725bc4fd89e64787c377366be`, manifesto `layout-auto-127-0813e5e5.json` con SHA-256 `3c42ab0846c83c5ddcf6c888ab11ed00d7f738c19b91001b5a42a49526bdd033`.

Il replay si avvia dalla radice con TMPDIR impostata.

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-sw4-termico.sh

Il replay recupera dal registro padre, librerie, riferimenti storici e controlli. Applica 84 azioni in µm su copia, riempie le zone, ricarica PCB e selettore in KiCad 10.0.7+dfsg-1. Confronta per byte PCB, regole, progetto, tabella delle librerie, manifesto e risultati numerici. Il confronto del DRC usa le firme degli oggetti.

## Commutazione e uscite

- L404 e C444 passano sul retro. C434 resta sul retro. U4, C425 e C435 restano fissi. Eliminata la coppia di vie 39161edb e 9eecf548 di VDD_NPU fra L404 e i condensatori, sostituita da due bracci diretti su B.
- U4.65 raggiunge in 0,319401 mm su F la via 4fe15165 da 450/200 µm in 58,392 · 4,839 mm. Il tratto da 400 µm su B arriva in 0,858077 mm a L404.1. Totale 1,177477 mm senza il foro. Anelli solo sulle due facce. Distanza dalla via GND 22adbd94 di 1,156458 mm.
- **Contatto limitante**. La pista frontale da 200 µm si unisce alla calotta del pad ovale di U4.65 con una corda di 46,438224 µm e una sovrapposizione radiale di 6,417676 µm. Il rame ricaricato regge un'erosione di 23 µm con e senza anello. Sulla calotta simmetrica di RESET_N a U4.67 il raggio passa da 22 a 23 µm. Il contatto SW4 è molto più stretto del tratto disegnato. Da qualificare per incisione, portata e densità di corrente prima di impiegare il convertitore.
- I due bracci da 800 µm partono al centro di L404.2. L'erosione da 399 µm mantiene ciascuna uscita. I ritorni terminano al centro dei PTH esistenti della matrice GND di U4.69 da 600/300 µm, su entrambi i piani riempiti, anello 150 µm.

| Uscita | Ramo vivo mm | Ritorno mm | Larghezza ritorno µm | PTH in mm |
|---|---:|---:|---:|---|
| C434 | 1,483472 | 1,332340 | 800 | 59 · 10 |
| C444 | 4,618962 | 1,146120 | 600 | 61 · 10 |

## Dipendenze conservate

- Fra 41e0e270 ed e370d732 il banco +3V3_SYS ha un parallelo da 400 µm su In2 lungo 3,107493 mm e un altro su B da 300 µm con restringimento a 200 µm per 0,903038 mm. Verificati separatamente a raggi di 199 e 99 µm. Il ramo In4 conserva 600 µm e la spalla torna all'asse originario a y 8,607 mm. L'inviluppo di MOSI rimane invariato.
- Traslato L405 di 110 µm verso nord. Alle due vie da 600/300 µm di +1V8_SYS restano gli anelli e i due accessi da 600 µm. La sezione In3 resiste a 299 µm. C435.1 conserva il ramo da 400 µm. La lunghezza totale di PMIC_SW5 rimane invariata.
- Su B il filtro C410, R410, R411 torna alla via 22adbd94 con un ramo da 300 µm. PMIC_VDC passa da 6,693192 → 3,456487 mm. C484.2 ha un percorso aggiuntivo verso C466.2. La via 6d86a1ed a 60,936 · 2,552 mm unisce C469.2 e C481.2 a In1 e In4 con un secondo percorso verso 642e8e9e.
- C412 e C470 cambiano posa nel settore nord-est. PMIC_PWRON_N ha due accessi su F alla stessa via e passa da 1,569411 → 2,288185 mm. PMIC_SCL passa da 48,600868 → 48,865295 mm. EXP_SPI_CLK da 51,353060 → 51,412550 mm e CS0 da 58,127167 → 58,185897 mm. Le misure sono somme geometriche delle piste della rete, senza modelli elettrici.

## Continuità, DRC e interruzioni

- Confrontati 2.008 pad, 412 → 411 gruppi. Mantenute le 1.083 coppie, verificata anche la nuova. In tutto 2.648 verifiche. La copia USB conserva le quattro coppie, 126 aperture, distribuzione per rete e 121 firme.
- `drc-delta.json` elenca le 121 firme via_dangling identiche per tipo, gravità, UUID e posizione. Nessuna violazione aggiunta o rimossa. Le linee fra oggetti aperti cambiano di 27 rimozioni e 26 aggiunte. Il conteggio per rete scende solo per PMIC_SW4. Il confronto delle isole comprende tutti i pad per distinguere una diversa selezione degli estremi da una nuova interruzione.
- `tagli.json` riporta 16 prove mirate e 3 confronti del PHY, 444 confronti di interruzione contro il padre, compresi tutti i 367 pregressi e i quattro ritorni recuperati in reset-traforo. Controllati anche i tagli dei rami sostitutivi. Ogni ripristino ricontrolla isole e UUID. Interrompendo F, foro e B di SW4 in tre esperimenti distinti si ricostituisce ogni volta la partizione del padre.
- Quattro distacchi singoli salvano ora un gruppo aggiuntivo. A 22adbd94 resta C484.2, a 5d69ddd7 C485.1, a c224632a C412.2, a df74c3a4 il gruppo L405.2 con C435.1 e U4.59. Verifica delle partizioni anche con taglio congiunto. Togliendo insieme i due ritorni 642e8e9e e 6d86a1ed si isolano esattamente C435.2 e il gruppo C469.2 con C481.2.
- Ripetute 568 sezioni ereditate, 658 prove geometriche in tutto. Mantenuti anche i raggi dei raccordi CPU, del banco Wi-Fi, degli accessi MDI e di RESET_N. Conservate la finestra F10, le riserve U2 G9 e T9, le quattro direttrici AON e gli otto corridoi a 5 V, il settore RF, H8105 e le tre pose di TP11. Resta l'interferenza pregressa di C432 nell'inviluppo della piastra TIM.

## Ritorni

Le vie GND comuni ai piani passano da 333 a 334. Delle 606 transizioni precedenti esterne a GND, due di VDD_NPU sono eliminate. Due distanze dal GND comune più vicino aumentano, 3e3c8ceb da 0,900000 → 0,990245 mm e cf0be9c6 da 0,781025 → 1,666555 mm. Restano rispettivamente 642e8e9e e 22adbd94 le più vicine. I percorsi di ritorno del filtro VDC e del convertitore condividono la zona di 22adbd94. Da verificare accoppiamento, impedenza e rumore.

Sui piani riempiti In1 perde 0,861599 e guadagna 2,605870 mm². In4 perde 0,873135 e guadagna 2,688401 mm². Controllati rispettivamente nove e sette oggetti incrociati. Confrontate tutte le 1267 proiezioni sulla scheda e sul selettore, comprese le 1140 precedenti. Nessuna nuova area fuori copertura oltre gli antipad locali della stessa rete. Per bcb47104 su MOSI la finestra è 468.685,233282 µm², con differenze nulle in entrambi i versi. Conservate le altre finestre pregresse in `margini.json`.

## Margini geometrici residui

Minimi nominali in µm oltre la soglia applicabile, calcolati sui 99 tratti, 7 vie e 28 pad considerati dopo il ricaricamento.

| Misura | Residuo µm |
|---|---:|
| Pista verso rame / foro | 0,499913 / 2,529701 |
| Pad verso rame / foro | 1,193465 / 12,000000 |
| Anello verso rame estraneo | 0,499739 |
| Foro verso rame, confermato da Excellon | 0,499143 |
| Foro verso land / foro | 6,786937 / 4,193107 |
| Anello oltre 100 µm | 25,000000 |
| Courtyard fra C410 e R411 | 15,000000 |
| Bordo del foro termico a 61 · 10 mm verso il courtyard di C444 | 5,826916 |
| Pad L405 rispetto al bordo nord oltre 250 µm | 140 |
| Via di bordo GPIO2 ereditata | 0,180000 |

Il valore per C444 è la minima distanza del centro del foro dai quattro lati del poligono di courtyard su B, meno il raggio di 150 µm. La distanza minima del rame di L405 da y zero è 390 µm. La finestra G9 dista 21016,000000 µm dalle modifiche, T9 23170,000000 µm, H8105 18872,326987 µm e AON ovest 46458,008997 µm.

Candidato per integrazione del layout. Restano 126 aperture e 121 segnalazioni di via. I margini inferiori al micron, il contatto SW4, l'assemblaggio sui due lati della matrice termica e i ritorni condivisi richiedono qualifica DFM, elettrica e termica. Mancano misure di portata, SI/PI, EMI e timing.
