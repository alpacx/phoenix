# SDA tra il convertitore CPU e R415

Sul padre ufficiale AG15, U10.B1 raggiunge R415.1 e R417.2. Restano 250 unioni aperte su 179 reti. Il taglio della prima via SDA ricrea esattamente le partizioni del padre. Passano le 959 coppie ereditate, la coppia nuova, i controlli locali e le quattro coppie del selettore USB. Il confronto DRC per UUID e coordinate conserva le 121 firme e le impostazioni del progetto. U1.AE23 rimane separato.

Padre `layout-auto-251-7dcd3e91.json`, commit `5ffea17b1c08afce9bebb90f1aba1d85e06c4738`, SHA-256 PCB `7dcd3e91116eba92cf3d9a4d80fca8ed5e37662a4f7ad0f661af9333fb4a03b0`. Candidato `2f0e9e137c11d6c410d36e0dbf8d7b10adf7fa266a40ab67ec92fc051f398818`. Dalla root eseguire `PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-sda-b1-r415.sh` con TMPDIR impostata.

## Geometria e margini nominali

R1002 ruota a −80° e passa a (59,550; 24,000) mm. Il raccordo di CPU_BUCK_EN e quello del bias +3V3_PMU terminano sui due pad riposati. La dorsale +5V_MAIN su In2 resta larga 0,80 mm e il tratto modificato si accorcia di 0,076 mm. RESET_N mantiene la larghezza di 0,20 mm e si allunga di 1,011 mm. Componenti e vie della sezione PHY conservano la posizione.

Il ramo SDA misura 33,529 mm, largo 0,20 mm, con cinque PTH da 0,45/0,20 mm. La minima distanza sul Gerber è 201,003 µm rispetto a ETH_MDI0_N su In2, con 1,003 µm residui. Il minimo margine foro–rame tracciato è 6,425 µm e il minimo foro–piano è 0,499 µm oltre i 250 µm richiesti. La differenza Excellon corrisponde esattamente ai cinque fori. Tolleranze di processo e accoppiamento verso MDI restano da qualificare.

I due piani GND conservano ciascuno un solo contorno. Nessun oggetto pregresso rimasto fisso perde più di 1 µm² di proiezione GND. Sul rame SDA nuovo 1,075 mm² cadono fuori dalla proiezione GND adiacente. Le distanze delle transizioni SDA dalla via GND comune ai due piani più vicina vanno da 0,752 a 3,275 mm. Sul rame modificato di +5V_MAIN la superficie fuori proiezione cresce da 2,471 a 3,128 mm², su RESET_N scende da 0,415 a 0,303 mm². La misura in pianta non qualifica impedenza di ritorno, EMI o risposta al carico.

Sui due stackup del progetto il modello RC con R417 da 2,2 kΩ, 0,8 pF per via e 10 pF per nodo stima una salita massima di 93,56 ns. Il minimo budget residuo per il completamento lato SoC a 400 kHz è 104,40 pF. Nello scenario da 50 pF per pin si arriva a 331,27 ns, oltre 300 ns. Il budget presuppone il pull-up alimentato. Carico, livelli e tempi effettivi richiedono misure sul montaggio.

[Delta per oggetto](drc-delta.json) · [Forature, lunghezze e modello RC](rame.json) · [Ritorni per oggetto](ritorni.json) · [Selettore USB](selector.json) · [Continuità](verifica.json)
