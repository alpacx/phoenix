# SECTION-ETHERNET · ETH-SERVER-SOLO-B

**SOSPESO.** Sul checkpoint C1612 + R1503 restano 40 aperture Ethernet su 30 reti e due aperture CHASSIS su J2. Chiusure su copia privata e adottate entrambe zero. Circa 0,03 h di esecuzione CAD e screening, zero ore di posa.

## Perimetro e oggetti

Il BACKLOG operativo coincide byte per byte con quello pubblicato in origin/hardware a `76fc76ed0a25a7748a092581d5fae80977e19d43`. La riga Ethernet è in lavorazione per phoenix-server. I lock SECTION-ETHERNET e zona-sezione-ETHERNET riportano lo stesso titolare, il worktree e il padre `d59143dbc03ec164d9455e8d73c7e58e1ffa534e`. Il manifest operativo, quello pubblicato e quello del padre hanno SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB privato coincide con il PCB del padre, SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. Verifiche con KiCad 10.0.7 ARM64 e spazio privato in /tmp.

La ripresa elimina il precedente conflitto con la riserva Mac. Le sette sezioni sono assegnate al server e le altre sei risultano sospese. Al controllo preliminare non risultavano processi CAD in esecuzione né il worktree storico dei lock ETH, zona-U1-escape e zona-U5-PHY. Questi lock restano a codex-root. La delega di posa riguarda MDC, i raccordi strettamente necessari nelle due finestre locali e un'estensione del solo segmento reset fino a x66,300 mm. Il lock storico MDIO autorizza un modello con componenti e rame fissi. La nota SOLO-B abilita lo studio congiunto, ma non identifica un'estensione per UUID dei lock di codex-root alla riposa e ai ritorni di entrambi i resistori. La disponibilità operativa dell'intera finestra resta quindi non confermata.

La finestra di studio è **x35–74, y23,8–40 mm**. Include R514 a (63,000; 38,200) mm e R515 a (70,000; 30,000) mm con l'estensione est del ramo di reset fino a x73,700 mm. R515.2 è a (70,510; 30,000) mm. L'inventario registra prima della prova footprint, pad, raccordi, vie, reti, strati, UUID e XY. R515.2–U5.12 e R514.2–C515.1 sono i due gruppi chiusi da conservare. Le proiezioni PTH sui sei strati e gli antipad vanno verificati sul tracciato effettivo. [Inventario e confronti](solo-b.json)

## Ipotesi e disposizione

La sola deviazione del reset coincide con l'ipotesi a1740bc68. Il nuovo confronto omette dal solo modello i quattro pad R514/R515 e i sei contatti di rame al centro dei land. Valuta il contributo dei resistori ai quattro lanci senza alterare PCB, piani o regole. A passo 10 µm, con pista da 0,20 mm e PTH da 0,45/0,20 mm, AC1, AC2, U5.13 e U5.14 hanno zero punti raggiungibili al bordo e zero siti PTH in entrambe le configurazioni. Il modello registra UUID dei fronti limitanti. Lo spostamento dei soli passivi non risolve il collo di bottiglia campionato. Il concorrente locale è il ventaglio di rame presso U5, compresi il segmento reset e la dorsale +3V3_PHY larga 1,05 mm. La riposa combinata richiede estensione puntuale della disponibilità del corridoio e conservazione della sezione del rail.

Per i resistori fissi, le distanze modellate minime dal bordo delle forature delle vie ai land sono 0,122 mm presso R514.2 e 1,027 mm presso R515.1. Il modello usa profili semplificati e non qualifica tolleranze CAM. Per il ritorno, le distanze centro-centro dalle vie GND vicine sono censite con UUID e XY. La continuità del rame di riferimento preesistente è preservata dall'identità byte per byte del refill, comprese le sette zone. Nessun margine di un nuovo foro o di un nuovo ritorno è disponibile.

| Gruppo | Aperture | Disposizione |
| --- | ---: | --- |
| MDC/MDIO | 3 | Bloccato. AC1/AC2 e U5.13/14 senza uscite campionate anche omettendo R514/R515. Riposa completa del fanout, del rail e del ritorno eccede i permessi puntuali. |
| Reset | 1 | U1.T2–R515.1 bloccato dai confini U1 e della riposa est. U5.12–R515.2 verificato dopo reload. |
| RGMII TX | 9 | Bloccato ai lanci U1 AA2/AA3/AB3 e U5.15–20. U5.15 non raggiunge il bordo locale né una PTH. Serve un fanout di gruppo con controllo di skew. |
| RGMII RX | 7 | Bloccato ai lanci U1 U2/V2/W1–W3/Y3 e presso U5.22–R510.2. U5.22 senza uscita locale campionata. |
| RX e strap | 3 | Bloccato presso U5.25/26. Restano da riposare insieme i rami verso R507/R526 e R511/R523 preservando i livelli di strap al reset. |
| RSET | 1 | U5.39 senza uscita campionata. Riposa R513 e suo ritorno in zona-U5-PHY. |
| MDI0 | 4 | U5.1 raggiunge il bordo del campo locale sul fronte ma manca un sito PTH campionato. Manca la coppia completa tra U5, U22 e J2 con stack qualificato. |
| MDI1 | 4 | U5.4 senza uscita campionata. L'assetto storico in linea stima 2,96 mm di disallineamento. La T bilanciata dipende dai siti PTH e dallo stack. |
| MDI2 | 4 | U5.6 raggiunge il bordo del campo locale sul fronte ma manca un sito PTH campionato. Bloccato anche per transizioni, antipad e riferimento di coppia U5–U23–J2. |
| MDI3 | 4 | U5.9 senza uscita campionata. Restano l'interfaccia con SDA presso J2 e la qualificazione della transizione differenziale. |
| CHASSIS | 2 | J2.P10–SHIELD0/1 bloccato da isolamento GND–CHASSIS e profilo metallico/dielettrico del contenitore. |
| Clock locale, alimentazioni PHY, modalità strap e center tap | 0 | Verificati i pad campione dopo refill e reload. |

Gli estremi esatti delle aperture del padre sono nel [replay corrente](solo-b-replay.json). Le geometrie e i riferimenti delle prove storiche sono nel [rapporto precedente](resume.md).

## Replay e saldo

DRC fresco su padre, refill ricaricato e copia privata con selettore USB. Identiche le 121 firme di violazione per tipo, severità, UUID e XY, e i conteggi delle aperture per rete. Le 287 aperture su 189 reti restano invariate. Verificate 917+4 coppie pregresse, 17 locali e quattro USB. Uguali le componenti di connessione dei pad UART U1.Y25/Y26 e J3.25/26. Nessuna connessione persa o da ripristinare. La copia combinata con USB rigenera SHA-256 `4491871b58188673531ad40e8d122bef1299cd3f50f7900afd51817ff3e99ee1`. Il delta Ethernet è vuoto. La copia B esiste solo come confronto nel modello e non come PCB riposato.

Per riprodurre, usare la [ricetta di estrazione privata, refill e USB](README.md#riproduzione). Il runtime deve vedere la tabella delle librerie anche nelle sottodirectory refill e usb. Copiare gli script di questa directory nella copia privata. Avviare `python3 "$W/screen_solo_b.py" "$W/phy-joint.kicad_pcb"` e confrontare con `solo-b.json`. Con lo stesso interprete pcbnew usato per audit.py, eseguire `check_solo_b_uart.py` passando nell'ordine i PCB padre, refill e USB. Confrontare con `uart_connectivity_equal` nel replay. Per le aperture KiCad può scegliere estremi rappresentativi differenti a parità di conteggi per rete.

## SECTION-MEMORY

Il registro corrente dà MEMORY sospesa. Riletta la nota di riapertura di 0b471cf8 e verificata la consegna storica eda94c19589648c39ef9d42df59e2fc9bce5ac43. Il candidato isolato F3, senza nuova via U3, chiude U2.F3–L403.2 e porta le aperture a 286. Foro–pad estraneo limitante U2.G3 a 265,389 µm, margine nominale 15,389 µm sopra 250 µm. Il combinato F3+U3 già revisionato porta le aperture a 285 e ha margine nominale U3 di 3,892 µm. Entrambi restano in attesa CAM e con zero adozioni. Nessuna nuova prova MEMORY in questa presa in carico Ethernet.
