# SECTION-RADIO · sospeso per sovrapposizione di risorse

Pad radio e gruppi rilevati su copia privata del checkpoint C1612 + R1503. Il replay con KiCad 10.0.7 conserva 121 firme DRC per tipo, severità, UUID e XY, e 287 aperture su 189 reti. Dopo refill e reload passano 921 coppie pregresse. La copia combinata con il selettore USB ripete il DRC e supera 921 coppie di layout e quattro del selettore. Il refill del solo padre conserva oggetti e piani GND In1/In4. La variante USB ha riempimenti diversi dal padre.

Il saldo sulla copia rimane **0 chiusure**. Il saldo adottato rimane **0 chiusure**. Il gate delle risorse ha preceduto qualsiasi modifica a footprint, piste o vie.

## Risorse verificate

Il registro operativo e il riferimento locale del registro pubblicato `origin/hardware` coincidono byte per byte alla revisione `e2dab9abc05e98ceb6078e6ef9e520a264be4904`. La riga SECTION-RADIO è in lavorazione per phoenix-server, `feature/section-radio`. I lock SECTION-RADIO e zona-sezione-RADIO confermano titolare, worktree e padre `294b5282be5d9ad37dc1f094461fe52a8d2107b6`. La revisione di prenotazione cambia soltanto il registro rispetto al padre. Il manifest C1612 + R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB estratto dal padre ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`.

Il lock **WIFI** di **codex-root** conserva il lato periferiche e la sua riga è **Da correggere**. Il registro conserva aperte le richieste di delega per pull-up lato U25 e oscillatore Y2002. La delega IO a SECTION-PERIPHERALS esclude RADIO. Il lock **zona-U1-escape** di **codex-root** conserva U1 e il corridoio verso U5. La prenotazione SECTION-RADIO consente la valutazione sull'intera sezione, mentre i lavori che impegnano le risorse riservate richiedono coordinamento esplicito. Un worktree storico assente lascia il lock in vigore secondo BACKLOG.

## Disposizione dei gruppi

Le coppie seguenti rappresentano gli archi DRC tra isole. In [evidence.json](evidence.json) ogni arco riporta UUID, strato nella descrizione KiCad e XY in mm. Gli archi del DRC archiviato e quelli della nuova esecuzione possono scegliere oggetti diversi sulla stessa isola. Il file conserva entrambe le rappresentazioni e la composizione delle isole.

| Gruppo | Archi aperti | Disposizione |
|---|---:|---|
| SDIO CLK, D1 e D2 | 4 | **Bloccati.** U1.U25–U25.17, U1.V25–U25.19 e R2011.1, U1.T25–tronco D2 presso (64,20 / 25,6875). Servono l'accesso a U1, la terminazione lato WIFI e la verifica congiunta di ritmo SDIO, carico, vie e riferimento. Lo studio SDIO-CLK-DATA-WINDOW è di sola lettura. |
| SDIO D0, D3 e CMD | 6 | **Bloccati.** U1.U26/T26/T27, U25.18/15/16 e R2010/R2013/R2014. La variante con pull-up sul fronte e quella sul retro impegnano il lock WIFI. Sul retro il registro richiede anche il rispetto di PHY_RXD1. Il precedente cambio di percorso sulla dorsale +5V_MAIN coinvolge PWR e ha introdotto una via pendente. Il gruppo D2 locale U25.14–R2012.1 è già continuo. |
| Abilitazione WLAN | 1 | **Bloccata.** U1.1J14 verso il ramo U25.12/R2002.1. Richiede l'uscita in zona-U1-escape e il raccordo al ramo WIFI. WIFI_HOST_WAKE è già un'isola connessa. |
| Oscillatore Wi-Fi | 5 | **Bloccati.** U25.10–Y2002.1–C2008.1 su XIN, U25.11–R2004.1 su XOUT e Y2002.3–R2004.2/C2009.1 su XTAL_OUT. Un collegamento a pose fisse attraversa aree adiacenti. Il riposizionamento dei passivi richiede la delega WIFI/IO e la finestra presso Y2002/J2 prevista dal registro, con ritorni C2008/C2009 conservati. LPO e LPO_SRC sono già continui. |
| RF e antenna | 2 | **Bloccati.** U25.2–R2001.1 e R2001.2–J2001.1. L'adattamento lato modulo impegna WIFI; quello lato J2001 richiede compatibilità con il percorso meccanico del coassiale. Il coupon storico mostra vincoli distinti: otto violazioni di larghezza per 3313 e aperture di tre pin passanti Ethernet nel riferimento 7628. I due ritorni J2001.2/3 appartengono al gruppo GND radio già connesso. |
| Alimentazioni, ritorni e supporto BLE | 0 locali | **Verificati per continuità del padre.** U26, +3V58_WIFI, FB2001, WIFI_VBAT, buck di U25, alimentazione I/O e ritorni locali appartengono ai rispettivi gruppi connessi. I pad GND previsti per il modulo e J2001 sono inventariati. La continuità CAD lascia aperte le qualifiche elettrica, RF e meccanica. |

Sulle reti condivise l'audit identifica due archi +3V3_IO e sette GND ancorati al gruppo che contiene anche carichi radio. Sono interfacce remote della dorsale e di U1/eMMC, fuori dal saldo radio di 18 archi su 12 reti. La loro chiusura resta alle sezioni adiacenti. Il file distingue gli archi remoti dalle isole locali connesse.

Riferimenti tecnici pregressi consultabili sul padre: [uscite D0/D3](../../experiments/phy-power-parallel/wifi-318-d0-d3-bias-and-escape.json), [pull-up frontali](../../experiments/phy-power-parallel/sdio-radio-front-pullup-screen.json), [deviazione SDIO/5V](../../experiments/phy-power-parallel/sdio-radio-detour-native-coupon.json), [riferimento RF](../../experiments/phy-power-parallel/rf-external-reference-obstructions.json). Si tratta di esperimenti su padri storici. La sospensione riguarda la delega e le finestre condivise, senza pronunciare un'impossibilità geometrica sul padre corrente.

## Ripresa del lotto e ipotesi distinte

Verificati nuovamente il registro operativo contro `origin/hardware`, i quattro lock del lotto e delle interfacce WIFI/U1, lo SHA del manifest nel checkout e lo SHA del PCB estratto da Git. La verifica nativa sui file di replay salvati ha rigenerato `evidence.json` byte per byte. Un nuovo DRC su padre, copia ricaricata dopo refill e combinato USB ha confermato tutte le firme, i conteggi e le continuità. Nel nuovo report KiCad ha scelto un altro segmento della stessa isola per un arco +3V3_IO e uno WIFI_REG_ON. La connettività nativa conferma entrambe le equivalenze e gli altri campi del JSON coincidono.

- **SDIO.** La consegna `7ede042fdf53` confronta F.Cu, B.Cu, In2 e In3 sul padre LCSC. D2 incontra +3V3_PHY in tutte e quattro le ipotesi. La posa prevalente sul retro aggiunge il conflitto fra i due fori CLK/D1 (0,494 mm contro 0,650 mm di separazione nominale nello screening). Il budget High Speed dipende dal tCO host garantito. Per provare un fanout sul padre corrente servono le finestre U1/WIFI e il coordinamento PHY.
- **Ramo antenna indipendente.** La consegna `09e7822297c7` valuta R2001 a sede fissa, presso U25 e presso J2001. La sede fissa conserva il piazzamento e richiede circa 26,68 mm di proiezione minima sul fronte per il solo ramo R2001.2–J2001.1. La sede presso J2001 riduce quella proiezione a circa 1 mm e richiede di riposare l'intero adattamento, inclusa la transizione del ramo U25. Il modello storico rileva campioni senza riferimento anche su questa seconda ipotesi. Resta da concordare la sede R2001 e lo stack a 50 Ω con il relativo ritorno.
- **Interfaccia meccanica RF.** La consegna `17094458c24b` individua un coassiale verso sud-ovest con 0,277 mm di gioco usando i courtyard sul modello LCSC. Nello scenario da 1,00 mm di estrazione verticale la figlia va rimossa prima di scollegare il plug. Per l'ipotesi R2001 presso J2001 va preservato anche l'inviluppo del cavo e dello sgancio. La geometria montata e il pigtail restano da verificare.

I tre studi sono recuperabili con `git show <commit>:hardware/phoenix-g1/migration-rk3562/review/<studio>/README.md`, usando nell'ordine le cartelle `sdio-clk-data-window`, `wifi-rf-match-placement` e `mech-j2001-coax-service-path`. I numeri di screening appartengono al padre storico indicato nelle consegne.

## Replay

Dalla radice del repository con KiCad 10.0.7, il relativo Python con `pcbnew` e la libreria standard (variabile KiCad `KICAD10_FOOTPRINT_DIR`):

```sh
work=$(mktemp -d)
bash hardware/phoenix-g1/migration-rk3562/review/section-radio/stage.sh "$work"
python3 "$work/audit.py" prepare "$work"
kicad-cli pcb drc --format json -o "$work/fresh.json" "$work/phy-joint.kicad_pcb"
for variant in refill selector; do
    kicad-cli pcb drc --format json -o "$work/$variant/drc.json" "$work/$variant/phy-joint.kicad_pcb"
done
python3 "$work/audit.py" verify "$work" > "$work/evidence.json"
```

Lo staging estrae solo i file necessari dal commit padre e normalizza le librerie nel progetto temporaneo. Il replay combinato riapplica la variante USB esistente sul padre in una cartella separata. Il risultato riproducibile di questo lotto è l'inventario con il replay del riferimento, con delta radio vuoto.
