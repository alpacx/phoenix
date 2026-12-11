# SECTION-USB · ritorno comune di U9 e C1105

**SOSPESO.** Il lotto riguarda il collo di massa su F.Cu fra U9.8 e la PTH presso C1105.2. I due pin del clamp, il condensatore e i piani tornano nello stesso gruppo. Saldo del lotto sulla copia **0 nuove chiusure**. Il vantaggio cumulativo sul checkpoint adottato è la chiusura pregressa J1.A6–U9.1. Saldo adottato in questa sessione **0**. [PCB combinato](combined/phy-joint.kicad_pcb) · [Misure per stadio](summary.json)

## Presa in carico e perimetro

Registro operativo identico a `origin/hardware` alla revisione `9a09acd6bcc978f3ec525cf9b584c369c8c2a958`, SHA-256 del registro `3879e4012df93fe65e82568d8d75fcc035f85801d9c57e792a66ec29f170d6c7`. La riga in lavorazione contiene la delega ADAPT-46b7494752f5df7f. La coda indica SECTION-USB, i due owner SECTION-USB e zona-sezione-USB indicano phoenix-server, lo stesso worktree e il padre `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. SHA-256 di ciascun owner `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. Gli altri lotti in lavorazione, U2.G9 e U2.T9, iniziano rispettivamente a x31,75 e x29,10 mm. Il lock storico USB copre il lato connettore. La nota concede su copia la sola riposa locale elencata sotto. Rimangono in capo ai titolari i connettori, le vie, le uscite mux, IO/U1, MEMORY, PWR e STACK.

Il manifest C1612+R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB adottato corrisponde al manifest nel padre di prenotazione, in HEAD e in origin/hardware. La prova inizia dal [combinato a6718cb4](../dm-a7-bordo/README.md). Il precedente studio ESD `fbcc430a` era in sola lettura. La riposa storica di U9 aveva traslato il componente e conservato il collo da 0,200 mm. La presente ipotesi cambia la larghezza e il tracciato del solo ritorno.

Prima del taglio sono stati controllati i lock di sezione, i processi CAD visibili, il file PCB sorgente e la disponibilità dell'intera finestra x11,19–14,01 e y16,79–17,96 mm su F.Cu. Il replay usa KiCad 10.0.7 ARM64, 2 CPU visibili e una nuova directory privata con tmpfs da 512 MiB. All'avvio risultavano 9,3 GiB di RAM disponibili e circa 21 MiB liberi sul volume di consegna. A ogni delta si verifica l'assenza di lock di editor e descrittori di scrittura visibili sull'inode sorgente e si registra l'inventario XY/UUID prima della modifica. Gli oggetti fissi possono attraversare la finestra. Il confronto integrale del PCB controlla il perimetro effettivo della modifica. [Inventari e delta bidirezionale](evidence.zip)

## Rimozione e ripristino

Cinque segmenti GND F.Cu da 0,200 mm rimossi sul coupon di taglio. Coordinate di asse in mm.

| UUID | Da | A |
|---|---|---|
| `778dc429-f6c5-5ca4-aa71-730186656999` | 11,400 / 17,100 | 12,000 / 17,000 |
| `01b69d23-3c32-41e4-9a96-bb01bd86077f` | 12,000 / 17,000 | 12,750 / 17,750 |
| `43034247-3b01-496a-ac9b-1c778d5b1a53` | 12,750 / 17,750 | 13,800 / 17,750 |
| `4c861d52-c6b7-40cb-ba26-9c70562b8b38` | 13,000 / 17,750 | 13,800 / 17,750 |
| `8638e551-592d-4c27-98bb-d1be890d9ea3` | 13,000 / 17,730 | 13,000 / 17,750 |

Il ponte U9.3–U9.8 `cd8627a9-1149-5121-8f5f-d25fbb138e05` resta continuo. La riposa parte da U9.8, passa per (11,850; 17,100) e (12,980; 17,750) all'interno del land C1105.2, e raggiunge la PTH `d62fbb5c-90e0-4f82-9c16-943a0a3b7cd7` a (13,800; 17,750). I tre nuovi segmenti hanno larghezza uniforme di 0,400 mm. Il delta JSON riporta i record KiCad completi in entrambi i sensi. Gli inventari prima del taglio, del ripristino e dell'inverso includono i vicini entro la finestra.

## Continuità dopo refill e ricarica

| Stadio | Aperture / reti | Isole di pad | Firme DRC | Gruppi locali |
|---|---:|---:|---:|---|
| C1612+R1503 adottato, riferimento | 287 / 189 | 572 | 121 | J1.A6–U9.1 aperto |
| Combinato di ingresso | 286 / 189 | 571 | 122 | U9.3/8 e C1105.2 raggiungono PTH e piani |
| Cinque segmenti rimossi | 288 / 189 | 573 | 122 | Ponte U9.3/8 e land C1105.2 su due isole distinte dal gruppo GND principale |
| Combinato riposato | 286 / 189 | 571 | 122 | Ripristinate entrambe le connessioni GND |
| Delta inverso | 286 / 189 | 571 | 122 | Identico al combinato di ingresso |

Le partizioni di **tutti** i pad sono confrontate per UUID, comprese le isole delle reti adiacenti. Le firme includono tipo, severità, UUID e XY. J1.A6–U9.1 e J1.A7/B7–corona D− sono continui a ogni stadio. U9.2 resta separato da J1.A7/B7. Il combinato conserva anche la firma via_dangling ereditata sulla PTH D−. [Partizioni, aperture per rete e firme](evidence.zip)

## Classificazione della sezione

| Gruppo | Aperture adottato → combinato | Esito e ostacolo |
|---|---:|---|
| CC1/2, orientamento, controllo mux/corrente, protezioni, VBUS locale e schermo | 0 → 0 | Verificati i gruppi di pad, inclusi A5–U9.4–U6.2, B5–U9.5–U6.1, VBUS_RAW (13 pad) e VBUS_PROTECTED (15). Ripristinato il ritorno comune di U9. |
| D+ e D− | 5 → 4 | Verificati A6–U9.1 e A7/B7–PTH D−. Il ramo D− verso U9.2 incontra la corona D+ e la retta B6–A6 incontra il ponte D−. Entrambi richiedono accesso oltre la finestra. AF27/26 richiedono l'escape U1. |
| TX1 lato J1 | 4 → 4 | Bloccati i lanci J1.A2/A3 da VBUS_RAW e le uscite U7.1/2 verso C601/602.2 da CC1/2. |
| TX2 lato J1 | 4 → 4 | J1.B2/B3, U8.1/2 e C603/604.2 fuori finestra. Il lancio dal clamp incontra CC_OUT1_N. La variante U8 sul retro ha revisione separata. |
| RX1 e RX2 | 8 → 8 | J1.B11/B10–U7.4/5–U6.15/14 bloccati da VBUS_RAW. J1.A11/A10–U8.4/5–U6.19/18 bloccati da +3V3_AON. Servono i lanci riservati lato connettore. |
| TX1 e TX2 lato mux | 4 → 4 | C601–C604 e U6.16/17/20/21 richiedono l'accesso al mux e le transizioni appaiate con STACK. |
| Coppie SS lato SoC | 4 → 4 | U6.6/7/9/10 e U1.AD26/27, AB26/27 richiedono accesso alle uscite mux e all'escape SoC. |
| SOC_VBUS_DET e bypass USB_AVDD | 3 → 3 | Verificati partitore e bypass locali. Le connessioni alle sfere 1P14, 1L14 e 1M15 restano bloccate all'interfaccia PWR/U1. |
| ADDON_USB_DP/DM | 2 → 2 | J3.19/21 e U1.AE27/26 sono nelle riserve IO e U1. |

Le interfacce sui rail +3V3_AON, +5V_MAIN e AON_READY e i gruppi preesistenti di GND, +3V3_IO e RESET_N conservano tutte le relazioni fra pad. VDDA_0V9 e VCCA_1V8 restano aperte verso U1. Le 45 reti dedicate sono inventariate nel delta di ciascuno stadio. Il rame mobile appartiene esclusivamente a GND. [Inventario e prove dei lanci sul padre adottato](../README.md) · [Inventari di questo lotto](evidence.zip)

Solo l'isola di C602.1 sulla rete aperta MUX_TX1_N tocca la nuova finestra per ingombro del land. U6.16 è a (18,800; 18,800) mm. Le altre 22 reti dedicate aperte non portano isole nella finestra. Le proiezioni sul nuovo Gerber F.Cu confermano un'interferenza di 304,201 µm per la retta dalla corona D− a U9.2 e di 200,000 µm per B6–A6, entrambe con pista da 0,200 mm. Il perimetro concesso esaurisce le possibilità di riposa autorizzate.

## Misure di fabbricazione e ritorno

| Misura sul Gerber | Ingresso | Combinato | Criterio |
|---|---:|---:|---:|
| Larghezza minima dell'unione GND fra x13,350 e x13,550 mm | 0,200 mm | 0,400 mm | ≥ 0,400 mm |
| Asse U9.8–PTH | 2,718936 mm | 2,573610 mm | ≤ 2,575 mm |
| Rame nuovo verso U9.7 / U9.9 | — | 0,200 / 0,200 mm | ≥ 0,200 mm |
| Rame nuovo verso C1105.1 (+3V3_AON) | — | 0,313339 mm | ≥ 0,200 mm |
| Distanza minima da altri fori, incluso NPTH e asole | — | 0,550 mm | Misura geometrica |

Il tratto orizzontale finale copre l'intero intervallo x13,350–13,550 mm con un solo tratto Gerber da 0,400 mm. A x13,450 mm sono state controllate tutte le primitive GND lungo una verticale di 1 mm. In ingresso i due tratti sovrapposti producono una sola sezione di 0,200 mm, nel combinato un'unica sezione di 0,400 mm. Questa ascissa realizza il minimo dell'intervallo. Il distacco globale minimo da rame estraneo, inclusi i land senza rete, è di 200 µm. In corrispondenza di U9.7 e U9.9 il margine oltre la soglia è zero. [Gerber e forature per A/B](artwork.zip)

Il refill ordinario conserva i cinque Gerber diversi da F.Cu e i due Excellon PTH/NPTH, confrontati byte per byte dopo la sola rimozione dei metadati temporali. Il controllo poligonale sul Gerber In1 misura 0 µm² scoperti sull'intera larghezza dei tre segmenti e sulla corona della PTH. La perdita aggiuntiva sotto le 5.127 piste fisse riferite a In1 e le 3.071 riferite a In4 è 0 µm². La PTH resta Ø0,450/0,200 mm, anello nominale 125 µm. A 25 µm di solo disassamento restano 100 µm. La risposta ESD e le tolleranze CAM combinate richiedono qualifica separata. Il lotto conserva la revisione CAM del ramo D+.

Tutti e quattro gli stadi superano le 921 coppie pregresse e i quattro controlli del selettore USB. Le due connessioni GND temporaneamente interrotte sono verificate a parte confrontando le partizioni complete e la raggiungibilità della PTH e dei due piani da ciascuno dei tre pad. Tutti gli altri record del PCB coincidono byte per byte dopo la rimozione dei cinque vecchi e dei tre nuovi segmenti dai file a confronto.

## Riproduzione

Dalla radice del worktree, con il runtime KiCad 10.0.7 ARM64 e i namespace utente disponibili, eseguire il replay. Senza argomenti confronta PCB, progetto, delta, misure e artwork con i file consegnati. Un percorso nuovo come argomento esporta i risultati nella directory indicata.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/u9-ritorno-040/replay.sh
```

| PCB | SHA-256 |
|---|---|
| C1612+R1503 adottato | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| Combinato di ingresso e delta inverso | `926e61c7243b7e23cc838d88699718fdcc832981a949cd307c3354a69af0ce04` |
| Taglio diagnostico | `222e54fd77533cd467d900c3e6e5d78c94e0df02d49e673a122d5fbe4df5658b` |
| Combinato riposato | `b1eb3fdfd22d4072c1141d955f05809c525d3182e1b3ca16efc3cc540fc37ddc` |

Il replay finale in un secondo ambiente privato ha riprodotto byte per byte il PCB, i tre file di progetto, summary.json, evidence.zip e artwork.zip. Tempo CAD trascorso osservato l'11 dicembre 2026 dal primo avvio al completamento del replay di riscontro, 01:30:04–01:35:03 UTC, 4 min 59 s (0,0831 h). Il dato comprende taglio, ripristino, analisi e ripetizioni, ed esclude il preflight del registro.
