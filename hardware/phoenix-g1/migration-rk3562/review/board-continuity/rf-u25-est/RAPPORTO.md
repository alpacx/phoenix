# WIFI_RF da U25.2 a R2001.1

Da root con TMPDIR impostata e PHOENIX_REGISTRY sul registro eseguire

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-rf-u25-est.sh

Padre 0958887d0e41decf5f81e773cc85c29340550346, layout-auto-150-163651df.json, hash del manifest e PCB in verifica.json. R2001 ruotato sul fronte nel varco fra J2 e C1012/C1013. U25.3 conserva il suo ritorno sul retro con via traslata a est di 300 µm. Nessun movimento dei connettori. WIFI_ANT resta aperta da R2001.2 a J2001.1. Da qualificare impedenza, transizione RF, accoppiamento Ethernet e accessibilità di assemblaggio.

Copia c57002d1612dcbe18d3a95fa869db6b921c338a7617b9b7883bab64962406335. Unica fusione fra 435 gruppi iniziali, annullata togliendo la via RF. Restano 149 aperture su 136 reti. Verificate 1060 coppie ereditate e una nuova, 2041 controlli compresi quelli locali, quattro coppie USB su overlay, 121 firme DRC invariate per oggetto. Regole, progetto e tabella librerie identici.

Gerber ed Excellon in margini.json. Piste RF da 200 µm per 2,017453 mm oltre al passaggio verticale. Residui minimi delle piste modificate verso rame e fori di 300 e 400 µm, dei pad di 64,035 e 164,035 µm. Cortile minimo nativo 60 µm. Anelli radiali RF e massa 125 e 150 µm, residui di isolamento minimi 0,499748 e 64,035 µm. Residuo foro RF verso rame 75,499748 µm e fra fori 410,824 µm. Il minimo sul piano richiede verifica CAM.

In1 e In4 con un poligono ciascuno, 315 vie comuni. Persi 0,572058 mm² per piano, nessuna perdita di riferimento fuori dalle aperture locali sui tratti interessati. Massa comune a 0,911 mm dalla via RF. Distanza alla massa comune più vicina per 45a37f71 da 2,802 a 2,864 mm e per 905151b4 da 1,400 a 1,432 mm. Queste distanze geometriche non misurano il comportamento elettrico.
