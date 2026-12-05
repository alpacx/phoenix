# PWR-C414-GND-DELTA

L’analisi in sola lettura è completa. Il trasferimento di C414 lascia realmente
pendente un segmento sul sito originale. Per quel trasferimento la minima
estensione da autorizzare è la rimozione puntuale di un solo UUID su F.Cu.
La via si conserva. Il raccordo di alimentazione resta sospeso perché il lancio
tondo da est su U4.44 apre a 25 µm di erosione per contorno. Saldo adottato
0, con 289 aperture sul checkpoint LCSC.

## Provenienza e perimetro

- Il commit padre della prenotazione è `2247a0e752462c9819f7beac312324ce3548a65b`.
  La riga **In lavorazione** coincide nel worktree `hardware` e nel riferimento
  locale `origin/hardware`. Il lock del lotto identifica il branch di lavoro e
  consente il confronto in sola lettura. I lock `PWR` e `zona-U4-PMIC` restano
  ai titolari.
- Il manifest `layout-eth-cfg-ext-lcsc.json` nel checkout e nel commit padre
  ha SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`.
  Il PCB nel checkout e sulla copia privata coincide con lo SHA-256 del manifest,
  `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
- Sono state rilette le tre copie CAD private già prodotte, il delta storico
  `3d71e24cdecfc3f93868930e4fc7d41afb718144` e il rapporto registrato a
  `5c8fb436589af9195f817f21f1c54f368673167a`. Le 121 firme ereditate, le
  288 aperture del candidato e il singolo nuovo `track_dangling` della prova
  entro corridoio sono evidenze del lotto precedente. Qui sono state rieseguite
  le sole verifiche di geometria e continuità pertinenti.

## Ritorni GND

| Oggetto | UUID | Geometria in mm |
|---|---|---|
| C414.2, nel padre → candidato | `e209cb59-37dd-4c99-9819-71ef543d6c7e` | (87,980; 33,000) → (64,625; 10,230) |
| Vecchio segmento F.Cu | `796c1f27-8d96-4a3d-8194-b3edae7f89b1` | (87,980; 33,000) → (88,630; 33,000), 0,30 |
| Via passante GND | `e6bfce13-fa9b-4e8d-b20f-65e807a4083d` | (88,630; 33,000), Ø0,60 / foro 0,30 |
| Nuovo segmento F.Cu lato C414.2 | `bd5e0724-f825-43ed-adc9-53f9fcf66dde` | (64,625; 10,230) → (64,444999; 10,050), 0,20 |
| Nuovo segmento F.Cu lato U4.40 | `5f4dd49f-fefc-4247-b060-7b96e7ea8e33` | (64,444999; 10,050) → (63,850; 10,050), 0,20 |
| U4.40 | `18fb5058-a3bc-42a5-888e-bb1a563a29bb` | (63,410; 10,050), ovale 0,74 × 0,15 |
| Fuga interna esistente F.Cu | `07519239-233d-4603-912d-c9badb0ec5f7` | U4.40 → (62,670; 10,050), 0,15 |
| Land esposto GND U4.69 | `b2f0b628-630f-4fd8-b02a-e7939bbc781a` | (60,000; 9,000), 5,50 × 5,50 |

Sul padre i soli contatti GND frontali del vecchio segmento sono C414.2 e la
via. Nella variante entro finestra resta solo il contatto con la via, coerente
con il marker salvato. Nel replay storico e in quello fine il segmento è
rimosso e la via rimane in tutte le copie, con la stessa intersezione della
proiezione del land sui riempimenti GND In1 e In4. Il nuovo ritorno chiude
direttamente su U4.40. Il pad stesso unisce la nuova pista alla fuga ereditata
verso U4.69. Le quattro intersezioni consecutive sono positive in tutte
le copie candidate e la connettività KiCad conferma C414.2–U4.40.

Il replay completo include anche il riposizionamento di C415 e L403. I due
segmenti GND rimossi a y5,25–5,78 mm (UUID `64d1f7e5-b06f-4aea-80c2-a6c3f99ef21b`
e `36a23714-2777-430c-8262-56cc6a5f6043`) appartengono al ritorno di C415.
La prova entro corridoio conserva il ritorno locale di C414 con C415 e L403
fissi. L’estensione minima per il GND di C414 è quindi un’eccezione per
`796c1f27-8d96-4a3d-8194-b3edae7f89b1`, con ingombro x87,830–88,780
e y32,850–33,150 mm, condizionata al trasferimento di C414. Conservare la via,
la fuga interna e i piani. Il limite del lancio di alimentazione è indipendente
da questa eccezione.

## Contatto PMIC_1V8A

Sul padre U4.44 è un ovale da 0,74 × 0,15 mm, centrato a (63,410; 8,650).
Il semicircolo est ha raggio 0,075 mm e centro x63,705. U4.43 a y9,000
(senza rete) e U4.45 a y8,300 (+3V3_SYS) hanno la stessa geometria.
Con pista tonda da 0,20 mm e clearance nominale di 0,20 mm, la distanza
minima fra il centro del suo terminale e il centro del cappuccio adiacente
è 0,375 mm. Il terminale centrato sul passo da 0,350 mm può arrivare
al più a ovest a x63,839629. Per toccare il land dopo l’erosione di
25 µm su ciascun contorno deve arrivare almeno a x63,830000, con margine
ulteriore per avere area positiva. Manca 9,629 µm già prima di considerare
il rame SYS. Sfalsare il lancio verso un vicino restringe il varco.
Allargare una pista tonda aumenta l’arretramento richiesto più del raggio
aggiunto. Il limite nominale di questa geometria è 20,185 µm per contorno.

| Copia | Contatto a 19 µm (mm²) | A 20 µm (mm²) | A 25 µm (mm²) |
|---|---:|---:|---:|
| Storica | 0 | 0 | 0 |
| Fine | 0,000031138044 | 0,000000060001 | 0 |
| Entro corridoio | 0 | 0 | 0 |

La prova fine C414.1–U4.44 è continua al nominale. A 25 µm, una riposa
tecnicamente sensata richiede un accesso o una geometria del land diversa
dal lancio tondo est con i tre land fissi. Serve un nuovo perimetro autorizzato
per esaminare tale geometria, oppure un limite CAM garantito da verificare
su una variante con area residua positiva. La sola riposa del ramo SYS e
l’eccezione per la vecchia pista GND lasciano il limite geometrico invariato.
Queste misure non qualificano il processo di fabbricazione né il ritorno
sotto carico.

## Riproduzione

Usare Python con `pcbnew` 10.0.7 e le quattro copie del lotto precedente
(PCB padre con il suo `.kicad_pro` accanto, replay storico, fine, entro
corridoio). Nelle copie già salvate i file si chiamano rispettivamente
`phy-joint.kicad_pcb`, `replay.kicad_pcb`, `fine.kicad_pcb` e
`local.kicad_pcb`. Gli SHA-256 sono nel JSON. La ricetta che definisce
le varianti è `review/pwr-c414-server/replay.py` nel commit
`5c8fb436`. Questo audit richiede solo i PCB già disponibili,
copia i file in una directory temporanea e non lancia il DRC.

```sh
LOT=hardware/phoenix-g1/migration-rk3562/review/pwr-c414-gnd-delta
PYTHONDONTWRITEBYTECODE=1 python3 "$LOT/audit.py" \
  "$COPIE/phy-joint.kicad_pcb" "$COPIE/replay.kicad_pcb" \
  "$COPIE/fine.kicad_pcb" "$COPIE/local.kicad_pcb" |
  cmp "$LOT/verification.json" -
```

Due esecuzioni hanno prodotto lo stesso JSON byte per byte.
[Script](audit.py) · [Dati e UUID](verification.json)
