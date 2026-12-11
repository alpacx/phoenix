# Strap PHY_RXDV_CRS sul lato sorgente

R511.2 e R523.1 sono ora sulla stessa isola. Il ramo B.Cu da 0,20 mm misura 1,218 mm e ha 305,681 µm di isolamento sul Gerber, con 105,681 µm residui. La resistenza di strap conserva il valore e la polarizzazione a massa. Il raccordo da R523.2 a R522.2 è lungo 1,176 mm e largo 0,30 mm. L’isolamento minimo del raccordo è 600 µm. Il rame di entrambe le piste è interamente riferito a In4. I file di foratura e i due piani GND coincidono col banco corretto.

La PTH estranea più vicina per margine al land di R511.2 lascia 442,532 µm sul Gerber, ossia 192,532 µm oltre il minimo. I courtyard lasciano 80 µm da R511 a L2001 e 10 µm da R523 a R512. I margini sono nominali. Rimangono da collegare il pin U5.26 a questo ramo e il lato carico R511.1 al SoC. Il collegamento RGMII, il campionamento dello strap al reset e l’assemblaggio restano da qualificare.

Il replay parte dal padre `layout-auto-249-a581b8c3.json`, applica la rettifica di C1643 e genera il PCB `edbc1740225b02ebfceeb8769870407d67f35387a0ff4777d7e96695ad12432d`. Restano 248 aperture su 179 reti. Le 121 firme di violazione DRC per UUID e posizione coincidono col padre ufficiale. La ricarica conferma la sola fusione R511.2–R523.1. Rimuovendo il raccordo fra i resistori si riottengono le isole precedenti. Passano le 962 coppie del layout, i controlli locali e le quattro coppie del selettore USB.

[Verifica](verifica.json) · [Misure Gerber](rame.json) · [Ritorni](ritorni.json) · [Confronto DRC per oggetto](drc-delta.json)
