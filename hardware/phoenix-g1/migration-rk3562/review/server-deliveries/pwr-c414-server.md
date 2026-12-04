SOSPESO  
C414.1–U4.44 chiuso in CAD e C414.2–U4.40 conservato. Verificate 917+1 coppie di layout e 4 del selettore USB. Restano 288 unioni aperte sul candidato e 0 chiusure adottabili.

- Il replay storico conserva tutte le 121 firme DRC per oggetto. La variante fine conserva 0,06 µm² di contatto a 20 µm di erosione per contorno e si apre a 25 µm.
- La prova entro i limiti del corridoio lascia pendente il vecchio tratto GND di C414.2 a (87,980; 33,000) mm. La rimozione richiede un’estensione della delega.
- I piani GND In1 e In4 coincidono con il padre. La resistenza stimata del ramo comune +3V3_SYS scende da 3,43 a 3,32 mΩ, assumendo rame da 35 µm a 20 °C. Restano da verificare la tolleranza CAM e il comportamento sotto carico.

Hash padre confermato. PCB adottato, registro e lock intatti. Evidenze locali in `review/pwr-c414-server/`, senza commit né push. [Rapporto](hardware/phoenix-g1/migration-rk3562/review/pwr-c414-server/README.md) · [Replay](hardware/phoenix-g1/migration-rk3562/review/pwr-c414-server/replay.py) · [Verifiche JSON](hardware/phoenix-g1/migration-rk3562/review/pwr-c414-server/verification.json)