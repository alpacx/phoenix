# SECTION-USB · spostamento della PTH N di U6.16

**SOSPESO.** Tutti e tre i centri di foratura della nota `ADAPT-fdfbdec689510308` portano U6.16 a B.Cu. In ciascuna prova il refill toglie riferimento sotto due piste fisse di CC_OUT1_N. La soglia sui Gerber è 0 µm². Il combinato P con selettore rimane la copia verificata. Saldo del lotto sulla copia 0 chiusure, saldo adottato 0. Restano 287 aperture su 189 reti. [PCB del combinato P](../c1663/combined-p-only/phy-joint.kicad_pcb) · [SHA-256 e misure dei tre delta](summary.json)

## Prova A/B

A è il combinato P con selettore, SHA-256 `6e40a38080e1a3f8bad3db8d560e3e090bee33e234dac4b3806a35cb947cf71f`. Per ogni B si riparte da A dopo refill e reload. L’unica aggiunta è la pista rettilinea F.Cu da 0,200 mm dal centro di U6.16 (18,800 × 18,800 mm) e la sua PTH Ø0,450/0,200 mm. Il vecchio esperimento manteneva N a (19,475 × 18,600 mm) e riposizionava C1663. Qui C1663, il suo ritorno, U6.17 e il suo lancio P sono fissi.

| Centro N, x × y (mm) | Lunghezza N (mm) | Scarto d’asse P/N (µm) | Corona–U6.15 (µm) | Corona–ramo +1V1_LPDDR4 (µm) | Foro–land estraneo minimo (µm) | Perdita CC su ciascun piano (µm²) |
|---|---:|---:|---:|---:|---:|---:|
| 19,481 × 18,625 | 0,703126 | 0,160 | 251,011 | 250,001 | 376,011 | 8,549434 |
| 19,487 × 18,650 | 0,703185 | 0,219 | 226,519 | 275,033 | 351,519 | 8,545730 |
| 19,491 × 18,670 | 0,703122 | 0,157 | 206,950 | 295,079 | 331,950 | 8,545730 |

- **Ritorni.** Gli estremi, la larghezza e la rete di tutte le 8.194 piste coincidono con i tratti esportati sui sei Gerber. L’intersezione a larghezza piena con il rame perso esamina 5.122 piste rispetto a In1 e 3.072 rispetto a In4. I soli due tratti colpiti sono `0077e2d1-8f5b-42ad-9889-9858386b841b` su F.Cu e `a5c41b70-9e38-48e7-9f32-53a05e55e2d3` su In3.Cu. La tabella usa l’integrazione razionale diretta dei contorni Gerber nella fascia testimone x15,100–15,300 e y18,000–18,800 mm. Il nuovo raccordo N ha 0 µm² scoperti fuori dal proprio antipad terminale. La continuità galvanica di CC_OUT1_N è conservata. [Gerber e forature](artwork.zip)
- **Fabbricazione.** La distanza minima corona–rame estraneo è 200,500 µm per entrambe le polarità in ciascuna prova, sui piani riempiti, contro 200 µm richiesti. Il limite foro–land è 250 µm. L’Excellon aggiunge un unico colpo N con utensile da 0,200 mm e riproduce gli altri PTH e NPTH. L’anello nominale è 125 µm. Con un disassamento ipotetico di 25 µm residuano 100 µm, pari al minimo CAD prima delle tolleranze di incisione e diametro. Impedenza differenziale e tolleranze CAM rimangono da qualificare.
- **DRC e continuità.** Il padre adottato riproduce 121 firme e il combinato A ne riproduce 122. Ogni B conserva le 122 per tipo, severità, UUID e XY e aggiunge la sola `via_dangling` N nella posizione provata. U6.16 e U6.17 raggiungono le rispettive corone su B.Cu. Ogni B supera 921 coppie pregresse e 4 del selettore. Tutti i 1.685 pad assegnati di A conservano le 573 isole, compresi CC_OUT1_N e i due domini di C1663. Il confronto con il padre controlla separatamente i pad introdotti o riassegnati dal selettore. Connessioni preesistenti perse 0, ripristini necessari 0. Ogni inverso rimuove solo la via e il segmento N e torna dopo refill e reload allo SHA-256 di A. [Inventari precedenti a ogni delta, firme, isole e misure sui sei strati](checks.zip)

## Classificazione e confini

L’inventario comprende 32 aperture dedicate USB-C e 2 add-on, su 23 reti. Anche includendo tutti gli oggetti con rettangolo d’ingombro che intercetta la finestra x18,69–19,72 e y18,39–18,91 mm, **solo l’isola di U6.16** la raggiunge sul padre, sull’ingresso e sui tre B. Nessun’altra isola delle 23 reti è raggiungibile restando nella finestra. [Dettaglio per pad, coordinata e riserva](../README.md#classificazione-delle-aperture)

| Gruppi | Aperture | Esito |
|---|---:|---|
| USB2 J1–U9 | 3 | DM e DP bloccati nella riserva connettore, incluse le sedi per preservare il ponte DM, CC2 e i ritorni U9.3/8. |
| SS TX1/TX2 e RX1/RX2 lato connettore | 16 | Contatti J1, clamp e terminali remoti fuori finestra. Posa appaiata e ritorni ricadono nella riserva USB. |
| MUX_TX1 e MUX_TX2 verso i condensatori | 4 | P verificato localmente. N respinto per perdita sotto CC. C601.1 e C602.1 sono su B.Cu a x10,98 e x11,48 mm. Sedi dei condensatori e gruppi TX2 esterni, delega USB/STACK aperta. |
| USB2 e SS fra mux/protezioni e SoC | 6 | Sei sfere isolate nell’escape U1 riservato. |
| SOC_VBUS_DET e due domini analogici | 3 | Partitore e bypass locali verificati. Sfere U1.1P14, 1L14 e 1M15 esterne. VDDA_0V9 e VCCA_1V8 restano interfacce PWR. |
| ADDON_USB_DM/DP | 2 | J3.19/21 e U1.AE27/AE26 esterni. Il subentro server sul lato periferiche conserva la riserva dell’escape U1. |
| Orientamento, CC1/2, protezioni, VBUS e ritorni locali | 0 dedicate a questi gruppi | Conservati i gruppi di pad del padre e del selettore, i ritorni locali U9/GND e il gruppo USB_SHIELD. |

## Presa in carico e riproduzione

Il BACKLOG operativo e quello pubblicato in `origin/hardware` a `a545431bd27ae198f2e7048401fa22ff597a4a99` coincidono byte per byte, SHA-256 `ffd4beb8258182290908778f0d3e3271ce22416144a602f72e24beebdcb2d831`. SECTION-USB è in lavorazione su phoenix-server, le altre sei sezioni sono sospese. I lock SECTION-USB e zona-sezione-USB concordano su titolare, worktree e padre `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. Il manifest C1612+R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB adottato ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` su padre, feature e riferimento pubblicato.

La coda indicava SECTION-USB come unico esecutore. Risorse all’avvio 2 CPU, 9,3 GiB di memoria disponibile e 2,9 GiB di disco disponibile. L’ispezione iniziale non mostrava processi CAD concorrenti nell’ambiente visibile. Ogni replay crea una directory privata con modo 0700. Prima di ogni delta si verificano lock KiCad e descrittori di scrittura visibili sulla sorgente. La finestra contiene le sagome complete dei due oggetti mobili, pista `63919fbf-500d-5bc2-b02b-84592d8b477b` e PTH `36e6c0d0-e8e2-560d-9883-f1569691d668`, entrambi su MUX_TX1_N. Le copie rispettano le sagome dei componenti, i bordi, le regole del progetto e le zone esistenti. La registrazione delle geometrie avviene prima del delta e prima dell’inverso. MEMORY e la relativa revisione CAM rimangono nella propria prenotazione.

Dalla radice del repository, con il runtime ARM64 di KiCad 10.0.7 installato sul server, eseguire il comando seguente. La directory stampata contiene l’ingresso, i tre PCB ricaricabili, i rispettivi inversi, i DRC nativi e i due archivi. I riferimenti alle librerie vengono risolti sulla copia privata. Il confronto fra esecuzioni esclude dai Gerber ed Excellon soltanto le righe con data di generazione.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/tx1-centro-n/replay.sh
```

Due replay consecutivi su directory private nuove hanno riprodotto byte per byte l’ingresso, i tre B, i tre PCB dopo l’inverso, il riepilogo e i due archivi. Tempo CAD trascorso dalla prima copia al confronto conclusivo **0,1622 h** (9 min 44 s, 20:03:18–20:13:02 UTC del 10 dicembre 2026), inclusi preparazione delle copie, misure e riproduzione.
