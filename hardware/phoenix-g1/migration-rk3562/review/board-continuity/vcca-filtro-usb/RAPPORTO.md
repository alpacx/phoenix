# Alimentazione VCCA del banco USB

R1602.1 e C1635.1 raggiungono U1.1K15. Il collegamento riunisce le due isole di VCCA_1V8 e porta il PCB da 245 aperture su 177 reti a **244 su 176 reti**. La ricarica conferma la sola fusione prevista, tutte le 965 coppie pregresse, la coppia nuova, i controlli locali e di banco e le quattro coppie del selettore USB. Le 121 firme DRC coincidono per tipo, severità, oggetto, coordinate e rete.

La riposa coinvolge R1602 e sei condensatori sul retro. Il ramo di ingresso da R1602.1 usa 0,847 mm di pista da 0,30 mm fino alla via VCCA esistente. Su In2 un raccordo da 1,192 × 0,500 mm riporta le sfere +3V3_IO alla dorsale. Le piste di segnale del clock eMMC e del bus DDR conservano la loro geometria. Il rame posteriore riunisce R1602.2, C1681.1 e C1682.1; manca ancora il collegamento a U1.1M15 su USB_AVDD_1V8.

| Ritorno del banco USB | Percorso sul candidato | Percorso documentato sul padre |
|---|---:|---:|
| C1681 da 100 nF | 0,557 mm a larghezza 0,50 mm | 0,68 mm |
| C1682 da 1 µF | 1,761 mm a larghezza 0,60 mm | circa 1,34 mm complessivi |

I ritorni arrivano alla stessa via GND in (48,450; 24,600) mm, connessa a In1 e In4. Entrambe le piste di ritorno e il nuovo rame USB_AVDD_1V8 hanno la proiezione interamente coperta dal piano. L'estensione del ritorno di C1682 e l'impedenza comune del foro richiedono qualifica elettrica.

I file di foratura e i riempimenti In1/In4 coincidono con il padre. Il margine minimo nominale sulle piste nuove è **12,046 µm rame–rame** e **95,017 µm foro estraneo–pista**. Sui componenti riposati restano almeno 180 µm oltre il requisito foro–land; il minimo tra courtyard è 60 µm. La corona +3V3_IO su In2 dista 324,772 µm dal rame VCCA. Sulle piste nuove la somma delle proiezioni per segmento fuori dal piano di riferimento è 0,550123 mm² per VCCA e 0,599118 mm² per +3V3_IO. Il rapporto distingue ogni oggetto e strato. Qualifiche CAM, PDN e di banco aperte.

[Misure e rami di ritorno](margini.json) · [Delta DRC per oggetto](drc-delta.json) · [Verifiche di continuità](verifica.json) · [Replay dal checkpoint a 245](../replay-vcca-filtro-usb.sh)
