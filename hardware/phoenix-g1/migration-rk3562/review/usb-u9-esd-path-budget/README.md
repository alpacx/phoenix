# USB-U9-ESD-PATH-BUDGET

Il primo intervento da verificare in un futuro lotto CAD è il raccordo **USB_DM da J1.A7/B7 a U9.2**. Una sola giunzione locale porterebbe al clamp entrambi i contatti D−, già uniti in rame. Nello stesso futuro lotto, D+ richiede due giunzioni locali per coprire entrambi i contatti reversibili. Accorciare la massa di U9 migliorerebbe i due CC oggi continui, mentre i quattro contatti dati resterebbero separati da U9. Il collegamento della coppia dati al SoC è un’apertura distinta, fuori dal corridoio.

## Percorsi sul checkpoint LCSC

| Ramo | Percorso e collo determinante |
| --- | --- |
| D+ · J1.A6/B6 – U9.1 | Tre isole. A6 (7,94; 19,50), B6 (6,24; 20,25) e U9.1 (10,60; 16,00) sono pad F.Cu isolati, privi di lancio. Le due aperture locali del DRC sono A6–B6 e A6–U9.1. Distanze fra centri verso il clamp 4,396 e 6,089 mm. |
| D− · J1.A7/B7 – U9.2 | A7 (7,94; 20,50) e B7 (6,24; 19,75) formano un’unica isola con sei tratti F.Cu da 0,20 mm. U9.2 (10,60; 16,50) è isolato. Il DRC marca il segmento `f8b74c50-9749-474d-ba0e-515144dd91c1` da (7,14; 19,80) a (7,49; 20,15). Le distanze fra i centri dei contatti e quello del clamp sono 4,804 e 5,438 mm. |
| CC1 · J1.A5 – U9.4 | 3,833 mm di pista da 0,20 mm su F.Cu, senza transizioni lungo il percorso al clamp. Nei campioni sul suo asse, In1 offre riferimento per tutto il percorso. |
| CC2 · J1.B5 – U9.5 | 12,016 mm di pista da 0,20 mm, due vie passanti 0,45/0,20 mm e percorso F.Cu → B.Cu → F.Cu. Le vie sono (7,05; 20,55), UUID `4b352c41-58d4-4276-a34f-6cade39070fc`, e (13,80; 18,60), UUID `0ec7abaf-5484-47c1-a720-0f4902494958`. Gli intervalli senza rame di riferimento campionato sui due lati si concentrano alle transizioni. Le vie GND più vicine distano rispettivamente 2,264 e 0,850 mm centro-centro. |

La [mappa riproducibile](evidence.json) riporta i pad, le isole dei rami aperti, gli estremi DRC nativi e archiviati, i colli con UUID e coordinate, le piste attraversate e gli intervalli campionati senza riferimento. La vista per strato comprende F.Cu, In1, In2, In3, In4 e B.Cu, con le piste e vie delle cinque reti esaminate e tutti i 49 PTH nel rettangolo x 0–18, y 12–28 mm. I 49 riscontri CAD–Excellon comprendono quattro asole, confrontate per centro, diametro e corsa. Le aperture verso U1 sono riportate come estremi esterni alla finestra. Per i vuoti nei piani il PTH circolare più vicino è un riferimento geometrico.

## Ritorno comune e budget

U9.3 e U9.8 sono continui verso J1.A1/B12 e J1.A12/B1 attraverso i piani GND. L’accesso modellato parte su F.Cu con rame da 0,20 mm, lungo 3,511 mm da U9.3 o 2,711 mm da U9.8, e raggiunge la stessa via 0,45/0,20 mm a (13,80; 17,75), UUID `d62fbb5c-90e0-4f82-9c16-943a0a3b7cd7`. Entrambi usano il tratto comune di 1,061 mm da (12,00; 17,00) a (12,75; 17,75), UUID `01b69d23-3c32-41e4-9a96-bb01bd86077f`, seguito da 1,050 mm fino alla via. Dal piano si risale a J1 dalle vie (7,15; 17,00) e (7,15; 23,00) con altri 0,790–0,931 mm su F.Cu.

Su In1 e In4 la congiungente diretta al lato A1/B12 attraversa un vuoto campionato per circa 0,67 mm vicino alla via CC1 (9,30; 17,00). Verso A12/B1 il vuoto campionato è circa 0,97 mm. I due piani presentano testimoni di passaggio da 6,930 e 8,710 mm via (9,30; 16,40) e (9,05; 20,25), rispettivamente. Il controllo verifica punti ogni 25 µm al centro e a ±50 µm sui segmenti dei testimoni. Lunghezza minima, larghezza effettiva di spandimento e distribuzione della corrente richiedono estrazione dedicata.

La pista è stimata come microstriscia sottile con parametro distribuito `L′ = Z0·√εeff/c`. I [due stack nominali del progetto](../stack-high-speed.md) danno 0,297 e 0,432 nH/mm per 0,20 mm su strato esterno. Per ogni transizione si usa `Lvia ≈ 0,2·h·(ln(4h/d)+1)` nH con profondità percorsa `h` e foro `d` in mm. Le due vie di CC2 percorrono nominalmente 1,6 mm ciascuna e contribuiscono 2,86 nH. I risultati seguenti sommano piste e accessi verticali in serie, esplorando separatamente ciascun pad GND di U9 e di J1. Le pendenze **10 e 30 A/ns** sono scenari di corrente nel percorso del clamp.

| Stack · riferimento di ritorno | Andata CC1 / CC2 (nH) | Accesso GND (nH) | CC1 (nH) · V a 10 / 30 A/ns | CC2 (nH) · V a 10 / 30 A/ns |
| --- | --- | --- | --- | --- |
| 3313 · In1 | 1,14 / 6,43 | 1,11–1,39 | 2,25–2,53 · 22–25 / 67–76 | 7,54–7,82 · 75–78 / 226–234 |
| 7628 · In1 | 1,66 / 8,05 | 1,72–2,12 | 3,37–3,78 · 34–38 / 101–113 | 9,76–10,17 · 98–102 / 293–305 |
| 3313 · In4 | 1,14 / 6,43 | 3,37–3,65 | 4,51–4,79 · 45–48 / 135–144 | 9,80–10,08 · 98–101 / 294–302 |
| 7628 · In4 | 1,66 / 8,05 | 3,64–4,05 | 5,30–5,70 · 53–57 / 159–171 | 11,69–12,09 · 117–121 / 351–363 |

Sono contributi geometrici di screening. Spandimento nei piani, mutua induttanza, package, ritorno esterno e ripartizione dinamica fra i due piani e i pin GND restano fuori dalla somma. Le aperture sotto CC2 limitano l’approssimazione a microstriscia uniforme. Le tensioni tabulate rappresentano `L·dI/dt` per il modello, con la tensione dinamica del clamp da trattare separatamente. D+/D− hanno un’apertura di rame, quindi il modello serie di un percorso continuo non si applica.

## Soglie per un futuro lotto CAD

- **Chiusura DM.** Accettare il primo coupon quando entrambi J1.A7 e J1.B7 raggiungono U9.2, con un solo ricongiungimento locale. Provare una derivazione F.Cu senza via, con larghezza almeno 0,20 mm, clearance di progetto e proiezione continua su In1 lungo l’asse campionato. Calcolare la soglia per l’intero tragitto da ciascun pad, includendo il rame DM già presente e confrontando la soluzione con il breakout D+ reversibile.
- **Margine elettrico.** Si usa un limite parametrico perché manca un margine concordato fra il clamp TPD4EUSB30, il ritorno e il nodo effettivamente protetto durante una scarica. Con margine residuo `M = V_ammissibile − V_clamp_dinamico − V_riservato`, il massimo contributo geometrico attribuibile è `M/S` nH a pendenza `S` A/ns. Usare il limite più severo fra le pendenze pertinenti. Per la prova DM a 0,20 mm senza vie, con ritorno In1 sul 7628, la soglia di lunghezza è `(M/S − 2,12)/0,432` mm per l’accesso GND più oneroso fra quelli campionati. Con B7 a 5,438 mm in linea retta da U9.2, il modello richiede già circa 4,47 nH di budget, equivalenti a 44,7 V a 10 A/ns o 134 V a 30 A/ns, prima di ogni detour o riserva. Se il margine ricavato è inferiore, va ridotto l’accesso GND oppure rielaborata la geometria del raccordo.
- **Ritorno accorciato.** Confrontare in un futuro coupon un accesso F.Cu ≤0,50 mm per ciascun pin GND di U9, a parità di larghezza 0,20 mm e via passante di riferimento 0,45/0,20 mm, fuori dalle piazzole e in contatto con In1. Isolando la sola riduzione di lunghezza, il miglioramento stimato è 0,66–1,30 nH, cioè circa 7–13 V o 20–39 V nei due scenari. Verificare anche la geometria di uscita di CC2, dove l’andata conserva 6,43–8,05 nH nel modello e il solo ritorno più corto lascia invariati i due cambi strato.

## Verifiche e riproduzione

Prenotazione e lock del lotto in sola lettura verificati sulla branch assegnata. Commit padre `d72292a276dd5660ceef3ca38f7bb23cd3e09497`. SHA-256 del [manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. SHA-256 PCB verificato `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`, con predecessore geometrico `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. Lavoro osservato circa 0,15 h.

KiCad 10.0.7 ripete 121 firme `via_dangling` per tipo, severità, UUID e XY, e 289 aperture su 189 reti. Il conteggio per rete e gli estremi locali coincidono con l’archivio. A livello scheda 75 coppie di estremi del ratsnest differiscono rispetto all’archivio. Il selettore USB riproduce byte per byte il rapporto del checkpoint, 917 coppie di layout più quattro del selettore, senza nuovi rilievi. Le chiusure sono **0**, con 289 aperture prima e dopo.

Per riprodurre, copiare il sottoalbero della migrazione in una directory privata conservando i percorsi relativi e rendere disponibile `hardware/phoenix-g1/tools/drc_regression.py` nella stessa struttura. Nella copia, riallineare il prefisso assoluto storico delle URI del solo `experiments/usb-current-selector/fp-lib-table` alla directory `experiments` privata vista da KiCad. Conservare tavole padre, progetti, regole, librerie e riempimenti salvati. Dalla copia della radice, con la CLI e il Python di KiCad:

```sh
H=hardware/phoenix-g1/migration-rk3562
E="$H/experiments"
P="$E/phy-power-parallel"
B="$P/runs/eth-cfg-ext-lcsc/phy-joint.kicad_pcb"
R="$H/review/usb-u9-esd-path-budget"
W=$(mktemp -d)
kicad-cli pcb drc --format json -o "$W/drc.json" "$B"
kicad-cli pcb export drill -o "$W/drill/" "$B"
python3 -B "$E/usb-current-selector/verify_layout_delta.py" \
  "$P/layout-eth-cfg-ext-lcsc.json" --output "$W/usb.json"
python3 -B "$R/audit.py" "$P/layout-eth-cfg-ext-lcsc.json" \
  "$W/drc.json" "$W/drill/phy-joint.drl" "$W/usb.json" > "$W/evidence.json"
cmp "$R/evidence.json" "$W/evidence.json"
```

La consegna riguarda il bilancio geometrico e la priorità del corridoio. Estrazione 3D del transitorio e prova IEC sull’assieme restano da eseguire.
