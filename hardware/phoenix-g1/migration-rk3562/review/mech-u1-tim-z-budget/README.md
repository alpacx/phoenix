# MECH-U1-TIM-Z-BUDGET

Per la piastra piana da **14,10 × 15,80 mm** e il TIM centrato da **12 × 12 mm**, la battuta nominale cade fra **1,902 e 1,930 mm sopra la faccia superiore del PCB** nello scenario TIM **1,50 ±0,05 mm**, compressione **20–40%** e incertezza della battuta **±0,025 mm**. A **1,916 mm**, i casi estremi danno compressione **20,97–39,10%** e almeno **0,944 mm** d’aria sopra U1 fuori dal TIM. La soglia di studio è 0,20 mm. La soluzione è condizionata alla conferma delle quote di montaggio e della finestra del TIM.

## Base e verifica in pianta

Prenotazione MECH-U1-TIM-Z-BUDGET di phoenix-server sul feature branch, con padre Git `7cb5a161d2e6817053748e66f005cb510b957591`. Il lock del lotto e la riga del registro hardware coincidono con il branch e il worktree. L’autorizzazione è in sola lettura. Il [manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) e la copia privata concordano sullo SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.

Coordinate KiCad in mm. Piastra x35,90–50,00 e y11,40–27,20. TIM x37,00–49,00 e y14,00–26,00. Per F.CrtYd si usa il contorno nominale sulla mezzeria del tratto. Per F.Mask le aperture CAD dei pad esaminati hanno espansione zero. Le distanze valgono per la geometria CAD.

| Riferimento | F.Cu e F.Mask, inviluppo dei pad | F.CrtYd | Distanza XY dal bordo piastra, Cu/Mask e courtyard |
| --- | --- | --- | --- |
| U1, 478 terre, estremi A1/AG27 | x36,375–49,625, y13,375–26,625 | x35,750–50,250, y12,750–27,250 | sovrapposti |
| Y2001.1–4 | x51,230–55,270, y22,550–25,950 | x50,250–56,250, y22,150–26,350 | 1,230 e 0,250 mm |
| TP11.1 DEBUG_RX | Ø1,00 a (45,100; 28,660) | Ø2,00 sullo stesso centro | 0,960 e 0,460 mm |

Si applicano alla posa relativa un errore radiale complessivo di **0,10 mm** e una rotazione di **±1°**, entrambi valori di studio da confermare in assemblaggio. Si proiettano in pianta tutti i courtyard frontali, usando un inviluppo conservativo per gli altri footprint. L’unico candidato in sovrapposizione è U1. Per Y2001, la proiezione esatta del courtyard ruotato conserva **0,114 mm** lato piastra, con soglia di primo contatto a **0,214 mm** di traslazione verso la piastra a 1°. Il corpo nominale Y2001 è 5,0 × 3,2 mm con altezza di famiglia circa 1,2 mm e quota superiore 1,30 mm prima del montaggio. Il courtyard offre la riserva XY per lo studio. Il bilancio Z usa l’esclusione geometrica di Y2001 anche nel caso di posa avversa considerato. [MPN LCSC](https://www.lcsc.com/product-detail/C5160127.html) · [Disegno di famiglia Taitien](https://www.taitien.com/wp-content/uploads/2016/01/XO-0041-OV-Type.pdf)

U1 ha altezza A **0,795–0,947 mm** dal piano di appoggio del package, nominale 0,870 mm, e D/E **13,80–14,00 mm**. Il TIM conserva almeno **0,696 mm** dal bordo del corpo minimo con l’errore relativo assunto. La quota A include la geometria dal piano di appoggio. Il bilancio usa gli estremi A come approssimazione della quota montata e riserva un budget separato per gli effetti aggiuntivi di rifusione, planarità e flessione. Confermare anche la superficie superiore effettivamente contattabile. [Disegno locale RK3562 v2.1, p. 17](../../../reference/rk3562-datasheet-v2.1.pdf) · [Quote package già estratte](../mech-daughter-proposal/README.md)

TP11.1 conserva un canale verticale. Con disallineamento radiale della punta di **0,10 mm**, una punta di diametro fino a **0,80 mm** resta interamente sull’apertura. La piastra ammette un utensile cilindrico centrato di diametro fino a **2,72 mm** includendo l’errore relativo rispetto all’asse. L’inviluppo avverso di L2201 limita il diametro vicino al PCB a **1,629 mm** con errore di centraggio dell’utensile di 0,10 mm. Sono limiti geometrici a contatto, da ridurre del gioco richiesto dalla dima. Il manifest verifica la coppia **TP11.1–U1.AF20** sullo stesso checkpoint.

## Bilancio della battuta

Sia `H` la quota nominale della faccia del dissipatore che tocca il TIM, `e` il suo errore bilaterale effettivo, `u_min/u_max` gli estremi del top montato di U1 e `t_min/t_max` gli estremi dello spessore libero del TIM. `d` è il rialzo minimo garantito della faccia scaricata fuori dall’area di contatto, `z_o` la quota massima dell’ostacolo. Tutte le quote Z si riferiscono alla faccia superiore locale del PCB.

- Compressione 20–40% in tutti i casi se `u_max + 0,60 t_max + e ≤ H ≤ u_min + 0,80 t_min − e`.
- Gioco verticale se `H ≥ z_o + 0,20 + e − d`. In una zona con più ostacoli si applica il massimo dei limiti inferiori. Il contatto TIM è intenzionale e il gioco si verifica fuori dall’area di contatto.
- Se la finestra TIM è valida, lo scarico minimo per un eventuale ostacolo sovrapposto vale `max(0, z_o + 0,20 + e − H_max)`. Nel caso 1,50 mm si ottiene `max(0, z_o − 1,705 mm)` al bordo alto della finestra. Per la quota scelta di 1,916 mm il limite senza scarico è 1,691 mm.

| TIM libero | Scarico minimo garantito | Intervallo H nominale | Margine comune |
| --- | --- | --- | --- |
| 0,50 ±0,05 mm | 0 | vuoto, 1,302 > 1,130 mm | deficit 0,172 mm |
| 1,00 ±0,05 mm | 0 | vuoto, 1,602 > 1,530 mm | deficit 0,072 mm |
| 1,36 ±0,05 mm | 0 | 1,818 mm, limite teorico | 0 |
| 1,50 ±0,05 mm | 0 | 1,902–1,930 mm | 0,028 mm |
| 1,50 ±0,05 mm | 0,15 mm fuori TIM | 1,902–1,930 mm | 0,028 mm |

La compressione limita entrambe le estremità del caso utile. Lo scarico aumenta il gioco locale e lascia identica la finestra. Con TIM 1,50 ±0,05 mm la tolleranza bilaterale massima dell’intera battuta effettiva è **±0,039 mm** alle quote package assunte. Fissando ±0,025 mm per la battuta rimangono **14 µm per lato** per allargare gli estremi Z di U1 in modo simmetrico. In alternativa, a quel budget di battuta lo spessore libero da 1,50 mm può variare fino a **±0,070 mm** senza ulteriore incertezza del top montato. Sono limiti alternativi dello stesso budget. Confermare il top di U1 dopo rifusione rispetto al datum della battuta, includendo planarità e flessione sotto precarico, e la curva pressione/compressione del TIM effettivo.

## Riproduzione

Dalla radice del progetto, con Python 3 e libreria standard.

```sh
r=hardware/phoenix-g1/migration-rk3562/review/mech-u1-tim-z-budget
replay=$(mktemp)
python3 "$r/verify.py" > "$replay"
cmp "$replay" "$r/verification.json"
git diff --check
```

Il replay legge una copia temporanea di PCB, progetto e regole, verifica l’hash prima e dopo, e controlla i casi estremi indipendenti in Z. Riconcilia i risultati salvati per lo stesso checkpoint, **289 aperture su 189 reti, 121 firme `via_dangling`, 917 coppie layout e 4 del selettore USB**. In questo ambiente mancano la CLI e il Python di KiCad. DRC, continuità e selettore USB sono evidenze archiviate del checkpoint. Il lotto produce zero chiusure elettriche e nessuna modifica CAD. La qualifica del contatto e la verifica termica richiedono l’assieme fisico.
