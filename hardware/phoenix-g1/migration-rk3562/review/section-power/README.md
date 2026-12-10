# SECTION-POWER · sospeso

**Saldo su copia privata 287 → 287 aperture su 189 reti, zero chiusure ammissibili. Saldo adottato 287 → 287, zero chiusure.** Il combinato verificato è la fixture del padre con il selettore USB. Il lotto non ha prodotto un delta di rame adottabile.

## Prenotazione e confini

Il registro operativo del worktree `hardware` coincide con il riferimento locale `origin/hardware` a `841cc4758939fe175f29a3e8726564838ccbae50`. La riga SECTION-POWER indica In lavorazione, `phoenix-server`, `feature/section-power`. I lock SECTION-POWER e zona-sezione-POWER riportano lo stesso titolare, il worktree corrente e il padre `1a3195c49906544357f3d59a88b3617e63b91744`. Il checkout era già a `841cc47`, che aggiunge soltanto la riga di prenotazione. Il PCB estratto coincide con il manifest C1612+R1503 e con il blob del padre della prenotazione. SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. La verifica diretta del server GitHub è rimasta indisponibile per DNS e mancata approvazione dell'accesso di rete.

I lock della sezione consentono l'analisi su copia privata. Il BACKLOG richiede un accordo sulle sovrapposizioni di pad, zone e strati. I lock PWR e zona-U4-PMIC, U1 e le riserve ETH, FLASH, IO, memoria e dei lotti sospesi conservano i perimetri precedenti. Il lock di sezione non riattiva quei lotti. Nessuna modifica a PCB adottato, registro operativo, lock, regole o librerie condivise.

## Inventario e classificazione

[inventario.json](inventario.json) riporta i conteggi di tutte le reti aperte e 27 coppie minime del DRC archiviato, con layer, coordinate e UUID degli estremi. Il perimetro di analisi include le cinque reti richieste, i due nodi di compensazione e quattro aperture alle interfacce PMIC (+3V3_PMU, SW1, SW2). Le coppie minime del DRC rappresentano isole da unire e possono cambiare rappresentante dopo un nuovo calcolo.

| Gruppo | Aperture | Esito e causa |
|---|---:|---|
| io-c1638 | 2 | Bloccato. Posa originale, traslazioni e rotazioni di C1638 con innesto In2 e lancio U1.1M4. Nessuna PTH raggiungibile nei due bracci su griglie 25 e 12,5 µm, anche ampliando il sondaggio dell'innesto. Sul retro ostacola il GND `78e3d5a3-c392-4562-aca2-5590bcd3f969`; lato dorsale, ETH_TXD3 sul fronte e VDD_NPU_COM sul retro. Restano fissi i raccordi estranei e le riserve U1/ETH. |
| io-u1 | 1 | Bloccato. Le due piste F.Cu/B.Cu presso (46,575; 22,025) e (46,52; 22,00) sono un'altra interfaccia dell'escape U1. La delega storica riguarda il lancio 1M4 e l'innesto di C1638, senza coprire questa transizione. |
| vdda-feed | 2 | Bloccato. C462.1–U4.20 e U4.20–banco lato U1. La richiesta riportata nel BACKLOG per sede C462, lancio U4.20 e innesto B.Cu resta aperta. La riposa di C462 deve preservare il suo ritorno e il banco C1629/C1630. |
| vdda-u1 | 2 | Bloccato. U1.1M11 e U1.1M13 verso il banco B.Cu richiedono un lancio quotato sotto il lock di escape U1. Il BACKLOG richiede una delega separata per gli innesti alle sfere. |
| cpu-c1607-sorgente | 1 | Bloccato. Ripetuto lo screening B.Cu diretto e B.Cu/In3.Cu da C1607.1 alla PTH sorgente esistente a (56,50; 28,50), su griglia 25 µm e pista da 0,20 mm. Nessuna PTH comune. Le frontiere raggiungibili distano 10,081 mm. Le riserve ETH/PHY e i ritorni impediscono di estendere il ramo o spostare C1607 nell'ambito della prova storica. |
| cpu-bypass-sud | 2 | Bloccato. C1605.1–C1607.1 resta riservato al lotto Mac sospeso dopo due pose con 4 e 6 nuove violazioni DRC. C1607.1–C1606.1 raggiungerebbe l'area dell'escape U1 dal corridoio sud. Le finestre precedenti non concedono una nuova posa o via per questo ramo. |
| cpu-c1608 | 1 | Bloccato. C1608.1 verso il raccordo B.Cu a (36,90; 17,70). È ancora aperta la richiesta di una sede alternativa quotata sotto zona-U1-escape e di un raccordo che ripristini C1608.2. |
| cpu-c1014 | 1 | Bloccato. C1014.1 verso la via sorgente di L1001.2. La richiesta di una sede alternativa per C1014 al confine ETH/PWR resta aperta. |
| gpu-carico | 2 | Bloccato. L402.2–tronco U1 e C1616.1 in derivazione. Il lotto Mac sospeso conserva la riserva. I due coupon riportati a registro hanno 41 e 29 nuove firme DRC, inclusi corti, con distanza foro–land 0,040 e 0,000 mm rispetto a 0,250 mm. Lo studio precedente favorisce il ramo diretto rispetto alla serie via C1616, ma la geometria resta da verificare su una sede PTH compatibile con DDR e FLASH. |
| gpu-banco | 1 | Bloccato. L402.2–C432.1 richiede un corridoio sorgente–banco coordinato con PWR, U4 e IO/J3. La finestra del lotto Mac riguarda il solo ramo U1; la finestra nord della compensazione non copre il feed da L402.2. |
| gpu-compensazione | 2 | Bloccato. R422.1–C432.1 e ramo VDD_GPU_COM–U4.8. Le due pose est/ovest del lotto nord sono state respinte per corti fra VDD_GPU e VDD_GPU_COM e courtyard in conflitto con C442. La mobilità di C442 nella riserva IO/J3 resta da concordare. |
| logic-u1 | 2 | Bloccato. Lancio U1.1G10–C1609.1 e raccordo fra il gruppo di C1612 e il ramo F.Cu U1. Occorre un accesso quotato a escape U1 con il rame +3V3_IO e il banco C1612 preservati. La continuità adottata C1612.1–C1614.1 passa sul padre. |
| logic-bypass | 2 | Bloccato. Rami di C1613 e C1615. Nessuna sede individuale o coppia di sedi entro 4 mm da L401.2, sia F.Cu sia B.Cu, su griglia 0,10 mm e rotazioni di 15°. La posa è vincolata dagli ingombri di L401/J2, dalla riserva sull'origine C1613 e dai due ritorni dedicati `42e93018-f870-488f-a7b6-9c3fdad2048d` e `f3929179-076d-4e80-a6ed-9e921c66e494`. |
| logic-dorsale | 1 | Bloccato. L401.2 e il banco U1 restano isole distinte. La riserva dell'uscita frontale L401 copre un rilancio locale, mentre manca un perimetro condiviso per la nuova dorsale fino al banco B.Cu. |
| logic-compensazione | 1 | Bloccato. Ramo VDD_LOGIC_COM a (82,43; 18,75) verso U4.13. Il lancio ricade nella riserva U4 PMIC e sul lato di espansione. Manca una finestra di innesto concordata. |
| pmic-u4 | 4 | Bloccato. +3V3_PMU e commutazione U4.12–L401.1 e U4.9–L402.1 sono interfacce PWR. I lock PWR e zona-U4-PMIC restano al perimetro locale di codex-root. Qualunque modifica va coordinata col percorso di commutazione e i ritorni del PMIC. |

## Verifiche e riproduzione

- [verifica-padre-usb.json](verifica-padre-usb.json) registra il DRC KiCad 10.0.7 a librerie risolte. Tutte le 121 firme `via_dangling` per tipo, severità, UUID e XY coincidono sul padre e sulla fixture USB. I conteggi per rete coincidono. Il DRC fresco cambia 36 rappresentanti di coppie aperte rispetto al report archiviato. L'inventario usa il report archiviato.
- Il refill e reload del padre hanno riprodotto lo stesso hash. Il combinato USB rifatto sulla copia privata, con refill, salvataggio e reload, riproduce lo SHA-256 `4491871b58188673531ad40e8d122bef1299cd3f50f7900afd51817ff3e99ee1` indicato nel JSON di verifica. Passano 917 coppie pregresse, quattro C1612/R1503, quattro USB e le due coppie locali U1.1M4–U1.1K3 e C1638.2–U4.69.
- [continuita-pad.json](continuita-pad.json) inventaria 53 pad e le rispettive isole dopo refill e reload. I ritorni GND campionati raggiungono U4.69. C1629.1 e C1630.1 formano il banco locale a due pad. Ripetere con `audit-pad.py PCB` usando Python KiCad sul PCB ricaricato.
- Le prove geometriche usano strumenti storici in sola lettura. C1638, 7,652 e 22,034 s, C1607, 6,077 s, e C1613/C1615, 50,618 s. Passano anche i tre test del comparatore DRC. La verifica di continuità CAD non misura corrente, stabilità del convertitore o impedenza del ritorno. Ore effettive complessive di lavoro CAD non rilevate.

Per gli input e l'audit nativo usare il README C1638 di `daacabd6` e `check_parent.py` dello stesso commit. Estrarre il checkpoint corrente e `layout-c1612-r1503.json` con `git archive` mantenendo le directory originali, comprese le librerie footprint. Il replay del selettore usa `experiments/usb-current-selector/verify_layout_delta.py` con `--write-temporary-board`, poi il DRC JSON della copia. Dare all'audit una root con `baseline-fresh.json` e `usb/drc.json`.

Ripetere gli screening con Python KiCad 10.0.7. Gli script si estraggono con `git show`; per C1638 aggiungere `hardware/phoenix-g1/tools` al percorso Python. Gli argomenti seguono il nome dello script.

| Sorgente | Argomenti |
|---|---|
| `daacabd6 …/review/3v3-io-c1638-dorsal-carico-server/screen.py` | `PCB 25000 --survey-tap` e `PCB 12500 --survey-tap` |
| `7813ee0 …/review/server-deliveries/vdd-cpu-c1607-l1001-sud-server/screen.py` | `25000 200000 200000 PCB` |
| `d3bf4284 …/review/vdd-logic-dual-caps-server/screen.py` | `PCB 100000 15 MANIFEST` |

Per confronto storico, vedere `f45987d7` come riportato a registro per il ramo GPU Mac, `5ea455f` per la compensazione GPU e `9c99d75` per il confronto elettrico parametrico. I coupon storici respinti non entrano nel combinato.
