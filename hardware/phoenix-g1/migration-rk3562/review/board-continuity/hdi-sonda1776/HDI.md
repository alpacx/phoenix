# Phoenix HDI · alimentazione VDDA_0V9

U4.21 raggiunge il gruppo di C461.1. Da cinque aperture su cinque reti si passa a quattro su quattro. Il controllo include le 1.205 coppie del padre, la nuova coppia e quattro controlli USB. Rimane la firma via_dangling del padre.

Il ramo aggiunge quattro intervalli L1–2 e due L2–3. I 126 intervalli L3–4 restano invariati. Stima dal centro di U4.21 a C461.1 di 282,055 ps XY più 4 t12 e 2 t23. Verificare caduta e rumore sulla tratta lunga, le sezioni presso U4, il passaggio fra i pad di U25, i cambi di strato e il disaccoppiamento. Il raccordo di U4.21 è un poligono di rame largo circa 0,120 mm. Le piste VDDA_0V9 misurano 0,20 mm.

Lo [studio](studio.json) riporta i ritorni, le stime geometriche e le perdite di piano, circa 7,144 mm² su L2 e 0,427 mm² su L5. C2 invariato. DM1_B su L4 a 0,262184 mm. Riesaminare VDD_CPU, +3V3_IO, LPDDR4, UART, Wi-Fi e gli incroci SPI. Il [controllo dei fori](process.json) è distinto dal filtro conservativo tra dischi. Verificare i margini inferiori al micrometro, corrente, temperatura, accoppiamento e tolleranze. Stack nominale da 1,6 mm non qualificato. Solo sviluppo.

L’angolo minimo fra assi dei tratti SYS modificati è 70,28°. Riesaminare i tre innesti sotto 90°. Le 438 vie GND appartengono alla massa. Le due nuove transizioni vicino a x=82 mm distano 3,534 e 4,499 mm dal ritorno GND L2–3 più vicino. Verificare il percorso di ritorno locale.
