# SECTION-PERIPHERALS · CS0 e clock sul lato ovest di J3

**SOSPESO.** Il gruppo J3.34–U1.AG17–R2103.1 è ripristinato su entrambe le copie. La seconda posa supera il minimo di 530 µm sui 4,500 mm centrali. Su entrambe rimangono **0,531225 mm** con distacco fra bordi ≤205 µm. Il massimo ammesso è **0,520 mm**. Il punto finale obbligato della deviazione e la coda da ricalcare impongono questo limite. **Nuove chiusure su copia 0, adottate 0.** Restano 287 aperture sulle stesse 189 reti. I due PCB consegnati sono coupon diagnostici con USB e lanci UART. [Posa prescritta](candidate/phy-joint.kicad_pcb) · [Seconda posa](shoulders/phy-joint.kicad_pcb) · [Combinato d’ingresso riprodotto dagli inversi](../tx-spi-sda/combinato/phy-joint.kicad_pcb)

## Perimetro e inventario iniziale

Il 10 dicembre 2026 la nota operativa ADAPT-ebb5daf8b966604f assegnava SECTION-PERIPHERALS, in lavorazione, a phoenix-server su feature/section-peripherals. Prima del taglio il BACKLOG del worktree hardware e quello di origin/hardware alla revisione `4eb669e2e2c2a89f6a112c9578a70b15638cfda4` avevano entrambi SHA-256 `58e66332b58ec5e32f5d0379507ed7258047c0fc51e9c35500ca0462d9416b18`. Il feature partiva dalla consegna `b558d282629a8da9553fe76467fd215dc54373ca`. Il PCB adottato aveva lo stesso hash in d58ae00d, nel feature e nel riferimento pubblicato.

I lock SECTION-PERIPHERALS e zona-sezione-PERIPHERALS riportavano il subentro UART e IO locale a phoenix-server, al riferimento 8e981824. Il lock storico IO di codex-root esclude U1 e PHY. Il suo vecchio worktree era assente. Gli altri sei lock di sezione erano assegnati al server e le sei sezioni sospese. La coda indicava un solo esecutore di sezione. Il controllo dei processi visibili, dei file aperti e dei lock di progetto prima della modifica non ha rilevato altri scrittori CAD sugli ingressi. I delta sono stati eseguiti in directory temporanee private. Disponibili due CPU, circa 9,3 GiB di RAM e 1,7 GiB su disco. KiCad CLI/pcbnew 10.0.7 ARM64.

La finestra utile per l'intera prova era x61,90–67,35 e y0,35–0,91 mm, solo In3.Cu. I lotti attivi U2.G9 e U2.T9 sono a x31,75–34,60 e x29,10–32,75. La stampa e l'accoppiamento di J3 dipendono da pad, maschera, pasta, contorno e fori fissi. Il loro rame esterno e le loro geometrie sono stati preservati. La finestra UART storica inizia a x67,40 mm. La consegna precedente aveva conservato il tratto occidentale di CS0. Il lotto MEMORY è sospeso e la revisione CAM rimane separata da questa prova.

| Oggetto prima del taglio | UUID | XY in mm |
|---|---|---|
| CS0 mobile, In3, larghezza 0,200 | e085e96c-0382-53c9-9e30-3e3dc86b8ee3 | (62,000; 0,800) → (67,850; 0,800) |
| Clock fisso, In3, larghezza 0,200 | 40624db3-1e93-5954-adbc-424e44b0cac8 | (62,200; 1,200) → (67,740; 1,200) |
| J3.34 | 97483d52-475e-46fb-bdad-9d889b2c7bcc | (70,100; 3,855) |
| U1.AG17 | b4b8dc7c-b4bf-41de-ae04-fc9c67f0715b | (44,500; 26,500) |
| R2103.1 | 97d7d1ff-1b7e-4e4b-8e88-b2c4ad5e7db4 | (46,392622; 26,531998) |

Prima di ciascun delta il replay registra gli oggetti vicini, la rete, gli UUID, i pad, le coordinate e l’hash dello stadio sorgente. Il taglio conserva la coda fino a x67,850. La posa prescritta passa per (62,340; 0,460), (66,900; 0,460) e (67,240; 0,800). La seconda ipotesi cambia solo le due diagonali con due vertici aggiuntivi a (62,280; 0,508) e (66,960; 0,508). Entrambe attraversano tutti i punti obbligati. [Delta](route_cs.py) · [Oggetti prima del taglio](evidenze/gap-before.json) · [Prima della riposa](evidenze/candidate-before.json) · [Prima della seconda posa](evidenze/shoulders-before.json) · [Prima del primo inverso](evidenze/undo-before.json) · [Prima del secondo inverso](evidenze/undo2-before.json)

## Gerber, rame e ritorni

| Misura sul rame esportato | Ingresso | Posa prescritta | Seconda posa | Requisito |
|---|---:|---:|---:|---:|
| Distacco tra i soli due tratti orizzontali, mm | 0,200 | 0,540 | 0,540 | Nominale 0,540 |
| Minimo tra bordi nell’intervallo x62,370–66,870, mm | 0,200 | 0,528579 | 0,535938 | ≥0,530 |
| Lunghezza proiettata con distacco ≤0,205 mm, mm | 5,540 | 0,531225 | 0,531225 | ≤0,520 |
| Aumento di lunghezza di CS0, mm | 0 | 0,281665 | 0,282783 | ≤0,285 |
| Rame fino alla mezzeria Edge.Cuts, mm | 0,700 | 0,360 | 0,360 | ≥0,350 |
| Margine di piano In4 oltre la larghezza di CS0, mm | 0,189957 | 0,109500 | 0,109500 | Copertura integrale |

Per la proiezione su X il controllo interseca con una verticale le pennellate Gerber complete da 0,200 mm. Comprende le diagonali e i terminali circolari. Sul percorso prescritto il distacco supera 530 µm tra x62,371421 e x66,868579, pari a 4,497157 mm. La seconda posa supera la soglia già a x62,362578 e la mantiene fino a x66,877422. Sul solo tratto orizzontale delle due pose il distacco nominale dura 4,560 mm. [Misure CAM e intervalli](evidenze/cam.json)

Il bordo del clock è a y1,100 mm. Per un distacco ≤0,205 mm basta che CS0 raggiunga y0,895 mm. In corrispondenza del vertice fisso (67,240; 0,800) il rame contiene il disco di raggio 0,100 mm. La sua intersezione con y0,895 inizia a **x67,208775** = 67,240 − √(0,100² − 0,095²). Da quel punto fino alla fine della proiezione originale a x67,740, il disco e la coda garantiscono almeno **0,531225 mm** sotto soglia. Il superamento di **11,225 µm** persiste per qualunque modifica a monte che conservi vertice, larghezza e coda. La prova della seconda posa esaurisce così il margine di intervento utile nella finestra assegnata.

Sui due piani il refill dà XOR nullo rispetto all’ingresso, quindi zero perdita aggiuntiva sotto tutte le piste fisse. Il controllo nativo verifica l’intera larghezza di ogni segmento nuovo. Una seconda misura sul poligono di massa del Gerber In4 conferma il margine in tabella. Il minimo globale locale CS0–CLK rimane 0,200 mm sulla coda. Il profilo ha 10 µm di margine sul requisito del lotto. Il copper XOR esatto resta in finestra anche al taglio, perché la coda è comune e le due estremità di ogni tratto variabile, espanse di 0,100 mm, sono interne. Sulla seconda posa la discretizzazione esterna di pcbnew a 100 nm registra 0,149489 µm² apparenti oltre x61,900. Il cerchio Gerber al punto (62,000; 0,800) termina esattamente a x61,900. [Verifiche native](evidenze/checks.json) · [Gerber e forature](evidenze/cam.zip)

Il Gerber In3 è l’unico dei sette plot a cambiare. Il confronto dei sei strati e del profilo uniforma le date di esportazione. L’Excellon nativo con intestazione minima è identico byte per byte sui tre PCB, SHA-256 `9324a9b7862743a337d9574c4af869ba20abbdc3c6add548ebaa1ee2cc07f333`. Il secondo export CLI a intestazione completa conferma anche gli attributi di placcatura e i comandi dopo la sola normalizzazione dei timestamp. Restano da qualificare diafonia, timing e tolleranze del fabbricante. [Excellon nativo](evidenze/fori.drl)

## Connettività e firme dopo refill e reload

| PCB | SHA-256 | Partizioni | Aperture / reti | Firme DRC | Coppie pregresse + USB |
|---|---|---:|---:|---:|---:|
| Padre adottato C1612+R1503 | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` | 899 | 287 / 189 | 121 | Selettore ricostruito separatamente |
| Ingresso b558d282 e due inversi | `99003bda77961bf65fba89d81cec87483e47ac56b3dac0d581a11792369f2976` | 900 | 287 / 189 | 123 | 921 + 4 |
| Taglio | `320348da9d88f8b5612da92a54fd3f863def930c4f09bfc9c27e785099b25886` | 901 | 288 / 190 | 125 | 920 + 4 |
| Posa prescritta | `e9d1cde9891a4da3b503ef233711599c57296853ebc4a499c35823bbc646f98d` | 900 | 287 / 189 | 123 | 921 + 4 |
| Seconda posa | `1638a502e46da1da1e5797695b495318dd97f04842e05b170a553e328be2cc0a` | 900 | 287 / 189 | 123 | 921 + 4 |

Il taglio perde una unione CS0 e due relazioni fra pad. J3.34 resta solo e U1.AG17 rimane collegato a R2103.1. La riposa ripristina entrambe le relazioni e tutte le 900 partizioni del controllo indipendente con selettore USB. Clock J3.31–U1.AE16 e lanci TX/RX da J3.25/26 a B.Cu risultano continui in ogni stadio. Il taglio aggiunge due firme di estremità libera. Su entrambe le pose il multinsieme delle 123 firme dell’ingresso coincide per tipo, severità, UUID e XY. Comprende i due avvisi pregressi sulle PTH UART rispetto alle 121 del padre adottato. I due inversi rimuovono i propri UUID e reinseriscono il singolo record originario. [Coppie, pad, firme e hash](evidenze/checks.json)

## Gruppi di sezione

Il replay rigenera dal DRC del padre l’inventario completo di 476 gruppi fisici su 189 reti aperte e lo confronta con il file storico. Le 41 aperture interessate dalla sezione, incluse le nove d’interfaccia, restano assegnate come segue. [Pad, UUID e XY delle partizioni](../gpio0-rx/parent-groups.json) · [Marker DRC per gruppo](../inventario.json)

| Gruppo | Aperture | Classificazione |
|---|---:|---|
| Display | 0 | Verificato per continuità, inclusi reset e MOSI. Timing aperto. |
| CS0 e clock locali | 0 | Gruppi di pad verificati. Obiettivo di separazione bloccato dalla coda fissa documentata sopra. |
| UART espansione | 2 | Bloccati i tratti fino a U1.Y25 e U1.Y26. Su entrambe le pose lo screening per intersezione dei poligoni ritrova il sito J3.25 e area PTH raggiungibile nulla nei due accessi SoC con gli oggetti fissi. |
| Altra espansione | 6 | GPIO2/3 e MISO/CS1 richiedono escape da U1.K3/L2/AE18/AF15. ADDON_USB_DP/DM richiedono U1.AE27/AE26 e percorso differenziale riferito. Tutti fuori finestra. |
| Comandi | 4 | DEBUG_TX, RECOVERY_ADC e RESET_N coinvolgono U1.AE20/D26/1P12. Il secondo ramo RESET_N raggiunge U4.67/POWER. |
| I²C lento | 4 | Due aperture lato U1. Anche dopo entrambe le ripose l’area PTH raggiungibile su U10.B1/A3 è zero. I sei percorsi storici a U10 fisso risultano bloccati, gli accessi passivi convergono su (70,000; 27,725). |
| Quarzo | 6 | Due aperture lato U1. Le quattro locali richiedono un diverso loop con carico e avvio verificati. Le pose compatte storiche stimano 13,05/12,40 pF rispetto al budget di 12 pF. |
| Ritorni GND | 10 | Sette aperture coinvolgono U1 e tre U8001. Il ritorno locale In4 di CS0 supera il controllo su entrambe le pose. |
| Interfacce adiacenti | 9 | +3V3_IO (3), PMIC_SLEEP (2), PMIC_INT_N e THERMAL_SHUTDOWN richiedono POWER o U1. CHASSIS (2) interessa J2/Ethernet e l’isolamento. |

[Screening ripetuto e ostacoli per UUID](evidenze/continuation.json) · [Limiti e prove pregresse della sezione](../tx-spi-sda/README.md)

## Riproduzione

Dalla radice del repository, con KiCad CLI e Python pcbnew 10.0.7, Python 3 e Git, eseguire in una directory vuota. Il replay estrae le librerie, il checkpoint adottato e il selettore dai blob Git anche con checkout sparso. A ogni stadio ricarica il PCB salvato. Confronta inventario, preimmagini, regole, PCB, inversi, rapporti, Excellon e archivio CAM. In un runtime isolato, `KICAD_CLI` e `KICAD_PYTHON` indicano i wrapper locali e `CAD_REPLAY_ROOT` il percorso del replay al loro interno.

```bash
kit=hardware/phoenix-g1/migration-rk3562/review/section-peripherals/cs0-clock
bash "$kit/replay.sh" "$(mktemp -d)"
```

Il replay da directory vuota è terminato con esito positivo il 10 dicembre 2026 dalle 21:17:06 alle 21:18:22 UTC, **76 s (0,0211 h)**. Dal primo DRC del lotto alle 21:11:14 UTC alla fine del replay sono trascorsi **428 s (0,1189 h)**, inclusi sviluppo e controlli intermedi. L’archivio CAM riprodotto byte per byte ha SHA-256 `ed74b3b2c76b601b1fef1fe8ca7bd6610fbff850456caa5dcbd04b469046e77c`. [Tempi misurati](evidenze/tempo.json)
