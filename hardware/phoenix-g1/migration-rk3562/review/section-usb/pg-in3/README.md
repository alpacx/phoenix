# SECTION-USB · riferimento della dorsale VBUS a sud della presa R601.1

**SOSPESO per il corridoio USB completo.** La riposa di SYS_3V3_PG recupera 1,398408 mm² di GND su In1 sotto la dorsale VBUS_PROTECTED. Sulla sagoma completa rimangono scoperti 0,019705 mm², tutti nell’antipad della presa VBUS. U17.4, TP14.1 e R1301.1 tornano sulla stessa isola. Il saldo del lotto è zero nuove chiusure su copia e zero sull’adottato.

## Mandato e ingressi

La nota ADAPT-f0aebbf14e843b0a della riga SECTION-USB coincide nel registro operativo e in `origin/hardware` a `56ab0177f4266812ee143abcae9b4bafc357f236`. SHA-256 del registro `13fecb202ffa448b81ed8b617828bc37f5d65e88f04973267e08a1b83fd91e84`. Entrambi i lock, SECTION-USB e zona-sezione-USB, riportano phoenix-server, feature/section-usb e il padre di prenotazione `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. SHA-256 dei due owner `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. Manifest C1612 + R1503 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`.

Il PCB A è il combinato RX2 di `1d12a4ea9b155084db21ba9dd26a619e4e094edf`. Quel lotto aveva riposato VBUS su In2 e lasciato PG su In1, compresa la diagonale `9fcdb703-73ac-48e8-8afa-d99407b4dfa4` che incrocia VBUS a (12,500, 30,500) mm. Qui si muove la sola PG fra due PTH esistenti. Le altre due righe in lavorazione sono esterne alla finestra USB, U2.G9 a x31,75–34,60 y4,90–7,10 e U2.T9 a x29,10–32,75 y9,90–12,65 mm. Il trasferimento UART/IO e la sospensione MEMORY lasciano le relative riserve ai rispettivi lotti. I risultati F3 e K3 e la revisione CAM rimangono distinti.

Alla presa in carico erano disponibili 2 CPU, circa 9,3 GiB di RAM e 208 MiB di disco. Nessun processo KiCad attivo al primo controllo. Ogni esecuzione usa una directory privata nuova. Prima di ogni delta si controllano lock editor e descrittori di scrittura visibili sull’inode sorgente e si salvano identità, reti, XY, ingombri e piano delle rimozioni/inserzioni. L’archivio contiene 240 oggetti nell’inventario pre-taglio, compresi gli ancoraggi aggiunti esplicitamente.

## Delta di rame e diagnosi del taglio

La sola rimozione interessa 47 segmenti PG da 0,200 mm su In1. La PTH ovest a (11,300, 31,900) mm ha UUID `58e6a443-6912-442c-ad41-f5c078b9cf11`. La PTH est a (17,700, 29,750) mm ha UUID `29393d5d-b25b-44a8-b1e2-3be0f494d0a3`. L’inviluppo KiCad complessivo del rame rimosso e inserito, comprese le calotte, è x11,200000–17,800001 y27,100000–32,000001 mm, interno alla riserva x11,19–17,81 y27,09–32,01.

Fra le due PTH i sei tratti In3 da 0,200 mm passano in sequenza per (11,300, 31,500), (13,000, 29,800), (14,600, 29,800), (14,950, 30,150) e (17,300, 30,150) mm. Il taglio isola R1301.1 a (17,490, 30,500) dal gruppo U17.4 a (12,600, 31,250) e TP14.1 a (10,347373, 32,449999). Perde temporaneamente le due relazioni R1301.1–U17.4 e R1301.1–TP14.1. Solo la prima fa parte delle 921 regressioni. Il nuovo raccordo ripristina entrambe e riassorbe l’unica firma temporanea, `via_dangling` sulla PTH est. Il confronto integrale delle partizioni di pad esclude altre separazioni o fusioni.

| Stadio | Isole di pad | Aperture / reti | Firme DRC | SHA-256 del PCB |
|---|---:|---:|---:|---|
| Adottato C1612 + R1503 | 572 | 287 / 189 | 121 | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| A · combinato RX2 | 570 | 285 / 189 | 122 | `568fb0a7b39322d8e5b26848aa5eb3ea0c861fd279352bd9aefe4677fcd39c78` |
| Taglio diagnostico | 571 | 286 / 190 | 123 | `05e67b450658160d85a8606e9b8e35a37314b7c823bd0f66786886308b1e6c38` |
| B · PG su In3 | 570 | 285 / 189 | 122 | `7940516568b3248d81f84fe97901ffd67e1a0c53a3350094b713c4d834fc7832` |
| Inverso B → A | 570 | 285 / 189 | 122 | `568fb0a7b39322d8e5b26848aa5eb3ea0c861fd279352bd9aefe4677fcd39c78` |

A e B passano direttamente tutte le 921 coppie. Sull’overlay del selettore passano le 921 coppie e i quattro controlli USB. Il DRC dopo refill ordinario e il DRC alla ricarica coincidono per tipo, severità, UUID e XY. L’avviso RX2_N a (11,900, 24,200) mm è già su A. I 15 pad VBUS comprendono R601.1, C605.1, C1101.1, C1201.1, C1902.1, U6.30, U11.1/3, U15.3/4 e U24.4/5/6/7/8. Restano uniti in ogni stadio. U8.5 raggiunge la corona RX2_N su F.Cu, U8.3 e U8.8 mantengono le rispettive vie GND.

## Gerber, rame e foratura

Le sei uscite rame per A e B sono state confrontate con le piste ricaricate. Il riferimento GND viene ricostruito dai contorni dei Gerber. Le sagome a larghezza intera comprendono le estremità arrotondate, poligonizzate con errore esterno KiCad di 50 nm. Per esentare un antipad si verifica che il contorno del vuoto appartenga alla singola PTH.

| Misura nominale | A | B | Limite del lotto |
|---|---:|---:|---|
| VBUS su In2, area priva di riferimento In1 | 1,418112 mm² | 0,019705 mm² | Recupero ≥1,390 mm² |
| Di cui fuori dall’antipad della presa (13,200, 25,000) | 1,398408 mm² | 0 mm² | ≤0,010 mm² |
| Di cui dentro l’antipad | 0,019705 mm² | 0,019705 mm² | Misura separata |
| Lunghezza d’asse PG fra le PTH | 10,193860 mm | 7,814823 mm | ≤7,820 mm |
| PG su In3 verso la corona GND a (13,800, 30,500) | — | 0,300000 mm | Nominale 0,300 mm |
| PG su In3 priva di riferimento In4 fuori dai due antipad | — | 0 mm² | 0 mm² |

Il segmento VBUS misurato è `ed604269-cde4-5694-95f2-4d1aca431c77`, largo 1,500 mm, da (12,500, 25,950) a (12,500, 36,000). La presa è `13b3d7d3-d2f9-432c-adc7-5b58f053fd28`. Il minimo distacco della nuova PG da rame estraneo su In3 è 300 µm presso la corona GND Ø0,600 mm, UUID `bcf77bc5-e0fb-4d6a-a6bb-5dfdbca344c1`. Dal bordo del foro GND Ø0,300 mm alla nuova pista PG restano 450 µm, minimo su tutte le forature estranee. I due antipad PG su In4 contengono rispettivamente 0,101489 e 0,100294 mm² di pista senza riferimento. Perdita aggiuntiva nulla sotto 5.117 piste fisse riferite a In1 e 3.024 riferite a In4. I file Excellon PTH e NPTH coincidono byte per byte dopo la sola normalizzazione dei timestamp. Le PTH PG esistenti Ø0,450/0,200 mm hanno 125 µm di anello nominale. Portata della dorsale, tolleranze CAM e prestazioni del canale restano da qualificare.

## Classificazione dei gruppi

L’inventario comprende 45 reti dedicate. Ventidue conservano la continuità fra tutti i pad. Le 23 reti aperte totalizzano 30 aperture USB-C e due add-on su A e B. Per ogni isola è stato confrontato l’ingombro di tutto il rame connesso con la finestra PG, su tutti gli strati. **Nessuna isola delle 23 reti interseca la finestra**, neppure con una pista o una corona già connessa. Questa verifica esclude anche il riuso di un accesso fisso per una chiusura ulteriore nel perimetro concesso.

| Gruppo | Stato su B e causa delle aperture residue | Aperture |
|---|---|---:|
| PG, VBUS, CC1/2, selettore, orientamento, protezioni, schermo e ritorni USB locali | Verificati. Ripristinati i tre pad PG e le due PTH. Partizioni dedicate e ritorni locali conservati. | 0 dedicate |
| USB_RX2_N/P | Verificato U8.5–corona F.Cu. Bloccati i rami da J1.A10/A11 e U8.5/4 a U6.18/19, tutti esterni. | 4 |
| USB_TX2_P/N | Verificate U8.1–C603.2 e U8.2–C604.2. Bloccati i due rami da J1.B2/B3 alle rispettive isole posteriori. | 2 |
| USB_TX1_P/N, USB_RX1_P/N | Bloccati i gruppi J1.A2/A3–U7.1/2–C601.2/C602.2 e J1.B10/B11–U7.5/4–U6.14/15. Richiedono il corridoio J1/U7. | 8 |
| MUX_TX1/2_P/N | Bloccati i quattro raccordi C601–C604 lato mux verso U6.17/16/21/20, esterni. | 4 |
| USB_DM/DP | Conservato DM J1.A7–B7. Bloccati il ramo DM di U9.2, i gruppi DP J1.B6/A6 e U9.1 e gli escape U1.AF26/27. | 5 |
| SOC_USB_TX/RX_P/N | Bloccati i quattro raccordi U6.6/7/9/10 verso U1.AD26/27 e AB26/27. Richiedono l’escape SoC. | 4 |
| SOC_VBUS_DET, USB_AVDD_0V9/1V8 | Conservati il partitore e i gruppi dei bypass. Bloccati gli accessi a U1.1P14, 1L14 e 1M15. | 3 |
| ADDON_USB_DM/DP | Bloccati i due raccordi J3.21/19 verso U1.AE26/27, nelle interfacce IO e U1. | 2 |

Le sole due unioni fra pad rispetto all’adottato sono quelle TX2 ereditate dal lotto U8 già in revisione CAM. La riposa corrente migliora il riferimento a conteggio invariato. Il percorso F3 senza via U3 appartiene alla sezione MEMORY.

## Riproduzione

Dalla radice del worktree, con il runtime KiCad 10.0.7 ARM64 del server, eseguire il replay in una nuova directory privata.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/pg-in3/replay.sh
```

Il replay finale in directory nuova ha riprodotto byte per byte il PCB B, le misure e i due archivi. L’inverso applicato a B e ricaricato dopo refill restituisce lo SHA-256 integrale di A. Tempo CAD osservato il 10 dicembre 2026 dalle 23:42:32 alle 23:50:13 UTC, 7 min 41 s (0,128 ore CAD).

[PCB combinato](combined/phy-joint.kicad_pcb) · [Misure per stadio](summary.json) · [Inventari pre-delta, partizioni, firme e record diretti/inversi](evidence.zip) · [Gerber ed Excellon A/B](artwork.zip) · [Replay](replay.sh)
