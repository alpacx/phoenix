# I2C0-CAP-AND-PULLUP

**Tenere R417 (SDA) e R416 (SCL) da 2,2 kΩ come candidati.** Lo scenario con deviazioni e 10 pF per pin rispetta la salita a 100 e 400 kHz su entrambi gli stackup. A 400 kHz, lo scenario da 50 pF per pin supera 300 ns su entrambe le linee. La disponibilità del pull-up, il livello basso dei driver e il carico effettivo restano condizioni per l'accettazione elettrica.

## Geometria e perimetro

Prenotazione server in sola lettura su `feature/i2c0-cap-and-pullup`, commit di prenotazione `f0ebd0e0873514f2426d95accd6df7693a95b974`, padre Git `3bf9346244a82cd78154db33c27e769fbadf093e`. La riga `In lavorazione` del [BACKLOG](../../BACKLOG.md) e il lock del lotto corrispondono a responsabile, padre e worktree. Il checkpoint [LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) ha hash manifest `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`, PCB `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` e PCB precedente `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La copia di lavoro conserva PCB, regole e progetto byte per byte.

| Linea | Raccordo aperto lato SoC | Raccordo aperto lato pull-up | Continuità esistente verificata |
|---|---|---|---|
| SDA | U1.AE23 (47,50 / 25,50) → U10.B1 (60,60 / 22,40), 13,462 mm | U10.B1 → R415.1 (74,49 / 33,00), 17,473 mm | R417.2 ↔ R415.1 e R415.2 ↔ U4.2 |
| SCL | U1.AG23 (47,50 / 26,50) → U10.A3 (59,80 / 22,80), 12,844 mm | U10.A3 → R414.1 (77,99 / 30,00), 19,563 mm | R416.2 ↔ R414.1 e R414.2 ↔ U4.1 |

Le distanze centro-centro in x47–80 e y21–35 mm sono riferimenti geometrici. KiCad può indicare come capo del ratsnest il segmento dell'isola anziché il pad. Il modello usa il pad più vicino di ciascuna isola, a connettività identica. Sul lato PMIC il carico comprende l'intera tratta esistente, anche fuori finestra. SDA percorre 66,77 mm su F.Cu/In2/In3 con 3 PTH e SCL 48,61 mm su F.Cu/In2/B.Cu con 4 PTH. Le vie misurano 0,45/0,20 mm. Entrambe le isole pull-up partono da 1,814 mm esistenti in F.Cu. In1/In4 sono riferimenti del modello e il rame resta fisso. Il [tentativo storico batch13](../storage-radio-io-batch13/README.md) non trovava i rami lato U10 a posa fissa nel campo provato. Le lunghezze ipotizzate qui non attestano un fanout realizzabile.

I due pad di alimentazione dei pull-up condividono la stessa isola +3V3_PMU. U4.31, sorgente di quella rail, è ancora separato. Tutti i risultati elettrici assumono la rail disponibile. La sua apertura era già documentata nella [revisione delle sorgenti di avvio](../erc-boot-sources/README.md).

## Salita e capacità

Il modello a due nodi separa il bus principale e la tratta del PMIC con R415/R414. Ricava C per millimetro da √εeff/(c Z₀) per F.Cu/B.Cu e In2/In3, usando i due [stackup candidati del progetto](../../experiments/phy-power-parallel/usb-ddr-stack-simulation.json). Integra i due poli e misura dal 30% al 70% di VPU su entrambi i nodi. Usa il peggiore dei due tempi. Il corner di salita usa VPU = 3,135 V, R al +1%, 30 µA di dispersione verso massa sul nodo PMIC e 24,22 Ω tra i nodi, inclusi 2 Ω di margine per il percorso. Questi sono parametri di screening. Pad, package e pin sono aggregati nella capacità assegnata a ciascun nodo IC. Il modello non estrae accoppiamento, antipad o ritorni lungo una geometria futura.

| Ipotesi per linea | Geometria modellata dei due raccordi | Carico assunto |
|---|---|---|
| Corto | Distanze centro-centro, lunghezza attribuita al tratto interno, quattro PTH in totale | 0,2 pF per PTH, 5 pF per nodo IC |
| Deviazione | 1,6× le due distanze, 75% interno e 25% esterno, quattro PTH in totale | 0,8 pF per PTH, 10 pF per nodo IC |
| Carico alto | Come deviazione | 0,8 pF per PTH, 50 pF per nodo IC come stress esplicito, non come specifica di pin |

Limiti adottati da UM10204, 1000 ns a 100 kHz, 300 ns a 400 kHz e 400 pF totali per linea. La salita è la stessa per entrambe le frequenze a parità di carico. Il limite cambia con la modalità. I risultati sotto usano 2,2 kΩ e mostrano l'intervallo fra i due stackup. [NXP UM10204](https://www.nxp.com/docs/en/user-guide/UM10204.pdf) · [TI SLVA689](https://www.ti.com/lit/an/slva689/slva689.pdf)

| Linea | Scenario | Salita max fra i nodi (ns) | Budget massimo per i due raccordi, 100 / 400 kHz (pF) | Capacità ancora aggiungibile dopo i raccordi, 100 / 400 kHz (pF) |
|---|---|---:|---|---|
| SDA | Corto | 51,8–53,4 | 377,2–377,7 / 128,8–129,3 | 373,1–373,9 / 124,7–125,5 |
| SDA | Deviazione | 94,4–95,1 | 360,4–360,9 / 112,0–112,5 | 352,0–352,4 / 103,6–104,0 |
| SDA | Carico alto | 332,1–332,8 | 240,4–240,9 / fuori limite | 232,0–232,4 / fuori limite |
| SCL | Corto | 49,3–52,5 | 377,4–379,4 / 129,1–131,0 | 373,5–375,1 / 125,1–126,7 |
| SCL | Deviazione | 92,3–96,5 | 360,0–362,0 / 111,6–113,6 | 351,3–353,4 / 102,9–105,0 |
| SCL | Carico alto | 330,0–334,2 | 240,0–242,0 / fuori limite | 231,3–233,4 / fuori limite |

I due raccordi assorbono 3,8–4,2 pF nello scenario corto e 8,3–8,7 pF nello scenario con deviazione. Nel secondo scenario il limite a 400 kHz equivale a circa **152 pF totali** per linea, inclusi percorso e pin, con capacità aggiunta sul nodo principale. Nel modello a carico alto il limite è già superato prima di aggiungere i raccordi. Con 1,5 kΩ lo stesso carico dà 222–224 ns ma aumenta la corrente richiesta a livello basso. Con 3,3 kΩ sale a 508–514 ns e riduce la corrente di sink. Il passaggio di frequenza richiede anche la verifica di discesa, setup/hold e temporizzazione del controller.

## Livello basso e criterio di scelta

Il [datasheet RK809 Rev. 2.3, pp. 26–27](../../../reference/RK809-5-C2939628.pdf) specifica ingresso basso fino a 400 mV, uscita bassa fino a 400 mV a 3 mA, soglia alta I²C riferita a VCC_1P8D e SCL fino a 1 MHz. Il [datasheet RK860-0 Rev. 1.2, p. 7](../../../reference/RK860-0-C19188628.pdf) indica VIL ≤ 540 mV e VIH ≥ 1,26 V per SDA/SCL. Il [datasheet RK3562 Rev. 2.1, pp. 13, 18–19](../../../reference/rk3562-datasheet-v2.1.pdf) conferma modi a 100/400 kHz e pin I2C0. I dati locali consultati non danno carico per pin, curva VOL/IOL per U1 o U10, soglia VIL del banco U1 nella configurazione effettiva o un limite di frequenza U10 utilizzabile per qualificare il bus completo.

Il calcolo DC usa 3,465 V, R al −1% e 30 µA di dispersione che immette corrente. I valori sono gli stessi a 100 e 400 kHz quando il livello ha raggiunto il regime. Rₒₙ è un parametro di sensibilità, non un valore garantito dai componenti. Per SDA valgono i casi U1/U10 in trasmissione e U4 durante l'ACK. Per SCL il caso ordinario è U1 e il caso lato U4 è solo uno stress ipotetico di sink, senza attribuire clock stretching a U4 o U10.

| Rₒₙ assunto | Sink lato principale, bus (mV) | Sink U4, pad U4 → bus (mV) |
|---:|---:|---:|
| 50 Ω | 81 | 78 → 116 |
| 133,3 Ω | 205 | 202 → 238 |
| 300 Ω | 429 | 423 → 457 |

Con 2,2 kΩ e obiettivo prudenziale di 400 mV sul nodo principale, U4 deve scendere a **365 mV o meno a 1,44 mA**. Se il pad U4 arriva a 400 mV, il modello dà circa **434 mV** lato bus. U10 ha circa 106 mV di margine rispetto al suo limite di 540 mV in quel caso, mentre il margine di U1 dipende dal suo VIL effettivo. Quando pilota U1 o U10, serve un VOL al pad di circa **399 mV o meno a 1,44 mA** per rispettare i 400 mV di U4 con il margine resistivo adottato. Con 1,5 kΩ, la soglia conservativa per U4 diventa circa **349 mV a 2,09 mA**. Il margine di salita guadagnato con 1,5 kΩ va quindi confrontato con una condizione di sink più severa.

Il dato che decide è la salita al carico reale, insieme a VOL durante ACK di U4 e U10 e durante i bit bassi di U1. Sul futuro bus chiuso, con rail alimentata, osservare simultaneamente il nodo principale e il pad PMIC dietro i 22 Ω, includendo il carico della sonda. Verificare anche la compatibilità a 3,3 V del banco U1 e il funzionamento di U10 a 400 kHz. La scelta a 100 kHz resta subordinata alle condizioni DC e di alimentazione.

## Verifica riproducibile

Da root, con KiCad 10.0.7 e Python abbinato comprensivo di `pcbnew`. Se necessario, impostare `KICAD_CLI`, `KICAD_PYTHON` e `KICAD10_FOOTPRINT_DIR`. Il DRC e il selettore operano su copie temporanee. Il report JSON su stdout è confrontabile con [evidence.json](evidence.json).

```sh
study=hardware/phoenix-g1/migration-rk3562/review/i2c0-cap-and-pullup
bash "$study/reproduce.sh" > /tmp/phoenix-i2c0-evidence.json
cmp "$study/evidence.json" /tmp/phoenix-i2c0-evidence.json
```

DRC ripetuto con 121 firme `via_dangling` coincidenti per oggetti e posizione e 289 aperture su 189 reti, con conteggi per rete invariati. Il selettore USB ha ricontrollato 917 coppie del layout e quattro proprie, senza nuove firme. Nel lotto, quattro aperture prima e dopo, zero chiusure fisiche. Restano da qualificare fanout, carico, livelli e timing sul futuro bus completo. Ore effettive non rilevate.
