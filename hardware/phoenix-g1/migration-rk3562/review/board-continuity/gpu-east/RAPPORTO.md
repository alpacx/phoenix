# L402.2 verso C1616.1

Da 97f71772da6b, replay-gpu-east.sh dalla radice. C1616 ruotato sul retro a (53, 14,57), via GPU 0,45/0,20 a (53,34 / 15,112), rami 0,40 mm. La deviazione In2 conserva le larghezze LPDDR4. Il ritorno GND a (54,81 / 15,803) serve entrambi i piani a 1,6244 mm o meno dalla nuova via. Nessuna distanza pregressa peggiora.

209 aperture su 170 reti. Unica fusione verificata, 1205 controlli inclusi 1001 del layout, quattro USB aggiuntivi. Nessuna variazione delle 121 firme. Il carico GPU resta aperto.

Margini residui geometrici in margini.json. Minimo pista 21,60 µm, anello GND 3,06 µm, foro GPU verso land L402 12 µm e verso C1616 32 µm. Su In4 l'antipad si unisce al vuoto vicino a +3V3_SYS. La perdita sotto rame interessa solo il lancio GPU entro 0,430 mm dal centro, misurato anche su In1. Nessuna perdita sotto SPI. Margini stretti da qualificare con CAM, portata e integrità elettrica da verificare.
