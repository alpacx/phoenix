# SDIO-CLK-DATA-WINDOW

Per dimensionare il fanout a 3,3 V, il riferimento è **High Speed a 50 MHz, condizionato al timing del RK3562**. Su tutte e quattro le ipotesi passa con un ritardo d’uscita host compreso fra 2,50 e 4,50 ns, setup e hold host di 1 ns ciascuno, 0,25 ns di riserva per bordo e campionamento di lettura a 18 ns. La peggiore geometria richiede tCO minimo ≥ **2,280 ns** e tCO massimo ≤ **13,711 ns** (arrotondamento indicativo). La finestra comune di campionamento a parità di setup, hold e riserva è **15,490–21,407 ns**. Con tCO ipotetico di 1–3 ns, High Speed e Default falliscono in hold di scrittura. Abbassare la frequenza senza cambiare la fase di lancio lascia invariato quel termine. I limiti garantiti e le fasi utilizzabili sul controller restano da confermare.

Si sono analizzati quattro raccordi. Il lotto è in sola lettura e chiude **0** unioni fisiche.

| Segnale | Lato host su F.Cu, mm | Lato modulo o derivazione su B.Cu, mm |
|---|---|---|
| CLK | U1.U25 (48,50 / 21,50) | U25.17 (61,50 / 25,6875) |
| D1 | U1.V25 (48,50 / 22,00) | U25.19 (59,70 / 25,6875) |
| D2 | U1.T25 (48,50 / 21,00) | Tronco D2 al centro di U25.14 (64,20 / 25,6875) |
| Ramo D1 | Derivazione dalla linea D1 | R2011.1 (45,89 / 21,42), 47 kΩ |

Il tronco D2 esistente parte dal centro di U25.14, prosegue per 0,490 mm e termina dopo altri 1,273 mm. Alla piazzola il modello termina il percorso principale. Il rame D2 oltre il contatto è uno stub esistente, lungo 1,621 mm entro finestra e 1,763 mm complessivi da inventario. La sua risposta è compresa fra gli effetti da verificare a livello di carico e integrità del segnale.

## Base e verifica

La riga «In lavorazione» e il lock del lotto coincidono per proprietario `phoenix-server`, ramo e perimetro. Il padre Git è `8023586b6ca30d2d38b900df08051f54305af8de` e la prenotazione `27dcb7052fdee6de0c9201ca51ac6f4530b55e66` coincide con il riferimento locale `origin/hardware`. È stato usato il PCB LCSC con SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`, verificato prima e dopo l’analisi. Le risorse delle zone di escape U1 e del PHY sono riservate. Le prove usano forme virtuali sovrapposte a una copia privata con piazzamento, rame, vie, regole e riempimenti fissi. [Registro](../../BACKLOG.md) · [Manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json)

KiCad 10.0.7 riproduce le **121 firme DRC** per tipo, severità, UUID e posizione. Riproduce inoltre **289 aperture su 189 reti** con conteggio identico per rete. KiCad può scegliere estremi diversi per rappresentare le aperture della stessa rete fra due esecuzioni. Il confronto delle aperture usa quindi il conteggio per rete e la connettività dei pad del lotto. La connettività nativa verifica a parte tutte le 917 coppie del manifest e le quattro aperture di questo lotto. La prova del selettore USB in copia privata riproduce le 917 coppie più quattro proprie, 289 aperture e zero nuove violazioni. [Inventario e modello](study.json) · [Selettore USB](usb.json)

## Quattro ipotesi geometriche

Finestra x45–65 e y20–27 mm. Le linee analitiche collegano i centri in pianta, con transizione verso B.Cu a circa 13% o 85% della distanza. Le linee interne inseriscono un gomito di ±1,5 mm e tornano su B.Cu prima del modulo. Lo screening usa linee da 0,20 mm, margine rame nominale da 0,20 mm e PTH da 0,45/0,20 mm. La presenza di massa In1 o In4 viene campionata sull’asse della linea a passo ≤ 0,05 mm sulle zone del checkpoint. È uno screening di tracce e pad fissi e di conflitti fra tracciati virtuali. Distanza foro-foro, copertura a larghezza intera, cuciture di ritorno, zone ricalcolate e DRC di un fanout richiedono un progetto successivo.

| Ipotesi | CLK / D1 / D2, mm in pianta | PTH per linea | Ramo D1, mm | Risultato dello screening |
|---|---|---:|---:|---|
| F.Cu prevalente | 13,658 / 11,791 / 16,385 | 1 | 12,686, lato modulo | Nessun conflitto reciproco allo screening. Piste e vie fisse bloccano comunque le linee, compreso +3V3_PHY su D2. Campioni mancanti su In1 e In4. |
| B.Cu prevalente | 13,658 / 11,791 / 16,385 | 1 | 4,202, lato host | Via CLK a 0,494 mm dalla via D1 contro 0,650 mm di separazione nominale. Il ramo incrocia CLK sul retro. D2 incontra +3V3_PHY. |
| In2.Cu verso y minore | 14,067 / 12,262 / 16,732 | 2 | 4,202, PTH condivisa lato host | Tutte e tre le linee incontrano +3V3_PHY. Conflitto alle vie di lancio e campioni senza riferimento In1. |
| In3.Cu verso y maggiore | 14,067 / 12,262 / 16,732 | 2 | 12,686, lato modulo | Conflitto D1–D2 su In3, vie di lancio in conflitto con CLK e campioni senza riferimento In4. D2 incontra +3V3_PHY. |

Si preservano le esclusioni documentate per PHY_RXD1 e i corridoi di fuga RGMII. Gli antecedenti D1 descrivono fronti senza uscita, occupazione presso U1 e prove di via ordinaria. I loro hash identificano basi storiche. Lo script riesamina blocchi, UUID e riferimenti sulla base LCSC corrente. [Interferenze SDIO/PHY](../../experiments/phy-power-parallel/phy-receive-exact-bends-sdio.json) · [Inventario vie D1 lato U1](../../experiments/phy-power-parallel/sdio-d1-ordinary-barrel-u1.json)

Il ramo corto limita l’andata e ritorno a 0,057–0,070 ns e aggiunge fino a 0,631–0,773 pF di linea, calcolati con C = ritardo/Z₀ e Z₀ ipotetica di 45–65 Ω. Quello lungo arriva a 0,171 ns e 1,904 pF. A High Speed, su 40 pF complessivi rimangono circa 39,23 pF per gli altri carichi con il ramo corto interno o 38,10 pF con quello lungo, includendo fra gli altri carichi pad, via, pin e tolleranze. Un resto compreso fra 38,10 e 39,23 pF rende il ramo corto preferibile secondo questo screening di carico. La stima non risolve riflessioni, risposta del pull-up o crosstalk.

## Margini e soglie

La velocità è c/√εeff. Si usa il candidato JLC06161H-3313 per le quote interne, 1,6 mm nominali per il PTH completo e, come intervalli ingegneristici, εeff 2,55–4,10 sulle facce e 4,16–4,60 sugli interni. I coefficienti lenti sono 6,754 ps/mm esterni e 7,154 ps/mm interni. I ritardi delle linee principali vanno da 0,0736 a 0,1293 ns, inclusa la percorrenza verticale. Il modello include la sola propagazione delle transizioni e le aperture ai pin. Richiede verifica di slew, duty cycle, carico, discontinuità, jitter e prestazioni del punto di campionamento. [Stack candidato](../../../review/stackup-3313-candidate.json)

In scrittura host→modulo si sottrae lo skew dati meno clock `Δ` al setup e lo si somma all’hold. In lettura modulo→host il clock compie il tragitto di andata e i dati il tragitto di ritorno. Si usa il ritardo somma `Σ`. Gli estremi applicano i ritardi veloci e lenti in senso conservativo.

```text
Wsetup = UImin − tSUmod − tCOhost,max − Δmax − riserva
Whold  = tCOhost,min − tHmod + Δmin − riserva
Rsetup = fase − apertura_mod − Σmax − tSUhost − riserva
Rhold  = chiusura_mod + Σmin − fase − tHhost − riserva
```

Per DDR50 si usa la minima semionda di 9 ns (duty 45–55%). Per SDR104 la fase comune alle due linee è riferita all’apertura dopo tuning, con finestra di 0,60 UI e deriva tardiva di 1,55 ns e anticipata di 0,35 ns. L’intervallo termico più ampio documentato peggiora il budget. Per Default e High Speed si usa un campionamento 2 ns prima del bordo successivo e per SDR50/DDR50 una fase pari al rispettivo UI minimo. Setup/hold host 1/1 ns e riserva 0,25 ns per bordo sono ipotesi, come tCO host 1–3 ns nel caso base. I numeri sono minimi su D1, D2 e sulle quattro ipotesi. [AP6256, §8.2, pp. 20–25](../../../reference/wifi-ap6256.pdf) · [RK3562, schema a blocchi SDIO 3.0](../../../reference/rk3562-datasheet-v2.1.pdf)

| Modalità | Lettura setup / hold, ns | Scrittura setup / hold, ns |
|---|---:|---:|
| Default, 25 MHz | +22,510 / +0,907 | +31,711 / −4,280 |
| High Speed, 50 MHz | +2,510 / +3,407 | +10,711 / −1,280 |
| High Speed, tCO host 2,5–4,5 ns | +2,510 / +3,407 | +9,211 / **+0,220** |
| DDR50, 50 MHz | +0,010 / +0,407 | +2,711 / −0,080 |
| SDR50, 100 MHz | +1,010 / +0,407 | +3,711 / −0,080 |
| SDR50, tCO host 1,2–3 ns | +1,010 / +0,407 | +3,711 / **+0,120** |
| SDR104, 208 MHz | −0,792 / −0,792 | +0,119 / −0,080 |

Il JSON fornisce per ogni modalità, ipotesi e linea due budget in mm per ciascuno strato. `same_layer_equivalent_D_minus_CLK_mm` è l’intervallo firmato di skew equivalente, ottenuto dividendo per il coefficiente lento. `data_length_adjustment_by_layer_mm` è la variazione applicabile alla lunghezza modellata a clock e fase fissi. Un intervallo invertito indica che nessun aggiustamento della sola lunghezza soddisfa entrambi i vincoli. Per High Speed con tCO 2,5–4,5 ns, intersecando gli intervalli equivalenti di tutte le linee e ipotesi:

| Strato | Intervallo equivalente dati–clock, mm | Limite simmetrico, mm |
|---|---:|---:|
| F.Cu, B.Cu | −37,01 a +374,42 | 37,01 |
| In2.Cu, In3.Cu | −34,94 a +353,49 | 34,94 |

Sono budget temporali equivalenti. Lo spazio disponibile e i blocchi di rame determinano lunghezze fisiche molto inferiori al limite positivo tabulato.

A 1,8 V il caso condizionale più rapido qui verificato è SDR50: occorrono tCO minimo ≥ 1,080 ns e massimo ≤ 6,711 ns, ai carichi e alle condizioni del datasheet AP6256. Il checkpoint ha VSEL U25.29 a GND, VDDIO U25.22 e pull-up R2011.2 a +3V3_IO, con VCCIO4 a 3,3 V nello schema. Un risultato UHS richiede dunque una diversa configurazione elettrica. Per SDR104, con fase comune e deriva modellata, setup host + hold host + due riserve devono stare entro circa **0,916 ns** nel caso peggiore (circa **0,416 ns** per la somma setup + hold mantenendo le riserve assunte). Una caratterizzazione del tuning o retuning che riduca la deriva complessiva di almeno circa 1,58 ns farebbe riaprire lo screening con l’apertura host ipotizzata. I limiti SDR25/SDR12 a 1,8 V sono parziali nella tabella AP6256 e non cambiano la decisione a 3,3 V. [Schema Wi-Fi integrato](../../kicad/integrated/wifi-module.kicad_sch)

## Riproduzione

Dalla radice del repository, con KiCad CLI e Python con `pcbnew` 10.0.7. Conservare il progetto e le librerie visibili allo stesso ambiente KiCad e risolvere `${KIPRJMOD}` rispetto alla directory originale nel solo `fp-lib-table` privato.

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
L="$E/phy-power-parallel"
P="$L/runs/eth-cfg-ext-lcsc"
R=hardware/phoenix-g1/migration-rk3562/review/sdio-clk-data-window
T=$(mktemp -d)
cp "$P"/phy-joint.kicad_{pcb,pro,dru} "$T/"
sed 's|${KIPRJMOD}|'"$(realpath "$P")"'|g' "$P/fp-lib-table" > "$T/fp-lib-table"
kicad-cli pcb drc --format json -o "$T/drc.json" "$T/phy-joint.kicad_pcb"
python3 -B "$R/study.py" "$T/phy-joint.kicad_pcb" \
    "$L/layout-eth-cfg-ext-lcsc.json" "$T/drc.json" "$P/drc.json" > "$T/study.json"
cmp "$R/study.json" "$T/study.json"
python3 -B "$E/usb-current-selector/verify_layout_delta.py" \
    "$L/layout-eth-cfg-ext-lcsc.json" --output "$T/usb.json"
cmp "$R/usb.json" "$T/usb.json"
```
