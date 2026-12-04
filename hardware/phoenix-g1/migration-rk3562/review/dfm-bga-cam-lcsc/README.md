# CAM dei BGA sul checkpoint LCSC

**Tutti gli 831 land BGA corrispondono ai file CAM.** Sul fronte di U1, 36 fori PTH da Ø0,20 mm intersecano aperture di maschera e pasta. Ogni foro è associato a una via della stessa rete del land, marcata tented su entrambe le facce nel padstack. Le intersezioni sono presenti negli export. La copertura e la tenuta effettive dopo CAM, foratura e saldatura richiedono una decisione di processo.

Base LCSC `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il DRC nativo in copia conferma 289 aperture di connettività e 121 via_dangling. Il PCB, i file di progetto e le librerie sono stati letti senza modifiche. I Gerber contengono l'indicazione del progetto *DRAFT - NOT FOR FABRICATION*. [Checkpoint](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json)

| Package | Faccia | Land verificati | Ø rame / mask / paste (mm) | Minimo bordo mask–mask / paste–paste (mm) | Minimo apertura mask–rame di altra rete (mm) | Minimo apertura mask o paste–foro (mm) |
| --- | --- | ---: | --- | --- | --- | --- |
| U1 RK3562 | F | 478 | 0,25 / 0,25 / 0,25 | 0,250000, A1–A2 | 0,078106, 1K14→+3V3_IO | 0, 36 intersezioni |
| U2 Hynix LPDDR4 | F | 200 | 0,30 / 0,30 / 0,30 | 0,350000, A1–B1 | 0,100000, A2→+1V1_LPDDR4 | 0,177217, AB5→via GND |
| U8001 Samsung eMMC | B | 153 | 0,25 / 0,25 / 0,25 | 0,250000, A1–A2 | 0,200000, K6→GND | 0,175797, K5→via EMMC_RESET_N |

Ogni land coincide per centro, faccia, forma circolare e diametro dei tre flash. Gli attributi Gerber riportano riferimento e pin sul rame e riferimento sulla maschera/pasta. Il match usa il centro per risalire al pin di maschera e pasta. Le facce opposte non contengono flash attribuiti a quei land. Il minimo U1→rame estraneo è presso U1.1K14 (46,900; 21,300), verso il segmento UUID `dc4b9898-3898-4fdd-8c86-fa3251bded14`. Su U1, 58 land hanno quel franco sotto 0,090 mm, 68 sotto 0,100 mm e zero sotto 0,075 mm. U2 e U8001 non hanno land sotto 0,100 mm nei risultati arrotondati a 1 µm. Il franco verso rame estraneo e il web fra due aperture descrivono grandezze diverse. [Minimi, UUID e hash](summary.json) · [Inventario di tutti i land](land-reconciliation.json)

## Foratura e tenting

I tre courtyard contengono 108, 108 e 89 corrispondenze Excellon, per 237 fori unici. Tutti i fori in quel perimetro sono PTH. Il totale sull'intera scheda è 743 PTH, inclusi quattro slot, e sette NPTH. Le coordinate Excellon sono in millimetri a tre decimali. L'associazione ammette fino a 0,0005 mm per asse rispetto alla posizione nativa e richiede un solo UUID per foro entro i courtyard.

Le 36 intersezioni uniche ricadono tutte sul fronte di U1 tra x37,95–49,50 e y13,30–16,10. Diciannove ricadono anche nel contorno planare di U8001 e compaiono nel relativo inventario F. Sul retro, sotto U8001, le aperture dei suoi land restano fuori dai fori. Lo stesso vale per il fronte di U2. Le aperture U1 intersecano i fori per 0,000642–0,008623 mm², fino al 27,45% della sezione nominale Ø0,20. Ad esempio U1.1A1, LPDDR4_DQS1P_A, ha centro (38,45; 15,45). La via `e9659de3-acd4-411d-9020-9c2af7bce133` a (38,30; 15,45) interseca sia maschera sia pasta per 0,008623 mm². I 36 fori restano senza flash di maschera dedicato alla via. Le aperture dei land sono quelle che li intercettano.

La coincidenza di rete evita un conflitto fra net in queste specifiche sovrapposizioni. Restano da qualificare la copertura parziale, l'eventuale riempimento/cappatura e il trasferimento di pasta. Maschera e Excellon misurano il nominale in pianta. Una via marcata tented può risultare parzialmente aperta nel Gerber quando l'apertura appartiene al land adiacente. [Inventario di fori, proiezioni F/B e aperture](courtyard-drills.json)

## Limiti di processo

- **Maschera.** Il diametro di apertura uguale al rame dà margine geometrico radiale nominale zero per la registrazione. Con crescita ipotetica del bordo di 0,020 mm per apertura, i web minimi diventano 0,210 mm U1/U8001 e 0,310 mm U2. Aggiungendo una traslazione locale ipotetica fino a 0,020 mm verso il rame estraneo, i tre franchi minimi diventano 0,038106, 0,060000 e 0,160000 mm. È un modello conservativo in pianta, privo di tolleranza garantita per il lotto. Il bridge pubblicato dal fabbricante dipende dalla combinazione di rame e colore. Il valore generico di 0,10 mm riguarda il web fra aperture. [JLCPCB PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) · [JLCPCB, registrazione e aperture](https://jlcpcb.com/blog/basic-design-of-solder-mask)
- **Stencil.** Per aperture circolari, d/(4t) vale rispettivamente 0,781 / 0,625 / 0,521 per d=0,25 mm con foil da 80 / 100 / 120 µm. Per d=0,30 mm vale 0,938 / 0,750 / 0,625. Il confronto con 0,66 dà limiti nominali di circa 94,7 e 113,6 µm per le due aperture. Sono soglie di screening della stampa, da associare a pasta e processo effettivi. [JLCPCB, geometria e area ratio dello stencil](https://jlcpcb.com/blog/bga-stencil-design-apertures-thickness-tips) · [TI SPRABB3, §24.1](https://www.ti.com/lit/an/sprabb3/sprabb3.pdf#page=26)
- **Fonti package.** I diametri riconciliati sono quelli del PCB in esame. Le quote package provengono dai tre datasheet, distinti da una raccomandazione di land, stencil o riempimento/cappatura per il processo specifico. [RK3562 Rev. 2.1, package p. 17](../../../reference/rk3562-datasheet-v2.1.pdf) · [Hynix H9HCNNN8KUMLHR, §2.2](../../experiments/lpddr4-1gb/H9HCNNN8KUMLHR.pdf) · [Samsung KLM8G1GETF-B041, §2](../../../reference/samsung-klm8g1getf-b041.pdf)

L'audit DFM precedente di U1 studiava incroci tra piste e coppie di pad sul checkpoint storico. Qui le misure partono dall'export del checkpoint LCSC. DFM-POS ha verificato il posizionamento, DFM-DRILL-MAP la corrispondenza dei fori e DFM-MASK-PASTE le aperture dei connettori. [Budget storico U1](../../experiments/phy-power-parallel/soc-mask-bga-corridor-budget.json) · [Posizioni LCSC](../dfm-pos-lcsc/README.md)

## Riproduzione

KiCad 10.0.7 genera Gerber X2 ed Excellon in coordinate assolute. Il Python di KiCad fornisce UUID, parametri nominali e padstack. Il parser open source Gerbonara 1.6.3 (Apache-2.0) tratta macro Gerber, attributi e tool Excellon. Shapely 2.1.2 (BSD-3-Clause, GEOS LGPL) misura le proiezioni. Le dipendenze si installano in un ambiente temporaneo. Il progetto non ne incorpora i sorgenti. La ricerca tramite KiCad GerbView e gli script precedenti copriva visualizzazione e screening del CAD. Gerbonara permette l'associazione automatica di primitive, flash e fori. Le curve sono approssimate con errore cordale di 0,0001 mm e le circonferenze con 64 segmenti per quadrante. Sul profilo verificato tutti gli oggetti principali Gerber sono dark. Il file Mask con FilePolarity Negative rappresenta le aperture nei dati tracciati. [Gerbonara, formato e API](https://gerbolyze.gitlab.io/gerbonara/api-concepts.html) · [Specifica Gerber X2 Ucamco](https://www.ucamco.com/en/gerber)

    k=/Applications/KiCad/KiCad.app/Contents
    p="$k/Frameworks/Python.framework/Versions/3.9/bin/python3"
    m=hardware/phoenix-g1/migration-rk3562
    r="$m/review/dfm-bga-cam-lcsc"
    b="$m/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc"
    d=$(mktemp -d)
    python3.13 -m venv "$d/env"
    "$d/env/bin/python" -m pip install gerbonara==1.6.3 shapely==2.1.2
    cp "$b"/phy-joint.kicad_pcb "$b"/phy-joint.kicad_pro "$b"/phy-joint.kicad_dru "$d/"
    "$k/MacOS/kicad-cli" pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste \
        --output "$d/" "$d/phy-joint.kicad_pcb"
    "$k/MacOS/kicad-cli" pcb export drill --format excellon --drill-origin absolute \
        --excellon-separate-th --output "$d/" "$d/phy-joint.kicad_pcb"
    "$p" -B "$r/native.py" "$d/phy-joint.kicad_pcb" "$d/native.json"
    "$d/env/bin/python" -B "$r/reconcile.py" "$d" "$d/check"
    for file in summary.json land-reconciliation.json courtyard-drills.json
    do
        cmp "$d/check/$file" "$r/$file"
    done

Una seconda esportazione riproduce byte per byte i tre JSON, inclusi gli hash degli otto file CAM calcolati escludendo solo le righe con data e ora. I file CAM nativi e la copia PCB restano temporanei.

Tempo osservato dalle 15:20:07 alle 15:28:25 CET, 8 min 18 s.
