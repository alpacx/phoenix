# SECTION-USB · J1.A6–U9.1

**SOSPESO per la sezione completa.** Il combinato privato chiude un collegamento USB_DP da J1.A6 alla protezione U9.1. Dopo il ripristino di USB_CC2 rimangono 284 aperture su 189 reti. Il saldo del lotto è **una nuova chiusura su copia e zero sull’adottato**. Delle 45 reti dedicate, 22 hanno tutti i pad connessi. Le altre 23 contano 29 aperture USB-C e due add-on.

## Presa in carico

La riga SECTION-USB in lavorazione identifica phoenix-server, feature/section-usb, la nota ADAPT-ac11d183160fa9d9 e la consegna bbabc478434cb6563a5a6342c8d71d3eb0042a52. Il registro del worktree operativo e il blob di origin/hardware a 20b881fc93226ba78a64094d6f4b8b5b31c44e3b hanno SHA-256 `66b35c3b49f413ce2030e37d1c7b3674d587fd279c18e76d261f0e2fa1ae23c5`. I due owner dei lock SECTION-USB e zona-sezione-USB identificano questo worktree e il padre di prenotazione f05e79f160033bfa8e4c2653f5d75797ff6f0c64. SHA di ciascun owner `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. Il manifest C1612+R1503 ha SHA `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`.

L'intera finestra x6,94–10,72 e y15,81–20,66 mm è compresa nella delega per la copia privata. Le altre righe attive riguardano U2.G9 a x31,75–34,60 y4,90–7,10 e U2.T9 a x29,10–32,75 y9,90–12,65 mm. Alla presa in carico erano visibili 2 CPU, 9.500 MiB di RAM disponibile, 199 MiB di disco e zero processi CAD. Ogni esecuzione usa una directory privata appena creata. Prima di ogni delta il replay controlla i lock di editor e i descrittori di scrittura visibili sull'inode sorgente, salva UUID, reti, XY, ingombri e piano delle modifiche. I quattro inventari contano rispettivamente 83, 81, 85 e 94 oggetti. Le uniche modifiche sui piani In1/In4 sono il refill ordinario di KiCad.

La prova storica del barilotto B6 investiva la via CC2 `4b352c41-58d4-4276-a34f-6cade39070fc` a (7,050, 20,550) mm. Qui quel foro rimane nella propria sede e il nuovo lancio parte da A6. Nel padre, al sito A6, la vecchia diagonale CC2 passava a 70,711 µm dal centro del foro previsto. Con i due raggi di rame l'interferenza era 254,289 µm. Il combinato e la revisione CAM del precedente lotto TX2 restano separati. F3/K3 appartengono alla sezione MEMORY. [Prova storica](../../../experiments/phy-power-parallel/usb-dp-b6-physical-barriers.json)

## Rimozione, ripristino e chiusura

1. **Taglio CC2 su B.Cu.** Rimossi `91b792df-6f39-409d-9c58-8d573b6e17a1`, dalla PTH (7,050, 20,550) a (8,200, 20,550), e `f32ab76b-213c-40d4-855f-fba2ebf53215`, da lì al giunto (9,600, 19,150). Entrambi larghi 0,200 mm. Il confronto di tutte le partizioni mostra due sole relazioni temporaneamente perse, J1.B5–U9.5 e J1.B5–U6.1. U9.5 e U6.1 restano uniti. Compaiono una firma track_dangling sul giunto `39a1babf-5dd2-4d91-8349-1e7e0d4e2b93` e una via_dangling sulla PTH CC2.
2. **Riposa CC2.** Quattro piste B.Cu da 0,200 mm raggiungono il giunto passando per (7,200, 20,550), (8,630, 19,120) e (9,570, 19,120). Lunghezza d'asse da 3,129899 a 3,154752 mm. Il refill e la ricarica confermano il ripristino di J1.B5–U9.5–U6.1, di tutte le partizioni del padre e delle sue 122 firme prima della posa D+.
3. **Ramo D+.** Il pad J1.A6 `e005e388-05d5-4f12-af42-9fa1f04fbf49` a (7,940, 19,500) e il pad U9.1 `7f5056ce-de80-4aeb-ab5e-dbc59af122f1` a (10,600, 16,000) raggiungono su F.Cu le due nuove PTH Ø0,450/0,200 mm a (8,970, 19,680) e (8,650, 16,050). I cinque tratti In2.Cu passano per (9,500, 19,680), (10,350, 18,830), (10,350, 17,200) e (9,200, 16,050). Tutte le piste D+ sono da 0,200 mm. J1.B6 e U1.AF27 rimangono su due isole distinte. J1.A7 e J1.B7 mantengono il ponte D−. I rami GND U9.3/8 raggiungono la via preesistente `d62fbb5c-90e0-4f82-9c16-943a0a3b7cd7` a (13,800, 17,750).
4. **Inversione.** Dal combinato si tolgono i 13 oggetti aggiunti e si rimettono i due record originari per UUID. Il refill e la ricarica restituiscono l'intero SHA-256 del padre.

| Stadio | Isole di pad | Aperture / reti | Firme DRC | SHA-256 PCB |
|---|---:|---:|---:|---|
| Adottato C1612+R1503 | 572 | 287 / 189 | 121 | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| A · combinato PG su In3 | 570 | 285 / 189 | 122 | `7940516568b3248d81f84fe97901ffd67e1a0c53a3350094b713c4d834fc7832` |
| Taglio CC2 | 571 | 286 / 190 | 124 | `622edd2408edc516aee35b94af0eeb807aa2db272bd4ae85f8086f4db78dec46` |
| CC2 ripristinata | 570 | 285 / 189 | 122 | `9b9e0339cbc22d9b8b9e793234fc8269fe28e32dac57b9860893d0f21a729573` |
| B · CC2 e D+ | 569 | 284 / 189 | 122 | `d074092032288a0becdd1c3b67db321b77ecec3a83c7b59b27cd05cdba8eb07b` |
| Inverso B → A | 570 | 285 / 189 | 122 | `7940516568b3248d81f84fe97901ffd67e1a0c53a3350094b713c4d834fc7832` |

Ogni stadio supera le 921 coppie pregresse e i quattro controlli sull'overlay del selettore USB. Il confronto A/B verifica tutte le partizioni per UUID e le firme DRC per tipo, severità, UUID e XY, sia dopo refill sia alla ricarica. Le due unioni TX2 U8.1–C603.2 e U8.2–C604.2 e l'avviso sulla via RX2_N a (11,900, 24,200) precedono questo lotto. B ha quindi tre aperture in meno dell'adottato, di cui una realizzata qui.

## Fabbricazione e ritorni

| Misura sui file esportati | B | Requisito |
|---|---:|---:|
| Lunghezza d'asse D+ esclusi i barilotti | 8,534678 mm | ≤8,550 mm |
| Corona D+ lato A6 – CC2, su B.Cu | 235 µm | ≥230 µm |
| CC2 – corona VBUS_RAW a (9,000, 18,500), su B.Cu | 220 µm | ≥215 µm |
| Rame aggiunto – rame estraneo, minimo su sei strati | 200 µm sul lancio F.Cu di U9.1 presso +3V3_AON | ≥200 µm |
| Foro – land estraneo, minimo nelle due direzioni | 377,353 µm lato A6 | ≥250 µm |
| Corona – piano GND, entrambe le PTH | 200,500 µm | ≥200 µm |
| Riferimento scoperto fuori dagli antipad terminali | 0 µm² su In1 per D+ e su In4 per CC2 | 0 µm² |
| Perdita aggiuntiva sotto 5.117 piste fisse riferite a In1 e 3.028 a In4 | 0 µm² | 0 µm² |

Le misure comprendono l'intera larghezza e le calotte. Le proiezioni unite sui piani incontrano 271.616,425 µm² di vuoto per D+ e 106.098,640 µm² per CC2, interamente nelle aperture terminali. Le sagome degli antipad sono state esportate anche con le sole tre PTH e un ancoraggio GND per distinguere il vuoto proprio da quello del rame circostante. In Excellon compaiono solo i due nuovi colpi PTH Ø0,200 mm. L'NPTH coincide dopo normalizzazione della data. L'anello nominale è 125 µm, con 100 µm residui per 25 µm di solo disassamento ipotetico. Il rame modificato mantiene almeno 1,320 mm dal bordo destro della keepout J1. I footprint conservano i record del padre. Restano da qualificare impedenza e simmetria della coppia completa, risposta ESD e tolleranze CAM. Il tratto da U9.1 ha margine nullo rispetto alla soglia nominale rame–rame del lotto.

## Gruppi residui e altri percorsi esaminati

Sul combinato sono stati confrontati tutti i gruppi di pad con gli oggetti connessi visibili nella finestra. Per le isole con più terminali locali sono state provate anche congiungenti da 0,200 mm sui Gerber, senza aggiungere rame al PCB. La corda In2 diretta tra le nuove PTH attraversa la dorsale VBUS_RAW. Il percorso a cinque tratti consegnato la evita.

| Gruppo | Aperture su B | Stato e causa nel perimetro |
|---|---:|---|
| CC1/2, orientamento, selettore, protezione, schermo, comando e alimentazione locale | 0 su 22 reti dedicate | Verificati tutti i gruppi, inclusi VBUS_RAW, VBUS_PROTECTED e USB_SHIELD. I relativi UUID sono in verified-closed.json nell'archivio. |
| USB_DP e USB_DM | 4 | A6–U9.1 e A7–B7 verificati. La congiungente B6–A6 interseca il ponte DM, B6 è fuori finestra. A7–U9.2 interseca CC1 su F.Cu. Le due uscite U1.AF26/27 appartengono al fanout SoC. |
| USB_TX1_P/N | 4 | I passaggi J1.A2/A3–U7.1/2 attraversano VBUS_RAW su F.Cu. U7.1–C601.2 attraversa CC1 e U7.2–C602.2 incontra CC2 frontale. Le piste frontali interessate sono fisse per questa delega. |
| USB_RX1_P/N e USB_RX2_P/N | 8 | Le tre isole di ciascuna rete, rispettivamente J1.B11/B10–U7.4/5–U6.15/14 e J1.A11/A10–U8.4/5–U6.19/18, hanno zero oggetti connessi nella finestra. L'accesso U8.5 alla corona RX2_N del padre è preservato. |
| USB_TX2_P/N | 2 | U8.1–C603.2 e U8.2–C604.2 verificati. Per raggiungere J1.B2/B3 serve il corridoio J1/U8 esterno. |
| MUX_TX1/2_P/N | 4 | Dei gruppi dei condensatori e dei pad U6.17/16/21/20, solo C601.1 interseca la finestra con il proprio land. Nessun gruppo di arrivo U6 ha accesso locale. |
| SOC_USB_TX/RX_P/N | 4 | U6.6/7/9/10 e U1.AD26/27, AB26/27 sono esterni. Servono entrambi gli accessi mux/SoC. |
| SOC_VBUS_DET e USB_AVDD_0V9/1V8 | 3 | Verificati partitore e gruppi di bypass. Le prese U1.1P14, 1L14 e 1M15 e i relativi gruppi di alimentazione restano esterni. |
| ADDON_USB_DM/DP | 2 | J3.21/19 e U1.AE26/27 richiedono le riserve IO e U1. |

La nota di riapertura ammette una sola unione, i soli due segmenti mobili B.Cu e i due fori D+ quotati. Gli ulteriori collegamenti locali richiedono altri pad, rame o finestre. Il combinato consegnato comprende il delta CC2 necessario alla chiusura D+.

## Riproduzione

Dalla radice del worktree, con il runtime KiCad 10.0.7 ARM64 del server, eseguire in una nuova directory privata tramite il comando seguente.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/a6-u9/replay.sh
```

[PCB combinato](combined/phy-joint.kicad_pcb) · [Misure per stadio e per oggetto](summary.json) · [Inventari pre-delta, partizioni, firme e delta diretti/inversi](evidence.zip) · [Gerber ed Excellon A/B](artwork.zip) · [Replay](replay.sh)

Il replay finale in directory nuova ha riprodotto byte per byte il PCB combinato, le misure e i due archivi. Tempo CAD osservato dalla verifica delle risorse alle 23:55:48 UTC del 10 dicembre 2026 alla conclusione del replay alle 00:04:14 UTC dell’11 dicembre, **8 min 26 s (0,141 ore)**.
