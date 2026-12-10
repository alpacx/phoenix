# SECTION-ETHERNET · ETH-MDC-PAIR-A

**SOSPESO.** La riposa congiunta U1.AC1/AC2–U5.13/14–R514 è bloccata al controllo preliminare. Restano 40 aperture Ethernet su 30 reti e due aperture CHASSIS su J2. Il refill privato conserva 287 aperture su 189 reti. Chiusure su copia 0, adottate 0. Tempo CAD di questa ripresa circa 0,03 h tra preparazione della copia, screening e replay, esclusa la stesura.

## Mandato e geometrie prima di una modifica

Al controllo, il BACKLOG operativo coincide byte per byte con quello di `origin/hardware` a `3aedb1da04d4b8ea3993d97d2a623473208e672e`. La riga Ethernet è in lavorazione per phoenix-server. I lock SECTION-ETHERNET e zona-sezione-ETHERNET confermano titolare, worktree e padre `d59143dbc03ec164d9455e8d73c7e58e1ffa534e`. HEAD `a1740bc68` comprende le consegne precedenti. Il manifest del padre e quello pubblicato hanno SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB estratto dal commit padre ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. Disponibili KiCad 10.0.7 ARM64 e spazio privato in /tmp.

- **R515 e reset.** R515.1 è a (69,490; 30,000) mm, R515.2 a (70,510; 30,000) mm, entrambi oltre il limite x68 del delta proposto. La riposa del componente richiede di includerne la sede originale. L'inventario rileva 106 segmenti di PHY_RESET_N con proiezione oltre x68, fino a x73,700 mm. Questo è un inventario di interfaccia. Il numero di segmenti da riposare dipenderebbe dalla soluzione. La delega precedente per il tratto a x66,050 arriva alla mezzeria x66,300 e riguarda determinati oggetti del reset.
- **UART concorrente.** Il subentro pubblicato a `8eab5b13` riserva U1 x47,8–51,0 e y22,2–25,2 mm su F.Cu, In2, In3 e B.Cu, con proiezione PTH sui sei strati e In1/In4 solo refill. Il rettangolo Ethernet interseca questa riserva per 4,48 mm², tra x47,8–51,0 e y23,8–25,2. J3 è disgiunto. Un tracciato potrebbe evitare l'intersezione. La disponibilità della finestra intera richiesta per la rimozione non è confermata. Il raggio della corona PTH nominale è 0,225 mm prima dell'antipad, quindi il controllo della sola mezzeria non basta per autorizzare il passaggio. Mancano via e tracciato candidati per misurare gli antipad e i loro riferimenti.
- **Scrittori e riserve.** Nessun processo CAD locale rilevato prima della prova e worktree storico ETH assente sul server. La presa in carico UART attiva sul registro impedisce di confermare l'esclusività sulla finestra sovrapposta. Restano in vigore ETH, zona-U1-escape, zona-U5-PHY, le deleghe MDC circoscritte e le riserve concorrenti. Nessuna rimozione temporanea, nessuna connessione persa o da ripristinare. La copia B con il delta resta bloccata al controllo preliminare.

## Ipotesi e disposizione

La sola deviazione est del reset già provata in `a1740bc68` e la riposa storica in `6f11283a` coincidono con il sotto-problema del reset. La nota nuova aggiunge il pull-up R514, il secondo lancio e i raccordi +3V3_PHY, incluso l'ostacolo `bd629004-f2e3-4a6a-abe2-7a2f0c389f47` su F.Cu, largo 1,05 mm. L'inventario registra entrambi gli ostacoli e i terminali con UUID, rete, XY e strato. La riposa del rail va verificata insieme a sezione, disaccoppiamento e continuità R514.2–C515.1 nella finestra concordata. Qui è stato eseguito lo screening dei quattro accessi frontali con gli ostacoli fissi, seguito dagli accessi indipendenti RX e RSET. A passo 10 µm, nessuno degli otto accessi campionati raggiunge il bordo della propria finestra. Si tratta di uno screening del solo fronte con geometrie dei pad semplificate. L'esito non quantifica un margine di fabbricazione di un nuovo foro. [Inventario e screening](pair-a.json)

| Gruppo | Aperture | Disposizione |
| --- | ---: | --- |
| MDC/MDIO | 3 | Bloccato. R515 fuori perimetro, riserva UART sovrapposta e zero uscite campionate a geometria fissa su AC1/AC2 e U5.13/14. |
| Reset | 1 | U1.T2–R515.1 bloccato dai confini U1 e R515. U5.12–R515.2 verificato dopo reload. |
| RGMII TX | 9 | Bloccato dalle riserve sui lanci MAC AA2/AA3/AB3 e PHY U5.15–20. Il riassetto di gruppo richiede verifica di skew e ritorni. |
| RGMII RX | 7 | Bloccato dai lanci MAC U1.U2/V2/W1–W3/Y3 e dalla sede PHY. Nessuna uscita locale campionata per U5.22 verso R510.2. |
| RGMII RX e strap | 3 | Bloccato. Nessuna uscita locale campionata per U5.25/26 verso R507/R526 e R511/R523 con la polarizzazione fissa. |
| RSET | 1 | Bloccato. Nessuna uscita locale campionata da U5.39. Riposa R513 soggetta alla delega puntuale ancora pendente e alla conservazione del suo ritorno. |
| MDI0 | 4 | Bloccato. U5.1/2–U22.1/2–J2.P2/P3 attraversa la riserva U5. La geometria differenziale dipende dallo stack. |
| MDI1 | 4 | Bloccato. U5.4/5–U22.4/5–J2.P4/P7. L'assetto storico in linea stima 2,96 mm di disallineamento. La T bilanciata richiede siti e ritorni verificati. |
| MDI2 | 4 | Bloccato. U5.6/7–U23.1/2–J2.P5/P6. Servono transizione, antipad e stack qualificabili fino a J2. |
| MDI3 | 4 | Bloccato. U5.9/10–U23.4/5–J2.P8/P9. Il coupon storico presso J2 corre quasi parallelo a SDA per 2,179 mm e lascia aperto il lato PHY. |
| CHASSIS | 2 | Bloccato. P10 e SHIELD0/1 oltre x68. Per i coupon storici restano da definire profilo metallico, spessore dielettrico garantito e isolamento rispetto a GND. |
| Clock locale, alimentazioni PHY, modalità strap e center tap | 0 | Verificata la continuità CAD dei pad campione. |

Le cause e gli esperimenti storici dei sottogruppi sono referenziati nel [rapporto di ripresa precedente](resume.md). Ogni apertura censita nel replay corrente è elencata con gli oggetti rappresentativi nel [rapporto KiCad](pair-a-replay.json).

## Replay e saldo

DRC fresco su padre, refill ricaricato e copia privata con selettore USB. Identiche le 121 firme di violazione per tipo, severità, UUID e XY. Gli estremi rappresentativi delle aperture storiche possono variare. Restano invariati i conteggi per rete. Verificate 917+4 coppie pregresse, 17 locali e quattro USB. Il refill coincide byte per byte col padre, comprese le sette zone e le geometrie di ritorno. Il combinato con selettore USB rigenera SHA-256 `4491871b58188673531ad40e8d122bef1299cd3f50f7900afd51817ff3e99ee1`. Nessun nuovo tratto o foro per cui misurare margini. Il differenziale Ethernet è vuoto. PCB adottato, registro e lock sono rimasti intatti.

Per riprodurre usare una directory privata nuova e la ricetta [del rapporto iniziale](README.md#riproduzione) per estrarre il padre e rifare DRC, refill e USB. Copiare anche `screen_resume.py` e `screen_pair_a.py` nella directory privata e lanciare:

```sh
python3 "$W/screen_pair_a.py" "$W/phy-joint.kicad_pcb" > "$W/pair-a.json"
cmp "$W/pair-a.json" "$O/pair-a.json"
```

Per il report del replay confrontare firme, hash e conteggi. Gli UUID e gli XY degli estremi scelti per rappresentare le aperture possono differire tra esecuzioni.

## SECTION-MEMORY

La nota operativa di `0b471cf8` chiedeva F3 isolato dal delta `2a64f5d`, escludendo U3. Il registro corrente indica MEMORY sospesa. La prova in directory nuova è già consegnata in `eda94c19589648c39ef9d42df59e2fc9bce5ac43`, in `review/section-memory-f3`. La copia F3 chiude U2.F3–L403.2 e scende a 286 aperture. Foro–pad estraneo limitante U2.G3 a 265,389 µm, margine nominale 15,389 µm sopra 250 µm. Il combinato F3+U3 già revisionato in `0c3262e89f03` conserva 285 aperture e margine U3 di 3,892 µm. Entrambi in attesa CAM, zero adozioni. Evidenza storica riletta, nessuna riattivazione né cambio ai due candidati in questo incarico.
