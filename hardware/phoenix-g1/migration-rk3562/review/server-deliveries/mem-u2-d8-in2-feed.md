SOSPESO  
U2.D8–L403.2 resta aperto, U2.F8 resta nel suo corridoio. Verificate 121 firme DRC per UUID e XY, 917 coppie pregresse e 4 verifiche USB. Zero chiusure ammissibili o adottate, 289 aperture.

- Registro operativo, `origin/hardware`, titolare e lock concordano sul padre `3ac8008721ce`. Verificato lo SHA-256 del PCB LCSC `8718a38e…`.
- Cinque pose con PTH chiudono D8 nelle copie di prova, con 288 aperture grezze e da 2 a 6 nuove violazioni DRC. Alla posa nominale, la distanza dal GND frontale è 0,1700 mm e quella da C2307.1 è 0,1254 mm, entrambe sotto il minimo di 0,2000 mm. La scansione di 26.887 centri dà zero sedi ammissibili nel modello geometrico della finestra.
- La sola deviazione B.Cu a x30,27 mm conserva la continuità C2306.1–C2307.1 su +1V8_SYS e i riempimenti In1/In4, con zero nuove violazioni. Verifiche eseguite dopo refill e ricaricamento.

Rapporto, hash delle prove e replay sono locali in [review/mem-u2-d8-in2-feed](/home/francesco/.local/state/phoenix-queue/jobs/feature/mem-u2-d8-in2-feed/hardware/phoenix-g1/migration-rk3562/review/mem-u2-d8-in2-feed/README.md). Nessun commit o push.