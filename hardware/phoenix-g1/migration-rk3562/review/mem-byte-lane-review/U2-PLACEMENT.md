# Ripiazzamento U2 · geometria e vincolo di alimentazione

**Esito:** mantenere U2 nel piazzamento adottato per il prossimo tentativo di escape locale. Conservare il ripiazzamento a 180° con centro (29,750, 9,250) mm come ipotesi per un rifacimento congiunto di MEM, PWR e FLASH. Il vantaggio per il byte pilota dipende dal rifacimento delle vie e delle alimentazioni, con un costo geometrico sugli altri gruppi.

Lo studio legge il PCB adottato PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La griglia esamina x 24–34 e y 5–14 mm a passo 0,25 mm, con U2 a 0°, 90°, 180° e 270°. Riserva 0,20 mm verso i rettangoli di ingombro degli altri componenti frontali e il bordo. I rettangoli sono gli inviluppi dei courtyard o, dove assenti, dell'ingombro KiCad. Il retro entra come proiezione e inventario di ostacoli condivisi. [Screening dei corridoi precedenti](MEM-BYTE-LANE-REVIEW.md) · [Dati e coordinate](placement.json)

| Ipotesi | Centro U2 (mm) | Minimo frontale e componente | Area proiettata sopra eMMC | Media DQ/DM/DQS byte 0 B da pad a pad |
| --- | --- | --- | ---: | ---: |
| Adottata | (30,000, 9,000) · 0° | 0,140 mm C8003 | 45,560 mm² | 19,492 mm |
| Traslazione | (29,750, 9,250) · 0° | 0,220 mm R1507 | 42,160 mm² | 19,736 mm |
| Rotazione e traslazione | (29,750, 9,250) · 180° | 0,220 mm R1507 | 42,160 mm² | 17,302 mm |
| Rotazione e traslazione con minore proiezione eMMC | (29,500, 9,250) · 180° | 0,220 mm R1507 | 38,760 mm² | 17,506 mm |

La posizione adottata ha già due margini geometrici inferiori al filtro di studio, 0,140 mm da C8003 e 0,155 mm da R201. La soglia va usata per il confronto delle nuove posizioni. Su 1.517 centri per angolo passano due posizioni per 0°, le stesse due per 180° e zero per ciascun quarto di giro. Il miglior centro a 90°/270°, (26,750, 13,250), dà un ingombro x 18,950–34,550 e y 7,950–18,550 mm, ancora sovrapposto a R1507, U19 e U16. Il riquadro a 180° preferito è x 24,450–35,050 e y 1,450–17,050 mm. Lascia 0,700 mm da U1 e 0,390 mm da C8003. U8001 rimane sotto il settore orientale di U2, con courtyard B.Cu x 31,950–44,050 e y 2,200–15,800 mm. La sovrapposizione quantifica la competizione in proiezione tra fanout, vie e rame su due facce.

A 180° le sfere del byte 0 B DQS0P/W3 e DQS0N/V3 si portano a (32,550, 4,375) e (32,550, 5,025) mm, entrambe nella proiezione di U8001. Il loro ordine in Y coincide con quello delle sfere U1. Il verso favorevole della coppia resta da verificare sui nuovi lanci effettivi. Le corde medie byte 0 A e byte 0 B calano rispettivamente da 15,938 a 6,946 mm e da 19,492 a 17,302 mm. La rotazione aumenta però il byte 1 B da 15,810 a 23,795 mm e il gruppo CK/CA B da 14,249 a 16,447 mm. Il massimo pad–pad del byte 1 B passa da 16,542 a 25,716 mm. Queste corde sono limiti inferiori della geometria di percorso, senza vincoli di clearance, riferimento o timing.

## Vincolo indipendente dominante · L403.2 e ritorni locali

La connettività del PCB adottato misura **32 delle 46 sfere U2 su +1V1_LPDDR4 già nel gruppo L403.2**. La traslazione a (29,750, 9,250) sposta **19 di queste 32 sfere** fuori da ogni pista F.Cu appartenente al gruppo di L403.2. A 180° nella stessa posizione il numero sale a **20**, comprese H5, H8 e R8. Con la traslazione più a ovest sale ulteriormente a **24**. Il test usa il raggio minore del pad e la forma effettiva delle piste già connesse alla sorgente. Il contatto geometrico dei rimanenti richiede un controllo elettrico sul futuro layout.

Il caso a 180° preferito produce inoltre 70 coppie pad/via estranea nel filtro di prossimità al foro contro 52 per la sola traslazione; la variante a estensione eMMC minore ne produce 74. I riscontri usano una soglia di 0,225 mm fra centri come proxy geometrico per pad e foro. In posizione preferita il pad U2.J9 su CLKN_A a (27,750, 10,875) passa a 0,159 mm dal centro della via GND a (27,610, 10,950). Il pad U2.AA2 su DQ0_B passa a 0,168 mm dalla via di DQ8_A a (33,200, 3,150). Nella variante più a ovest, U2.F5 (+1V1_LPDDR4) passa a 0,090 mm dal centro della via GND a (30,650, 12,750), rendendo necessario il riassetto congiunto di alimentazione e ritorno anche a prescindere dal routing dati.

Le due varianti a 180° mantengono in proiezione C1655, C1657, C1664, C1666, C1672 e C1674 sotto U2. La posizione dei condensatori resta fissa, mentre cambiano le sfere alimentate e i percorsi locali. Occorre ripristinare il gruppo L403.2, l'accesso alle 14 sfere U2 ancora separate, le vie GND e il collegamento CA già chiuso U2.J2–U1.A10. Nessuna variante è stata salvata come PCB.

## Sequenza verificabile

1. Provare per primo il riassetto DQS0_B su In3 a U2 fermo, con P/N, ritorni e riserva dati verificati insieme. Trattare un eventuale insuccesso come criterio per estendere l'ambito al ripiazzamento di U2.
2. Prima di aprire CAD per la prova a 180°, riservare U2, l'area x 24,450–44,050 e y 1,450–17,050 mm, U8001 e i condensatori a 1,1 V con PWR/FLASH. Progettare prima il ripristino delle 32 sfere già alimentate dal ramo L403.2, mantenendo bypass e vie di ritorno e predisponendo la chiusura delle 14 sfere residue. Conservare o ripristinare i gruppi eMMC VDDI/VCCQ, i ritorni In1/In4 e la connessione CA1_A.
3. Prima di rifinire il byte pilota, verificare spazio fisico per byte 1 B e CK/CA B con i nuovi terminali. Poi confrontare il gruppo DQS0±, tutti i DQ/DM e la reale geometria dei lanci. Rifiutare soluzioni che risolvono il byte pilota consumando l'unica uscita degli altri gruppi.
4. Su una copia candidata, eseguire riempimento, ricarica, delta DRC e inventario dei gruppi connessi, incluse le coppie già protette e il selettore USB. Verificare piani, ritorni, geometria di bypass e impedenza; solo dopo valutare timing e qualifica fisica. Il controllo dei soli courtyard e delle corde non dà evidenza di instradabilità.

Da root del worktree, KiCad 10.0.7 su macOS.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
"$p" "$d/placement.py" > "$scratch"
cmp "$scratch" "$d/placement.json"
```

Zero collegamenti chiusi. Il checkpoint adottato rimane la base della revisione.
