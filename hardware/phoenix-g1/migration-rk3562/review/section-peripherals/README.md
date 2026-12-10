# SECTION-PERIPHERALS — Sospeso

La prova a centro fisso sulla PTH EXP_GPIO0 recupera 20.933,406 µm² di riferimento In1 sul coupon RX. J3.26 raggiunge la corona su B.Cu e U1.Y25 resta aperto. Saldo su copia e adottato 0. [Combinato, CAM e replay](gpio0-pth/README.md)

Nel precedente lotto J3.26 la riposa della dorsale +5V_ADDON aveva ripristinato i dieci pad. Il lancio RX aveva ridotto il riferimento sotto GPIO0 su In2. [Prova, combinato con USB e classificazione aggiornata](j3-rx/README.md)

La sezione resta senza chiusure ammissibili. Il saldo del checkpoint C1612/R1503 è di 287 aperture su 189 reti. Il subentro sequenziale delegato da codex-root è registrato su hardware in `a835f79a`. Il worktree storico era assente e il branch IO era a `13232d7f`. I lock e la storia di IO sono conservati. Il PCB e le regole del progetto sono intatti.

## Inventario e limiti del perimetro

[Inventario DRC](inventario.json) con UUID e coordinate in millimetri degli oggetti segnalati. Una pista indicata dal DRC rappresenta il suo gruppo connesso.

| Gruppo | Aperture | Esito |
| --- | ---: | --- |
| Display | 0 | Nessuna apertura LCD sul padre. I precedenti batch 10 e 13 chiudono RESET e MOSI. Restano le qualifiche di timing e ritorno indicate nel [checkpoint](../../README.md#checkpoint-precedente-batch13). |
| Espansione | 8 | GPIO2/3, UART RX/TX, SPI MISO/CS1 e coppia USB add-on terminano tutti su U1. Il precedente batch 12 arriva da J3.35 al pull-up R2104.1 e lascia aperto U1.AF15. Le piste dalla sola estremità J3 non chiuderebbero alcuna unione. |
| Comandi | 4 | DEBUG_TX e RECOVERY_ADC terminano su U1. RESET_N ha un'apertura lato U1 e una lato U4/POWER. Il [checkpoint recovery](../../README.md) conserva già il gruppo locale R1504–TP10. |
| I²C lento | 4 | Due aperture verso U1 sono escluse. U10.B1–R415.1 e U10.A3–R414.1 sono state ritestate nel corridoio precedente. |
| Quarzo | 6 | Due aperture terminano su U1. Le quattro locali restano bloccate dal budget elettrico a pad fissi. La prova server sui condensatori vicini è sospesa e la ripresa richiede un loop compatto, il ricalcolo dei carichi e la verifica di avvio. |
| GND | 10 | Sette aperture coinvolgono U1 e tre U8001. Il DRC non segnala isole di ritorno aperte sul lato periferiche. |
| Interfacce escluse | 9 | +3V3_IO, PMIC_SLEEP, PMIC_INT_N e THERMAL_SHUTDOWN sono lato POWER/U1. CHASSIS appartiene a J2/Ethernet. |

[Esito precedente del budget quarzo](https://github.com/alpacx/phoenix/tree/d48eb243567d6cd57c137ab2c7fcc6461bce0b7f/hardware/phoenix-g1/migration-rk3562/review/xtal24-load-budget) · [Registro dei lotti](../../BACKLOG.md)

## Replay I²C e controlli

Il replay su KiCad 10.0.7 riusa lo [script del lotto precedente](https://github.com/alpacx/phoenix/tree/3b0e9a4d4b119a4d6d1fbe39bde95914f14907b7/hardware/phoenix-g1/migration-rk3562/review/i2c0-u10-pullups-mac). Mantiene U10, PHY e alimentazioni fissi e rispetta il keepout MDC/reset del server. Su griglia da 50 µm il controllo positivo ritrova il ramo esistente SDA da 0,999 mm. I due nuovi rami danno 0 percorsi su 2. A 25 µm non emerge un'uscita frontale a est o un centro via passante ammissibile nella finestra locale, anche nel replay diagnostico a guardia zero. Il JSON coincide con l'evidenza precedente sullo stesso SHA PCB. [Replay](replay-i2c.json)

Il refill indipendente del padre su copia privata e il reload conservano 121 firme DRC per tipo, severità, UUID e XY, le 921 coppie e il conteggio delle aperture per rete. Cambiano 40 firme delle annotazioni di ratsnest per UUID/XY, con saldo per rete invariato. Il replay del selettore USB esegue un refill e reload separato e verifica 921 coppie di layout e quattro USB. Non è stato applicato alcun delta a rame, fori, componenti o ingombri. Nessun candidato da consegnare per integrazione e nessuna qualifica fisica.
