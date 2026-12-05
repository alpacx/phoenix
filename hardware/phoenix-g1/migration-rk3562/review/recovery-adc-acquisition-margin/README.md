# RECOVERY-ADC-ACQUISITION-MARGIN

**Esito dello studio** — R1504 e TP10 sono compatibili con gli scenari che superano il confine parametrico sotto. La decisione di conservarli resta subordinata alla finestra BootROM e alla misura su un campione con alimentazione analogica, reset e raccordo ADC continui. Zero chiusure CAD. La prenotazione prescrive pad, componenti, piste, vie e piani fissi.

## Base e verifica

- Branch `feature/recovery-adc-acquisition-margin`, prenotazione `f0b76adad763f347da7ed00cdd909a09a83e3de0`, padre Git `72029155c85437cd66ee189d621633883aa27b84`. La riga in lavorazione del worktree `hardware` e il lock del lotto concordavano su responsabile, padre, perimetro e worktree. L'analisi non richiede riserve di rame sulle aree condivise.
- [Manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json), SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. PCB `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il PCB padre indicato dal manifest è stato verificato a `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`.
- KiCad 10.0.7 sulla copia privata con file di progetto e regole originali. DRC con 121 firme `via_dangling` identiche per tipo, UUID e posizione. 289 segnalazioni di connessione aperta in entrambe le esecuzioni, con 213 firme di estremi coincidenti. Sono state riverificate 917 coppie e le due aperture locali. Una copia temporanea con il selettore ha verificato 917 + 4 coppie, 121 firme DRC identiche e 289 aperture. [Audit CAD](cad-audit.json)

| Pad | XY in mm | Evidenza |
|---|---|---|
| U1.D26 | 49,00 · 15,00 | F.Cu, Ø0,25 mm, SARADC0_BOOT isolato |
| R1504.1 | 53,39 · 12,30 | B.Cu, 10 kΩ verso il pad 2. Collegato a TP10.1 da 1,90 mm × 0,20 mm |
| R1504.2 | 52,37 · 12,30 | B.Cu, VCCA_1V8, gruppo C1636.1/C1644.1/U1.1E14/U1.1E15. U4.3 e U1.1G1/1K2/1K15 raggiungono gruppi separati |
| TP10.1 | 55,29 · 12,30 | Disco Ø1,00 mm in B.Cu e B.Mask, espansione nominale zero |
| C1636.1 / .2 | 53,48 · 13,50 / 52,52 · 13,50 | B.Cu, 1 µF nominale fra VCCA_1V8 e GND, a monte di R1504 |
| TP9.1 / U1.1P12 | 29,20 · 15,40 / 45,60 · 23,90 | TP9 raggiunge U16.2. L'ingresso RESET_N del SoC è isolato |

L'inventario nel rettangolo x48–56, y11–16 mm usa intersezioni dei rettangoli d'ingombro sui sei strati e B.Mask. In1 e In4 hanno zone nella finestra. I conteggi comprendono le vie sugli strati attraversati e servono a documentare l'area, senza attribuire la copertura di riferimento a un raccordo futuro. La distanza diretta U1.D26–R1504.1 è 5,15 mm, quella verso TP10 è 6,85 mm. Nello scenario piatto dello stack candidato JLC06161H-3313 (εr 4,1, 0,0994 mm), disco e pista esistente danno circa 0,43 pF a piastra parallela prima di bordo e accoppiamento laterale. Lo stack non è qualificato sul checkpoint. [Stack candidato](../../../review/stackup-3313-candidate.json)

## Modello e confine

Il datasheet RK3562 v2.1, p. 20, identifica D26 come SARADC0_BOOT. Il riferimento Oomwoo, p. 9, mostra configurazioni nominali a più livelli da codice 0 a 1023 e riporta il codice 0 per USB Maskrom. I valori nominali della tabella non danno bordi di decisione, tempo di apertura o tolleranza del BootROM Phoenix. Il TRM locale parte 1 e i contratti di progetto consultati non forniscono questi limiti. [Datasheet locale](../../../reference/rk3562-datasheet-v2.1.pdf) · [Riferimento locale](../../../reference/rk3562-oomwoo-reference.pdf) · [TRM locale](../../../reference/rk3562-trm-part1.pdf)

La sorgente è la tensione **locale** misurabile a C1636.1, modellata con ritardo rispetto a RESET_N, rampa lineare e plateau. Il ramo di C1636 agisce sulla rampa di alimentazione attraverso il regolatore, la distribuzione e il carico analogico. Il condensatore è a monte del pull-up e non entra nella capacità del nodo ADC. Il modello richiede VCCA alimentata e valida al SoC. Con il ramo U4.3 aperto, il PCB corrente non fornisce questa condizione.

Il nodo ha 5 pF fissi assegnati per lo studio (pad, stub, ingresso equivalente), più capacità del futuro raccordo e carico della sonda. Tre casi di sonda: assente, 10 MΩ / 12 pF, 1 MΩ / 100 pF. La resistenza serie aggregata dal rail e verso il contatto è simulata con 0,1 Ω su ciascuna gamba, scenario conservativo per pochi mm di rame e vie rispetto a 10 kΩ. Contatto e ritorno alla massa locale formano insieme la resistenza Rcont. Le ipotesi sono riproducibili nel [modello](model.py).

- Per un circuito lineare a contatto fisso, `Rs = R1504 + Rserie_sorgente`, `G = 1/Rsonda + 1/(Rcont + Rserie_contatto)`, `Rth = 1/(1/Rs + G)`, `K = Rth/Rs`, `τ = Rth · Ctot`. A contatto aperto il suo ramo vale zero conduttanza.
- Per rampa di durata `Tr`, a `0 ≤ t ≤ Tr` si ha `V(t) = K·Vrail/Tr · [t − τ(1−exp(−t/τ))]`. Dopo Tr si prosegue esponenzialmente verso `K·Vrail`. Usare `t = tcampione_dopo_RESET − (inizio_rampa − RESET↑)`. Prima dell'inizio della rampa, il modello di avvio a freddo dà 0 V.
- Con rail stabile e chiusura del contatto `a` prima del campione, il limite alto recovery parte dal massimo livello normale e vale `Vlow + (Vhigh−Vlow)·exp(−a/τlow)`. Vale anche come inviluppo superiore se il contatto resta chiuso durante una rampa monotona con lo stesso plateau massimo. Dopo un rilascio, la ricostruzione del livello normale da 0 V segue `Vhigh·(1−exp(−b/τhigh))` con `b` tempo dal rilascio. Il tempo al 99% di un gradino o del residuo all'inizio del plateau è `4,605·τ`. Per rimbalzi usare l'ultima chiusura continua e il livello iniziale più alto, oppure concatenare gli esponenziali con gli istanti misurati.
- Per ogni istante possibile dell'apertura servono `Vnorm−E ≥ soglia_normale_bassa` e `Vrec+E ≤ soglia_recovery_alta`, con margini pari alle rispettive differenze in mV. Per finestre a due bordi verificare anche `Vnorm+E ≤ soglia_normale_alta` e `Vrec−E ≥ soglia_recovery_bassa` se il bordo basso è attivo. Con soglie in codici usare i corrispondenti limiti in volt rispetto al riferimento ADC valido nello stesso istante, inclusi errore e quantizzazione secondo il trasferimento effettivo. Se lo zero è un bordo fisico di saturazione, applicare la regola di codifica del convertitore.
- La guardia E aggrega errore di misura, ground bounce, leakage, accoppiamento e acquisizione. Il carico di campionamento effettivo resta da caratterizzare. Come stime per il budget, una corrente di leakage dà `|ΔV| ≤ |I|·Rth`, un gradino accoppiato dà `|ΔV| ≈ Cmut/Ctot·|ΔVaggressore|`, e una condivisione istantanea con condensatore di sample/hold dà `|ΔV| ≈ Csh/(Ctot+Csh)·|Vsh−Vnodo|`. L'assestamento interno dipende anche dalla resistenza di switch e dalla durata di acquisizione. Il modello lumped vale se i disturbi e l'errore residuo sono contenuti in E durante tutta l'apertura.
- In DC, posto `A = soglia_recovery_alta − E` con `0 < A < Vrail`, il massimo `Rcont = [ (Vrail/A−1)/Rs − 1/Rsonda ]⁻¹ − Rserie_contatto` se la parentesi è positiva. In transitorio usare anche il vincolo esponenziale: a partire da `Vhigh > A > Vlow`, serve `Ctot ≤ a/[Rth_low·ln((Vhigh−Vlow)/(A−Vlow))]` in unità SI. Sottrarre la capacità fissa e quella di sonda per avere il budget del raccordo. Dal lato normale il limite su C si ricava dalla rampa o dal rilascio con il bordo normale basso. La regione valida è l'intersezione dei vincoli, compresi gli eventuali bordi aggiuntivi.

## Scenari e limiti numerici

Finestre illustrative di 1.500 mV minimo normale e 100 mV massimo recovery, guardia 20 mV. Nominale 1,80 V e 10 kΩ. Corner di studio 1,71–1,89 V e 9,90–10,10 kΩ, senza attribuire questi limiti al datasheet del PMIC. Al nominale con sonda 10×, C raccordo 10 pF, contatto 100 Ω, rampa 1 µs, campione a 2 µs dall'inizio rampa e contatto stabile da almeno 1 µs, il modello dà **1.786,6 mV normale e 17,84 mV recovery**, margini **+266,59 e +62,16 mV**. Assestamento al 99% da gradino **1,242 µs e 12,32 ns**. Nel corner conservativo i margini sono **+176,73 e +61,08 mV**.

| Caso, stessi tempi salvo dove indicato | C raccordo max a 100 Ω | Rcont max a 10 pF |
|---|---:|---:|
| Senza sonda | 59,78 pF | 437,47 Ω |
| Sonda 10× | 47,59 pF | 437,49 Ω |
| Sonda 10×, chiusura 10 ns prima dell'apertura | 12,49 pF | 108,52 Ω |
| Sonda 1× | nessuna regione | nessuna regione |
| Sonda 1×, campione a 5 µs | 91,33 pF | 437,67 Ω |
| Sonda 10×, rampa 100 µs | nessuna regione | nessuna regione |

I due massimi in una riga sono sezioni distinte dell'inviluppo. Con sonda 10× e tempi base, 50 pF portano il margine normale corner a −14,88 mV mentre 400 Ω lasciano +6,59 mV lato recovery; 1 kΩ fallisce già al nominale. L'integrazione numerica indipendente verifica la soluzione della rampa, i limiti iniziali e il tempo di assestamento. [Risultati completi](model-results.json)

## Misura che decide la topologia

Usare un campione identificato con continuità verificata da TP10 al ball D26, da TP9 a U1.1P12 e dal regolatore al banco analogico del SoC. Verificare anche la massa del contatto. Acquisire contemporaneamente TP10 e RESET_N con sonde a bassa capacità e massa corta al riferimento locale. Usare TP9 dopo conferma della sua continuità al SoC, oppure misurare sul nodo di reset lato SoC. Su un terzo canale acquisire C1636.1 per determinare rampa, offset, droop e finestre relative al reset. Una commutazione a massa temporizzata, con resistenza nota e traccia del comando, consente di scansionare rispetto a RESET↑ i ritardi di chiusura e rilascio. Ripetere avvio a freddo e riaccensione, contatto aperto, premuto prima del reset e premuto o rilasciato vicino alla transizione. Includere il carico della sonda, ripetere l'esito anche a sonda rimossa e registrare il risultato reale di ogni prova (boot normale da immagine nota o enumerazione ROM/Maskrom). In assenza di specifica BootROM, delimitare sperimentalmente la finestra efficace variando livello e anticipo del contatto su un campione dedicato. Conservare R1504 e TP10 quando entrambe le finestre misurate conservano margine durante l'intera apertura ai corner richiesti e i due esiti si ripetono. Le verifiche CAD e il modello non includono questa prova fisica.

## Riproduzione

Dalla radice del repository, rigenerare il JSON elettrico con `python3 hardware/phoenix-g1/migration-rk3562/review/recovery-adc-acquisition-margin/model.py`. Per il CAD copiare i file `phy-joint.kicad_{pcb,pro,dru}` e `fp-lib-table` del run LCSC in una directory temporanea, risolvendo i percorsi della tabella rispetto al run originale e alle librerie KiCad 10. Eseguire `kicad-cli pcb drc --format json -o fresh.json phy-joint.kicad_pcb` sulla copia. Eseguire `cad.py` con il Python di KiCad e, nell'ordine, PCB temporaneo, manifest LCSC, DRC storico del run, DRC appena generato, prova USB storica del run e DRC della copia USB combinata. Per la prova USB ripetere [il verificatore di progetto](../../experiments/usb-current-selector/verify_layout_delta.py) sullo stesso manifest in una seconda directory privata. Il verificatore espone anche `--write-temporary-board` e `--check-temporary-board` per eseguire separatamente scrittura e ricarica nel runtime KiCad. Risolvere i percorsi della tabella del selettore, usare il suo .pro/.dru e confrontare il DRC della copia combinata con quello LCSC. Il JSON CAD consegnato include i quattro campi riepilogativi della seconda prova.
