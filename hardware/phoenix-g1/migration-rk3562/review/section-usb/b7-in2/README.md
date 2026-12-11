# SECTION-USB · ponte B7 su In2 e accesso B6 su F.Cu

**SOSPESO.** Il combinato verificato ripristina J1.B7–J1.A7 su In2, conserva J1.A6–U9.1 e passa da 122 a 121 firme DRC. Restano 286 aperture su 189 reti. Il coupon con J1.B6–J1.A6–U9.1 arriva a 285 aperture, ma il trasferimento della via CC2 toglie riferimento In4 a una pista che deve restare fissa. Il saldo del lotto è **1 unione topologica sul coupon respinto, 0 nuove chiusure ammissibili, 0 adottate**. Il PCB adottato C1612+R1503 resta a 287 aperture.

[Combinato verificato](combined/phy-joint.kicad_pcb) · [Coupon diagnostico compresso](diagnostic/phy-joint.kicad_pcb.gz) · [Risultati per stadio](summary.json) · [Partizioni, inventari e delta bidirezionali](evidence.zip)

## Presa in carico

Il registro operativo e la versione pubblicata in `origin/hardware` alla revisione `9c35f890bdf5bae5c0f55c2373ad8d5822e039ea` coincidono byte per byte, SHA-256 `85f9ffb2fee7a61cfc6db9ceb017642522136e0dffc582a55b9ac8597db4c77e`. La riga in lavorazione contiene la delega `ADAPT-1287249d48946f10`. Coda, branch e lock SECTION-USB e zona-sezione-USB concordano su phoenix-server, feature/section-usb e prenotazione `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. Lo SHA-256 di ciascun owner è `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. I due lavori concorrenti G9 e T9 iniziano rispettivamente a x31,75 e x29,10 mm. Il lock storico USB copre il lato connettore. La nota autorizza qui sul combinato privato i soli oggetti e giunti indicati. Le riserve adiacenti e le geometrie di J1, U9 e U6 sono fisse.

Il manifest C1612+R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB adottato è stato controllato nella storia Git e dopo estrazione dal padre della prenotazione. Il punto di partenza è il combinato di `8afe09879851d466ed1659da8ee21292aa5789d8`. La vecchia ipotesi prevedeva una PTH D+ presso B6. La prova presente usa una sola nuova PTH D− presso B7 e riutilizza la PTH di A7.

KiCad 10.0.7 ARM64, 2 CPU visibili, circa 9,3 GiB di RAM disponibili e 11 MiB liberi sul volume all'avvio. Ogni esecuzione usa un mount privato di tmpfs da 512 MiB. Controllati i lock di editor e i descrittori di scrittura visibili sul PCB sorgente e nella copia prima di ogni delta. La riposa è confinata a x4,29–9,16 e y16,34–21,21 mm, anche per l'ingombro dei nuovi oggetti. La keepout di J1 vale su F.Cu e termina a x5,630 mm. Il rame interessato più vicino sul fronte ne dista almeno 0,660 mm nel coupon. In1 e In4 seguono il refill ordinario. La revisione CAM del ramo precedente è conservata.

## Tagli e ripristini

A ogni stadio il confronto comprende tutte le isole dei pad per UUID, i conteggi DRC per rete, le firme per tipo, severità, UUID e XY e la copia con il selettore. I file `before.json` nell'archivio riportano le coordinate, gli oggetti presenti nella finestra, i record rimossi e la posa prevista prima di ogni intervento. Il delta cumulativo di D− è in `dm/delta.json`, quello del coupon in `delta.json`.

| Stadio dopo refill e ricarica | Aperture | Isole | Firme | Connessione verificata |
|---|---:|---:|---:|---|
| Adottato C1612+R1503 | 287 | 572 | 121 | Riferimento |
| Ingresso privato | 286 | 571 | 122 | J1.A6–U9.1 già chiusa |
| Taglio ENABLE → riposa B.Cu | 287 → 286 | 572 → 571 | 124 → 122 | U15.2 ritrova R1102.1 e U19.4 |
| Taglio CC1 → riposa B.Cu | 287 → 286 | 572 → 571 | 124 → 122 | J1.A5 e U9.4 ritrovano U6.2 |
| Taglio dei sei segmenti D− → ponte F.Cu/In2 | 287 → 286 | 572 → 571 | 122 → 121 | J1.B7 ritrova J1.A7 tramite le due PTH |
| Taglio CC2 → trasferimento | 287 → 286 | 572 → 571 | 123 → 121 | J1.B5 ritrova U9.5 e U6.1 |
| Aggiunta D+ su F.Cu, diagnostico | 285 | 570 | 121 | Sola unione nuova J1.B6–J1.A6–U9.1 |
| Inverso del coupon | 286 | 571 | 122 | Hash e gruppi di ingresso riprodotti |

Tutti gli stadi ripristinati superano 921 coppie pregresse e i quattro controlli USB. Durante il solo taglio D− si perde una coppia pregressa, J1.B7–J1.A7, e si verificano le altre 920. Prima della posa D+ si ritrovano tutte le 571 isole e scompare soltanto la firma della PTH A7 `5714d848-bd47-5f6e-8e60-edb1e958cd12`. U9.2 e U1.AF26 restano separati da A7/B7, U1.AF27 dal gruppo D+. U9.3, U9.8 e C1105.2 restano nel gruppo di massa. Nessun componente o vincolo meccanico cambia.

## Misure sui Gerber ed Excellon

| Misura nominale | Combinato D− | Coupon con D+ |
|---|---:|---:|
| Pista del ponte D−, esclusi barilotti e raccordo preesistente ad A7 | 2,522972 mm | 2,522972 mm |
| Pista D+ fra B6 e A6, limite 1,755 mm | — | 1,752655 mm |
| D+ verso corona CC2 / raccordo F.Cu B7, soglia 205 µm | — | 207,217 / 207,261 µm |
| Minimo rame estraneo, inclusi i piani | 200,500 µm | 200,500 µm |
| Minimo foro–land estraneo, soglia 250 µm | 361,330 µm | 345,000 µm |
| Area scoperta sotto i nuovi tratti fuori dagli antipad terminali | 0 µm² | 0 µm² |
| Perdita aggiuntiva sotto piste fisse | 0 µm² | circa 14.518,225 µm² su In4 |

La PTH B7 è a (7,050; 19,435) mm. Quella di A7 resta a (8,635; 20,260) mm. Entrambe sono Ø0,450/0,200 mm, anello nominale 125 µm. Un disassamento radiale ipotetico di 25 µm lascerebbe 100 µm. La PTH CC2 conserva centro (7,050; 20,550) nel combinato D− e passa a (7,145; 20,560) nel diagnostico. L'Excellon conferma il solo colpo B7 nel primo caso, più il trasferimento CC2 nel secondo. NPTH identico, asole comprese. I minimi per strato e i contorni dei colpi sono nei risultati. [Gerber e fori A/B del combinato](dm-artwork.zip) · [Gerber e fori A/B del diagnostico](artwork.zip)

Lo screening dei ritorni considera 5.124 piste fisse su In1 e 3.069 su In4 nel combinato D−, 5.123 e 3.068 nel coupon. Il vuoto di 2.265,841 µm² presso il primo tratto CC1 appartiene all'antipad della propria PTH di terminazione a (9,300; 17,000), verificato con refill isolato. Due residui numerici inferiori a 0,005 µm² su LCD_RESET_N hanno perdita esattamente nulla integrando le sezioni Gerber nei rettangoli che contengono le intere piste.

Nel coupon il refill presso la nuova CC2 sottrae riferimento sotto il segmento B.Cu fisso `57ae9e72-b30f-5fe9-9384-09758f94edc5`, da (7,200; 20,550) a (8,630; 19,120). L'intersezione dei poligoni misura 14.518,225 µm². Un controllo indipendente integra un quadrato interno di 20 × 20 µm centrato a (7,440; 20,310) mm. Vi erano 400 µm² di piano sotto la pista, tutti persi. Questa perdita impedisce l'accettazione anche variando la spezzata D+ e conservando il centro CC2 prescritto.

## Alternative nello stesso corridoio

- **Conservare il centro CC2 di ingresso.** Liberato il vecchio ponte, rimangono 0,571304 mm fra lo spigolo del land B7 e la corona CC2. La pista e i due distacchi richiedono 0,600 mm. Ogni percorso tra i due punti prescritti attraversa la retta passante per lo spigolo B7 e il centro CC2. Per superare le estremità del varco, la lunghezza minima è rispettivamente 2,126658 o 2,798458 mm. Entrambe eccedono 1,755 mm.
- **Cercare un altro centro CC2 conservando i giunti.** Il confronto sui Gerber copre il rettangolo continuo dei centri compatibili con la finestra, la corona e la keepout. Per ciascun sottorettangolo usa la distanza al centro più il semidiagonale come limite conservativo. Con D+ prescritto tutte le 85 celle terminali sono escluse. Rilassando l'intera spezzata D+ entro il budget e mantenendo i giunti e i due raccordi diretti di CC2, sono escluse tutte le 121 celle terminali. I vincoli usati sono il rame estraneo, il varco B7–CC2 e punti già riferiti su due piste CC2 fisse. Il calcolo usa un raggio interno prudente di 0,424 mm per il vuoto della PTH. Questa verifica geometrica riguarda i raccordi diretti e le altre ripose prescritte nel registro. [Calcolo](corridor.py) · [Limiti e partizione della finestra](corridor-screen.json)

## Classificazione dei gruppi della sezione

Il DRC del padre adottato censisce 34 aperture USB dedicate, quello del combinato D− ne censisce 33 e quello del coupon respinto 32. Le partizioni includono tutte le reti e proteggono anche le interfacce sui rail. Per le 45 reti dedicate l'archivio elenca anche pin, UUID, XY, isole e oggetti nella finestra. Nel combinato verificato sono aperte 23 reti dedicate. Solo USB_DP porta due isole nella finestra. USB_DM, USB_RX1_P/N e USB_TX1_P/N ne portano una ciascuna. Le altre 17 reti aperte non vi portano alcuna isola. Il coupon con D+ lascia una sola isola locale su ciascuna delle sei reti.

| Gruppo | Stato rispetto al combinato D− |
|---|---|
| CC1/2, orientamento, protezioni, VBUS locale, schermo, controllo corrente/mux | Verificati i gruppi di pad e i quattro controlli del selettore. ENABLE e CC1 ripristinati, CC2 nella propria sede. |
| D− locale, D+ locale e lato SoC | Verificati B7–A7 e A6–U9.1. B6–A6 bloccato dal ritorno CC2. Da A7 resta da raggiungere U9.2 a x10,60 mm, oltre il limite x9,16 mm. U1.AF26/27 sono nel fanout riservato. |
| TX1 / TX2 lato J1 | Quattro aperture per coppia. I lanci A2/A3 incontrano VBUS_RAW, le uscite U7 verso C601/C602 incontrano CC1/2. U8 e C603/C604 sono fuori finestra, il lancio da U8 incontra CC_OUT1_N. La variante posteriore resta nella revisione separata. |
| RX1 / RX2 | Quattro aperture per coppia. J1.B11/B10–U7–U6.15/14 richiede i lanci oltre VBUS_RAW. J1.A11/A10–U8–U6.19/18 incontra +3V3_AON. Clamp e mux sono fuori finestra. |
| TX lato mux e SS lato SoC | Quattro aperture per gruppo. C601–C604 richiedono transizioni appaiate verso U6.16/17/20/21. U6.6/7/9/10 e le sfere AD26/27 e AB26/27 richiedono l'escape U1 e coordinamento con STACK. |
| SOC_VBUS_DET, bypass USB_AVDD e interfacce rail | Verificati partitore e banchi locali. Tre aperture alle sfere 1P14, 1L14, 1M15, oltre il confine PWR/U1. VDDA_0V9 e VCCA_1V8 restano alle rispettive interfacce. |
| ADDON_USB_DP/DM | Due aperture. J3.19/21 e U1.AE27/26 ricadono nelle riserve IO e U1. |

## Riproduzione

Dalla radice del worktree, con il runtime KiCad indicato e i namespace utente disponibili, i comandi ripetono gli undici stadi inclusi i tagli, la calibrazione degli antipad, i confronti byte per byte e le verifiche geometriche indipendenti.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/b7-in2/replay.sh
python3 -B hardware/phoenix-g1/migration-rk3562/review/section-usb/b7-in2/corridor.py
```

| PCB | SHA-256 del file KiCad |
|---|---|
| C1612+R1503 adottato | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| Ingresso privato e inverso del coupon | `b1eb3fdfd22d4072c1141d955f05809c525d3182e1b3ca16efc3cc540fc37ddc` |
| Combinato verificato D− | `2f27eb913068ec10514b6aa940fa704cc9379f373399719d7641f4b34d7417c3` |
| Coupon B6–A6 respinto | `94f8dc0f97faa0add9b27c2f64da7b22f9213512eacbb8b7108064a3b010eb14` |

Il replay di riscontro in una seconda directory privata ha riprodotto byte per byte il PCB D−, il coupon compresso, i file di progetto, i delta, i risultati numerici e i due archivi Gerber/Excellon. Il ricalcolo separato del corridoio ha riprodotto il risultato geometrico. Tempo CAD trascorso osservato l’11 dicembre 2026 dalle 01:44:42 alle 02:04:53 UTC, 20 min 11 s (0.3364 h). Comprende generazione, diagnostica e replay. Impedenza USB, tolleranze CAM combinate, risposta ESD e funzionamento fisico restano da qualificare.
