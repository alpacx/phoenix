# W1–R508, passaggio a ovest di MDC

**Una nuova unione, da 91 a 90 aperture su 84 reti.** U1.W1 raggiunge R508.1 sulla rete ETH_RXD1. Il [PCB ricaricato](phy-joint.kicad_pcb) mantiene le 1119 coppie del padre, inclusa U1.B11–U2.H4. Il [manifest](manifest.json) elenca 1120 coppie. Restano aperte fra le altre ETH_RXCLK, ETH_RXDV_CRS e le altre tre linee dati RX lato SoC.

## Origine e riproduzione

- Registro origin/hardware alla revisione `78715415c7f854157b8dab68a184bea097dfd961`. Il [padre](../dq11b-arco-u11/report.md) è `layout-auto-91-ca074814.json`, SHA-256 del manifest `4a10d99831b3524e825e0134f45f722599e4389a0ae5e089b1578a39afd39539`.
- PCB di partenza `ca074814c86a975451376f6200d6863c66a3bfc0764e583bf2c43d9a9fd762f4`. PCB del candidato `ef3e7523e7cb5ae095abf906288f0dde0c74ea2865bdf143eaa276a44b24b42b`. KiCad 10.0.7+dfsg-1. Le impronte di progetto, regole e tabella delle librerie sono quelle del padre.
- Dalla radice del registro, con TMPDIR impostata, eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-w1-varco-mdc.sh`. Se il registro è separato indicarne il percorso con PHOENIX_REGISTRY. Il [replay](../replay-w1-varco-mdc.sh) estrae il padre, le librerie e gli strumenti storici, applica [le modifiche](actions.json) sulla copia, ricarica e confronta i risultati. Il solo input di layout è il padre ufficiale.

## Geometria

L'uscita di W1 lascia spazio su In2 a DQ10_B e al ramo GPU. La cucitura di massa a ovest di ETH_MDC libera il passaggio a +3V3_IO e a +3V3_PHY. La discesa su B raggiunge il varco fra R2012 e R2013. U5, la via termica daaf8f3c, i gruppi MDI e le reti RF restano fermi. La [verifica geometrica](margini.json) elenca 24 piazzamenti, 40 spostamenti di vie, 17 riduzioni ai soli anelli funzionali. I due insiemi di vie possono sovrapporsi. Gli anelli eliminati erano privi di contatto, le vie preesistenti conservano fori, diametri, rete e strati connessi.

La nuova pista da 200 µm misura **52,410810 mm**, barilotti esclusi. Segue F, B, In3, In2, In3, In2, In3 e B. Comprende 105 segmenti e sette vie passanti da 450/200 µm. Svolta massima 44,674°. DQ10_B conserva i cambi di strato e le larghezze, con una svolta massima di 44,820° sulle curve modificate.

Sul lato PHY il percorso da U5.24 a R508.2 passa da 3,245688 a 3,146887 mm. Il ramo di configurazione da R508.2 a R525.1 passa da 2,903367 a **5,377383 mm**. Il [calcolo](electrical.json) segue il centro delle piste fino all'ingresso del pad e separa il ramo di configurazione. Il percorso RXD1 attraverso la resistenza comprende 55,557697 mm di piste, esclusi il corpo del resistore e i barilotti. Da verificare skew, ritardi e riflessioni del ramo di configurazione quando il gruppo RGMII sarà completo.

## Continuità, DRC e USB

- Le [partizioni KiCad](verifica.json) passano da 376 a 375. Una sola fusione fra gruppi di pad. Sono stati controllati 2008 pad e 3381 coppie complessive. Il [confronto dei recuperi](continuita.json) conferma CS0 e 12 delle 14 coppie dq5-dm su padre, candidato e selettore. B1–E11 e B2–F11 restano aperte nella riserva G9.
- Il [DRC nativo](drc.json) conserva 70 avvisi via_dangling. Il [delta](drc-delta.json) è nullo per UUID, severità e posizione, senza errori o spostamenti. Nessuna via pendente dichiarata risolta. La sola diminuzione per rete riguarda ETH_RXD1.
- Il [selettore USB](selector.json) ripete i 2261 controlli locali, le 1120 coppie e quattro collegamenti USB. Stesse firme del candidato e stesse aperture per rete. Le 22 differenze di record del selettore del padre sono riprodotte integralmente. Un ulteriore salvataggio senza USB riproduce le sole due differenze aggiuntive, di 1 nm sui poligoni Fab di C514 e R523. Verificati i singoli vertici, nessuna variazione aggiuntiva su rame, pad o fori.
- La rimozione di ogni tratto e via del [nuovo percorso](percorso.json) ripristina la partizione del padre. Ripetuti 3662 insiemi distinti di [interruzioni pregresse](inherited.json), 526 [tagli singoli](touched.json) sugli oggetti ritoccati e 115 controlli sulle 35 serie e sulle loro parti. I [controlli locali](local.json) includono le cuciture singole e collettive, i test di doppia alimentazione e gli estremi ancora separati di DQ0_B.

## Ritorni

Le [vie di riferimento](return.json) comuni ai piani In1 e In4 passano da 349 a 354. Nessuna delle 663 distanze preesistenti fra via di segnale o alimentazione e massa comune aumenta. Il ritorno fcdc36d0 attraverso 67067f32 passa da 0,582024914 a 0,581984784 mm. Le cinque cuciture aggiunte sono connesse a entrambi i piani e al gruppo di U4.69.

| Via ETH_RXD1 | GND comune | Distanza in mm | Residuo su 1,80 mm in µm |
| --- | --- | --- | --- |
| df4c8895 | eac3edf8 | 0,576499 | 1223,501 |
| 633f9652 | 91eae6b3 | 0,975032 | 824,968 |
| 70c441c1 | 354e9331 | 1,338746 | 461,254 |
| 80f68515 | 803e6278 | 1,470810 | 329,190 |
| 21ae8894 | d1b713af | 1,495194 | 304,806 |
| 9d23bc2f | 24cddd57 | 1,649349 | 150,651 |
| 1d6db912 | 67067f32 | 0,575750 | 1224,250 |

Le [proiezioni](projection.json) su 5110 oggetti e strati coincidono nelle due configurazioni. Nessuna area nuova nella sottrazione dei poligoni esposti oltre gli antipad propri. Per USB_TX1_N il differenziale è nullo anche sul contorno ricalcolato senza le linee di frattura. Permangono le esposizioni anteriori alla modifica.

I valori grezzi dei poligoni richiedono attenzione alla griglia intera di KiCad. Su LCD_SCLK il tratto accorciato è esattamente contenuto nel segmento precedente. Applicando il suo stesso perimetro ai due piani si ottengono 430602,6340365 e 430603,0590070 µm². Un singolo vertice si sposta di 1 nm per asse lungo il bordo a 45° di LCD_DC. La variazione di distanza dal bordo è 0,189 nm. Per le differenze di area sui tre oggetti fissi di +3V3_IO, i vertici divergono dal contorno opposto di al più 0,816 nm. Ricalcolando le proiezioni sui piani senza linee di frattura lo scostamento massimo su quei tre oggetti è 0,686 nm.

Su CC_VBUS_SERIES_2, oggetto c572ad08, la diversa suddivisione del poligono sposta un solo vertice sul bordo. Le aree grezze sono 55374,1479685 e 55374,1556140 µm². Eliminando le linee di frattura si ottengono gli stessi vertici e 55374,1677795 µm² prima e dopo. Sia sui piani nativi sia su quelli ricomposti, il controllo richiede una differenza booleana nulla per ciascuno dei quattro oggetti fissi. Le prove sono eseguite separatamente per il PCB e per la configurazione USB.

## Alimentazioni e vincoli

Le [sezioni](sections.json) comprendono 5513 prove di continuità dopo erosione, incluse tutte quelle del padre. Sul doppio percorso di +3V3_PHY da 1,05 mm il raggio verificato è 524 µm sui tratti continui e 523 µm attraverso la sovrapposizione con scarto assiale di 70 µm già presente. Sui terminali da 600 µm il raggio è 299 µm. Il ramo NPU fra C434.1 e C1623.1 resta invariato nelle due configurazioni con 54,895 µm di margine su 30,4 mm. Ricontrollati i due rami GPU paralleli su F. I [limiti](budget.json) comprendono sia l'incremento della singola modifica sia il margine cumulativo. La tabella include tutte le reti con rame cambiato. Ogni residuo è il minore tra la misura lungo gli assi e quella sulla griglia di KiCad. Il trattino indica che il padre non assegna una riserva numerica di quel tipo.

| Rete | Prima in mm | Dopo in mm | Variazione in µm | Residuo per intervento in µm | Residuo cumulativo in µm |
| --- | --- | --- | --- | --- | --- |
| +1V0_PHY | 46,206780 | 45,689101 | -517,679 | — | — |
| +1V1_LPDDR4 | 340,956137 | 340,952945 | -3,192 | — | 395,728 |
| +3V3_IO | 297,495310 | 297,384623 | -110,687 | — | 814,165 |
| +3V3_PHY | 83,363333 | 83,208105 | -155,228 | — | — |
| +3V3_PMU | 195,181092 | 195,176412 | -4,680 | — | 192,389 |
| +5V_MAIN | 182,398781 | 182,398601 | -0,180 | 2,500 | — |
| CPU_BUCK_EN | 1,111019 | 1,051358 | -59,661 | — | — |
| ETH_MDC | 46,168887 | 46,166577 | -2,310 | — | 159,100 |
| ETH_RESET_GPIO_N | 81,041821 | 80,964358 | -77,463 | — | — |
| ETH_RXD1 | 0,000000 | 52,410810 | 52410,810 | — | — |
| ETH_TXCLK | 2,819268 | 2,818705 | -0,563 | — | — |
| ETH_TXD2 | 6,363268 | 6,534781 | 171,513 | — | — |
| ETH_TXEN | 1,951454 | 1,043712 | -907,742 | — | — |
| EXP_GPIO1 | 104,740463 | 103,816618 | -923,845 | 2428,359 | — |
| EXP_I2C_SDA | 90,880818 | 90,884818 | 4,000 | — | — |
| GND | 667,856641 | 666,972575 | -884,066 | 953,439 | — |
| LCD_CS_N | 34,044402 | 34,064738 | 20,336 | — | — |
| LCD_MOSI | 34,774867 | 34,651785 | -123,082 | — | — |
| LCD_SCLK | 18,921743 | 19,029875 | 108,132 | — | — |
| LPDDR4_DQ10_B | 30,001855 | 29,468149 | -533,706 | — | — |
| PHY_CFG_EXT | 2,181371 | 2,452169 | 270,798 | — | — |
| PHY_CFG_LDO0 | 9,268436 | 9,665206 | 396,770 | — | — |
| PHY_CFG_LDO1 | 23,105307 | 23,384125 | 278,818 | — | — |
| PHY_RESET_N | 16,854640 | 16,847762 | -6,878 | — | — |
| PHY_RSET | 1,736810 | 1,720406 | -16,404 | — | — |
| PHY_RXCLK | 5,533779 | 6,130852 | 597,073 | — | — |
| PHY_RXD0 | 6,735298 | 6,370516 | -364,782 | — | — |
| PHY_RXD1 | 6,149055 | 8,524270 | 2375,215 | — | — |
| PHY_RXD2 | 4,100715 | 4,377256 | 276,541 | — | — |
| PHY_RXD3 | 2,265745 | 2,543546 | 277,801 | — | — |
| PHY_RXDV_CRS | 3,973435 | 3,944621 | -28,814 | — | — |
| PHY_SW | 3,063957 | 2,668851 | -395,106 | — | — |
| PHY_TXD0 | 55,220814 | 55,529999 | 309,185 | — | — |
| PHY_TXD1 | 47,643429 | 47,725355 | 81,926 | — | — |
| PHY_TXD2 | 64,204524 | 64,023826 | -180,698 | — | — |
| PHY_XIN | 6,823401 | 6,740374 | -83,027 | — | — |
| PMIC_SDA | 70,897392 | 71,020393 | 123,001 | — | 58,937 |
| RESET_N | 161,803087 | 161,629859 | -173,228 | — | 591,013 |
| SOC_VBUS_DET | 30,105392 | 30,103393 | -1,999 | — | — |
| VCCA_1V8 | 48,060143 | 47,694614 | -365,529 | 1001,352 | — |
| VDDA_0V9 | 18,938318 | 18,969939 | 31,621 | — | 561,532 |
| VDD_CPU | 106,467283 | 106,683084 | 215,801 | — | 1569,893 |
| VDD_GPU | 54,951366 | 54,673506 | -277,860 | — | — |
| VDD_NPU_COM | 1,240161 | 1,076185 | -163,976 | — | — |
| WIFI_BUCK_OUT | 7,197873 | 7,197852 | -0,021 | — | — |
| WIFI_BUCK_SW | 3,649617 | 3,349479 | -300,138 | — | — |
| WIFI_D0 | 18,855999 | 18,522779 | -333,220 | 339,457 | — |
| WIFI_D1 | 17,115387 | 17,054302 | -61,085 | 82,055 | — |
| WIFI_D2 | 2,241387 | 2,534734 | 293,347 | — | — |
| WIFI_D3 | 20,505972 | 20,499972 | -6,000 | 67,871 | — |
| WIFI_HOST_WAKE | 75,411978 | 75,413392 | 1,414 | — | 1,858 |

Per i condensatori spostati sono stati confrontati gruppi di pad, reti, distanze e continuità. C454 chiude sul ramo di compensazione VDD_NPU_COM. Per gli altri la tabella indica la distanza geometrica dal centro del pad 2 alla via comune connessa più vicina. L'aumento locale, maggiore su C517, va considerato nella verifica del disaccoppiamento. Queste distanze non misurano l'induttanza d'anello.

| Condensatore | Alimentazione | Pad 2 al GND comune prima in mm | Dopo in mm |
| --- | --- | --- | --- |
| C1622 | VDD_NPU | 0,801561 | 0,804154 |
| C1644 | VCCA_1V8 | 1,457061 | 1,456461 |
| C2003 | WIFI_BUCK_OUT | 0,965984 | 1,021103 |
| C514 | +1V0_PHY | 0,860959 | 0,809636 |
| C517 | +3V3_PHY | 0,638443 | 0,864572 |
| C519 | +3V3_PHY | 1,794397 | 1,221492 |

## Margini geometrici

I [controlli di riserva](guard.json) includono oggetti attivi del backlog, sagome, fori, antipad e otto allargamenti previsti. Distanza minima dalle finestre di G9 e T9 rispettivamente 12,754960 e 7,508225 mm. Margine H8105 0,893136 mm. Il minimo sugli allargamenti di alimentazione è 1,125681 mm rispetto agli oggetti modificati.

| Verifica | Margine minimo in µm | Oggetto limitante |
| --- | --- | --- |
| Pista e rame estraneo | 0,000000 | 1562525e |
| Pista e foro | 0,596116 | 7d95f0d3 |
| Pad e rame | 0,055037 | a81d3804 |
| Pad e foro | 0,652000 | 0a00f68a |
| Anelli e rame | 0,014468 | 58a85777 |
| Foro e rame nominali | 0,498849 | 11b9f076 |
| Foro e rame dopo Excellon | 0,029170 | 1d6db912 |
| Foro e land dopo Excellon | 0,652000 | 49f5741d |
| Fori dopo Excellon | 1,781825 | 4eb5bd79 |
| Anello oltre 100 µm dopo Excellon | 24,385948 | 7d097c3e |
| Cortili | 1,099000 | C517 |

I [minimi CAM](cam.json) si riferiscono a 670 piste, 53 vie e 46 pad dopo il ricaricamento e l'esportazione Gerber ed Excellon. Il residuo nullo al passo del PHY e i margini submicrometrici sono limiti effettivi. Restano aperte la qualifica di fabbricazione, le verifiche di alimentazione e integrità del segnale e le connessioni residue. Il candidato non è pronto per la produzione.
