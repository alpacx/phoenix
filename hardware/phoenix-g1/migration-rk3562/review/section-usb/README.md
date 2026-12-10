# SECTION-USB · sospeso

**Saldo sulla copia verificata: 0 chiusure, 287 aperture su 189 reti. Saldo adottato: 0.**

La [giunzione frontale CC2](cc2-giunzione/README.md) ripristina J1.B5–U9.5–U6.1, elimina la PTH a (14,100; 19,200) mm e porta il raccordo a 1,819239 mm. Il combinato conserva le 123 firme DRC e le 573 isole della copia di partenza.

I [ritorni separati di U7](u7-ritorni-separati/README.md) misurano 0,650 mm da U7.8 e 1,091421 mm da U7.3 alle rispettive PTH. La riposa di CC2 ripristina J1.B5–U9.5–U6.1. Le 573 isole della copia di partenza sono conservate.

La [ripresa TX1 sulla protezione U7](u7-uscite-tx1/README.md) verifica 1,200 mm di uscita rettilinea per U7.1 e U7.2, con 0,300 mm tra i bordi. Il ritorno U7.3/U7.8 raggiunge la PTH GND trasferita e i piani In1/In4. Le tre isole di ciascuna polarità restano separate.

La [prova del ritorno comune TX1](tx1-ritorno-comune/README.md) ripristina C1663.1–U2.AB4 e verifica la nuova via GND di C1663.2 a 0,674 mm da P e 0,801 mm da N. Entrambi i lanci conservano l’accesso a B.Cu.

La [ripresa CC_OUT2_N con doppio accesso TX1](cc-out2-antipad/README.md) verifica U6.16 e U6.17 fino a B.Cu e ripristina U6.26–R604.2–R1104.1. Il combinato privato conserva il riferimento fuori dagli antipad e aggiunge la sola firma N rispetto alla copia P. I terminali C602.1 e C601.1 restano aperti.

## Inventario iniziale sul padre

Il registro operativo e `origin/hardware` coincidono alla prenotazione `4accdef15269ec5ebda8900898a2c4e995307661`. Il suo unico delta rispetto a `f05e79f160033bfa8e4c2653f5d75797ff6f0c64` è la riga SECTION-USB. I lock `SECTION-USB` e `zona-sezione-USB` indicano `phoenix-server`, lo stesso padre e il worktree `feature/section-usb`. Il manifest [C1612 + R1503](../../experiments/phy-power-parallel/layout-c1612-r1503.json) ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB estratto dal padre ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. La prova usa una copia ricostruita da Git in una directory privata.

Il lock concorrente `USB` di codex-root copre il lato connettore, inclusi mux, protezioni e ingresso VBUS per il perimetro del bundle già prenotato. Il registro marca la prenotazione come mantenuta e le richieste per J1–U9 e TX1 lato mux come aperte. `zona-U1-escape` di codex-root copre le uscite SoC condivise. Le interfacce PWR, IO, memoria e storage restano riservate. Cambi ai piani e alle zone sono riservati all’integratore. Il perimetro residuo ha consentito verifiche in sola lettura e il replay del selettore già validato.

## Classificazione delle aperture

Le **32 aperture su reti dedicate USB-C** coincidono per conteggio con il DRC archiviato. Il DRC nativo mostra anche un’apertura sul rail condiviso VDDA_0V9 direttamente al pin R1601.1. Le due aperture add-on sono attribuite all’interfaccia U1/IO. Gli altri estremi dei rail condivisi sono elencati a parte in [evidence.json](evidence.json), con UUID, XY, lato e gruppi fisici.

| Gruppo | Aperture | Esito |
|---|---:|---|
| D− locale, J1.A7/B7–U9.2 | 1 | **Bloccato.** J1.A7/B7 restano uniti. Il lancio frontale verso U9.2 incrocia rame estraneo. La riposa richiede accesso al corridoio USB già prenotato e la preservazione del ponte DM, di CC2 e di U9.3/8. |
| D+ locale, J1.B6–A6 e A6–U9.1 | 2 | **Bloccato.** La congiungente B6–A6 incrocia J1.B7 e due segmenti del ponte DM, incluso `f8b74c50-9749-474d-ba0e-515144dd91c1`. I lanci PTH provati interferiscono con rame esistente. L’accesso per UUID e il ripristino congiunto di DM, CC2 e ritorni sono ancora da delegare. |
| D± verso SoC, U9.1/2–U1.AF27/AF26 | 2 | **Bloccato.** Entrambe le sfere sono isolate nel fanout riservato. Occorre la finestra U1 coordinata per ciascuna polarità e il raccordo con i gruppi locali della coppia. |
| SS TX1, J1.A2/A3, U7.1/2 e C601/602.2 | 4 | **Bloccato.** Tre isole per polarità. Posa e lanci appartengono al lock USB. Le transizioni provate a posa fissa incontrano ostacoli e la coppia ha bisogno di un ritorno congiunto. |
| SS TX2, J1.B2/B3, U8.1/2 e C603/604.2 | 4 | **Bloccato.** Tre isole per polarità. Le PTH ipotetiche interferiscono con il rame esistente. Il riassetto congiunto di contatti, clamp e condensatori compete al corridoio USB. |
| SS RX1, J1.B11/B10–U7.4/5–U6.15/14 | 4 | **Bloccato.** Clamp e mux sono distinti dai contatti J1. Le geometrie campionate intersecano il rame e manca l’accesso al corridoio riservato per instradare entrambe le polarità e preservarne il riferimento. |
| SS RX2, J1.A11/A10–U8.4/5–U6.19/18 | 4 | **Bloccato.** Riserva USB, ostacoli nei lanci campionati e nessuna delle tre topologie dello studio storico a 0,80 pF raggiunge le soglie modellate sui due stack. |
| Lato mux dei condensatori, U6.16/17–C602/601.1 e U6.20/21–C604/603.1 | 4 | **Bloccato.** Quattro transizioni fronte/retro aperte. Le ipotesi PTH campionate interferiscono con il rame e il registro lascia in attesa la delega TX1. Serve un percorso appaiato con stack e ritorno coerenti. |
| SS lato SoC, U6.6/7/9/10–U1.AD26/27 e AB26/27 | 4 | **Bloccato.** Due coppie, quattro sfere isolate. I lanci e la proiezione delle transizioni coinvolgono entrambe le riserve USB e U1. |
| VBUS detect, C1503.1/R1505.2/R1506.1–U1.1P14 | 1 | **Bloccato al SoC.** Il gruppo del partitore è verificato; le cinque ipotesi da R1506.1 hanno ostacoli e il lancio 1P14 richiede accesso all’escape U1. |
| Bypass analogici, R1601.2/C1679/C1680–U1.1L14 e R1602.2/C1681/C1682–U1.1M15 | 2 | **Bloccato al SoC.** I due gruppi locali dei bypass sono continui. Le sfere sono isolate nell’escape U1 e il ramo di alimentazione deve conservare l’interfaccia PWR. |
| Sorgenti analogiche condivise | Interfaccia | **Bloccato oltre l’interfaccia.** Il DRC nativo mostra R1601.1–U1.1M10 su VDDA_0V9. Su VCCA_1V8 l’apertura adiacente è C1635.1–U1.1K15. Entrambe richiedono coordinamento PWR/escape U1. |
| ADDON_USB, J3.19/21–U1.AE27/AE26 | 2 | **Bloccato all’interfaccia U1/IO.** Il lancio verso J3 esula dal corridoio J1 e serve una finestra coordinata con IO e U1. |

## Orientamento, protezioni e ritorni

- **Verificati sul PCB ricaricato.** CC1 e CC2 collegano ciascuno J1, U6 e U9. Le reti di orientamento, enable, CC_OUT e rilevamento corrente mantengono i rispettivi gruppi. CC2 conserva le due PTH esistenti. La continuità del segnale e del ritorno di U9 è verificata in CAD. Il budget d’impedenza ESD resta aperto.
- **Verificati sul PCB ricaricato.** I 13 pad VBUS_RAW e i 15 VBUS_PROTECTED formano ciascuno un gruppo. I rami di protezione, limite, fault e avvio locale sono conservati. Il dominio +5V_MAIN e gli altri rail comuni sono trattati come interfacce. La tensione sotto carico e il transitorio richiedono prove fisiche.
- **Verificati sul PCB ricaricato.** I pad GND locali catalogati raggiungono un unico gruppo, compresi U9.3/8 e i quattro GND di J1. I quattro pad USB_SHIELD formano il proprio gruppo. Le aperture remote GND verso U1 e U8001 rimangono in capo alle sezioni adiacenti. Lo stesso vale per le aperture remote sui gruppi +3V3_IO e RESET_N.

## Geometrie provate e combinato

Lo screening ha usato le forme del PCB padre attraverso pcbnew. Tutte le 138 geometrie su 36 coppie di pad incontrano ostacoli. Per le coppie con entrambi i pad sullo stesso lato confronta il segmento diretto e due gomiti ortogonali. Per tutti gli estremi prova due passaggi In2 con PTH da Ø0,45 mm ai siti sfalsati di ±1 mm. Le larghezze sono 0,20 mm per USB2 e controlli locali e 0,30 mm per SuperSpeed, con 0,20 mm di distanza di screening dal rame estraneo. Il JSON registra gli XY delle ipotesi e gli UUID, la geometria e gli strati degli ostacoli. Le collisioni sono filtri geometrici a posa fissa. Non stimano la fattibilità di tutte le topologie, l’accoppiamento della coppia o l’impedenza dei ritorni.

Sono state rilette le prove precedenti su più ordini di ripristino DM/DP/CC2, sui condensatori TX riposizionati e sull’allargamento VBUS, con i rispettivi pad e rami di ritorno. Il [bundle storico](../../experiments/usb-connector-bundle/README.md) registra che il barile D+ presso J1.B6 può impedire il ripristino CC2 nelle finestre esplorate. Lo studio della coppia RX2 è archiviato in Git a `97f6dca` e quello ESD U9 a `fbcc430`. Le prove storiche conservano i propri pad, finestre e hash padre.

KiCad 10.0.7 ripete **121 firme DRC** per tipo, severità, UUID e XY, **287 aperture su 189 reti**, e **921 coppie pregresse**. Il solo refill riproduce il PCB padre byte per byte e conserva i poligoni In1/In4. KiCad può scegliere estremi diversi per le stesse isole del ratsnest. L’evidenza riporta i conteggi delle differenze di estremi e mantiene il conteggio per rete. Il combinato riproduce il **selettore USB preesistente**, supera le quattro coppie del selettore dopo refill e reload, e conserva le 121 firme e le 287 aperture. Il JSON registra il delta del selettore prima dell’applicazione. I suoi riempimenti sono quelli della variante con selettore. Il PCB adottato, il registro e i lock non sono stati modificati.

Per riprodurre da root con KiCad CLI e Python pcbnew 10.0.7:

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/replay.sh
```

Il comando stampa la directory privata e vi scrive le copie ricaricabili, i rapporti DRC e l’evidenza. `KICAD_PYTHON` può indicare l’interprete con pcbnew.
