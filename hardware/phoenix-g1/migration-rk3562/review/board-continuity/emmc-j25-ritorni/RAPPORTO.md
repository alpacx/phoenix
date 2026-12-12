# EMMC_D0 da U1.J25 a U8001.A3

Il nuovo ramo host è lungo 15,135 mm, di cui 1,249 mm su F.Cu e 13,886 mm su In3. Raggiunge il ramo memoria alla via esistente (34,200 / 16,600) mm. Il padre è `layout-auto-234-5d47a901.json` al commit `ebc74786099ae93317f623d94d2d1200f9f5185b`. Il PCB ricostruito ha SHA-256 `9d75afa1c9eae1c47f774aba6879c13492ea52535e21542bdd79f9a0ee4abe56`.

La partizione del PCB ricaricato cambia solo per la fusione prevista. Restano **233 aperture su 172 reti**. Passano 977 coppie cumulative, 151 controlli locali e di banco e quattro coppie del selettore USB. Le 121 firme di violazione coincidono per oggetto con quelle del padre. Il combinato USB conserva gli stessi risultati. Progetto e regole coincidono per hash. [Continuità](verifica.json) · [Delta DRC](drc-delta.json) · [Selettore](selector.json)

La deviazione EXP_GPIO0 aggiunge 2,675 mm su In2. Su In3 il ramo CPU rimane largo 0,45 mm e si accorcia di 0,730 mm. Il passaggio di PMIC_SDA si allunga di 0,015 mm. Le due PTH GND da 0,45/0,20 mm sono riposizionate in (38,020 / 18,295) e (38,860 / 15,850) mm, con nuovi raccordi sul fronte. La via D0 in (47,920 / 16,410) mm dista 2,194 mm dal ritorno comune più vicino. Per tutte le 472 vie pregresse di segnale o alimentazione la distanza dal ritorno comune si conserva o si riduce.

| Minimo sul rame modificato | Margine nominale |
|---|---:|
| Foro verso land, via GND nord-est rispetto a DQS1N_A | +5,208 µm |
| Foro della PTH D0 verso land DQS1N_B | +7,701 µm |
| Pista verso foro estraneo | +9,674 µm |
| Rame verso rame, passaggio PMIC_SDA–D0 | +9,986 µm |

La perdita di piano interessa esclusivamente rame D0. Le nuove piste su tutti gli strati conservano il riferimento fuori dagli antipad della propria rete. I dettagli comprendono larghezze, distanze per oggetto e superfici rispetto a In1/In4. [Misure Gerber e forature](margini.json)

Sul PCB il ramo dal giunto al pull-up R8001 da 10 kΩ conserva circa 14,16 mm di pista, di cui 13,578 mm su In2. Il percorso host–memoria misura circa 20,07 mm di asse pista, esclusi i barilotti. L'effetto del ramo di pull-up, lo skew verso gli altri bit ancora aperti e la temporizzazione ai pin restano da qualificare prima dell'uso ad alta velocità. I margini di fabbricazione riportati sono nominali.
