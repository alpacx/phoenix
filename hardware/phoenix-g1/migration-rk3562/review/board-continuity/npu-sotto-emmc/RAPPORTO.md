# VDD_NPU da L404 a U1 sotto U8001

**122 aperture su 112 reti.** Sulla copia ricaricata si uniscono solo i due gruppi di L404.2 e U1.1G3. Restano aperti il feedback VDD_NPU_COM fra U4.64 e R424.2 e il comando eMMC lato SoC. Il collegamento della potenza da solo non consente di alimentare la scheda.

| Riferimento | Identità |
| --- | --- |
| Registro origin/hardware | 0c0d0698d03038a5809fb82146bfeb7009e5438d |
| Manifest adottato | layout-auto-123-84f19144.json |
| SHA-256 manifest | b3f86d41dc4bb59aaf757c228f69fe6a9d298c22643b44105d901f2c777985c2 |
| PCB p14-divisore | 84f191442649ca5181a9f439a7eb4fb64111bcb9502855143d11b07812bcdde7 |
| PCB npu-sotto-emmc | c46eefd540269fc21dc43ee7386cba8a8c7556ecf2bf12acbb004c8086084a34 |
| Manifest candidato | 8d109cd6829e69cc4f61eb17540bb348c983b681a8631569ecec3104f77e1cdd |

Dalla radice del worktree, con TMPDIR impostata e il registro disponibile

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-npu-sotto-emmc.sh

Il replay usa KiCad 10.0.7, estrae padre, librerie e controlli storici fissati nel registro. Ricostruisce da [actions.json](actions.json), riempie i piani e confronta PCB, progetto, tabella e regole byte per byte. Rigenera ogni risultato numerico e confronta anche il DRC nativo escludendo i metadati temporali.

## Ramo e bilancio di tensione

Le 46 primitive del ramo sorgente e del banco al carico rimangono invariate. Dal centro di C434.1 il nuovo ramo passa da B a In3, In2, F, In3 e infine B fino al centro di C1623.1. Cinque PTH da 450/200 µm con anelli sui due strati di ciascun passaggio. Le 35 piste da 350 a 780 µm misurano 5,915273 mm su B, 6,761799 su In3, 15,176146 su In2 e 2,487045 su F. Totale 30,340262 mm esclusi i barili, 59,738 µm sotto il tetto di progetto adottato qui per il solo ponte. Il limite di 14 µm per l'allungamento dei tratti NPU preesistenti rimane integro. Nessun movimento di L404, dei condensatori del convertitore, dei punti di feedback o dei tratti su SW4. Rimane il contatto SW4 limitante presso U4.65.

[percorso.json](percorso.json) segue tutte le primitive del ponte centro a centro e contiene le 33 coppie fra i tre pad sorgente e gli undici al carico. Le interruzioni individuali riaprono il solo collegamento nuovo in 34 casi, comprese le cinque vie. In sei curve brevi si sovrappongono le estremità adiacenti e la partizione resta intera. Tutti gli oggetti sono ripristinati. Altri 25 tagli del verificatore confermano separatamente il ritorno alle 408 isole.

| Ipotesi del modello | Ponte mΩ | Percorso modellato L404.2–1G3 mΩ |
| --- | ---: | ---: |
| 20 °C, sezione nominale, metallizzazione 20 µm | 63,77 | 96,39 |
| 85 °C, sezione nominale, metallizzazione 20 µm | 80,06 | 121,02 |
| 85 °C, larghezza efficace 80%, metallizzazione 15 µm | 101,50 | 153,17 |

Stima resistiva di 58,765 quadrati nuovi ripartiti sugli strati. Ipotesi di rame esterno 35 µm e interno 15,2 µm, resistività 17,24 nΩ m a 20 °C e coefficiente 0,00393 /°C. Ogni barile è modellato su 1,6 mm, anche quando il tratto attivo è più corto. Il percorso esteso include il tronco interno già presente di 11,920385 mm e il tratto frontale da 250 µm. A 1 A concentrato sul percorso esteso la caduta in mV ha lo stesso valore numerico della resistenza in mΩ. La ripartizione effettiva tra i ball, la diffusione nei pad, i contatti, il ritorno, i transitori e il riscaldamento richiedono verifica. Corrente, metallizzazione e temperatura sono scenari. Restano da qualificare la caduta e il convertitore con retroazione chiusa.

## Memoria e alimentazioni vicine

- U8001 sul retro in 37,952715 · 9,000813 mm a −1,2°. Identità, lato, reti e diametro dei 153 ball invariati. SOC_EMMC_CLK ed EMMC_CLK conservano anche via e piste. Il centro M6 si scosta di 14,4 µm dalla partenza. Restano 10,6 µm fra bordo della calotta di partenza e bordo del pad e 3,733 µm oltre le distanze richieste nella finestra di uscita.
- [memoria.json](memoria.json) separa il percorso dati D0, più corto di 64,956 µm, dal ramo di pull-up verso R8001, più lungo di 521,811 µm. Il ramo resta sulla transizione d7baf347. Nessuna via aggiunta a D0. Il capo al ball A3 resta interno di 22,095 µm rispetto al bordo. Nessuna conclusione sul ritardo o sull'integrità dei segnali.
- LPDDR4_A1_A mantiene entrambi i raccordi su F, le due vie e la larghezza di 200 µm su In3. La differenza fra le lunghezze geometriche è inferiore a 0,0001 µm. Nessun foro DDR spostato. Per 3ef459e2 di DQ10_A e 4c5b1e0f di massa sono assenti i soli anelli interni inutilizzati. La seconda via resta su entrambi i piani. Il ramo 21c5ea38 da 600 µm termina a 44 µm dal centro di f7b8a71e e ne ricopre l'anello con 31 µm residui. Conservato b9a55964.
- C445 sul retro in 53,054298 · 7,829061 mm e C468 sul fronte in 53,730289 · 7,422516 mm a 7°. Restano connessi a L405.2 e U4.6 e alla massa comune. Su SW2 la crescita geometrica è 46,905 µm, su RESET_N la riduzione è 73,880 µm. I nuovi segmenti +3V3_SYS e SW2 sono larghi almeno 200 µm. [budget.json](budget.json) conserva i limiti ereditati e quelli locali con residui, tra cui +3V3_SYS 27,147 µm, SW2 3,094 µm, D0 3,145 µm, CMD 3,232 µm e RESET eMMC 3,685 µm. Sono vincoli di regressione del layout.

## Ritorni, riserve e margini

Le 336 vie di massa comuni a In1 e In4 sono ancora connesse e se ne aggiungono tre. Distanza in pianta alla cucitura comune più vicina per ciascuna transizione nuova nell'ordine del percorso, in mm

| B–In3 | In3–In2 | In2–F | F–In3 | In3–B |
| ---: | ---: | ---: | ---: | ---: |
| 1,826012 | 1,976700 | 1,195033 | 1,280687 | 1,471931 |

Quattro distanze preesistenti aumentano. [margini.json](margini.json) conserva anche gli UUID delle cuciture. Per 37e6fb0f si passa da 1,5583 a 1,5778 mm, per b2c28fe8 da 1,7275 a 1,8127 mm, per 36eb6c73 da 1,1296 a 1,1488 mm e per afb4c3cc da 1,0440 a 1,0743 mm. Residui ai limiti locali rispettivamente 2,24, 2,32, 1,23 e 5,74 µm. Tutte le distanze controllate sulle vie cambiate sono minori di 2 mm. Le distanze geometriche non misurano l'induttanza.

In1 perde 3,2414 mm² e recupera 1,6016 mm², In4 perde 3,2028 mm² e recupera 1,6016 mm². Nessuna proiezione nuova scoperta oltre gli antipad locali nei confronti eseguiti sul riempimento. Confermate le finestre pregresse in [windows.json](windows.json). Le lacune pregresse sono conservate e quantificate. [projection.json](projection.json) riporta i 2.334 confronti per ciascuna delle due configurazioni.

[sections.json](sections.json) riporta 1.502 sezioni con 44 controlli tradotti seguendo la geometria. Conservati finestra F10, aree U2 G9 e T9, riserve AON e 5 V, settore RF, H8105 e pose TP11. Distanze libere dalle finestre G9 e T9 rispettivamente 25 e 497,39 µm. Per il controllo dell'inviluppo da 2,711 mm in 53 · 4 del foro nord restano 0,226 µm sulle primitive toccate. Il tratto preesistente 7cf78ba6 resta fisso e rientra per circa 9,5 µm in tale inviluppo di studio.

| Controllo sui film e fori | Eccedenza minima in µm |
| --- | ---: |
| Pista verso rame | 0,219587 |
| Pista verso foro | 0,769760 |
| Contatti e anelli verso rame | 0,106736 |
| Contatti verso foro | 0,298000 |
| Foro arrotondato Excellon verso rame | 0,078956 |
| Anello oltre 100 µm dopo arrotondamento | 24,328100 |
| Courtyard | 20,939 |

I residui submicrometrici sono geometrici. Necessaria una verifica CAM con le tolleranze reali di fabbricazione, inclusi registrazione, incisione e foratura. Rimane l'interferenza pregressa di C432 con l'inviluppo TIM. La distinta e la piastra non sono qualificate. Il manifest mantiene assembly_ready falso.

## Confronti ripetibili

[verifica.json](verifica.json) registra 2.008 pad, 408 gruppi diventati 407 secondo la sola unione prevista, 1.088 coppie e 2.171 controlli locali e di banco. [drc-delta.json](drc-delta.json) riporta le sole 121 violazioni via_dangling ereditate, con stesso tipo, gravità, UUID, coordinate e molteplicità. [selector.json](selector.json) conferma le quattro coppie USB oltre ai 3.259 controlli, le stesse firme e le stesse aperture per rete. Regole, severità, controlli ignorati e impostazione di parità conservati.

## Interruzioni su copie ricaricate

[inherited.json](inherited.json) ripete 481 confronti. In [local.json](local.json) coincidono i 617 confronti pregressi inclusi i 56 elementi del percorso P14. Su 269 tagli delle modifiche, 266 producono la partizione prevista e 3 mantengono più connessioni per sovrapposizione. Per questi tre il controllo verifica inclusione di ogni gruppo e assenza di unioni fra gruppi distinti della scheda intatta. Le tre cuciture aggiunte sono rimovibili anche insieme senza perdere connessioni tra pad. Superati anche 16 prove puntuali e tre tagli combinati PHY. Riprodurre dalla radice con bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-npu-sotto-emmc.sh e TMPDIR impostata.
