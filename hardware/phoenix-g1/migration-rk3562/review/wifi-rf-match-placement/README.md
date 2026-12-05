# WIFI-RF-MATCH-PLACEMENT

Predisporre la revisione di R2001 **presso il connettore** come prima ipotesi per un'interfaccia quasi 50 Ω. Nello scenario nominale riduce la perdita simulata da 0,79 a 0,24 dB sul 3313 e da 0,60 a 0,19 dB sul 7628. Il vantaggio sulla posa presso U25 è di soli 0,014–0,016 dB e cambia con il carico. Con un carico capacitivo come 50−j20 Ω e sorgente da 50 Ω, la posa presso U25 vince su entrambi gli stack. All'estremo del reticolo dei parassiti basta perdere 0,4–0,5 dB di return loss per portare la posa presso J2001 sotto la soglia di 10 dB. La scelta resta condizionata al percorso di ritorno e all'impedenza misurata.

## Perimetro e integrità

La riga attiva del registro, la copia del branch hardware, il riferimento locale `origin/hardware` e il lock del lotto corrispondono alla prenotazione `phoenix-server`. Il commit di prenotazione `2820e00680fee22f18c16c79cd7df08747ec149a` ha padre `e87b5ec995d5eb510686e5a101ed42a9b7396445`. L'autorizzazione copre lo studio in sola lettura entro x30–69, y15–37 mm. Le risorse condivise Wi-Fi e meccaniche restano disponibili ai rispettivi titolari durante l'analisi perché questa lavora su una copia privata con accesso in lettura.

| Verifica | Risultato |
|---|---|
| SHA-256 manifest LCSC | `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe` |
| SHA-256 PCB LCSC | `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` |
| SHA-256 PCB precedente PHY_CFG_EXT | `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0` |
| Continuità e DRC archiviati LCSC | 917 coppie CAD + 4 USB, 121 firme `via_dangling`, 289 aperture su 189 reti |
| Ripetuto sulla copia | Hash prima e dopo, pad e UUID, assenza di piste/vie sulle due reti RF, riconciliazione delle due aperture con il DRC archiviato, proiezione sui riempimenti salvati |
| Chiusure del lotto | 0. U25.2–R2001.1 e R2001.2–J2001.1 restano aperte per il successivo lotto CAD. |

KiCad CLI e pcbnew assenti nell'ambiente. Le verifiche native cumulative vengono dal [checkpoint LCSC](../../experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/README.md). Il replay Python legge direttamente il PCB, conferma il suo hash e rilegge gli inventari nativi salvati.

## Pad, ipotesi geometriche e ritorni

| Pad | XY in mm | Faccia e funzione |
|---|---|---|
| U25.2 | 67,1875 / 16,400 | B.Cu, WIFI_RF |
| R2001.1 / .2 | 30,990 e 32,010 / 35,500 | F.Cu, WIFI_RF e WIFI_ANT, serie 0 Ω |
| J2001.1 | 53,000 / 19,025 | F.Cu, WIFI_ANT |
| J2001.2 / .3 | 51,525 e 54,475 / 17,500 | F.Cu, GND |

| Configurazione | R2001.1 → .2 ipotetici | Transizione B→F | Lunghezze delle sezioni del modello in mm |
|---|---|---|---|
| Attuale | Pad sul PCB LCSC | (32,500; 34,000) | B 38,897 / F 2,128 / F 26,683 |
| Presso U25 | (68,000; 16,400) → (68,000; 17,420), retro | (54,650; 15,025) | B 0,812 / B 13,563 / F 4,327 |
| Presso J2001 | (54,800; 19,650) → (53,780; 19,650), fronte | (54,650; 15,025) | B 12,613 / F 4,627 / F 1,000 |

Le sezioni rettilinee sono limiti inferiori delle lunghezze per i punti scelti. La proiezione ai bordi e al centro della futura pista, ogni ≤0,20 mm, trova campioni fuori da In1/In4 rispettivamente **85/1029, 31/294, 23/288** sul 3313 e **84/1029, 29/294, 22/288** sul 7628. Il replay conserva le coordinate dei campioni per distinguere i varchi del piano dalle particolarità dei pad. La proiezione è uno screening del riferimento già riempito. Restano da verificare clearance, ingombri, antipad dopo refill e percorsi effettivamente instradabili.

Sulla copia LCSC, J2001.2 raggiunge la PTH a (51,525; 18,970) con 0,700 mm di pista da un punto interno al land. J2001.3 raggiunge la PTH a (54,700; 15,800) con 1,475 mm. U25.1 raggiunge la PTH a (67,200; 14,700) con 0,800 mm. Il replay associa a ogni ramo gli UUID della pista e del foro.

Per la transizione presso J2001, le due PTH GND esistenti a (54,700; 15,800) e (55,800; 14,700) distano 0,777 e 1,195 mm dal centro ipotetico. I due raggi formano un angolo di circa 102°. Per la transizione presso la posa attuale, la prima PTH GND dista 2,649 mm. La stima usa un'induttanza di anello variabile per incorporare ritorno e barilotto del segnale. La distanza XY da una PTH non basta a ricavare l'induttanza o a dimostrare la chiusura del ritorno. Il primo sito presso J2001 viene dal [precedente screening 3313](../../experiments/phy-power-parallel/ufl-rf-transition-3313.json), il cui reticolo usciva dalla finestra di questo lotto. Sul PCB storico, le ricerche del percorso completo raggiunsero **0/2** transizioni candidate sul 3313 e **0/82** sul 7628. Il replay distingue lo SHA di quelle ricerche dal PCB LCSC. Le geometrie nominali da 50 Ω sono **0,154 mm** sul 3313 e **0,338 mm** sul 7628. Nello studio precedente il 3313 incontrava la regola di larghezza 0,20 mm. Nessuna deroga è inclusa qui. [Studi stack e vincoli](../stack-high-speed.md)

## Modello in banda 2,400–2,4835 GHz

Cascata ABCD di microstrisce, lanci capacitivi a U25 e J2001, R2001 con ramo serie 0,10 Ω + 0,20 nH e 0,08 pF a massa per lato, PTH con induttanza serie di anello e capacità a massa divisa ai due estremi. Valori nominali PTH 0,65 nH e 0,20 pF, oltre a 0,12 pF per lancio esterno. Il piano di riferimento è In4 sul retro e In1 sul fronte. Il calcolo usa gli stessi parametri di impedenza per le due facce come ipotesi di stack simmetrico e usa εeff 3,3954 e 3,3283 dal modello precedente come proxy. Attenuazioni ipotetiche a 2,45 GHz sul retro 0,012 e 0,009 dB/mm, sul fronte l'85% di tali valori, scalate con √f. I dati dei lanci e delle perdite vanno sostituiti con quelli dello stack e dei componenti effettivi. La banda è campionata ogni 2 MHz più il bordo superiore.

| Stack | R2001 | Return loss minimo a 50 Ω | Perdita d'inserzione in banda a 50 Ω | RL minimo nel reticolo a 50 Ω |
|---|---|---:|---:|---:|
| 3313 | Attuale | 23,28 dB | 0,784–0,793 dB | 11,61 dB |
| 3313 | Modulo | 21,34 dB | 0,250–0,259 dB | 10,08 dB |
| 3313 | Connettore | 23,09 dB | 0,234–0,243 dB | 9,59 dB |
| 7628 | Attuale | 22,88 dB | 0,597–0,603 dB | 11,26 dB |
| 7628 | Modulo | 21,48 dB | 0,195–0,203 dB | 9,99995 dB |
| 7628 | Connettore | 23,25 dB | 0,181–0,189 dB | 9,54 dB |

Il reticolo incrocia fattori di lunghezza 1/1,25/1,50, induttanze 0,25/0,65/1,25 nH, capacità PTH 0,08/0,20/0,40 pF, capacità di lancio 0,04/0,12/0,25 pF per estremità e deviazioni di impedenza −5/0/+5 Ω. Per sorgente o carico complessi si riporta la perdita di guadagno trasduttivo, che comprende il disadattamento, e la riflessione in onde di potenza al piano di U25. Il modello non include le perdite dei varchi reali nei piani, l'accoppiamento 3D del connettore, il cavo o il case.

## Limiti a 10 dB e impedenze che cambiano la scelta

| Stack | R2001 | L di anello max con C = 0,20 pF | C PTH max con L = 0,65 nH | Lunghezze raggiunte a 50 Ω senza attraversare 10 dB |
|---|---|---:|---:|---|
| 3313 | Attuale | 3,215 nH | 1,118 pF | 194,49 / 10,64 / 133,42 mm |
| 3313 | Modulo | 2,234 nH | 1,407 pF | 4,06 / 67,82 / 21,63 mm |
| 3313 | Connettore | 2,320 nH | 1,373 pF | 63,06 / 23,14 / 5,00 mm |
| 7628 | Attuale | 3,178 nH | 1,072 pF | 194,49 / 10,64 / 133,42 mm |
| 7628 | Modulo | 2,220 nH | 1,396 pF | 4,06 / 67,82 / 21,63 mm |
| 7628 | Connettore | 2,310 nH | 1,358 pF | 63,06 / 23,14 / 5,00 mm |

I massimi di L e C valgono con l'altro parassita fisso al nominale e le lunghezze della tabella geometrica. Sono i primi limiti rilevati partendo da zero nella scansione, affinati per bisezione. I due massimi non costituiscono una coppia ammissibile. A 50 Ω il limite di return loss non interviene entro il fondo scala di 5× delle lunghezze nominali. Queste quote sono limiti inferiori del massimo RF nel modello, che può beneficiare di attenuazione, e possono eccedere le dimensioni fisiche del corridoio. Il replay estende anche ogni ramo singolarmente fino a +70 mm e riporta il primo attraversamento per ciascuno dei quattro carichi reattivi campione e per 50 Ω. Ad esempio, con 35−j20 Ω presso U25 sul 7628, l'estensione simultanea si ferma a circa **+2,3%**, cioè **0,831 / 13,88 / 4,43 mm**, e L scende a **0,745 nH** a C nominale. Presso J2001 sul 7628, con 75−j20 Ω, l'estensione si ferma a circa **+62%**, cioè **20,44 / 7,50 / 1,62 mm**. Il criterio considera il primo fallimento campionato perché la fase può ripristinare il margine dopo un intervallo respinto.

La scelta minimizza la perdita massima in banda tra le configurazioni che raggiungono 10 dB. A sorgente 50 Ω e R di carico 50 Ω, questi sono gli intervalli campionati della reattanza X in passi da 5 Ω. Una riga senza preferenza indica che le tre pose falliscono la soglia.

| X del carico | 3313 | 7628 |
|---|---|---|
| −60…−40 Ω | Nessuna | Nessuna |
| −35…−5 Ω | Modulo | Modulo |
| 0…+40 Ω | Connettore | Connettore |
| +45 Ω | Attuale | Nessuna |
| +50…+60 Ω | Nessuna | Nessuna |

Variando la sorgente a 35+j15 Ω, a carico 50+j0 Ω vince la posa modulo su entrambi gli stack. A sorgente 65−j15 Ω e carico 50+j30 Ω vince la posizione attuale nel modello, con la penalità geometrica del percorso lungo. Il risultato contiene tutti gli intervalli discreti sulla griglia R = 20…100 Ω e X = −60…+60 Ω per tre sorgenti. I dati locali usati non forniscono le impedenze complesse di sorgente e antenna al piano dei lanci. La decisione fra modulo e connettore richiede una misura VNA de-embedded di antenna, lancio e transizione sullo stack scelto e l'impedenza o la rete di adattamento prescritta per U25.

## Riproduzione

Dalla radice del worktree, con Python 3 e libreria standard. Il replay verifica casi analitici di linea ideale adattata, carico da 25 Ω e conservazione della potenza su una reattanza serie ideale.

```sh
D=hardware/phoenix-g1/migration-rk3562/review/wifi-rf-match-placement
python3 "$D/replay.py" | cmp "$D/results.json" -
```

[Replay](replay.py) · [Dati e limiti per frequenza, parassiti e carico](results.json) · [Geometrie di partenza](../../experiments/phy-power-parallel/wifi-selector-impedance-model.json)
