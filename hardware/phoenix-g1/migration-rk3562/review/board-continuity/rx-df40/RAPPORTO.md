# UART RX dal SoC al connettore J3

**121 aperture su 111 reti.** U1.Y25 e J3.26 formano una sola isola di EXP_UART_RX. Fra i 2.008 pad, la partizione nativa passa da 407 a 406 gruppi con questa sola unione. Restano 121 marcatori `via_dangling` sulle reti di memoria. Il PCB richiede ancora routing, verifiche elettriche e qualifica di fabbricazione.

## Provenienza e riproduzione

| Riferimento | SHA |
| --- | --- |
| origin/hardware alla lettura del README | 8181a13f83737ece51a5d2b9926729686b64e330 |
| layout-auto-122-c46eefd5.json | 1ebd6ba64613ad0c4f9ff8c4ca11fb58855cffebc0dcddca31d241bbd54b70d7 |
| npu-sotto-emmc | c46eefd540269fc21dc43ee7386cba8a8c7556ecf2bf12acbb004c8086084a34 |
| [rx-df40](phy-joint.kicad_pcb) | c2662dddade98c0a4b2360e4f22b81491cfb482fac0f056c0860340109266822 |
| Sovrapposizione USB | 3ad321e4ce8221fc233e37a11726e6d237ad3a771d9b4f38f351a53aa3010370 |
| [Azioni](actions.json) | 3a02f4f643dfe94e9353334c1a004eb53e52a3a5205e46f931b1ab4a24fa9139 |

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad 10.0.7 del server, eseguire

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-rx-df40.sh

Il [replay](../replay-rx-df40.sh) estrae dal registro il padre fissato, le librerie, i controlli storici e il selettore. Il [costruttore](build.py) rigenera il PCB dalla [ricetta](route.json) senza scrivere sull'originale. Dopo il riempimento ripristina le ordinate arrotondate di 1 nm sulla serigrafia di due componenti e confronta i blocchi con il padre. Il replay richiede l'identità binaria di PCB, progetto, regole e tabella delle librerie. Per il DRC confronta anche le firme per oggetto con posizione e molteplicità.

## Rame e ritorno

Il percorso [ricostruito dal PCB](percorso.json) misura 34,352750 mm di piste, di cui 2,786898 su F, 25,461560 su In2 e 6,104292 su In3. Le lunghezze escludono i barili. Larghezze di 76,5 µm per 10,186025 mm, 100 µm per 3,919806 mm, 127 µm per 11,221843 mm e 200 µm per 9,025077 mm. Le cinque vie da 450/200 µm conservano gli anelli sui due strati effettivi. Rimuovendo a turno ciascuna via e ciascuno dei 43 tratti si ripristinano esattamente i gruppi del padre. Il selettore ricostruisce lo stesso percorso.

| Transizione | Via | Cucitura comune | Distanza in mm |
| --- | --- | --- | ---: |
| F → In2 | b7543fae | 1bb89823 | 1,20178 |
| In2 → In3 | ca0eb513 | 86d79712 | 0,65292 |
| In3 → In2 | eca93e56 | 62ecf60b | 0,92769 |
| In2 → In3 | 7494b51b | 9c1a22e6 | 1,40228 |
| In3 → F | e1c3b1d1 | a38861b0 | 1,05822 |

Restano le 339 vie GND comuni ai riempimenti In1 e In4. [Margini e distanze](margini.json) riportano nove aumenti locali della distanza in pianta alla cucitura più vicina. Il maggiore valore finale fra questi è 1,74448 mm su WIFI_CLK. Per WIFI_VBAT 84a79118 si passa da 0,91659 a 1,56761 mm e cambia la cucitura più vicina, come accade anche a EXP_GPIO1 ce6fd213. Tutte le vie di segnale modificate rimangono entro 2 mm. Queste distanze geometriche non misurano il comportamento ad alta frequenza.

In1 perde 3,360493 mm² e recupera 2,561738 mm². In4 perde 3,272605 mm² e recupera 2,466503 mm². Le intersezioni con le perdite di piano sono 70 e 36. Nessuna risulta scoperta oltre gli antipad locali. Il [confronto PCB e selettore](projection.json) coincide su 3.120 proiezioni. Restano le [finestre pregresse](windows.json).

Nel [varco di In4](varco.json) generato da 4015aed2, immobile, la proiezione scoperta di VDD_LOGIC resta identica a 104.496,708 µm². Sulla spalla da 1 mm di +5V_MAIN la proiezione si riduce per ciascuno dei cinque tratti originari confrontato con la sua [serie](series.json). L'unione passa da 3,837949 a 3,722556 mm², con 0,228613 mm² rimossi e 0,113220 aggiunti. Ogni aggiunta cade nella striscia già priva di piano lungo il conduttore di In4. La parte esterna alla striscia passa da circa 7.666 µm² a zero. Il calcolo usa intersezioni poligonali e viene ripetuto con il selettore.

## Limiti delle reti coinvolte

C423, FB2001, C2001 e R2014 si spostano senza variazioni di faccia, orientamento, valore, land o rete. Il percorso Wi-Fi lascia fermi WIFI_RF, WIFI_ANT, WIFI_D2 e +5V_ADDON. Tutte le piste sostituite conservano strato e larghezza minima della sorgente. Le lunghezze preesistenti sotto le soglie di 120, 127 e 150 µm sono controllate in [budget.json](budget.json) su tutte le reti interessate. I tetti locali supplementari documentano questa geometria per le riprese successive.

| Rete | Variazione in µm | Residuo in µm |
| --- | ---: | ---: |
| +1V1_LPDDR4 | +13,617 | 2,037 |
| WIFI_HOST_WAKE | +44,735 | 3,273 |
| WIFI_CLK | −13,026 | 13,026 |
| WIFI_D1 | −20,970 | 20,970 |
| WIFI_D0 | +713,763 | 6,237 |
| WIFI_CMD | +389,762 | 10,238 |
| WIFI_VBAT | +1.750,207 | 9,793 |
| USB_AVDD_1V8 | −6,059 | 6,059 |
| +5V_MAIN | −2,320 | 2,320 |

[Sezioni](sections.json) riporta 2.440 prove geometriche, comprese le 1.502 ereditate con 189 adattamenti agli oggetti o alle coordinate. Le sei tratte RX conservano la sezione lungo tutto l'asse fra terminali e barili. Le otto estensioni di larghezza già riservate sui 5 V superano i controlli. Restano 213,107 µm rispetto alla riserva e9ab9573 e 589,935 µm rispetto a 0fc2156a. Le riserve AON, G9, T9, i fori e i conduttori vincolati rimangono liberi dagli interventi. [Memoria](memoria.json) ricontrolla DDR, SW2, D0 e i 153 ball di U8001. Il margine locale M6 è 3,732725 µm. [NPU](npu.json) riproduce il percorso completo di 30,340262 mm con gli stessi 40 esiti di interruzione e la stessa stima resistiva. Il feedback resta aperto.

## Margini geometrici

I [minimi CAM](cam.json) sono eccedenze sulle distanze richieste. Si riferiscono a 931 piste, 38 vie e otto land della modifica. Il controllo include le coordinate dei fori arrotondate in Excellon.

| Controllo | Eccedenza minima in µm |
| --- | ---: |
| Pista verso rame | 0,346191 |
| Pista verso foro | 0,634641 |
| Land verso rame | 0,254952 |
| Land verso foro | 1,647088 |
| Anello verso rame | 0,254952 |
| Foro nominale verso rame | 0,499340 |
| Foro esportato verso rame, 225ccaab | 0,036949 |
| Foro esportato verso land | 0,751439 |
| Foro esportato verso foro | 1,076220 |
| Anello esportato oltre 100 µm | 24,536600 |
| Cortili | 1,668000 |

Il residuo di 0,036949 µm è particolarmente critico. Le tolleranze di incisione, metallizzazione, foratura e registrazione richiedono una valutazione separata. Il controllo CAD non qualifica i 5 V, il bus SDIO o la fabbricazione.

## Continuità e regressioni

Il [manifest](manifest.json) mantiene le 1.088 coppie pregresse e aggiunge RX. La [verifica](verifica.json) ripete 3.285 controlli complessivi, con 131 controlli locali e 2.065 di banco. Sul [selettore](selector.json) sono verificate anche le quattro coppie USB. Il [DRC](drc.json) ha gli stessi controlli abilitati ed esclusioni del padre. Il [delta](drc-delta.json) è vuoto per tipo, gravità, UUID e posizione delle violazioni. L'unica apertura in meno appartiene a EXP_UART_RX.

I [481 confronti ereditati](inherited.json) riproducono la partizione attesa. I [tagli locali](local.json) includono 16 prove mirate, tre interruzioni combinate delle alimentazioni e 951 confronti dai passi precedenti. In 948 dei 951 casi la partizione attesa coincide. Negli altri tre il taglio mantiene più pad uniti sugli stessi gruppi integri, per da811b27, c1ab2fd5 e 81831b57.

Sulle modifiche sono stati confrontati 654 insiemi distinti di UUID precedenti, ciascuno contro l'intera serie sostitutiva quando applicabile. Si osservano 638 partizioni identiche a quelle attese e 16 con più pad collegati. Sette vie hanno due azioni, conteggiate una volta per UUID. Il controllo di inclusione su tutti i pad dimostra che nessun gruppo atteso viene diviso e nessun gruppo osservato attraversa due isole della scheda intatta. Le tre cuciture aggiunte dal padre restano indipendenti, tolte una alla volta e tutte insieme.

Il replay isolato sul padre 8181a13f8373 ha riprodotto il PCB byte per byte e tutti i risultati numerici, compresi i tagli, con DRC equivalente.
