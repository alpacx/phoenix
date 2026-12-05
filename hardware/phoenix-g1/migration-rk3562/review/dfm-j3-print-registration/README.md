# DFM-J3-PRINT-REGISTRATION

Per J3.1–J3.40, sottoporre all’assemblatore i seguenti massimi simultanei, tutti riferiti al rame e al datum (67,50; 2,50) mm.

| Errore | X (µm) | Y (µm) | Rotazione |
|---|---:|---:|---:|
| Registrazione della maschera | ±15 | ±20 | Fissa |
| Registrazione dello stencil | ±12 | ±15 | ±0,10° |

Per ogni combinazione indipendente entro questi limiti il modello garantisce **almeno l’81,46% di copertura** e **almeno 0,14005 mm di separazione dal rame estraneo esposto**, arrotondando per difetto. L’area limita il processo. Con gli altri limiti della tabella fissi, il massimo conservativo per X dello stencil è **±15,60 µm**. I valori sono una specifica di studio da riscontrare con dati CAM di maschera e stencil e con la misura della pasta dopo stampa.

- **Copertura.** J3.1 e J3.2 a x63,70 mm, J3.39 e J3.40 a x71,30 mm, sulle file y1,145 e y3,855 mm. Il minimo fra le pose campionate con intersezione poligonale vale 81,72%. Ogni land misura 0,23 × 0,66 mm, pari a 0,1518 mm² di pasta nominale.
- **Separazione.** J3.11 e J3.12 a x65,70 mm, rispettivamente verso rame GND esponibile dalle aperture J3.13 e J3.14. Le piste limitanti compaiono per UUID nell’evidenza. Il modello include le piazzole adiacenti della stessa rete nella verifica della separazione. Le quattro aperture per gli ancoraggi J3.MP1–MP4 entrano nel confronto. Verificando anche i loro depositi in senso reciproco, il limite inferiore di separazione è 0,17005 mm.

## Verifiche delle ipotesi

| Scenario | Copertura minima garantita | Separazione minima garantita (mm) |
|---|---:|---:|
| Nominale | 100,00% | 0,170 |
| Sola maschera, ±30 µm per asse | 83,00% | 0,140 |
| Solo stencil, ±30 µm per asse e angolo zero | 83,00% | 0,140 |
| Sola rotazione dello stencil, ±0,10° | 95,41% | 0,16705 |
| Inviluppo combinato proposto | 81,46% | 0,14005 |
| Maschera e stencil ciascuno a ±20 µm per asse, con ±0,10° | 75,55% | 0,12705 |
| Maschera e stencil ciascuno a ±25 µm per asse, con ±0,10° | 70,35% | 0,11705 |
| Inviluppo proposto con X stencil portato a ±20 µm | 78,20% | 0,13205 |
| Inviluppo proposto con rotazione portata a ±0,25° | 78,33% | 0,13562 |

Per gli ultimi quattro casi, una posa esplicita con area inferiore all’80% conferma il mancato rispetto della soglia. Con la sola traslazione X di maschera o stencil la copertura cala linearmente. Tocca l’80% a 46 µm su una larghezza di 230 µm. Il gap nominale di 170 µm lascia 70 µm rispetto alla soglia di separazione da 100 µm. La copertura peggiora quando maschera e stencil si spostano in direzioni opposte.

## Metodo e riproduzione

L’audit legge su copia temporanea PCB, progetto e regole KiCad. Estrae i tre strati nominali nella finestra x62–73 e y0,5–4,5 mm e inventaria le aperture e il rame frontale anche nella fascia circostante. Nel checkpoint le aperture nominali dei pad di J3 coincidono con i rettangoli di rame. La stima tiene conto delle impostazioni di tenting delle vie. La deposizione è il profilo geometrico dell’apertura dello stencil dopo rotazione e traslazione. Il modello varia solo le registrazioni e assume aperture di dimensioni nominali, pasta con il profilo dello stencil e nessuna espansione CAM.

Per ogni pad, lo spostamento massimo dei vertici, proiettato separatamente su X e Y, delimita un rettangolo interno e uno esterno alla pasta ruotata, per ogni angolo ammesso. La copertura usa l’intersezione del rettangolo interno con il land e con la maschera. Per ciascun asse la perdita massima è il maggiore fra due volte la riserva di rotazione e la somma delle due traslazioni più la riserva di rotazione. Per la separazione si misura la distanza del rettangolo esterno dal rame che qualsiasi posa della maschera può esporre. Gli ingombri rettangolari di piste e vie rendono questa distanza un limite inferiore. Sotto l’apertura del pad in esame, le piste e vie della sua rete contribuiscono al proprio rame. Sotto le aperture vicine, ogni oggetto esposto contribuisce alla separazione. Un secondo calcolo interseca i poligoni effettivi nei casi con traslazioni ai limiti di entrambi i segni e angolo zero o ai limiti.

    r=hardware/phoenix-g1/migration-rk3562/review/dfm-j3-print-registration
    python3 -B "$r/audit.py" | diff -u "$r/evidence.json" -

Padre Git **fbd5c1968b02d0b0ef935e731940c9ec4f169d83**. Manifest LCSC SHA-256 **f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe**. PCB SHA-256 **8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255**. Il PCB conserva i 289 collegamenti aperti su 189 reti del checkpoint, con zero chiusure. I 121 riscontri DRC, le 917 verifiche di coppia e le quattro verifiche USB sono evidenze salvate del checkpoint. Questo lotto ha rieseguito i controlli geometrici di stampa, con confronto byte per byte degli ingressi, e non comprende DRC nativo o prove fisiche. Ore effettive non misurate.
