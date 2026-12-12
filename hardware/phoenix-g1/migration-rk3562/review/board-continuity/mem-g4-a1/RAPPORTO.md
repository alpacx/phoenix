# U2.G4 verso L405.2 e compensazione di A1_A

La pista da U2.G4 raggiunge la dorsale +1V8_SYS attraverso una PTH da 0,45/0,20 mm in (28,330; 6,335) mm. Il raccordo mantiene 0,20 mm di larghezza per 0,420 mm su F.Cu e 3,674 mm su In2 fino alla via esistente in (25,000; 5,325) mm. Il confronto delle isole del PCB ricaricato conferma una sola fusione sul padre ufficiale a 236. Restano 235 aperture su 173 reti. Passano 975 coppie cumulative, i controlli locali, le quattro coppie del selettore e il confronto per oggetto delle 121 firme DRC. [Continuità](verifica.json) · [Delta DRC](drc-delta.json) · [USB](selector.json)

La deviazione di LPDDR4_A1_A resta su In3 a 0,20 mm fra le due PTH originali. U1.A10 raggiunge U2.J2. La lunghezza calcolata sui segmenti ricaricati è 17,86917647 mm contro 17,86917652 mm del padre. Il rame esterno e le due vie della linea restano alle coordinate originali. La superficie complessiva della pista interna fuori riferimento scende da 0,175352 a 0,170151 mm². Su ciascuna estremità l'estensione radiale massima coincide con quella del rispettivo antipad misurata sul padre. La nuova apertura per G4 sottrae 0,376779 mm² a ciascun piano e interessa esclusivamente rame +1V8_SYS. DQ4_A conserva il riferimento. [Confronti geometrici e misure Gerber](margini.json)

| Misura nominale | Margine residuo |
| --- | ---: |
| Foro G4 verso land CS0N_A, 260,882 µm | 10,882 µm oltre 250 |
| Nuova pista verso foro estraneo, minimo 264,735 µm | 14,735 µm oltre 250 |
| Nuove piste verso rame estraneo | almeno 63,535 µm oltre la regola |
| PTH GND comune più vicina a G4 | 1,305 mm fra centri |

Uno scostamento di foratura di 25 µm verso CS0N_A consumerebbe il margine foro–land e lascerebbe 235,882 µm. La registrazione CAM, la caduta del rail sotto carico e il timing CA–CK restano da qualificare. Entrambe le polarità del clock A sono ancora aperte. Padre layout-auto-236-2754cf33.json al commit 22172168c938f08a5f070bbc34221313edfcb91b. SHA-256 del candidato 399d3c644ad8a48d1fc9afe8a768d9cd36d5382e0718a4d43e722d3d00ca1bb5. [Replay dal padre ufficiale](../replay-mem-g4-a1.sh)
