# EMMC-VDDI-LOOP-BUDGET

Per il prossimo lotto FLASH, studiare insieme la fuga di U8001.C2, il ritorno locale presso U8001.C4 e la posa di C8001 più vicina a C2. Accettare la posa attuale soltanto se un percorso reale rispetta la soglia elettrica con margine. Spostare il solo condensatore lascia invariato il collo geometrico di C2.

## Perimetro e pad

La prenotazione `585ea3b18dc0` su `feature/emmc-vddi-loop-budget` ha padre Git `0ad1ad90b22407193e7d0f4b95d18b52ff9d520c`. Lo studio è in sola lettura, nella finestra x29–39 / y5–15 mm. Il [manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) identifica il PCB con SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` e il padre CAD con SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. Entrambi sono stati verificati. Le ipotesi sono calcolate a partire dalle copie, con geometria CAD fissa. Chiusure fisiche del lotto **0/4**.

| Pad su B.Cu | XY in mm | Stato sul checkpoint |
|---|---:|---|
| C8001.1 | 30,48 / 13,50 | VDDI aperto verso C2 |
| C8001.2 | 29,52 / 13,50 | GND connesso, verificato con KiCad anche verso U8001.A6/E7/G5/H10/J5/K8/P4/P6 |
| U8001.C2 | 35,25 / 11,25 | VDDI aperto, pad da 0,25 mm |
| U8001.C4 | 36,25 / 11,25 | Raccordo GND aperto, ritorno modellato più vicino |
| U8001.N2 | 35,25 / 6,25 | Raccordo GND aperto |
| U8001.N5 | 36,75 / 6,25 | Raccordo GND aperto |

Le quattro sfere C1, C3, B2 e D2 circondano C2. Fra due vicine ortogonali la distanza diagonale fra i centri è 0,7071 mm. Tolti i due raggi da 0,125 mm e due clearance da 0,20 mm restano 0,0571 mm per la pista, contro 0,20 mm richiesti. L'unione delle regioni vietate alla mezzeria impedisce una fuga B.Cu da C2 a geometria fissa. [Screening storico](../../experiments/phy-power-parallel/emmc-318-vddi-vccq-breakout.json)

Il programma campiona le possibili transizioni PTH che toccano ciascuna sfera, sulla griglia da 0,025 mm. Per ciascuno di C2/C4/N2/N5 risultano **zero siti** per diametri 0,45 e 0,60 mm, rispettivamente foro minimo 0,20 mm e foro nominale 0,30 mm. Lo screening usa 0,20 mm di separazione, con pad non circolari rappresentati dal cerchio circoscritto. È un filtro geometrico di rame con segmenti e via, senza qualifica dei fori, delle arcate o dei poligoni di zona. Per C4/N2/N5 lo screening dei riusi considera anche le via GND esistenti a distanza ≤2 mm. C4 non ha via candidata, N2 ne ha una e N5 ne ha due, con tutti i raccordi rettilinei bloccati. Gli UUID sono nel risultato. Le proiezioni dirette VDDI B.Cu/In3.Cu intercettano rispettivamente 6/5 ostacoli dalla posa attuale e 7/6 dalla posa vicina. Sono prove di ipotesi distinte, con limiti dichiarati, senza ricerca esaustiva delle deviazioni In3.

## Modello elettrico

C8001 è candidato da 2,2 µF sul nodo interno VDDI. Il [dossier locale](../../experiments/emmc-8gb/README.md) non stabilisce un budget di caduta, un profilo di corrente o una capacità efficace garantita per il Samsung KLM8G1GETF-B041. Si usa un budget illustrativo di 25 mV. La posa vicina è una sensibilità a coordinate ipotetiche C8001.1 (31,50; 11,25) e C8001.2 (30,54; 11,25), con interasse conservato. L'ingombro di montaggio e il percorso effettivo restano da verificare.

Si confrontano andate B.Cu e In3.Cu, ritorni In4.Cu e In1.Cu e tre sfere GND considerate separatamente. Le lunghezze planari sono 1,20 volte la distanza fra i pad, con andata e ritorno quotati separatamente. I PTH attraversano tutto il PCB, ma il modello usa la lunghezza elettrica fra i centri degli strati collegati. Il modello include 0,20 mm di pista, una larghezza efficace di 0,50 mm per la stima resistiva sul piano, rame a 60 °C, foro da 0,20 mm e deposito assunto da 25 µm. Gli spessori nominali sono quelli delle due costruzioni nel [dossier stackup](../stack-high-speed.md). La resistenza comprende pista, ritorno e cilindri placcati. L'induttanza comprende un'approssimazione quasi-statica pista/piano e la somma delle induttanze parziali delle transizioni, senza mutua fra i PTH. Il riferimento In1 è un caso alternativo a piano singolo. Discontinuità locali dei piani, parassiti del package e risposta del regolatore interno richiedono un modello o misure del percorso reale.

| Strati andata/ritorno, GND C4 | R attuale → vicina (mΩ) | L attuale → vicina (nH) | Caduta attuale → vicina (mV) |
|---|---:|---:|---:|
| 7628 B.Cu/In4 | 40,92 → 31,34 | 2,97 → 2,18 | 20,66 → 16,24 |
| 7628 In3/In4 | 65,89 → 49,52 | 4,69 → 3,67 | 30,49 → 24,59 |
| 7628 In3/In1 | 68,25 → 51,89 | 7,18 → 6,00 | 43,04 → 36,35 |
| 3313 B.Cu/In4 | 40,67 → 31,09 | 1,98 → 1,43 | 15,66 → 12,47 |
| 3313 In3/In4 | 65,72 → 49,36 | 5,02 → 3,88 | 32,11 → 25,63 |
| 3313 In3/In1 | 68,56 → 52,19 | 7,56 → 6,35 | 44,96 → 38,11 |

Per la tabella, 1 µF efficace, 50 mA con salita lineare di 10 ns, plateau di 100 ns senza ricarica. ESR/ESL del condensatore assunti 20 mΩ/0,5 nH e inclusi solo nella caduta. Il massimo durante il transitorio è il maggiore fra la caduta prima del termine della salita (`I·R + L·I/tr + I·tr/(2·C)`) e quella al termine del plateau (`I·R + I·(tr/2 + th)/C`). Il limite di corrente a tempo di salita e plateau fissati è il budget diviso per il massimo dei due coefficienti di caduta per ampere. Il limite di pendenza è calcolato a carica di rampa fissata e vale se anche il termine in plateau rispetta il budget.

Sul 7628 In3/In4 con C4, la soglia passa da **41,0 a 50,8 mA** a 10 ns. A 50 mA le soglie di pendenza sono **3,94 e 5,10 mA/ns**, a fronte di 5 mA/ns nello scenario. Il limite di lunghezza planare totale è **10,92 mm** per il rapporto andata/ritorno della posa attuale e **11,67 mm** per quello della posa vicina, a parità di transizioni. Le lunghezze del modello sono 14,84 e 11,35 mm. Sul 3313 anche la posa vicina resta sopra 25 mV di 0,63 mV. Per In3/In4, cambiando il ritorno da C4 a N2/N5 aumenta la resistenza stimata del piano e scende la soglia di corrente. C4 è la prima ipotesi locale per il futuro routing, con N2/N5 da ripristinare per completare la rete di massa.

Il [risultato](result.json) contiene 36 topologie e 1.944 punti, con 0,47/1/2,2 µF, 25/50/100 mA, salita 2/10/50 ns e plateau 0/100 ns. Il campo `null` sul limite di lunghezza significa che i soli termini fissi esauriscono il budget. Il margine di 0,41 mV del 7628 nella posa vicina indica una decisione sensibile alle ipotesi. Prima dell'adozione servono budget VDDI e transitorio del componente esatto, capacità efficace al bias e verifica del percorso di andata e ritorno effettivo. Il prossimo confronto va eseguito su un candidato instradato, con continuità dei quattro raccordi, copertura locale dei piani e misura differenziale C8001.1–C8001.2 durante il carico eMMC.

## Verifiche native

KiCad 10.0.7 sulla copia privata riproduce le 121 firme `via_dangling` per tipo, severità, UUID e coordinate e le 289 aperture totali. Le firme del ratsnest differiscono per 75 coppie di estremi rispetto all'archivio. Nel corridoio cambia l'estremo GND associato a N5, che resta aperto. Il selettore USB, dopo la risoluzione degli URI storici nella copia privata, verifica 917 coppie del layout e quattro proprie, con zero nuove segnalazioni e 289 aperture. [Esito nativo](native-verification.json)

## Riproduzione

Dalla radice del repository:

```sh
R=hardware/phoenix-g1/migration-rk3562/review/emmc-vddi-loop-budget
python3 "$R/budget.py" > /tmp/emmc-vddi-loop-budget.json
cmp "$R/result.json" /tmp/emmc-vddi-loop-budget.json
```

Per le prove native usare KiCad 10.0.7 e i comandi del [checkpoint LCSC](../../experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/README.md), con PCB, progetto e regole in una copia privata e le librerie risolte rispetto alla copia. Per il selettore, rimappare gli URI assoluti storici di `usb-current-selector/fp-lib-table` alla copia locale prima di eseguire il verificatore.
