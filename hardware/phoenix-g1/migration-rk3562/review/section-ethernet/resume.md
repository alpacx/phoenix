# SECTION-ETHERNET · Ripresa dopo 7d137bf

**SOSPESO.** Sul checkpoint C1612 + R1503 restano 40 aperture Ethernet su 30 reti e due aperture CHASSIS su J2. Chiusure su copia privata **0**, adottate **0**. Il combinato con il selettore USB è stato rigenerato. La ripresa ha prodotto uno screening geometrico con UUID e XY senza generare un delta di rame.

## Presa in carico

Il BACKLOG operativo coincide con quello pubblicato in `origin/hardware` a `1fd3708b820c3c32a7a047d4c63f787110ffe9f8`. La riga SECTION-ETHERNET è «In lavorazione» per `phoenix-server` su `feature/section-ethernet`. I due lock SECTION-ETHERNET e zona-sezione-ETHERNET indicano il worktree corrente e il padre `d59143dbc03ec164d9455e8d73c7e58e1ffa534e`. HEAD contiene anche la prenotazione e la prima consegna. L'archivio del padre e il riferimento operativo pubblicato hanno lo stesso manifest SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277` e lo stesso PCB SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`.

I lock ETH, zona-U1-escape e zona-U5-PHY restano a `codex-root`. Le deleghe MDC e reset specificano pad, finestre, strati e ripristini. L'omissione di oggetti nello screening serve a valutare un'ipotesi sui colli di bottiglia. Non attribuisce mobilità ai singoli oggetti. Restano applicabili le riserve circostanti e i vincoli GND, STACK e meccanici.

## Screening dei fanout MDC

Il modello valuta siti campionati a 25 e 10 µm per una pista da 0,20 mm e una PTH da 0,45/0,20 mm. Riprende la geometria semplificata dei pad dello studio storico e controlla la proiezione della via sugli strati in rame, la distanza nominale foro–pad e la distanza dagli altri fori modellati. Il modello non sostituisce un percorso continuo, il DRC KiCad o la verifica dei ritorni su un candidato.

A 10 µm si ottengono questi conteggi di punti raggiungibili al bordo e siti di transizione campionati.

| Pad | Geometria nel modello | Punti al bordo | Siti PTH |
| --- | --- | ---: | ---: |
| U1.AC1 | Padre fisso | 0 | 0 |
| U1.AC1 | Omessi 19 oggetti locali | 125 | 0 |
| U5.13 | Padre fisso | 0 | 0 |
| U5.13 | Omesso il tratto reset d07609f3 | 0 | 0 |
| U5.13 | Omessi tre oggetti locali, incluso il tratto reset | 0 | 0 |
| U5.13 | Stesse omissioni con tutta la fascia est fino a x66,300 nel modello | 0 | 0 |

Sul lato U1, la migliore posizione PTH valutabile a 10 µm con rame fisso cade a (36,780; 24,710) mm ed è limitata dalla dorsale +3V3_IO In2. Omettendo il rame locale, a (36,230; 24,260) mm resta un deficit modellato di 255 µm verso C1617.2 su B.Cu. Serve un innesto che eviti gli ostacoli su tutti gli strati. Sul lato U5 il modello raggiunge 56, 100 e 118 punti rispettivamente, sempre confinati dai land U5.12/14/41 e dal rame. Anche estendendo idealmente tutta la fascia, i raccordi terminali del reset a (66,025; 32,400) e (66,050; 31,625) mm restano ostacoli. La fascia intera è una prova geometrica più ampia dell'estensione autorizzata per i singoli tratti. Gli oggetti omessi e quelli limitanti sono registrati con rete, strato, UUID e XY. [Geometrie e conteggi](resume-screen.json)

## Disposizione del corridoio

| Gruppo | Aperture | Disposizione |
| --- | ---: | --- |
| RGMII TX | 9 | Bloccato dai lanci U1.AA2/AA3/AB3 e U5.15–20 nelle riserve U1/U5. Serve un fanout di gruppo con controllo di skew e ritorni. |
| RGMII RX | 7 | Bloccato dai lanci riservati U1.U2/V2/W1–W3/Y3 e dal ramo U5.22–R510.2. |
| RGMII RX e strap | 3 | Bloccato presso U5.25/26. Serve accesso coordinato ai resistori serie e di strap con verifica della polarizzazione al reset. |
| MDC/MDIO | 3 | MDC bloccato dai due fanout sopra. MDIO U1.AC2–R514.1–U5.14 richiede l'accesso a U1/U5 e la conservazione del pull-up. |
| Reset | 1 | U1.T2–R515.1 bloccato dalle riserve. U5.12–R515.2 verificato, con raccordi e ritorni del padre. |
| RSET | 1 | U5.39–R513.1 bloccato in zona-U5-PHY. La riposa locale e il ritorno di R513.2 attendono la delega registrata. |
| MDI0 | 4 | U5.1/2–U22.1/2–J2.P2/P3 bloccato da riserva PHY e stack. Il clamp in linea è l'ipotesi storica preferita. |
| MDI1 | 4 | U5.4/5–U22.4/5–J2.P4/P7 bloccato da stack e riposa della derivazione. L'ipotesi in linea storica ha 2,96 mm di disallineamento minimo stimato. |
| MDI2 | 4 | U5.6/7–U23.1/2–J2.P5/P6 bloccato dalla transizione differenziale con fori, antipad e riferimento da qualificare sullo stack. |
| MDI3 | 4 | U5.9/10–U23.4/5–J2.P8/P9 bloccato anche all'interfaccia SDA espansione. Il coupon storico ha 2,179 mm quasi paralleli a SDA. |
| CHASSIS | 2 | J2.P10–SHIELD0/1 bloccato dalla decisione GND/CHASSIS e dal ritorno nel contenitore. Il provino storico diretto proietta 0,651 mm² su ciascun piano GND. |
| Quarzo, rail locali, modalità strap e center tap | 0 | Continuità dei pad campione verificata. Qualifica elettrica e EMC ancora aperte. |

Le coordinate complete delle aperture e i riferimenti agli studi storici sono nella prima consegna. [Inventario](inventory-and-verification.json) · [Rapporto iniziale](README.md)

## Replay privato

In una nuova directory, la procedura del rapporto iniziale ha rigenerato il refill e il combinato con il selettore USB usando KiCad 10.0.7. Il refill coincide byte per byte con il padre e conserva tutte le sette zone serializzate. Sul padre, sul refill e sul combinato le 121 firme DRC per tipo, severità, UUID e XY coincidono. Su tutti e tre restano 287 aperture su 189 reti e gli stessi conteggi per gruppo. I rappresentanti scelti dal DRC fresco possono variare a parità di conteggio. Dopo ricarica sono state ricontrollate 917 coppie pregresse, quattro C1612/R1503, 17 coppie locali e, sul combinato, quattro collegamenti del selettore USB. SHA-256 del combinato `4491871b58188673531ad40e8d122bef1299cd3f50f7900afd51817ff3e99ee1`.

Per rigenerare anche lo screening, usare la directory privata `W` del rapporto iniziale con il suo `historical.py`.

```sh
cp "$O/screen_resume.py" "$W/"
python3 "$W/screen_resume.py" "$W/phy-joint.kicad_pcb" > "$W/resume-screen.json"
cmp "$W/resume-screen.json" "$O/resume-screen.json"
```

## Riferimento distinto a SECTION-MEMORY

Il registro corrente indica SECTION-MEMORY come «Sospeso». La nota operativa della riapertura storica `0b471cf8` e la consegna `eda94c1` documentano F3 isolato senza via U3. È stato verificato l'hash del PCB F3 archiviato. Sul candidato F3 il foro dista 265,389 µm dal pad limitante U2.G3, con 15,389 µm di margine nominale sul minimo CAD. Il saldo storico è 287→286 su copia F3 e 287→285 sul combinato già revisionato, con zero chiusure adottate. Quel risultato e la revisione CAM rimangono separati dalla presente ripresa Ethernet.

## Verifica successiva sul registro e prova del reset

Il registro operativo e il BACKLOG di `origin/hardware` coincidono a `e52adcf593d582f992cd6ccf7a169370fc3e7e07`. SECTION-ETHERNET è in lavorazione per phoenix-server. Entrambi i lock di sezione indicano il worktree e il padre `d59143dbc03ec164d9455e8d73c7e58e1ffa534e`. Gli hash del manifest e del PCB coincidono con quelli riportati sopra. HEAD `7d137bf` contiene la prima consegna e la prenotazione precedente. Il PCB estratto dal commit padre e quello pubblicato hanno lo stesso SHA-256.

È stata provata una deviazione del segmento verticale del reset su F.Cu, con entrambi gli estremi fissi a (66,050; 32,375) e (66,050; 31,625) mm, larghezza 0,20 mm e raccordi a 45°. Il modello conserva il resto del reset, le piazzole dei componenti e gli altri oggetti del padre. A x66,060 resta un margine modellato di 15 µm verso +3V3_PHY. A x66,075 il margine è zero. Alle quote x66,150, x66,250 e x66,300 il deficit è rispettivamente 75, 175 e 225 µm. Il limite è la pista +3V3_PHY F.Cu `bd629004-f2e3-4a6a-abe2-7a2f0c389f47`, da (66,900; 32,000) a (67,700; 31,900) mm. In nessuna prova U5.13 raggiunge il bordo della finestra campionata o dispone di un sito PTH ordinario. Il risultato persiste anche omettendo il segmento centrale nel modello. Sul lato U1 resta il blocco geometrico già misurato su AC1 e la riserva sui rami vicini. La prova non ha prodotto un delta di rame. [Screening con XY e UUID](reset-bow-screen.json)

Per CHASSIS, la consegna storica `ad1df45f` documenta i coupon a una e due alette con margini laterali CAD rispettivamente di 0,680052 e 0,225001 mm sul checkpoint LCSC. Il primo raccordo P10–SHIELD0 proietta rame su In1 e In4 GND. Per il corridoio J2 restano da definire il profilo metallico sotto il jack, lo spessore dielettrico garantito e il criterio d'isolamento dell'assieme. Le chiusure storiche dei coupon non entrano nel saldo Ethernet. Per MDI0–3 restano i blocchi di fanout, riferimento e stack riportati nella tabella.

In un'altra directory privata sono stati rigenerati refill e combinato USB, poi ricaricati per DRC e continuità con KiCad 10.0.7. Il refill coincide byte per byte con il padre. Il combinato riproduce lo SHA-256 precedente. Il saldo è 287→287, con 40 aperture Ethernet e 2 CHASSIS. Il replay conserva sette zone, le 121 firme DRC, 917+4 coppie pregresse e 17 coppie locali. Passano anche i quattro controlli USB. [Riepilogo del replay](replay-summary.json)

Per ripetere lo screening della deviazione usare la directory privata del rapporto iniziale:

```sh
cp "$O/screen_reset_bow.py" "$W/"
python3 "$W/screen_reset_bow.py" "$W/phy-joint.kicad_pcb" > "$W/reset-bow-screen.json"
cmp "$W/reset-bow-screen.json" "$O/reset-bow-screen.json"
```

La nota MEMORY di `0b471cf8` prescrive la prova F3 isolata già consegnata in `eda94c1`. Il PCB archiviato del solo F3 ha SHA-256 `2376c702da0a756e5c397ba2f0ccbd1a75678740cee61992eadf53dc48379387`. La revisione indipendente del combinato resta in `0c3262e`. Il registro corrente indica MEMORY sospesa, con CAM pendente.
