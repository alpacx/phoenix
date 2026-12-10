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

## Verifica della riapertura RADIO-SDIO-GROUP-A

Il registro operativo coincide con il file in `origin/hardware` a
`342f8b9bd52915992ad6bb024d59fe2c974fb221`. La riga riapre SECTION-RADIO
per phoenix-server su `feature/section-radio`. I due lock di sezione
confermano il worktree e il padre `294b5282be5d9ad37dc1f094461fe52a8d2107b6`.
Manifest e PCB coincidono con gli SHA-256 sopra. Il controllo locale del
PCB adottato e dei processi KiCad non ha rilevato scrittori. I worktree
storici WIFI e zona-U1-escape sono assenti, ma i rispettivi lock di
codex-root sono presenti. Il registro mantiene in attesa la delega WIFI/IO
delle sedi di origine e della finestra B.Cu presso U25.15/16/18. Il
subentro IO di SECTION-PERIPHERALS esclude esplicitamente RADIO. La nota di
riapertura identifica l'obiettivo SDIO, senza svincolare quelle risorse o
quotare l'intera finestra. SECTION-MEMORY è sospesa nel medesimo registro.

[inventory_sdio.py](inventory_sdio.py) genera [sdio-before.json](sdio-before.json)
dal PCB padre. Il file riporta XY, UUID e strati dei pad SDIO di U1 e U25,
i cinque pull-up, le piste di segnale e i contatti geometrici dei raccordi
+3V3_IO ai pad 2. I contatti geometrici servono a individuare i raccordi da
verificare, senza attribuire loro esclusività. Ripetendo l'inventario sul
padre staged si ottiene lo stesso JSON.

```sh
python3 hardware/phoenix-g1/migration-rk3562/review/section-radio/inventory_sdio.py \
    "$work/phy-joint.kicad_pcb" > "$work/sdio-before.json"
```

- **Ipotesi prioritaria.** I tre pull-up presso U25.18/15/16 riprendono
  l'impostazione dei tentativi locali D0/D3 e del coordinamento B.Cu che
  include CMD. La riposa combinata di due fanout sarebbe una modifica
  aggiuntiva. Sul padre l'unico rame di segnale SDIO esistente è costituito
  dai due segmenti B.Cu WIFI_D2
  `caedaa15-871d-4dcc-baeb-a5281a79f7b4` e
  `0435d4dd-5e06-4387-87bb-73cabd2e2df7`, larghi 0,20 mm.
  Entrambi servono lo stesso collegamento già continuo U25.14–R2012.1.
  La prima pista parte da (64,20 / 25,6875) mm, la seconda da
  (64,20 / 26,1775) mm. Il loro spostamento richiede il ripristino di D2.
  Un secondo fanout indipendente, o una deviazione del rame PHY, richiede
  una finestra autorizzata distinta. I cinque pull-up conservano la
  connessione di alimentazione da verificare nella futura riposa.
- **Ostacoli alternativi.** La riposa di R2004/C2009 per l'oscillatore è
  distinta dai pull-up e richiede la delega WIFI/IO e la finestra presso
  Y2002/J2 compatibile con Y1. La riposa di R2001 per l'antenna richiede
  gli innesti autorizzati presso U25.2 e J2001.1, oltre alla verifica dello
  stack e dell'inviluppo coassiale. Lo studio RF già prenotato consente
  analisi in sola lettura. Il raccordo WLAN_REG_ON richiede entrambi i
  confini WIFI e zona-U1-escape. Le alimentazioni e i ritorni locali
  risultano continui sul padre. Rimane valida la classificazione dei
  18 archi radio su 12 reti riportata sopra.

Il replay fresco in directory nuova con KiCad 10.0.7 conferma
**287 aperture su 189 reti, 121 firme DRC UUID/XY, 921 coppie pregresse
e quattro USB sul combinato**. Il refill del padre conserva oggetti e
piani GND In1/In4, con SHA PCB identico. Il combinato USB ha SHA-256
`4491871b58188673531ad40e8d122bef1299cd3f50f7900afd51817ff3e99ee1`
e conserva le firme DRC dopo reload. Nel report fresco KiCad ha
selezionato U25.14 al posto del segmento D2 allo stesso XY e un altro
segmento per WIFI_REG_ON. La connettività nativa conferma le due
equivalenze sulle rispettive isole.

Ore di riposa CAD: **0**. Il gate delle risorse ha preceduto l'A/B con
rimozione temporanea. Connessioni perse **0**, ripristinate **0**,
chiusure su copia **0**, adottate **0**. Margini foro-pad, timing e
ritorni di una posa nuova restano da misurare su un delta autorizzato.
