# U4.58 e C469 su +3V3_SD

Padre ufficiale `870ad3f81c34e0b5773c153b371eb7b7d0165e13`, `layout-auto-169-e247db7e.json` (SHA-256 `6679c13e1f5e677c5b51dc8b3d83f8846305b6a6a90b1f7c522c7052a742f6cf`), PCB `e247db7e46d786d1e75e1f2dc73cb9115fabe4abe831e72dc67899b1f9a3fdef`.

**168 aperture su 149 reti**. SHA-256 del PCB `a0e88779331a4febafc5902842986f03174f233441191b001cab75ede1f709ef`. Riprodurre dalla root con TMPDIR impostata e il percorso del registro in PHOENIX_REGISTRY.

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-sd-c469-uscita.sh

## Geometria e controlli

C469 da 1 µF passa sul retro del PMIC a (60,665 · 6,195) mm. Il raccordo da 0,20 mm sul fronte e quello da 0,32 mm sul retro misurano insieme 1,198 mm, esclusa la via passante da 0,45/0,20 mm a (60,700 · 4,835). Un raccordo di rame sul contatto di U4.58 aumenta da 49 a 73 µm il raggio di erosione superato. I due rami da 0,50 mm raggiungono direttamente i fori di massa di U4.69 a (60 · 8) e (61 · 8). Raggio verificato 249 µm. Conservati tutti e dieci i pad 69 nella partizione di C435.2 e il ritorno di R1201.2.

Alla ricarica passa solo la fusione prevista, da 454 a 453 gruppi. Verificati 2.008 pad, 1.041 coppie pregresse più la nuova, 698 controlli locali e quattro USB sul selettore. Tre tagli separati del tratto frontale, della via e del tratto posteriore ripristinano i gruppi del padre. Identiche le 121 firme via_dangling per UUID, posizione, tipo e gravità. I cambi di estremi della ratsnest sono registrati nel delta per oggetto. La sola riduzione per rete è +3V3_SD. Progetto, regole, librerie, riserve e impostazioni DRC conservati.

## Margini nominali

* Fra SW5 e +3V3_SYS restano 2,981 µm oltre il minimo di 200 µm. Sul raccordo di U4.58 restano 1,932 µm. Due innesti SPI sui tratti esistenti sono esattamente a 200 µm. Il varco sul retro verso C470 è di 185 µm fra courtyard, quello di C425 verso L405 è di 160 µm.
* Il foro di alimentazione di C425 mantiene 127 µm dalla propria piazzola, 27 oltre il minimo di studio. Anelli delle vie da 125 µm, 25 oltre il minimo. Residuo minimo fra fori 563,71 µm. Residui verso i piani da circa 0,499 µm.
* GPIO0 e GPIO1 su In2 si allungano di 0,422 e 0,408 mm. CLK e CS0 su In3 si allungano di 0,414 e 0,404 mm. Tutti e quattro conservano la sezione da 0,20 mm e un raggio di erosione di 99 µm. Le uscite 53, 54, 55, 57 e 59 superano 63 µm. Il pin 57 passa da 0,15 a 0,127 mm nel tratto più stretto, con allargamento progressivo verso il bus. Sui tratti frontali sostituiti la somma lunghezza/larghezza diminuisce per ciascuna delle quattro reti di potenza, anche su SW5. È un confronto geometrico aggregato. Corrente, caduta, stabilità e risposta termica dei singoli rami richiedono misure.
* In1 e In4 restano ciascuno in un pezzo, con 303 vie GND comuni. Ciascun piano perde 0,529274 mm² e recupera 0,141109 mm². Nessuna scopertura oltre gli antipad propri sugli oggetti modificati e sulle proiezioni interessate dalla perdita. La via SD dista 2,300 mm dalla via GND più vicina. La via +3V3_IO si allontana da 3,225 a 3,314 mm dalla sola via GND dedicata più vicina. Includendo i nove fori metallizzati del pad 69 verificati sui due piani, la distanza minima passa da 3,225 a 3,207 mm. Sul ramo C425 passa da 2,864 a 2,862 mm.

Restano da verificare CAM e assemblaggio, induttanza dei ritorni, PI dei convertitori e SI dei segnali. Nessuna qualifica fisica o autorizzazione alla produzione.

[Manifest](manifest.json) · [Connettività](verifica.json) · [Delta DRC](drc-delta.json) · [Selettore](selector.json) · [Gerber, fori, ritorni ed erosione](margini.json)
