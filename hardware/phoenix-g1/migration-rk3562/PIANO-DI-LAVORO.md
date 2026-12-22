# Phoenix RK3562 · Piano di lavoro

## Ordine operativo dal 22 dicembre 2026

`PMIC_SW3` (U4.25–L403.1) è chiusa. Il server ha adottato il checkpoint `hdi-sonda1891` nel commit `3ca0956f` su `hardware`, con zero aperture. Conservare come riferimento e copia di ripristino il PCB con SHA-256 `874d82163c1aaff84820c6745aac0c8a0a5e19c1dc3a5e86983ca29627512f85`.

0. **Verificare la disponibilità della BOM prima di consolidare il progetto.** Il [controllo del 22 dicembre](review/jlc-disponibilita-2026-12-22.md) lascia aperti U6, Y2002, R1201 e cinque passivi da qualificare. Confermare le quantità per due e cinque schede nel BOM Tool di JLCPCB, inclusi minimi e sfridi. Risolvere prima le eventuali sostituzioni che cambiano il circuito o il footprint. Ripetere il controllo sulla revisione finale prima dell’ordine.
1. **Riesaminare la [variante SE-01](#modifica-pianificata--secure-element-atecc608c)** prima dell’adozione. Schema, PCB e distinta incrementale sono disponibili su copia separata. Il punto decisionale è l’esposizione del bus agli accessori su J3.
2. Ottimizzare alimentazioni e ritorni di massa sulla variante adottata, includendo alimentazione e disaccoppiamento del Secure Element.
3. Verificare l’integrità dei segnali LPDDR4, USB ed Ethernet e i tempi di salita del bus I²C con il nuovo carico.
4. Confermare con JLCPCB lo stack-up HDI e la producibilità. Ripetere i controlli elettrici interessati se cambiano strati, dielettrici o geometrie delle vie.
5. Verificare BOM, CPL e file di produzione sulla stessa revisione e completare la checklist prima dell’ordine.

Lo [studio del case AL01 e dei dissipatori](review/pre-ordine-2026-12-22/README.md) include lo STEP e le tavole per il solo preventivo.

## Piano iniziale e stime

Piano del 17 dicembre 2026. Le durate sono stime di lavoro per le sette fasi. I livelli di ragionamento indicano la modalità prevista per ciascuna fase. Il [checkpoint corrente](README.md#checkpoint-corrente) resta il riferimento per riprendere il CAD.

| Fase | Attività | Durata stimata | Ragionamento |
|---|---|---:|---|
| 1 | Analisi globale delle congestioni e delle dipendenze | 1–2 h | Ultra |
| 2 | Ottimizzazione dell'algoritmo di ricerca dei percorsi | 3–5 h | Ultra |
| 3 | Verifica dei limiti geometrici eMMC e BGA | 2–3 h | XHigh |
| 4 | Riprogettazione congiunta delle byte lane LPDDR4 | 5–10 h | Ultra |
| 5 | Ottimizzazione alimentazioni e ritorni di massa | 3–5 h | XHigh |
| 6 | Ethernet, USB, Wi-Fi e segnali residui | 4–8 h | XHigh |
| 7 | Verifiche, integrazione e preparazione della ripartenza | 2–3 h | Medium |
| **Totale** | | **20–36 h** | |

I [materiali per riprodurre le prove](review/diagnosi-89/README.md) comprendono gli input fino alla 4L e lo studio 5A. I percorsi storici sotto `results/` si riferiscono ai file estratti.

## Modifica pianificata · Secure Element ATECC608C

**Variante SE-01 del 22 dicembre 2026.** Nel worktree server `feature/section-security`, cartella `review/section-security`, U8201 **Microchip ATECC608C-MAHDA-S** e C8201 da 100 nF sono sul retro della scheda da 90 × 40 mm. [Verifiche e materiali per la revisione](review/pre-ordine-2026-12-22/README.md#variante-se-01) · [Posizione](review/pre-ordine-2026-12-22/SE-01/posizione.png) · [Schema](review/pre-ordine-2026-12-22/SE-01/SE-01.pdf) · [Pacchetto KiCad](review/pre-ordine-2026-12-22/SE-01/Phoenix-SE-01.zip).

La candidata con SHA-256 `0f6c1f082ebd41462d7a23c1c66bd0284d043088b137f5876bc4aeacba137dff` è riproducibile byte per byte su Mac e Linux ARM64. Restano zero aperture, con 1.210 coppie conservate, sette nuove connessioni verificate e quattro controlli USB superati. Nessuna nuova segnalazione DRC o ERC. La base conserva un avviso DRC su DM1_B, 17 errori ERC di alimentazione e l’avviso su USB_SHIELD. DS1 resta presente solo nello schema. Nessuna qualifica fisica o attivazione delle chiavi.

Il chip custodirà un segreto AES-128 per proteggere la chiave che cifra i dati sensibili sulla eMMC, incluse le chiavi private post-quantum. ML-KEM e ML-DSA resteranno sul RK3562. Le chiavi private in uso potranno quindi essere presenti nella RAM di Linux.

**Acquisto.** [JLCPCB C23291019](https://jlcpcb.com/partdetail/MicrochipTech-ATECC608C_MAHDAS/C23291019). Alla verifica del 22 dicembre il listino indicava 2,66 USD per un pezzo e 1,61 USD per pezzo da 1.000 unità, esclusi montaggio e personalizzazione. La prevendita è passata da 17 a 19 pezzi nel [controllo delle 17:34 CET](review/jlc-disponibilita-2026-12-22.md). La disponibilità per l’assemblaggio è da confermare.

- [x] Verificare l’ingombro CAD sul retro. La zona intorno a X 37,72 e Y 36,49 mm permette derivazioni SDA e SCL di 4,78 e 6,34 mm senza spostare componenti o piste esistenti.
- [x] Verificare i collegamenti a +3V3_IO, i pull-up da 4,7 kΩ e il budget RC. Riservare 0x60 a 7 bit sul bus I²C2 condiviso con J3. Il connettore resta utilizzabile con un accessorio fidato.
- [ ] Confermare sequenza di alimentazione, indirizzo configurato e fronti con e senza modulo. Per accessori non fidati rivalutare l’isolamento elettrico del bus prima di usare chiavi reali.
- [ ] Definire la configurazione degli slot per la variante MAHDA-S, la personalizzazione per dispositivo e il recupero dei dati. Verificare su prototipo la protezione del trasferimento I²C e che una copia della eMMC su un secondo dispositivo non basti a recuperare i segreti.
- [x] Ricaricare entrambe le configurazioni, confrontare schema e netlist, ripetere ERC, DRC, continuità, controlli USB e verifica geometrica dei ritorni.
- [ ] Dopo l’adozione aggiornare BOM e CPL principali. I CSV della SE-01 riguardano solo i due nuovi componenti.

## Risultato della fase 5C · 19 dicembre

[Studio locale di T9 e G9](../../../results/phase5c-87/README.md) · [Confronto del rame](../../../results/phase5c-87/confronto.png) · [Verifiche](../../../results/phase5c-87/risultato.json) · [Pacchetto locale 5B e 5C](../../../results/Phoenix-fase5c-86.zip)

**Una chiusura netta sulla copia, zero adottate.** E07 collega U2.T9 a L405.2 con una via passante da 450/200 µm. Da 5B `e334df24` a 5C `ecb677ab` si passa da 87 a **86 aperture su 81 reti**, mantenendo 90 × 40 mm e sei strati. Restano E59 ed E60 della 4L. La 5A con foro cieco è una variante distinta. Il PCB adottato `7cf1e0c7` rimane a 89 aperture su 83 reti.

Il nuovo ramo misura 3,979 mm. La fusione dei tratti sovrapposti presso L405 e la revisione delle terminazioni riducono la somma delle lunghezze di +1V8_SYS di 0,098 mm, compreso il ramo. Riproduzione identica, 3.382 controlli storici e quattro controlli USB superati. Conservate tutte le 186.158 coppie precedenti. Dei 65 avvisi DRC, 64 coincidono e uno segue lo spostamento della via di DQ12_B, ancora collegata a U2.U9. L’uscita si allunga di 0,942 mm. E49 fino a U1.A24 resta aperta. Verificati anche piani, Gerber e foratura. Restano da qualificare alimentazioni, integrità dei segnali e costruzione.

**Decisione.** Per E06, ultimo collegamento di +1V8_SYS, la sola finestra locale per una via di U2.G9 a vie esistenti fisse interrompe A1_A su In3. La verifica fra i due estremi di A1_A a 200 µm esclude una deviazione della sola pista. Tra 136 coppie di reti liberate virtualmente solo A0_A con CKE0_B riapre il passaggio nel modello. Spostando invece una via, le candidate sono DQ12_A e A2_A. Nelle finestre a ovest richiedono rispettivamente tre e cinque combinazioni di rete e strato da rivedere. Riprendere da 5C con DQ12_A, GND e alimentazioni presso F8, G8, C2304 e C2306, ripristinando U2.F9–U1.A4 e il ritorno. Il limite rilevato è locale e non giustifica un aumento del contorno.

## Risultato della fase 5B · 19 dicembre

[Studio locale delle uscite U4](../../../results/phase5b-87/README.md) · [Grafico](../../../results/phase5b-87/confronto.png) · [Limiti per pin](../../../results/phase5b-87/accesso.csv) · [Pacchetto locale](../../../results/Phoenix-fase5b-87.zip)

**0 chiusure nette.** La copia 5B `e334df24` deriva da 4L `2a5c53a3` senza HDI e resta a 87 aperture su 81 reti. Il PCB adottato `7cf1e0c7` resta a 89 su 83. La prova 5A con foro cieco rimane separata.

Su undici contatti esistenti di U4 il minimo raggio di erosione conservato sale da 23 a 63 µm. Su U4.23 e U4.44 due piste da 200 µm conservano la continuità anche togliendo i raccordi. U4.3 e U4.46 dipendono ancora dalle sagome presenti nei Gerber. I tratti di U4.22 e U4.24 mantengono 127 µm di larghezza e almeno 201,232 µm di distanza. Riproduzione identica dei due PCB, 3.382 controlli pregressi e quattro controlli USB superati, 65 firme DRC invariate. Nessuna qualifica di portata, fabbricazione o prova fisica.

**Decisione.** A 100 µm oltre il bordo dei pad, U4.25–29 richiede 1.800 µm per cinque piste parallele a piena larghezza. Restano al massimo 1.675,736 µm fra i pad esterni anche ignorando vie e piste. Per questa uscita serve una disposizione diversa fin dai pad. Il limite locale resta spostando solo C464 o il bordo scheda. Mantenere 90 × 40 mm. Per le prossime chiusure su +1V8_SYS verificare E06 ed E07 (U2.G9 e U2.T9 verso il gruppo U2.F1), dove la prova 4L isolava un ostacolo sulle piste vicine. Ripristinare gli eventuali tratti deviati e verificare separatamente il ritorno e i vincoli LPDDR4.

## Risultato della fase 5A · 18 dicembre

[Studio del PMIC e dell’eMMC](review/diagnosi-89/phase5a-87/README.md) · [Confronto geometrico](review/diagnosi-89/phase5a-87/confronto.png) · [Verifiche e copia sperimentale](review/diagnosi-89/README.md)

**Una chiusura sperimentale, zero adottate.** L’esperimento con foro cieco sotto U8001.N5 e correzione locale della pista da 350 µm chiude E04 sulla copia 5A `cca3238b`. La copia passa da 87 a 86 aperture su 81 reti. Conservati E59 ed E60, 3.382 coppie, quattro controlli USB, le 65 firme DRC, i piani e i file di maschera, pasta e foratura passante. Replay identico. Il riferimento ordinario per le prove resta la copia 4L `2a5c53a3`. Il PCB adottato `7cf1e0c7` resta a 89 aperture su 83 reti.

**Decisione.** Mantenere 90 × 40 mm. Su U4, per 12 coppie con almeno un terminale isolato (10 pin distinti), due uscite tonde da 200 µm possono distare al massimo 388,8 µm fra centri contro i 400 necessari. Il limite è locale. Prima di spostare C464 riesaminare insieme U4.25–29 e le due vie 51fcd7f0 e f80f7854, conservando larghezze e ritorni. Per U4.21 verificare la sagoma già presente su U4.20 e la via 5b58fb2b. La variante HDI resta separata in attesa di conferma della costruzione, delle tolleranze e del costo. N2 e C4 richiedono anche la revisione delle piste LPDDR4. Nessuna qualifica produttiva o prova fisica.

## Risultato della fase 4L · 18 dicembre

[Diagnosi e verifiche](../../../results/phase4l-87/README.md) · [Mappa](../../../results/phase4l-87/uscita.png) · [Tabella delle 87 aperture](../../../results/phase4l-87/aperture.csv) · [Pacchetto con verifiche](review/diagnosi-89/README.md)

**Mantenere 90 × 40 mm.** Nessun caso in cui il solo bordo sia risultato determinante nei test eseguiti. Le 12 uscite bloccate a livello del componente (9 eMMC e 3 U1) restano tali anche eliminando il resto del layout nel modello. Su altre 20 aperture l'accesso locale ricompare eliminando le piste (13) o anche le vie (7). Per 32 collegamenti fra gruppi preesistenti, togliere il vincolo del bordo non aiuta. Ignorando il resto delle piste compare un percorso interno per ognuno preso singolarmente. Le altre 23 uscite presentano una possibilità locale. E09 ed E17 sembravano sensibili al bordo con una sonda da 76,2 µm, ma rimangono separate anche con spazio esterno libero alla larghezza di 200 µm. Non è una dimostrazione di fattibilità globale né una verifica elettrica.

**0 nuove chiusure.** Sulla copia 4L `2a5c53a3` derivata da 4K `534bf59e`, centrata la via GND 63eed0b1 sotto U2 con spostamento di 10 µm. Restano 87 aperture su 81 reti. Conservati E59 ed E60, 3.382 coppie, quattro controlli USB, 65 firme DRC e i piani. Il PCB adottato `7cf1e0c7` resta a 89 aperture su 83 reti. Il passaggio nord degli strobe richiede anche il riesame di A1_A e CS0N_A a DQ1_A e vie fisse. La finestra sud sul retro resta separata da VDD_CPU a contatti fissi.

**Indicazione della fase 4L, ora verificata in parte.** Verificare prima la fattibilità delle uscite interne U8001 e U1 con il processo produttivo. Per le aperture sensibili alla riorganizzazione considerare il gruppo completo e ricontrollare il ripristino delle reti interferenti. Sui pin U4.21 e U4.29 il [confronto locale](../../../results/phase4l-87/pmic-oggetti.csv) limita il raggio di uscita frontale a 0,518 mm. Esaminare insieme +3V3_SYS, via 51fcd7f0, sede di C464 e ritorno di massa. Ignorando via e tratti vicini nel modello, il raggio sale a 1,461 mm su U4.29 e a 2,473 mm su U4.21 liberando le sole piste locali. Evitare di spostare soltanto i segnali del display per raggiungere la finestra sud. Ripetere la diagnosi su estrazioni aggiornate se cambia il PCB padre.

## Risultato della fase 4K · 18 dicembre

[Report e prove](../../../results/phase4k-87/README.md) · [Geometria](../../../results/phase4k-87/uscita.png) · [Copia privata senza sonde](../../../results/phase4k-87/pulito/phy-joint.kicad_pcb) · [Pacchetto con verifiche](review/diagnosi-89/README.md)

**0 nuove chiusure.** Il candidato privato `534bf59e` deriva da 4J `75d7f5c5`. Accorciata di 0,058385 mm la derivazione di R8001 su In2, invariata la linea dati eMMC. Riprodotti il PCB byte per byte e 20 file JSON. Confermati 87 collegamenti aperti su 81 reti, E59, E60, 3.382 coppie pregresse, quattro verifiche USB e 65 firme DRC identiche. Il PCB adottato `7cf1e0c7` resta a 89 aperture su 83 reti.

Per la via est mancano ancora 0,874362 mm a tratti esterni fissi. La [prova congiunta dei tre GPIO](../../../results/phase4k-87/barriera.json) esclude il recupero a vie e rame circostante fissi. Scartata la [via sotto U2](../../../results/phase4k-87/ritorni.json) dopo il riempimento, per perdita del piano di riferimento di DM1_B, DQ14_B e DQ9_B. La [sede sud](../../../results/phase4k-87/sud.json) coinvolge meno reti ma richiede di cambiare almeno un'uscita del display. Esiti geometrici locali, senza simulazioni SI/PI o prove fisiche.

**Indicazione della fase 4K per la 4L, ora verificata.** Verificare prima l'accesso di entrambi gli strobe a U2 e il passaggio presso VDD_CPU. Se il corridoio è utilizzabile, cambiare l'uscita di LCD_DC dentro U1.N1 e il raccordo di LCD_SCLK su In3. Ripristinare LCD_RESET_N e mantenere il piano di riferimento per EXP_GPIO1. Evitare di ripetere la ricerca a contatti fissi.

## Risultato della fase 4J · 18 dicembre

[Report e prove](../../../results/phase4j-87/README.md) · [Geometria](../../../results/phase4j-87/uscita.png) · [Copia privata senza sonde](../../../results/phase4j-87/pulito/phy-joint.kicad_pcb) · [Pacchetto con verifiche](review/diagnosi-89/README.md)

**0 nuove chiusure.** Il candidato privato `75d7f5c5` deriva da 4I `b12df69c` e sposta soltanto C1604. Mantiene E59, E60, 87 aperture su 81 reti, 3.382 controlli pregressi, quattro verifiche USB e le 65 firme DRC. Il PCB adottato `7cf1e0c7` resta a 89 aperture su 83 reti. Riprodotti il PCB byte per byte e 15 file JSON. Verificati 20 calcoli dei limiti di lunghezza. Nessuna qualifica elettrica o di produzione.

Il tratto CPU esterno al pad scende da 0,666 a 0,280 mm e il margine minimo delle sonde DQS0 sale da 3,64 a circa 9 µm. Il campione 18 è scartato per EXP_GPIO3, C1604 e spazio su In3. Escluse anche le [sedi intermedie](../../../results/phase4j-87/coppie.json) a PWM, 1,1 V e fori esistenti fissi nella finestra studiata. La [variante est](../../../results/phase4j-87/budget.json) richiederebbe su In3 almeno 15,954 mm di EMMC_D0 contro 15,022 disponibili senza compensazioni. Anche recuperando sugli altri strati mancano almeno 0,128 mm se si conserva uno dei due gruppi GPIO esaminati.

**Indicazione della fase 4J per la 4K, ora verificata.** Provare il [recupero congiunto su In2](../../../results/phase4j-87/recupero.json) con EMMC_D0, EXP_GPIO1, EXP_GPIO2 e i tratti di EXP_GPIO0 `54d6b31e` e `0434c32d`. L'asse provvisorio eMMC recupera 1,040 mm e invade 22 segmenti. Conservare sezione, bilanci di lunghezza, piani e uscite di tutti i segnali. Il primo tratto di GPIO0 blocca il ritorno di GPIO2, il secondo lo porterebbe ad almeno 7,392 mm contro 6,789 consentiti a estremi invariati. Verificare anche la linea dati separatamente dalla derivazione di R8001. Se il gruppo non rientra, cambiare disposizione delle vie. Non ripetere la ricerca del campione 18 a geometria invariata.

## Risultato della fase 4I · 18 dicembre

[Report e prove](../../../results/phase4i-87/README.md) · [Uscita da U1](../../../results/phase4i-87/uscita.png) · [Copia privata senza sonde](../../../results/phase4i-87/minimo/phy-joint.kicad_pcb) · [Pacchetto con verifiche](review/diagnosi-89/README.md)

**Uscita locale raggiunta, 0 nuove chiusure.** Le piste di prova DQS0P_A e DQS0N_A arrivano entrambe a x = 35,655 mm sul retro di U1, 2,245 mm oltre la prova 4H. Si fermano fra i pad di C1604. Il PCB privato `b12df69c` deriva da 4G `299fccec` e sposta soltanto C1604 di +12 e +28 µm con rotazione di −1,5°. Piste, vie, DQ8_A, DQ9_A, EMMC_D0, E59 ed E60 preservati. La copia resta a 87 aperture su 81 reti. Adottato invariato a 89 su 83, hash `7cf1e0c7`.

Le due copie pulite sono state riprodotte byte per byte. Confermati i 3.382 controlli, le quattro verifiche USB, le 65 firme DRC preesistenti e le forature della soluzione preferita. Riprodotti 31 JSON. Riserva minima della coppia temporanea 3,64 µm. Nessuna qualifica SI, DFM o fisica.

**Indicazione della fase 4I per la 4J, ora verificata.** Riprogettare la posa e il disaccoppiamento di C1604 mantenendo fermi PWM e +1V1_LPDDR4. Il [controllo dei due percorsi sul fronte](../../../results/phase4i-87/due-fronti.json) limita l'interasse disponibile nella finestra studiata a meno di 0,356 mm contro i 0,575 mm richiesti. Nel [campione 18](../../../results/phase4i-87/traslazione.json), liberando i due pad, provare le sedi (36,107 · 17,104) e (35,252 · 17,972). Le dieci reti superano il filtro singolarmente. Verificare insieme le uscite e i rientri, i nuovi piani e i vincoli di lunghezza prima di procedere verso U2. Preservare DQ0_A, DQ1_A, regole e ingombri.

## Risultato della fase 4H · 18 dicembre

[Report e prove](../../../results/phase4h-87/README.md) · [Grafico dei due ostacoli](../../../results/phase4h-87/limiti.png) · [Pacchetto con verifiche](review/diagnosi-89/README.md)

**0 nuove chiusure. Topologia locale respinta.** La base privata resta 4G `299fccec` con 87 aperture su 81 reti, E59 ed E60 preservate. Il PCB adottato `7cf1e0c7` resta a 89 aperture su 83 reti. Nessuna integrazione. Le prove su copie temporanee passano 3.382 coppie e quattro controlli USB. La riproduzione ha confermato i 20 file di esito.

Le uscite di DQS0P_A e DQS0N_A sono state provate insieme dai quattro pad. Sotto U1 una pista singola non esce dalla regione accessibile su nessuno dei quattro strati e manca una sede passante. Sotto U2 alla coppia affiancata mancano almeno 21,4 µm tra i fori nelle celle studiate. Spostare solo il ritorno GND e il ramo da 1,8 V non risolve il percorso.

Lo studio di 168 vie ha portato a provare su KiCad lo spostamento di DQ15_B di (+16, +5) µm. Stesse 65 firme DRC. Il calcolo continuo trova un asse che le griglie non rilevavano con dieci reti liberate. Nessuna delle dieci rientra su In3 lungo tale asse. Scartata la variante. Per i futuri passaggi stretti verificare la connettività continua prima di escludere un varco sulla sola griglia.

**Indicazione della fase 4H per la 4I, ora verificata.** Riprogettare insieme le uscite sul lato U1. Provare il varco nord-ovest su B.Cu con DQ8_A, DQ9_A ed EMMC_D0, partendo dai sette segmenti identificati nel [test locale](../../../results/phase4h-87/nord.json). Richiedere l'uscita della coppia oltre x 35,70 mm con ripristino delle reti coinvolte e verifica dei piani prima di proseguire verso U2. Preservare DQ0_A, DQ1_A, regole e ingombri.

## Risultato della fase 4G · 18 dicembre

[Report CAD](../../../results/phase4g-87/README.md) · [Confronto delle uscite da U2](../../../results/phase4g-87/lanci.png) · [Pacchetto con verifiche](review/diagnosi-89/README.md)

**0 nuove chiusure.** Il candidato privato `299fccec` deriva da 4F `ec53895d` e mantiene le due chiusure pregresse E59 ed E60. Restano 87 aperture su 81 reti. Il PCB adottato `7cf1e0c7` rimane a 89 aperture su 83 reti. Nessuna integrazione. La ricostruzione ha riprodotto il PCB byte per byte, 25 report e 10 maschere. Restano le stesse 65 segnalazioni DRC della 4F. Superati i 3.382 controlli pregressi, le verifiche di E59 ed E60 e i quattro controlli USB.

Il candidato conserva il corridoio locale su B.Cu e i segnali di controllo riposizionati. Su due copie temporanee, DQS0P_A e DQS0N_A raggiungono y = 10,270 mm da U2.D3 ed E3. La seconda geometria porta la differenza di lunghezza planare sotto 0,001 mm, aumentando la separazione fra le piste. Nessuna delle due è stata adottata. Mancano il percorso fino a U1, la verifica dell'accoppiamento e la qualifica elettrica.

**Indicazione della fase 4G per la 4H, ora verificata.** Riposizionare insieme la via GND `63eed0b1` e il ramo da 1,8 V a sud di U2. Dimostrare per primi il ripristino dei ritorni su F.Cu da 0,30 e 0,25 mm e dei tratti da 1,8 V su In3 e B.Cu da 0,20 e 0,35 mm. Lo studio geometrico con entrambi gli ostacoli rimossi raggiunge y = 13,621 mm, senza dimostrare una transizione praticabile verso U1. Verificare questa possibilità prima della compensazione delle lunghezze.

## Risultato della fase 4F · 18 dicembre

**Due uscite locali verificate, zero nuove chiusure.** Sulla [copia privata ec53895d](../../../results/phase4f-87/finale/phy-joint.kicad_pcb) restano **87 aperture su 81 reti**. Restano collegate DQ0_A (E59) e DQ1_A (E60). DQS0P_A e DQS0N_A restano aperte fra i due componenti. Il [PCB adottato 7cf1e0c7](experiments/phy-power-parallel/layout-auto-89-7cf1e0c7.json) resta a **89 su 83**. Ingombro 90 × 40 mm, regole, strati e server invariati.

Su U2 ho permutato le sedi delle vie DM0_A, DQ6_A e DQ7_A e reinstradato DQ1_A. Su U1 ho spostato la via GND 1a09f881 di 54 µm e rifatto la giunzione sul fronte. Il varco da 781 µm misura ora 817 µm rispetto ai 790 richiesti. Le [sonde temporanee](../../../results/phase4f-87/sonda.json) passano sui due lati. La [tavola](../../../results/phase4f-87/varchi.png) distingue le prove dal rame conservato.

Il [replay](../../../results/phase4f-87/verifica.sh) da 4E con `--corridoi` ha riprodotto il PCB byte per byte e 14 report. Passano 3.382 coppie, quattro controlli USB, 32 limiti di distanza dalla massa, 33 segmenti Gerber e 1.028 vie Excellon. Restano le stesse 65 firme DRC della 4E. La distanza dalla massa di DM0_A migliora, quella di DQ7_A passa da 1,146 a 1,495 mm. La differenza planare massima del gruppo DQ/DM collegato sale a 15,611 mm. Conservare la 4E finché timing, ritorni e tolleranze CAM restano da qualificare. [Analisi](../../../results/phase4f-87/README.md), [hash](../../../results/phase4f-87/riepilogo.json) e [archivio locale](review/diagnosi-89/README.md).

**Indicazione della fase 4F per la 4G, ora eseguita.** I due assi centrali studiati su In3 richiedono ciascuno di liberare 11 reti. Il [test di ripristino](../../../results/phase4f-87/ripristino.json) esclude entrambi nelle geometrie provate. Sul percorso più favorevole rimangono sette reti senza passaggio. Affrontare insieme A0_A, A1_A, CKE0_B e CS0N_A nel tratto x 29,7–30,6 e y 7,5–8,2 mm. Prima di scrivere rame verificare il ripristino di ciascuna linea, poi la capacità congiunta. Includere vie e distribuzione 1,1/1,8 V. Evitare la sola aggiunta di una via per CS0N_A a est di U2 e la discesa da B.Cu presso U1 a fori fermi, già esaminate [nelle finestre locali](../../../results/phase4f-87/transizioni.json). Restano poi DQ9_B e DQ10_B al secondo varco, RESETN e lo studio congiunto DQ3_A/DQ4_A previsto in 4E. Prima dell'integrazione riconciliare il ramo privato con l'ultimo checkpoint condiviso e il titolare MEMORY.

## Risultato della fase 4E · 17 dicembre

**Una nuova chiusura CAD sulla copia privata.** La [4E](../../../results/phase4e-88/README.md) collega DQ1_A fra U1.B8 e U2.C2 (E60) e conserva DQ0_A (E59). Restano **87 aperture su 81 reti**, di cui 34 aperture sui segnali LPDDR4. Il [PCB adottato](experiments/phy-power-parallel/layout-auto-89-7cf1e0c7.json) rimane a **89 su 83**. Le due chiusure sono ancora da integrare. Restano invariati ingombro, strati e regole. Nessuna modifica al server.

| Stato | Aperture | Reti aperte | Avvisi via_dangling |
|---|---:|---:|---:|
| Adottato 7cf1e0c7 | 89 | 83 | 68 |
| Copia 4D 49388654 | 88 | 82 | 66 |
| Copia 4E 98e5ea5f | 87 | 81 | 65 |

Il [replay](../../../results/phase4e-88/verifica.sh) ricostruisce il PCB byte per byte da 4D. Passano 3.382 controlli precedenti, i quattro del selettore USB e i 32 limiti espliciti sui ritorni. Nessuna nuova firma DRC rispetto a 4D. Verificati 283 segmenti su Gerber e 1.028 vie in Excellon. Il margine minimo nominale osservato oltre la regola foro–piano è 0,499 µm. [Riepilogo e hash](../../../results/phase4e-88/riepilogo.json) e [archivio locale](review/diagnosi-89/README.md) restano in results, fuori da Git.

**Ordine di lavoro alla ripresa**

1. Ripartire dalla [copia 98e5ea5f](../../../results/phase4e-88/finale/phy-joint.kicad_pcb). Provare insieme le uscite DQS0P_A e DQS0N_A da U2, le vie DQ5_A e DQ6_A e il ritorno di DM0_A. La via comune GND più vicina a DM0_A è passata da 1,031 a 1,495 mm. Nel [modello di passaggio](../../../results/phase4e-88/strobe60.json) tre segmenti consecutivi di DQ1_A su In3.Cu chiudono il corridoio. Riaprire localmente 8ed3d8b5, 0045713f e 0c5b7359 e ripristinare E60 insieme agli strobe. La disposizione rettilinea ipotizzata richiede 1,3886 mm fra i centri delle vie, contro 1,300 mm disponibili. Il [grafico](../../../results/phase4e-88/confronto.png) localizza i tratti. Non congelare ancora il fanout.
2. Studiare DQ3_A e DQ4_A come gruppo. Evitare di ripetere sul retro le due combinazioni minime che confliggono con DQ8_A. Su In3.Cu includere CKE0_B e l'uscita adiacente di A0_A nella revisione del restringimento a x 32,50 e y 8,02 mm. [Sezioni misurate](../../../results/phase4e-88/passaggi60.json).
3. Prima di proporre l’integrazione confrontare la catena 4A–4E con il checkpoint corrente e ripetere i controlli in caso di divergenza. Restano 15,080 mm di differenza planare fra i dati già chiusi. Servono i vincoli di timing RK3562 e lo stack-up confermato. Proseguono separatamente i controlli CAM, di alimentazione e sui dodici pad BGA indicati in 4D. Nessuna qualifica di produzione.

## Risultato della fase 4D · 17 dicembre

**Una chiusura sulla copia, zero adottate.** La [copia 4D](../../../results/phase4d-89/README.md) collega DQ0_A fra U1.B6 e U2.B2, conserva DM0_A e passa da 89 a 88 aperture su 82 reti. Il [PCB adottato](experiments/phy-power-parallel/layout-auto-89-7cf1e0c7.json) resta a **89 su 83**. I file di studio in `results/` sono locali, esclusi da Git. Nessun aggiornamento del server.

| Revisione | Aperture | Reti aperte | Vie segnalate dal DRC |
|---|---:|---:|---:|
| Adottata `7cf1e0c7` | 89 | 83 | 68 |
| Copia 4C `4a6d0e41` | 89 | 83 | 68 |
| Copia 4D `49388654` | 88 | 82 | 66 |

La [verifica ripetibile](../../../results/phase4d-89/verifica.sh) ricostruisce il PCB da 4C, ricarica il risultato da disco e controlla 3.382 coppie pregresse, le quattro del selettore USB, le firme DRC e i file esportati. I due avvisi rimossi corrispondono alle estremità di DQ0_A. Nessun nuovo avviso rispetto a 4C. Restano 35 aperture fra i segnali LPDDR4 sulla copia. L'ingombro resta 90 × 40 mm.

**Ordine di lavoro alla ripresa**

1. Ripartire da 4D e conservare la chiusura E59. Studiare insieme DQS0P_A (U1.1A3–U2.D3), DQS0N_A (U1.1B3–U2.E3) e i tre dati ancora aperti DQ1_A, DQ3_A e DQ4_A. Valutare ritardi e riferimenti per strato prima di compensare le lunghezze. Tra DQ5_A e DQ6_A ci sono 15,319 mm di differenza planare. CS0N_A è più corto di 7,893 mm rispetto al PCB adottato e richiede il confronto con CLK_A, anch'esso aperto.
2. Verificare il ritorno della nuova via DM0_A e il processo di foratura. Il margine nominale oltre il minimo rispetto ai piani è 0,499 µm. Tenere separata la [verifica CAM dei 12 pad BGA](../../../results/phase4d-89/cam/README.md). Prima di cambiare processo servono riscontro del costruttore e rivalutazione degli arrivi. Il [controllo PMIC](../../../results/phase4d-89/pm/README.md) documenta anche il limite comune di U4.8 e U4.9.
3. Per l'integrazione confrontare la catena completa 4A–4D con il checkpoint allora in uso. Ripetere i controlli in caso di divergenza. L'integratore mantiene il controllo del PCB condiviso. La verifica geometrica lascia aperte la qualifica elettrica e la fabbricabilità.

## Revisione dopo la fase 4C · 17 dicembre

L’obiettivo stabilito dopo la 4C era una chiusura netta riproducibile sulla copia, da 89 a 88 aperture o meno. La stima iniziale di 14–26 h per le fasi 4–7 descrive il lavoro preventivato all'inizio. Dopo tre studi LPDDR4 senza chiusure nette e con dodici uscite BGA ancora bloccate, manca una base per prevedere quando si arriverà a zero.

Il [confronto per rete](../../../results/phase4c-89/aperture.json) conferma le stesse 89 aperture su 83 reti nel padre adottato e nella copia 4C. Per [area di lavoro](../../../results/phase1-89/data/server-screen.json) si contano 36 aperture sui segnali LPDDR4, 4 sulle alimentazioni DDR, 14 nella zona PMIC, 13 nella zona eMMC, 10 Ethernet, 8 USB, 2 Wi-Fi e 2 sul clock. Le dodici uscite BGA sono incluse nel totale.

| Priorità | Lavoro alla ripresa | Tempo proposto | Risultato da ottenere |
|---|---|---:|---|
| 1 · Uscite BGA | Preparare le geometrie quotate per i nove pad U8001 e i tre pad U1. Confrontare i vincoli del processo attuale con una soluzione via-in-pad riempita e ricoperta o un package alternativo. | 30–45 min · XHigh | Individuare le opzioni da sottoporre a verifica CAM prima di fissare il routing adiacente. Tempi di risposta esterni esclusi. |
| 2 · Memoria | Sulla copia 4C ottimizzare insieme DM0_A, DQ2_A e DQ8_A verso U1. Verificare anche la continuità verso U2 e la conservazione di DQ0_A dove già instradata in prova. | 60–90 min · Ultra | Cercare una chiusura completa. Se il gruppo non passa, salvare il vincolo misurato e passare a un gruppo indipendente. |
| 3 · Verifica e scelta | Ricaricare da disco e confrontare aperture per rete, 3.382 controlli, selettore USB, firme DRC, lunghezze e riferimenti di massa. | 15–30 min · Medium | Registrare separatamente chiusure su copia e chiusure adottate. In assenza di una soluzione valida, mantenere il padre e dare priorità ad alimentazioni e ritorni indipendenti. |

Il tempo previsto per il blocco 4D era di **1 h 45 min–2 h 45 min**. Mantenere 90 × 40 mm, fissaggi e regole attuali. La valutazione delle alternative di processo non implica modifiche al progetto o contatti esterni.

## Stato al 17 dicembre

**Fase 1 completata in sola lettura.** Sul [checkpoint di partenza](experiments/phy-power-parallel/layout-auto-89-7cf1e0c7.json) restano 89 collegamenti aperti su 83 reti, con 3.382 controlli di continuità superati. Il report locale è in `results/phase1-89/report.html` dalla radice del repository. La directory è esclusa da Git.

**Fase 2 completata come studio software locale.** La [ricerca congiunta](../tools/lpddr_search/README.md) ha confrontato tre coppie su In3 a due risoluzioni. Le sei misure sono riproducibili. A 12,5 µm le reti interferenti passano da 7 a 4 per DQ10_A/DQ11_A, da 14 a 8 per DQ0_A/DQ4_A e da 24 a 9 per DM1_B/DQ13_B. Sul primo caso la prova è condizionata alla compatibilità con G9 e a un anello interno mancante. Tutte le proposte richiedono ancora riposa di rame. Restano 89 aperture su 83 reti, senza modifiche al PCB o al worker. Rapporto locale in `results/phase2-89/README.md`.

**Fase 3 completata come verifica geometrica locale.** Su `7cf1e0c7`, 12 delle 48 piazzole isolate dei tre BGA hanno una barriera anche senza piste circostanti. Sono U8001.B2–B6, C2, C4, N2, N5 e U1.AE26, AF25, AF26. Con larghezze e isolamenti attuali non si esce in superficie o con una via passante convenzionale fuori pad. Sul lato U1 cinque segnali eMMC condividono tre varchi teorici e al massimo uno con il rame attuale. Le proiezioni di fori passanti centrati richiedono ulteriori modifiche. Restano 89 aperture su 83 reti, 3.382 controlli superati e 68 firme DRC invariate. Rapporto e limiti in `results/phase3-89/report.html`, dati e prove in `results/Phoenix-fase3-89.zip`, esclusi da Git.

**Fase 4 in corso · primo studio LPDDR4 su copia.** Si mantengono 90 × 40 mm e i fissaggi correnti. Padre adottato `7cf1e0c7`, 89 aperture su 83 reti, zero chiusure adottate. Nella variante locale `f0d6ad6c`, tre vie riposizionate e la riposa di DM0_A e CKE0_B liberano su In3 un passaggio di 2,314 mm per una sonda DQ0_A. Entrambi gli estremi restano da collegare. Ricaricata la copia in KiCad, passano 3.382 coppie e quattro controlli USB. Su 68 avvisi, uno cambia posizione con la via ancora aperta A2_A. Nessuna integrazione. [Rapporto locale](../../../results/phase4-89/report.html) e [ricetta di studio](../../../results/phase4-89/gruppo/varco/tripla.json) in `results/Phoenix-fase4-89.zip`, esclusi da Git.

**Fase 4B · U1.B6 e U2.B2 su copia.** Nello studio locale `results/phase4b-89/` la ricetta `ram.json` riproduce dal padre `7cf1e0c7` la variante `60aa51ab` e, con selettore, `d70b8343`. Due tratti temporanei di DQ0_A su In3 si collegano ai rispettivi pad per 4,606 mm e 8,322 mm. Lo scambio di posizione con CKE0_B conserva DQS e DQ7_A. Restano 14,264 mm in linea d’aria fra le estremità. Ricaricati e verificati 3.382 collegamenti pregressi e quattro controlli USB. Nessuna nuova perdita locale di riferimento. Margini minimi 1,504 e 4,049 µm. **Zero chiusure, 89 aperture su 83 reti**. Nessuna variante adottata.

**Fase 4C · passaggio misto sul retro, studio privato.** Dal modello 4B `60aa51ab` lo spostamento della via eMMC_CLK `27b0e44d` e dei due raccordi da 0,200 mm mantiene la somma delle lunghezze a 3,243084 mm. La distanza dalla via GND comune passa da 0,770 a 0,613 mm. La copia [4a6d0e41 senza sonde](../../../results/phase4c-89/studio/phy-joint.kicad_pcb) e la variante USB `8c457a83` conservano 3.382 controlli, quattro verifiche USB e le 68 firme DRC della 4B. I due tratti di prova DQ0_A sono stati ricaricati insieme alla nuova pista temporanea di 11,561 mm su In3 e retro. Il tratto è isolato, quindi la prova ha 90 aperture ed è esclusa dal PCB salvato. **Zero chiusure nette. Restano 89 aperture su 83 reti, padre adottato invariato a 7cf1e0c7.** [Rapporto locale](../../../results/phase4c-89/report.html), [verifiche](../../../results/phase4c-89/riepilogo.json) e pacchetto `results/Phoenix-fase4c-89.zip`, esclusi da Git.

**Ipotesi storiche dopo la 4C, superate per DQ0_A dalla 4D.** Mantenere i tratti di prova DQ0_A fino a (42,760 · 13,910) e (34,880 · 2,020) mm. Il solo scambio con DM0_A perde U1.B7–U2.C3. Per la via di prova (41,784718 · 7,324434) mm, ricalcolare insieme le traiettorie DM0_A, DQ2_A e DQ8_A su B.Cu verso U1 lasciando mobile l’ultimo tratto presso (41,425 · 12,125). Evitare i sei ordini sequenziali già falliti. Sul lato U2 da (37,375 · 9,550) su In3 studiare CS0N_A con EMMC_RESET_N, conservando A1_A. Preservare il rail da 1,1 V, le finestre G9 e T9 e le riserve eMMC A4/A5. Entro ±0,45 mm per asse muovere solo DQ2_A e DQ6_A lascia almeno 43 µm di deficit. Una seconda via GND locale accanto a 369afd5e è esclusa nella finestra studiata. Per DQ4_A resta insufficiente il passaggio A4_B–EXP_GPIO3 con sezione centrale vincolata.

Le due sonde locali su A4/A5 incontrano sei segmenti di DQ12_A e la via DQ5_A `5a95b65e`. Per quella geometria, ricollocare la sola via entro ±2 mm per asse è escluso. Servono almeno altre tre reti oppure un'altra topologia. Proteggere le connessioni U1.B5–U2.E4 e U1.A4–U2.F9 e verificare le distanze dalle aperture della maschera su entrambi i lati. Non ridurre le regole. Prima di fissare il fanout definitivo qualificare con CAM un processo o un package che risolva i dodici blocchi. La somma delle stime iniziali delle fasi 4–7 è **14–26 h** e non include un eventuale cambio di processo, package o layout.

## Decisione prima dell'ordine dei prototipi

Al termine della fase 7 registrare sulla stessa revisione del PCB l'esito dei controlli seguenti e gli eventuali blocchi. Le durate sopra non includono i tempi di risposta del produttore, l'approvvigionamento, le rilavorazioni impreviste o i collaudi fisici.

- [ ] Verificare che siano chiusi tutti i collegamenti richiesti. Riconciliare schema, netlist e PCB. Eseguire ERC, DRC, continuità e controlli del selettore USB. Risolvere o motivare singolarmente le segnalazioni residue, incluse le vie senza collegamento utile.
- [ ] Riesaminare avvio e programmazione eMMC, sequenze di alimentazione, corrente disponibile dalla USB-C, cadute di tensione e ritorni. Verificare vincoli di lunghezza, temporizzazione e impedenza delle interfacce veloci sullo stack-up scelto.
- [ ] Confermare con il produttore la fattibilità delle geometrie BGA, fori, vie, maschera e assemblaggio. Controllare ingombri, orientamenti, polarità, accessibilità dei punti di test e collegamenti del display.
- [ ] Rigenerare e ricontrollare Gerber, forature, distinta e file di posizionamento (CPL). Ripetere il punto 0 sulla BOM finale nel BOM Tool di JLCPCB. Confermare disponibilità per il lotto, quantità raccomandate, tempi e alternative approvate. Ricontrollare U6, Y2002, R1201 e la disponibilità di U8001, U2 e dell’eventuale U8201.
- [ ] Preparare la procedura di prima accensione, recupero e collaudo. Registrare la decisione di ordinabilità sul preciso hash esaminato.

Solo i prototipi assemblati permetteranno di misurare avvio, stabilità della memoria, assorbimenti, temperature e prestazioni reali di rete. La decisione sulla serie seguirà quei collaudi.
