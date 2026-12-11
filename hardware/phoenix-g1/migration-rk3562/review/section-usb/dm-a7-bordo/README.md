# SECTION-USB · lancio D− dal bordo di J1.A7

**SOSPESO.** Il nuovo lancio dal bordo di J1.A7 soddisfa i limiti geometrici del registro. L’integrazione sul Gerber ricaricato misura **0 µm²** fuori dall’antipad terminale isolato. J1.A7/B7 raggiungono la corona su B.Cu. U9.2 resta separato. Saldo del lotto sulla copia **0 nuove chiusure**, saldo adottato **0**. Il vantaggio cumulativo sul PCB adottato è la chiusura pregressa J1.A6–U9.1. [PCB combinato](combined/phy-joint.kicad_pcb) · [Misure e verifiche](summary.json)

## Padre e autorizzazione

La riga SECTION-USB del registro operativo e quella di `origin/hardware` coincidono al commit `5e93695320455a7c38aaa09cdf11feff69fb7c18`. SHA-256 del registro `ab30bb668a260b6a855824683c588bc87fb360a9d0315c028a371cc9873f50f1`. Prenotazione in lavorazione per phoenix-server, branch `feature/section-usb`, nota ADAPT-c104434adcdcd9d3. I file owner di SECTION-USB e zona-sezione-USB indicano entrambi questo worktree e il padre `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`, con SHA-256 `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. La coda indicava SECTION-USB. Le altre due righe in lavorazione sono U2.G9 e U2.T9, con finestre da x31,75 e x29,10 mm. Le richieste di accesso più ampio a J1/U9 e alle uscite mux sono aperte nel registro. Rispettate le riserve USB del connettore, IO, STACK, PWR, U1 e MEMORY.

Il manifest C1612+R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB adottato ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. I due blob del padre di prenotazione coincidono con quelli di HEAD e del riferimento operativo. L’ingresso della prova è il coupon B di `832941c96a75a033fef3c819bcab684f211f17bc`. La chiusura D+ già in revisione CAM B72F241B05CF95B2 proviene dal combinato dp-in2. [Consegna di ingresso](../dm-a7-aon/README.md)

La prova storica partiva da (7,940; 20,500) mm. L’attacco prescritto qui è a (7,940; 20,370) mm, sullo stesso land e a 20 µm dal bordo. Il solo UUID mobile è `8d673f05-eca8-5c1f-bbd8-8d6f0bb10a4e`, USB_DM, F.Cu, larghezza 0,200 mm. L’altro estremo è il centro della PTH `5714d848-bd47-5f6e-8e60-edb1e958cd12` in (8,635; 20,260) mm. Il perimetro del rame esplicito, incluse le calotte vecchie e nuove, rientra in x7,83–8,74 e y20,15–20,61 mm. Piazzamento di J1/U9, land, ponte, PTH, riposa +3V3_AON su In3 e regole sono fissi.

Prima del rame sono stati controllati i lock, il perimetro e i processi CAD visibili. Il replay usa KiCad 10.0.7 ARM64 e una directory privata nuova sotto /tmp, con tmpfs da 512 MiB. All’avvio erano disponibili 2 CPU, circa 9,3 GiB di RAM e 9,7 MiB liberi sul volume del worktree. Prima di ogni modifica il replay verifica i lock di editor e i descrittori di scrittura visibili sull’inode sorgente, salva SHA, UUID, reti, XY, ingombri e piano del delta. Le prove e i refill operano esclusivamente sulle copie.

## Confronto dopo refill e ricarica

| Stadio | Aperture / reti | Isole di pad | Firme DRC | J1.A7/B7–PTH |
|---|---:|---:|---:|---|
| C1612+R1503 adottato, riferimento storico | 287 / 189 | 572 | 121 | PTH del coupon assente |
| B in ingresso | 286 / 189 | 571 | 122 | Continuo |
| Solo lancio rimosso | 287 / 189 | 571 | 122 | Interrotto |
| Combinato dal bordo | 286 / 189 | 571 | 122 | Ripristinato |
| Delta inverso | 286 / 189 | 571 | 122 | Continuo, identico a B |

Il taglio lascia il ponte A7–B7 continuo e separa soltanto la PTH, che diventa un’isola di rame priva di pad. Le tre aperture D− del taglio tornano a due nel combinato. Tutti i 21 pad di +3V3_AON, la continuità A6–U9.1 e i ritorni U9.3/8 ai piani In1 e In4 sono verificati in ogni stadio. Tutte le partizioni dei pad concordano con B. Il controllo completo registra 921 coppie pregresse e le quattro coppie del selettore USB anche sul taglio e sull’inverso. Per il taglio, l’overlay applica il selettore alla scheda tagliata e verifica esplicitamente l’isolamento della PTH. Entrambi i DRC del taglio contano 287 aperture anche con questo overlay.

Le 122 firme del combinato coincidono con B per tipo, severità, UUID e XY, inclusa la segnalazione ereditata `via_dangling` sulla PTH D−. Il confronto integrale dei due file PCB dopo refill e reload trova una sola riga diversa, la coordinata iniziale del segmento. I due file Excellon (PTH e NPTH, incluse le asole) e cinque Gerber sono identici normalizzando i soli metadati temporali del plotter. L’unico Gerber modificato è F.Cu. [Delta per UUID, oggetti prima di ogni modifica e aperture D−](evidence.zip) · [Gerber e forature](artwork.zip)

## Margini sul rame esportato

| Misura | Combinato | Criterio |
|---|---:|---:|
| Area pista–land A7, approssimazioni interna ed esterna | 0,042574258–0,042576140 mm² | ≥ 0,0196 mm² |
| Asse del lancio | 0,703651192 mm | ≤ 0,704 mm |
| Pista F.Cu verso rame estraneo, corona GND in (9,300; 20,300) | 0,341201921 mm | ≥ 0,340 mm |
| Corona PTH D− verso rame estraneo su F, In2, In3 e B | 216,202 µm su ciascuno | ≥ 200 µm |
| Corona PTH D− verso rame estraneo su In1 e In4 | 200,500 µm su ciascuno | ≥ 200 µm |
| Foro D− verso altro land / altro foro verso corona D− | 341,202 / 341,202 µm | ≥ 250 µm |
| Area scoperta su In1 fuori dall’antipad isolato | limite inferiore e superiore 0 µm² | limite superiore 0 µm² |
| Perdita aggiuntiva sotto piste fisse | 0 µm² su In1 e In4 | 0 µm² |

La calibrazione via-only rigenerata a pari sito e regole riproduce il Gerber della prova precedente. L’integrazione razionale delle sezioni X2, con inviluppi interno ed esterno del lancio, riproduce su B il residuo di 0,015321541–0,015321543 µm². Con il nuovo attacco entrambi gli integrali sono esattamente zero. Le 5.131 piste fisse riferite a In1 e le 3.071 riferite a In4 conservano il riferimento. Il conteggio su In4 include i cinque segmenti del rail già riposato, tutti fissi in questo lotto. Verificata la corrispondenza tra flash rettangolare Gerber e land CAD di A7, e fra le piste CAD ed esportate sui sei strati.

La PTH da Ø0,450/0,200 mm conserva un anello nominale di 125 µm, o 100 µm con il solo disassamento radiale ipotetico di 25 µm. Il margine nominale della corona verso i piani oltre il minimo del padre è 0,500 µm. La qualifica del processo CAM e la verifica USB sul banco restano aperte. [Dettaglio per strato e per tipo di oggetto](summary.json)

## Inventario della sezione

Il confronto riguarda tutti i pad di tutte le reti. Per le 45 reti dedicate, l’inventario riporta i pad per UUID e XY, la loro partizione e gli oggetti che toccano la finestra, inclusi quelli che la attraversano. Sul padre adottato erano aperti 32 collegamenti USB-C e 2 add-on. Il coupon B ne porta 31 e 2. Gli stati nella tabella riguardano il completamento di ciascun gruppo. [Inventario del padre adottato](../evidence.json) · [Inventari per stadio](evidence.zip)

| Gruppo | Aperture adottato → B | Stato e causa |
|---|---:|---|
| CC1/2, orientamento, controllo del mux e della corrente, protezioni, VBUS locale, schermo | 0 → 0 | Verificati i gruppi di pad, inclusi A5–U9.4–U6.2, B5–U9.5–U6.1, i 13 pad VBUS_RAW e i 15 VBUS_PROTECTED. |
| D+ e D− | 5 → 4 | Verificati A6–U9.1 e A7–B7. Bloccati i rami verso U9.2, B6 e U1.AF26/27. U9.2 è a (10,60; 16,60), B6 a (6,24; 20,25) e le sfere richiedono l’escape SoC. |
| TX1 lato J1 | 4 → 4 | Bloccato. J1.A2/A3, U7.1/2 e C601/602.2 sono fuori finestra. I lanci dal connettore incontrano VBUS_RAW, le uscite dal clamp incontrano CC1/2. |
| TX2 lato J1 | 4 → 4 | Bloccato. J1.B2/B3, U8.1/2 e C603/604.2 sono fuori finestra. Dal clamp la posa di ingresso incontra CC_OUT1_N. La variante U8 sul retro ha revisione separata. |
| RX1 e RX2 | 8 → 8 | Bloccati. J1.B11/B10–U7.4/5–U6.15/14 e J1.A11/A10–U8.4/5–U6.19/18 sono fuori finestra. I lanci frontali incontrano rispettivamente VBUS_RAW e +3V3_AON. |
| TX1 e TX2 lato mux | 4 → 4 | Bloccati. C601–C604 e U6.16/17/20/21 richiedono accesso al corridoio mux e transizioni della coppia coordinate con STACK. |
| Coppie SS lato SoC | 4 → 4 | Bloccate. U6.6/7/9/10 e U1.AD26/27, AB26/27 richiedono le uscite del mux e l’escape U1. |
| SOC_VBUS_DET, USB_AVDD_0V9/1V8 | 3 → 3 | Verificati i gruppi locali di partitore e bypass. Bloccati i collegamenti a U1.1P14, 1L14 e 1M15 sulle interfacce PWR/U1. |
| ADDON_USB_DP/DM | 2 → 2 | Bloccati. J3.19/21 e U1.AE27/26 ricadono nelle riserve IO e U1. |

Sui domini condivisi +3V3_AON, +5V_MAIN e AON_READY sono continui. GND, +3V3_IO e RESET_N conservano i precedenti gruppi locali. VDDA_0V9 e VCCA_1V8 hanno ancora aperture verso U1. Le partizioni dei pad includono queste interfacce. [Interfacce e antecedenti delle proiezioni](../dm-a7-aon/README.md)


Sul combinato ricaricato, fra le 23 reti aperte solo USB_DM ha oggetti nella finestra, tutti della stessa isola A7/B7. Le altre 22 reti aperte, inclusa USB_DP, non vi portano alcuna isola. Sono state misurate due prosecuzioni distinte sui nuovi Gerber. La retta PTH–U9.2 da 0,200 mm interferisce per 304,201 µm con la corona D+ in (8,970; 19,680) su F, In2, In3 e B. La retta B6–A6 su F interferisce per 200,000 µm con il ponte D−. Entrambe richiedono anche accessi fuori dal perimetro. La nota autorizza un solo UUID e non offre una seconda isola unibile in questa finestra. [Proiezioni e inventario per rete](summary.json)

## Riproduzione

Dalla radice del worktree, con il runtime KiCad indicato e il supporto ai namespace utente, eseguire il replay. Senza argomento il comando confronta il risultato con il PCB, i file di progetto, le misure e i due archivi consegnati. Un argomento indica una nuova directory per l’esportazione.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/dm-a7-bordo/replay.sh
```

| PCB | SHA-256 |
|---|---|
| Padre B e inverso | `d1d99a33d85e3613f8d60efdbf9d019db29858bbd971cb67974e065782a970db` |
| Combinato dal bordo | `926e61c7243b7e23cc838d88699718fdcc832981a949cd307c3354a69af0ce04` |

Due esecuzioni complete da directory private nuove hanno dato lo stesso combinato e le stesse evidenze byte per byte. L’inverso riproduce il padre B. Tempo CAD trascorso osservato l’11 dicembre 2026 dal primo avvio al riscontro del replay, 01:14:55–01:21:53 UTC, 6 min 58 s (0.1161 h), inclusa la diagnosi del taglio.
