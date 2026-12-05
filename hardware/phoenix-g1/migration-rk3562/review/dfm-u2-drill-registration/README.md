# DFM U2 · registrazione foro–rame

**Il limite geometrico comune è 25 µm radiali per conservare 100 µm di anello e 100 µm dal rame estraneo, a diametri nominali.** Si può sottoporre al fabbricante un budget radiale complessivo di 25 µm, comprensivo della crescita del raggio foro e della perdita radiale del land. Serve una conferma del processo, con il diametro effettivo prima della metallizzazione, l'erosione del rame e la registrazione su ciascuno dei sei strati. Con contributi di diametro e rame nulli, 25 µm radiali equivalgono a limiti indipendenti di ±17,67 µm per asse, arrotondati verso il basso.

A **50 µm radiali** rimangono **75 µm di anello** sulle vie Ø0,45/0,20 mm e **100 µm** sulle Ø0,60/0,30 mm. Dal foro al rame estraneo rimangono almeno **200,498 µm**. Tra le vie collegate a U2 con rame esplicito, 92/113 mancano la soglia d'anello da 100 µm di **25 µm** e le altre 21 la raggiungono esattamente. Sulle 124 vie della finestra, le corrispondenti quantità sono 97 e 27.

## Perimetro e inventario

Prenotazione di sola lettura **DFM-U2-DRILL-REGISTRATION**, lock phoenix-server e riga concorde nel worktree hardware. Padre Git **04279996f8c9a760cff57553345d34db6e3aa1c8**. Il [manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) coincide col padre, SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. PCB SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.

- Finestra inclusiva x24–36 e y0–18 mm, U2 a (30,00; 9,00) mm. Inclusi tutti i 124 centri di via PTH. Il confronto sui sei strati comprende anche gli ostacoli a cavallo del perimetro.
- 111 vie raggiungono 149 sfere U2 sul fronte seguendo rame esplicito senza attraversare una seconda via. Fra queste, 34 vie GND raggiungono 54 sfere di ritorno. Altre due vie a (30,90; 1,50) e (31,50; 1,50) mm raggiungono F1 e F12 via la distribuzione multistrato di +1V8_SYS. L'inventario include le 11 vie rimanenti come contesto del corridoio.
- Le sfere sono assegnate seguendo gli oggetti connessi, con la traversata dei piani condivisi esclusa per evitare attribuzioni generiche su GND. Un campo sfere vuoto indica assenza di un cammino esplicito nella ricerca, anche quando la via raggiunge un piano. Per ciascuna via il rapporto riporta UUID, XY, sfere, rete, foro, sei strati, minimi e margini per scenario. [Inventario e misure](verification.json)

## Bilancio geometrico

L'anello nominale è il raggio del flash meno il raggio del foro. Il distacco nominale foro–rame è la distanza dal centro foro alla geometria estranea meno il raggio del foro. Lo spostamento radiale massimo riduce entrambi i limiti inferiori della stessa quantità. Il budget per via è il minimo dei due scarti dalle soglie sui sei strati. Un aumento del raggio foro si sottrae a entrambi gli scarti. Le piste rettilinee e i flash circolari sono modellati analiticamente, le altre forme CAD con poligoni esterni e scostamento di approssimazione impostato a 0,1 µm. Il distacco flash–rame estraneo è riportato separatamente e rimane fisso al variare della posizione del foro.

La soglia d'anello da 100 µm applica al residuo il minimo nominale del progetto KiCad. Le soglie 76,2, 100 e 200 µm sul distacco **foro–rame** sono scenari di studio, distinti dalle regole DRC tra oggetti di rame e dal minimo foro–foro. I primi due valori richiamano le scale delle regole DDR e U2 del progetto. Anche l'anello residuo di 75 µm e l'aumento del raggio foro di 25 µm sono ipotesi di studio.

| Anello minimo (µm) | Foro–rame minimo (µm) | Aumento raggio foro (µm) | Massimo radiale (µm) | Margine a 50 µm | Vie conformi a 50 µm |
|---:|---:|---:|---:|---:|---:|
| 100 | 100 | 0 | 25 | −25 µm | 27/124 |
| 100 | 76,2 | 0 | 25 | −25 µm | 27/124 |
| 75 | 100 | 0 | 50 | 0 µm | 124/124 |
| 75 | 76,2 | 0 | 50 | 0 µm | 124/124 |
| 100 | 100 | 25 | 0 | −50 µm | 0/124 |
| 100 | 200 | 0 | 25 | −25 µm | 27/124 |

Le **97 vie Ø0,45/0,20 mm**, di cui 92 collegate a U2, fissano il limite su tutti e sei gli strati. Sulle 27 vie Ø0,60/0,30 mm il budget individuale nominale è 50 µm con soglie 100/100. Il rapporto associa ogni budget al suo UUID e alle sue coordinate.

| Strato | Distacco minimo foro–rame a 50 µm | Distacco minimo nominale flash–rame |
|---|---:|---:|
| F.Cu | 203,115 µm | 128,115 µm |
| In1.Cu | 200,498 µm | 125,498 µm |
| In2.Cu | 202,079 µm | 127,079 µm |
| In3.Cu | 227,079 µm | 152,079 µm |
| In4.Cu | 200,498 µm | 125,498 µm |
| B.Cu | 205,330 µm | 130,330 µm |

Gli antipad GND limitano il distacco minimo per 33 vie di segnale. Un esempio è U2.B2, UUID `e398de43-dd1f-4ee4-989a-f37dc7a20417`, a (26,80; 3,15) mm. Con soglia foro–rame di 200 µm, il suo margine a 50 µm è **+0,498 µm**. Il suo anello residuo è 75 µm, margine **−25 µm** alla soglia da 100 µm. Su In1.Cu e In4.Cu i piani contattano le 40 vie GND nella finestra e formano antipad attorno alle 84 vie di altra rete. Tutte le vie conservano il proprio flash anche dove il piano è estraneo. Fra i ritorni GND il distacco peggiore è **207,598 µm** su F.Cu, UUID `63eed0b1-4688-4173-8321-b9884c8f65bf` a (27,61; 10,95) mm, con sfere G3, J1, J3, K2, N2, P3 e T3.

## Verifiche e riproduzione

- KiCad 10.0.7 ARM64. Due esecuzioni su copie private hanno prodotto un rapporto identico byte per byte. Riconciliati 124 fori Excellon PTH per XY e diametro, con differenza di coordinate al massimo 1 nm, e 744 flash Gerber per XY, diametro e strato. Le distanze dei due piani GND dai 124 centri sono state ricalcolate direttamente dai contorni Gerber, con scarto massimo arrotondato di 1 nm rispetto ai poligoni CAD.
- DRC nativo con progetto, regole e librerie. Coincidono le 121 firme via_dangling per tipo, severità, UUID e XY. Restano 289 aperture su 189 reti, con conteggi per rete identici. KiCad sceglie 81 coppie di estremi diverse per rappresentare le aperture rispetto al report storico.
- Il verificatore del progetto sul PCB temporaneo con selettore USB ha superato 917 coppie del layout e quattro del selettore, con 289 aperture e nessuna nuova violazione. Gli URI assoluti storici delle librerie USB sono stati risolti nella sola copia privata.
- Aperture 289 → 289, **0 chiusure**. Il PCB condiviso mantiene il checkpoint LCSC. Tempo di lavoro osservato circa 8 minuti. Restano da verificare registrazione fisica e tolleranze di processo con il fabbricante.

Dalla radice del repo, con CLI e Python pcbnew di KiCad 10.0.7. Impostare KICAD_CLI e KICAD_PYTHON se gli eseguibili sono fuori dal PATH. La fase stage verifica gli hash e copia gli ingressi. Nell'ambiente ARM64 isolato si può montare la directory privata su /work ed eseguire `bash /work/replay.sh run /work` nell'ambiente KiCad, con una directory temporanea scrivibile.

```sh
r=hardware/phoenix-g1/migration-rk3562/review/dfm-u2-drill-registration
scratch=$(mktemp -d)
bash "$r/replay.sh" stage "$scratch"
bash "$scratch/replay.sh" run "$scratch"
cmp "$scratch/verification.json" "$r/verification.json"
```
