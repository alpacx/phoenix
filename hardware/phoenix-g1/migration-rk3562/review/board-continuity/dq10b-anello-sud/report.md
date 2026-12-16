# LPDDR4_DQ10_B fra U1.B27 e U2.V11

Dalla radice eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq10b-anello-sud.sh`. Commit f9dccec6714bc01244651b2c5fa039c7a462598c, layout-auto-96-39acc6a8.json. SHA-256 manifest eab6ed63a4b50a6ca081f1016ba0dc80476a9c19e47d02c9e5bf08d3f47879d3. PCB padre 39acc6a884839249ad436cf10ca3b9e55d5197ac0adece85d14e58d6443251f8.

PCB d114374a18e15a526836100c7d285740889477c75ce7522f75ab1df4eabac929. KiCad 10.0.7 ricarica 2.008 pad e 13.040 piste e vie. Conservate 1.114 coppie con CS0 e DQ9_B. Una coppia nuova, da 381 a 380 gruppi, 95 aperture su 87 reti. Progetto, regole, librerie, posizioni dei componenti e forature esistenti invariati.

## DRC e continuità

Le 74 firme residue corrispondono per tipo, gravità, UUID, coordinate e molteplicità in entrambe le configurazioni. Nessuna aggiunta o traslazione. Rimossi solo due via_dangling di LPDDR4_DQ10_B a diametro 450 µm, foro 200 µm e geometria invariata. Prima toccavano soltanto F. Dopo il reload 4951f674-df66-4b4b-85ae-af7a1096c2f9 a (33,200 12,900) mm tocca F e In3. f89b2666-064d-48b3-821d-7c0439b8420c a (50,000 14,000) mm tocca F e In2. Per ciascuna KiCad identifica entrambi i pad U2.V11 e U1.B27. In verifica.json le prove e in drc-delta.json l'intero confronto.

La deviazione a sud della PTH di EXP_GPIO1 evita un cambio di strato aggiuntivo. Da V11 percorso su In3 e poi su In2, a 76,2 µm fra i lanci. Nuova via dbb4b6c0 a (33,675 16,766) mm con ritorno d522eecc a 0,791367 mm. I raccordi modificano VDD_NPU sul retro presso C1623 e VDD_GPU, VDD_CPU, EXP_GPIO1 e CKE0_A su In2. Rimossi gli anelli inattivi di LCD_DC 7c8edfd0, senza modificare le connessioni F e In4. DQ5_A e clock eMMC invariati.

Confermati 3.337 tagli ereditati distinti e 45 prove sul rame ritoccato, incluso il tratto GPU 9f76b53f. Il primo passaggio aveva alterato la sovrapposizione ai capi di quel tratto. L'assetto qui riprodotto ne conserva la risposta al taglio. Ciascuno dei 38 oggetti nuovi e ciascuna via risolta, rimossi singolarmente, restituiscono la partizione del padre. Verificate 3.965 sezioni. Controllate le quattro coppie del selettore, il delta fisico USB, le 4.168 proiezioni nelle due configurazioni e il contorno TX1_N prima e dopo l'approssimazione, senza superficie scoperta aggiuntiva.

## Ritorni e margini residui

Nessun ritorno preesistente peggiora. Le altre due distanze di ritorno di DQ10_B sono 0,675001 e 0,923810 mm. Restano 348 vie GND comuni ai piani In1 e In4 con un solo contorno ciascuno. Il nuovo foro toglie 0,359282 mm² per piano. In1 recupera 0,183893 mm². Nessun peggioramento fuori dagli antipad locali.

DQ10_B misura 30,001855 mm con tre barilotti. DQ15_B misura 31,479655 mm con quattro barilotti e ha ancora 20,345 µm sul limite. DQ9_B misura 72,176284 mm. Lo scarto fra DQ9_B e DQ10_B è 42,174429 mm di pista, senza barilotti. CKE0_A scende di 100,581 µm a 25,054028 mm. DQ5_A 37,282386 mm. Il ponte NPU conserva 52,889 µm sul limite di 30,4 mm. Residui di crescita in µm per VDD_NPU 59,340, VDD_CPU 1.785,694 ed EXP_GPIO1 1.325,457.

Nei tratti di In2 interessati la lunghezza a 280 µm di VDD_GPU scende da 1,184036 a 1,153063 mm, il numero di quadrati da 48,756517 a 48,684043. VDD_CPU cresce di 20,738 µm complessivi, con il tratto da 330 µm ridotto da 0,931944 a 0,925694 mm. I quadrati di rame passano da 13,486646 a 13,535176. Grandezze geometriche, da validare sotto carico.

Residui minimi in µm sul delta. Pista verso rame 0,498745, pista verso foro 0,970691, anello verso rame 0,499776, foro verso rame 0,499396 e 0,497822 sul tracciato, foro verso pad 3,461, foro verso foro 131,950170. Anello oltre 100 pari a 24,998 dopo arrotondamento. Riserve G9 e T9 rispettivamente a oltre 5,761 e 0,476 mm. H8103 e H8104 a oltre 12,962 e 10,775 mm, bordo nord con 12,6119 mm residui. Confermata la finestra M6.

Restano da qualificare ritardi di byte e strobe, diafonia, impedenze, distribuzione di potenza, margini CAM submicrometrici e tolleranze di montaggio. Il candidato non è pronto per produzione.
