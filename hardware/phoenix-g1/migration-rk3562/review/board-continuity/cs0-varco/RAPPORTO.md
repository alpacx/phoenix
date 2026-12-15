# CS0N_A da U1.B11 a U2.H4

**120 collegamenti aperti su 110 reti.** Sulla copia ricaricata KiCad 10.0.7 unisce esclusivamente le due isole di LPDDR4_CS0N_A. Le 406 isole dei pad con rete diventano 405. Il controllo riguarda tutte le 2.008 piazzole. Resta da qualificare la scheda.

## Riproduzione

| Riferimento | SHA-256 o commit |
|---|---|
| origin/hardware alla lettura del README | f35f91571029bdceb27a517b9c2191a18d3e085b |
| layout-auto-121-c2662ddd.json | 1d6509f7af29d9203648ea80e8f4650fbf91e271bfd6a5851d2f1b4a9e4d861b |
| rx-df40 | c2662dddade98c0a4b2360e4f22b81491cfb482fac0f056c0860340109266822 |
| [Azioni in µm](actions.json) | 194cd863a40de1933b1a5286e66bf3858eff72f5eddc7e147c4c8644724cb14f |
| [PCB](phy-joint.kicad_pcb) | 3dee941f5c49456db871d040448fbabb15988b46c9e3ee997fb9347754edb188 |
| [Copia con selettore](selector.json) | 4ddd1ed833b894d13747fe82f634b7faa7fa697fdc7b00bfa10f4d5aabdf9583 |

Eseguire dalla radice con TMPDIR impostata e il runtime KiCad del server.

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-cs0-varco.sh

Il [replay](../replay-cs0-varco.sh) estrae dal commit fissato il padre, il progetto, le regole, le librerie e il selettore. Ricrea il rame su copia, riempie i piani e confronta PCB e risultati. La ricetta usa i terminali del coupon cs0-isolato. La sagoma storica generava 12 corti, due errori di distanza fra conduttori e due rispetto ai fori sul padre attuale. Il nuovo percorso aggira G9 a nord e passa fra EMMC_RESET_N ed EMMC_3V3. A1_A, GPIO2 e GPIO3 restano fermi.

## Due avvisi risolti

[Confronto DRC](drc-delta.json) con tipo, severità, UUID, coordinate e molteplicità. Restano 119 firme identiche, zero aggiunte o spostamenti, zero errori. Le sole rimozioni sono due avvisi via_dangling. Il test IsConnectedOnLayer e le piste direttamente connesse rilevano F.Cu e In3.Cu dove prima risultava soltanto F.Cu. GetConnectedItems trova per ciascuna via sia U1.B11 sia U2.H4. Il selettore ripete queste misure. UUID, rete, XY, pila, anelli Ø450 µm, foro Ø200 µm e strati delle due vie sono identici.

| Via CS0N_A | XY in mm | Pista diretta aggiunta | Cucitura comune e distanza |
|---|---|---|---|
| 3a2063fc-47da-489e-a21d-d5f0a4c45bbd | 28,400 · 7,050 | 0e05912a-2c4f-58ba-abed-81528743ec59 | a805f742 · 0,955249 mm |
| ce59aa49-a16f-4d05-8a7a-eda3545d92b4 | 41,500 · 13,850 | 2976a683-31ae-55ff-8494-6eb3a55b8596 | 693eb4c1 · 0,824621 mm |

Le [verifiche native](verifica.json) includono 1.089 coppie pregresse, quella nuova e 2.200 controlli locali. La [copia USB](selector.json) verifica anche quattro coppie dedicate. I due DRC coincidono per firme di violazione e aperture per rete. Per le aperture KiCad può scegliere altri estremi del filo virtuale fra le medesime isole. Il replay ricostruisce separatamente sia il delta archiviato sia quello rigenerato e confronta le partizioni reali.

## Dimensioni e ritorni

I 21 segmenti CS0 su In3 a 76,2 µm misurano 32,526485 mm, 33,191874 mm inclusi gli accessi su F. Deviazione massima 44,775°. Il ramo da 500 µm fra le vie EMMC_3V3 41f7a8d7 e d3fe68f2 scende da 4,415426 a 4,341166 mm. [Residuo di lunghezza](budget.json) di 79,815 µm sul rail e 3,685 µm sul reset. A1_A resta a 18,564842 mm. Lo scarto geometrico fra i due segnali DDR richiede ancora verifica di timing, lunghezze elettriche e SI.

Per il passaggio, la via GND 79171a3f conserva F, In1, In4, B e la via reset c4a4510d conserva F, In3, B. Sono stati tolti soltanto anelli interni privi di contatti. Le forature, i componenti, i due piani di riferimento della cucitura e le 339 cuciture comuni sono preservati. Le distanze delle 624 vie diverse da GND alla massa comune restano identiche. Rimane il valore pregresso di 2,154635 mm al terminale d3fe68f2. Il confronto USB usa anche il selettore del padre per la via CC_OUT2_N che cambia fra configurazioni.

Su ciascun piano il guadagno vale 0,183893 mm². Lo scarto per sottrazione di poligoni di 0,002232 µm² non interseca alcuna pista o pad. [Proiezioni](projection.json) su 3.146 oggetti sia nel PCB sia col selettore. Nessun tratto modificato fuori riferimento oltre i propri antipad. Le [2.443 sezioni](sections.json) comprendono tutti i controlli del padre e le otto riserve dei rail. Distanza dalle finestre G9 e T9 rispettivamente 0,921155 e 2,896606 mm. Riserve AON, RF, termiche e meccaniche conservate.

| [Minimo residuo](cam.json) | µm oltre il limite |
|---|---:|
| CS0 verso rame | 14,761900 |
| CS0 verso foro estraneo | 15,316840 |
| EMMC_3V3 verso rame | 14,761900 |
| EMMC_3V3 verso foro estraneo | 14,000000 |
| Anello verso rame estraneo | 24,265131 |
| Foro verso rame dei piani, anche su Excellon | 0,499396 |
| Foro verso land | 120,000000 |
| Anello radiale oltre 100 µm | 25,000000 |

Il residuo di circa mezzo micrometro sul piano è nominale e richiede revisione CAM delle tolleranze. Le [misure Gerber ed Excellon](margini.json) e il [percorso](percorso.json) non qualificano il processo, l'impedenza, la potenza o il comportamento elettrico.

## Tagli

Ogni segmento nuovo CS0 e ciascuna delle due vie, interrotti a turno sulla copia, ripristinano la partizione del padre. I tagli [ereditati](inherited.json) e [locali](local.json) confrontano le impronte delle partizioni di pad con quelle del padre. Per i 1.848 tagli distinti già registrati il replay interroga la connettività incrementale delle reti tagliate, mantenendo le altre isole della ricarica completa. Ripete la ricostruzione integrale ogni 100 casi, ogni 10 confronti di percorso e per tutti i 15 interventi locali. La seconda fase dei tagli accetta soltanto i risultati della prima con lo stesso hash del circuito.

Sul ramo EMMC_3V3 la rimozione dell'intera serie riproduce il distacco di C8008 e C8009. Due segmenti da 478,117 e 420,268 µm sono più corti del diametro dei terminali di pista. Togliendo ciascuno da solo restano sovrapposizioni di 21,883 e 79,732 µm. Il taglio aggiuntivo di ciascuno dei due vicini in prove separate riproduce il distacco del padre. A fine prova tutti gli oggetti e tutte le isole tornano allo stato iniziale del candidato.
