# Phoenix HDI · chiusura PMIC_SW3

Dal checkpoint layout-auto-1-5be0de44, U4.25 raggiunge L403.1 con due microvie L1–2. Sul [PCB e sul selettore ricaricati](studio.json) restano zero aperture. Le 1.209 coppie pregresse e la nuova unione sono connesse, così come le quattro USB. I gruppi passano da 286 a 285 e da 287 a 286. Rimane il solo avviso via_dangling pregresso su LPDDR4_DM1_B a (49,35 13). La distanza DM1_B–DQ12_A presso (30,613 9,71) resta 0,262184 mm su L4.

## Ritorni e tempi geometrici

Riposati il ritorno GND L2–3, IO e UART. Tutte le 441 vie GND sono connesse. Nessun aumento della distanza alla via GND L2–3 più vicina per gli UUID comuni. Le due transizioni SW3 distano 1,819 e 1,796 mm dal ritorno secondo questa metrica. Il massimo sulle vie di segnale modificate è 3,046 mm. C2 invariato. Si perdono 11,164 mm² di riferimento su L2 e 0,146 mm² su L5, da riesaminare in particolare sotto IO, SYS e CPU.

SW3 misura circa 9,870 mm fra centri, 59,222 ps XY più 2 t12. Raccordo poligonale di circa 0,150 mm di larghezza per 1,167 mm dal centro del pad, poi piste da 0,20 mm. Su L2 corre parallelo ad ADDON_USB_DM per 0,74 mm con 0,220 mm fra bordi. Verificare corrente impulsiva, induttanza dell’anello, interferenza con USB e DDR_FB, disaccoppiamento e termica. DDR_FB passa su L3 con due transizioni L2–3 aggiuntive, stima 190,596 ps XY più 2 t12 e 2 t23. SD resta lungo circa 108,061 mm con 648,366 ps XY più 4 t12 e 10 t23. Stime a 6 ps/mm senza stack qualificato.

## Limiti di sviluppo

Riesaminare le uscite poligonali da circa 0,120 mm, l’innesto SYS da 79,729°, le pile IMAGE, SYS e ACODEC e i margini nominali submicrometrici. Minimi continui locali su geometrie cambiate di 0,200005 mm rame–rame e 0,250100 mm foro–rame. Il filtro conservativo tra dischi sale da 335 a 347 coppie. I [minimi tra bordi dei fori](process.json) con intervallo comune e almeno un laser sono 0,252704 mm sulla stessa rete e 0,350983 mm fra reti diverse. Verificare anche le proiezioni disgiunte. Gli intervalli laser L3–4 passano da 128 a 130. Il CAD nominale a 1,6 mm resta HDI-6-development. Nessuna qualifica di fabbricazione, assemblaggio o SI/PI. Non ordinare.
