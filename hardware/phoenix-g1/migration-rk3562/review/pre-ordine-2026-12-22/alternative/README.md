# Phoenix · Alternative di approvvigionamento del 22 dicembre 2026

**Ipotesi di confronto per 2 o 5 prototipi.** Nessuna sostituzione adottata. I due PCB ricaricati in KiCad, hdi-sonda1891 e SE-01, hanno la stessa geometria locale e gli stessi collegamenti per U6, R1201, Y2002, R2004, C2008 e C2009. Le verifiche sono documentali e CAD. Mancano il riscontro dell'assemblatore e le prove fisiche.

[Confronto prezzi e disponibilità](confronto.csv) · [Verifica della base](ipotesi-hdi1891-solo-verifica-una-scheda.csv) · [Verifica della SE-01](ipotesi-SE01-solo-verifica-una-scheda.csv)

Le copie per verifica mantengono le quantità **per una scheda**. Cambiano solo codice e modello di tre righe. Sono esclusi DS1, presente solo nello schema, e le cinque posizioni prive di MPN qualificato. Il confronto del 22 dicembre copre 82 codici per 354 posizioni sulla base e 83 per 356 sulla SE-01. Applicando le tre sostituzioni, la prevendita pubblica coprirebbe cinque schede per tutte queste righe. Lo stock effettivo, i minimi e gli sfridi restano da verificare nel [BOM Tool JLCPCB](https://jlcpcb.com/parts/bom-tool/). Differenza di listino 1+ di +1,1909 USD per scheda, esclusi costi di montaggio e minimi.

## U6 · Stesso chip TI

Da HD3SS3220IRNHR a [HD3SS3220IRNHT, C2876685](https://jlcpcb.com/partdetail/HD3SS3220IRNHT/C2876685). La [tabella TI](https://www.ti.com/ods/sysadd/oa/symlink/hd3ss3220_oa.pdf) associa entrambi a HD3220, WQFN RNH a 30 pin, da −40 a +85 °C. Cambiano bobina da 3.000 a 250 e livello di sensibilità all'umidità da MSL 2 a MSL 1. Confermare orientamento pin 1 nel piazzamento. I pin CC, il multiplexer SuperSpeed e la segnalazione della corrente rimangono invariati. Il profilo di avvio USB a 1,5 A resta una verifica separata.

## R1201 · Stesso limite nominale di corrente

Da RT0603BRD07806RL a [Vishay TNPW0603806RBEEA, C4224299](https://jlcpcb.com/partdetail/TNPW0603806RBEEA/C4224299). Il [datasheet Vishay](https://www.vishay.com/docs/28758/tnpw_e3.pdf) conferma 0603, 806 Ω, 0,1%, 25 ppm/K, 75 V e potenza sufficiente per il requisito di 100 mW. Lo schema riporta 1%, mentre entrambe le distinte selezionano 0,1%. Allineare il testo prima dell'export. Con U15 TPS259531, [formula TI del limite](https://www.ti.com/lit/ds/symlink/tps2595.pdf), si stimano 2000/806 + 0,04 ≈ 2,52 A per il solo ramo principale.

Le piazzole di Phoenix sono 0,80 × 0,95 mm, separate da 0,85 mm. Le [raccomandazioni Vishay per rifusione](https://www.vishay.com/docs/28950/recsoldpaddims-drabeyresfus.pdf) riportano due geometrie per 0603. Le quote di Phoenix sono intermedie. Confermare col montatore il deposito di pasta prima di congelare l'impronta.

## Y2002 · Compatibilità meccanica delle piazzole, qualifica elettrica aperta

Da X1E0000210877 a [JGHC S3237400121040, C426987](https://jlcpcb.com/partdetail/S3237400121040/C426987). Il [disegno S32](https://jlcpcb.com/partdetail/S3237400121040/C426987) coincide con i quattro pad di Phoenix da 1,4 × 1,2 mm, interassi da 2,2 × 1,7 mm, terminali attivi 1 e 3, massa 2 e 4. La scheda [LCSC del codice esatto](https://www.lcsc.com/product-detail/C426987.html) indica 37,4 MHz, 12 pF, ±10 ppm a temperatura ambiente e 40 Ω. Il documento [Epson originale](https://datasheet.lcsc.com/lcsc/2012171134_Seiko-Epson-X1E0000210877_C841679.pdf) specifica 45 Ω per la resistenza dinamica e altezza massima 0,6 mm. JGHC arriva a 0,8 mm. Verificare lo spazio sul retro.

- Chiedere conferma della stabilità termica del codice esatto. La famiglia JGHC ammette ±10 o ±20 ppm e invecchiamento fino a ±3 ppm/anno. L'Epson indica ±10 ppm di deriva termica e ±2 ppm/anno. Verificare il margine ammesso dal modulo AP6256.
- Conservare per la prima prova i due 8 pF C0G e R2004 da 100 Ω. I due 8 pF in serie equivalgono a 4 pF prima dei contributi di modulo e PCB. Il carico effettivo di 12 pF è ancora da dimostrare anche sul disegno originale. Verificare avvio a freddo e a caldo, frequenza, potenza di pilotaggio e margine di oscillazione sul prototipo.
- Se il margine è insufficiente, privilegiare il codice Epson originale da altro canale. Il LIMING C2981708 dichiara fino a 50 Ω nella [scheda generica](https://jlcpcb.com/partdetail/3225-37.4-12-10-10%2FA/C2981708) e il candidato YXC C51289925 indica ±20 ppm di stabilità. Non adottarli automaticamente.
