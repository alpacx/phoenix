# Canale A · corridoio In3 per il byte 0 con via standard

Il byte 0 del canale A ha **10 reti su 11** con una via passante originale compatibile a ogni estremità, contro **9 su 11** per il byte 1. Il tratto centrale su In3 fra x = 34,200 e 37,500 mm ha spazio per DQS0P, DQS0N e DM0. Qui le tre piste mantengono 0,200 mm di gap fra bordi e la mezzeria è sempre sopra In4 riempito. Gli accessi alle vie esistenti non risultano raggiungibili nelle condizioni provate. Restano aperti anche i DQ e il lancio DQ1 lato U1.

L'analisi usa PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. L'inventario KiCad parte dai gruppi connessi alle sfere e verifica vie F.Cu–B.Cu Ø 0,450/0,200 mm. Un lancio viene contato come compatibile se dalla sua mezzeria è possibile iniziare una pista In3 da 0,200 mm con 0,200 mm dal rame estraneo e 0,250 mm dai fori nella posizione iniziale. È il controllo del punto iniziale del lancio, seguito dalle prove di uscita. [Dati e misure](channel-a-in3.json)

| Byte del canale A | Vie standard collegate a U2 | Vie standard collegate a U1 | Coppie di lanci via–via con margine locale | Uscite U1 senza via |
| --- | ---: | ---: | ---: | --- |
| 0 | 11 | 10 | 10 | DQ1_A, U1.B8 a (40,000, 14,000) mm |
| 1 | 11 | 9 | 9 | DQ13_A e DQ14_A, U1.B4 e U1.A3 |

Sul byte 0, DQS0P precede DQS0N in Y presso entrambi i package. Il riuso delle vie non richiede un'inversione dell'ordine elettrico lungo questo corridoio.

| Rete | Sfera U2 e via originale (mm) | Sfera U1 e via originale (mm) |
| --- | --- | --- |
| DQS0P_A | D3 → (27,600, 4,450) | 1A3 → (39,600, 15,450) |
| DQS0N_A | E3 → (27,600, 5,100) | 1B3 → (39,600, 16,100) |
| DM0_A | C3 → (27,600, 3,800) | B7 → (39,500, 13,850) |

## Corpo del corridoio fra i package

Il tratto da 3,300 mm segue x = 34,200–37,500 mm a y = 11,250 per P, 11,650 per N e 12,050 mm per DM. Lo spazio continuo per le mezzerie è y = 11,065685–12,223367 mm, largo **1,157682 mm**. A questa larghezza entrano tre piste da 0,200 mm a passo 0,400 mm. I confini sono il comando CA1_A già collegato su In3, UUID `8f31e011-e6a1-4abc-94b4-5307f281e2dd`, e il reset memoria, UUID `9e53c49a-4dfe-4d63-8e45-27f2b9b46992`.

| Traccia | Minima distanza dal rame estraneo | Rilievo In4 sulla mezzeria |
| --- | ---: | --- |
| DQS0P_A | 0,330330 mm, rispetto a CA1_A | 100% |
| DQS0N_A | 0,410329 mm, rispetto a LPDDR4_RESETN | 100% |
| DM0_A | 0,256460 mm, rispetto a LPDDR4_RESETN | 100% |

Per undici piste parallele servono 4,000 mm continuativi fra la prima e l'ultima mezzeria. A x = 35,000 mm c'è una luce singola da 5,980262 mm. Scende a 3,605297 mm a x = 36,000 e a 1,522660 mm a x = 37,500 mm. Queste sezioni misurano il passaggio approssimativamente perpendicolare alla linea di taglio. La disponibilità su una sola sezione non basta a mantenere tutto il byte nello stesso gruppo di piste fino al SoC.

Nel tratto x = 34,200–37,500 mm, considerando insieme le sezioni e limitando la ricerca a rette orizzontali uguali lungo l'intero tratto, l'unico altro intervallo utile è y = 18,097913–18,275000 mm. Ospita una sola pista e ha GND e LCD_DC ai bordi. Il massimo nella finestra y = 1,500–18,750 mm è quindi **quattro piste rettilinee**. Il corridoio centrale testato può riservare DQS± e DM. Gli otto DQ richiedono altre finestre o traiettorie con svolte.

## Accessi dai lanci standard

Su In3, le rette fra le 10 coppie di vie presenti hanno da 8 a 20 riscontri con rame o fori estranei. Una ricerca indipendente per rete prova raccordi con svolte nella finestra x = 22,250–42,000 e y = 0,250–18,750 mm. Usa griglia 0,025 mm con otto direzioni, ostacoli estratti dal PCB e verifica analitica segmento–segmento o segmento–foro. In questo screening nessuna coppia via–via risulta connessa. Per DQS, il grafo che avanza entrambe le polarità insieme prova sei sezioni di uscita a nord, ovest e verso il corridoio. Raggiunge 2.621 stati presso U2 con centro entro x = 27,000–28,200 e y = 4,525–5,075 mm. Nessuna sezione terminale è raggiunta.

La ricerca verso il corpo centrale è stata ripetuta anche separatamente dalle vie U2 e U1. La distanza residua sottostante è la corda fra il nodo raggiungibile più vicino al corpo e il relativo punto di ingresso. Le interferenze elencate appartengono alla proiezione della corda residua. Il JSON conserva coordinate e UUID completi.

| Segnale | Accesso U2 · distanza residua e vincolo principale | Accesso U1 · distanza residua e vincolo principale |
| --- | --- | --- |
| DQS0P_A | 3,443563 mm, CA1_A su In3 | 4,174476 mm, reticolo DQ12/DQ0/DQ4/DQ7 |
| DQS0N_A | 8,375149 mm, CA1_A, vie GND, +1V1 e vie CA | 3,795557 mm, stesso reticolo DQ12/DQ0/DQ4/DQ7 |
| DM0_A | 4,173503 mm, CA1_A su In3 | 1,475212 mm, vie DQ12_A e DQ15_A |

Il ramo DQS0P può raggiungere (35,750, 8,175) mm da U2, dove CA1_A separa il nodo dall'ingresso del corridoio. Due segmenti della connessione sono `2ca14f9d-80b6-49bf-b461-0d7743438fea` e `6eb41ca6-eb52-47ee-b571-7752ca8a8046`. Il ramo N resta nell'area dei land U2. Fra i punti di contesa della corda N, il rail +1V1 ha UUID `798a295b-2092-4ec3-bf7e-63bc94468b26`. Sul lato U1, la via DQ4_A `74dc27ad-fed0-445c-b1d3-9023c046180c` è uno degli ostacoli vicini all'uscita DQS. DM0 si avvicina al corpo da (37,475, 13,525) mm. Per la corda residua, la via DQ15_A `2d3b4f85-e890-4c7d-b493-e26bcb5a19e1` manca del margine di 0,291983 mm.

## Perimetro della prova successiva

Riservare i tre tratti centrali come possibile corpo di DQS±/DM. Verificare insieme i lanci U2 prima di modificare la connessione CA1_A già chiusa e le vie del +1V1. Lato U1, provare per primo l'accesso DM nel riquadro di DQ12/DQ15. Il riassetto delle vie condivise richiede coordinamento con il byte 1 A. Un candidato per tutto il byte deve anche aggiungere il lancio DQ1_U1 e predisporre otto uscite dati separate dal corpo DQS/DM. La lunghezza di 3,300 mm, il buon riferimento locale e le vie già connesse ai pad descrivono soltanto i tratti verificati. Antipad, skew, copertura a larghezza finita, impedenza e prossimità fra strati vanno verificati prima di proporre la chiusura del byte.

Il modello considera su In3 le piste rettilinee e le vie ottenute da KiCad. La proiezione di riferimento usa il riempimento GND salvato su In4, campionato ogni 0,025 mm o meno. La ricerca circoscrive l'esito alla geometria su griglia e ai margini indicati. Tutte le misure sono riferite al checkpoint esistente.

## Riproduzione

Dalla root del worktree, KiCad 10.0.7 su macOS con NumPy nel Python di KiCad.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562
r="$d/experiments/phy-power-parallel"
o="$d/review/mem-byte-lane-review"
scratch=$(mktemp -d)
PYTHONDONTWRITEBYTECODE=1 "$p" "$r/runs/mem-u2-local-width/inventory-signals.py" "$r/runs/eth-cfg-ext" "$scratch/inventory.json"
PYTHONDONTWRITEBYTECODE=1 "$p" "$o/channel_a_in3.py" "$scratch/inventory.json" > "$scratch/geometry.json"
cmp "$scratch/geometry.json" "$o/channel-a-in3.json"
```

Zero collegamenti chiusi. Il checkpoint del PCB conserva il proprio hash.
