# LPDDR4_A1_B fra U1.A18 e U2.P2

Riproduzione dalla root con `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-a1b-arco-nord.sh`. Il replay legge il commit 6ed4c063339e8938844a07810ecd843265da8ea6 e ricostruisce la scheda su copia. Padre layout-auto-103-493c3358.json, SHA-256 del manifest 8a2e1b73fc8bdf41acda48c84fad8f962cf55862572dede8214032df490881bb. PCB padre 493c3358eb1ba5af2708363f4763af491c5bdbd01c429c854b6b8c5aa47a4162.

PCB candidato 552448374e9a436b8190eae277c0c4aa2eb8cc5067fc4f70d69ba4208541ebe9. Rimangono 102 aperture su 93 reti. KiCad 10.0.7 ricarica 2.008 pad e verifica 1.107 coppie pregresse, A1_B e 2.247 controlli locali e di banco. Gruppi di pad da 388 a 387 con la sola unione dichiarata. CS0 U1.B11–U2.H4 e DQ5_A U1.B5–U2.E4 confermate. Progetto, regole, librerie, posizioni dei componenti e fori esistenti invariati.

## Risoluzioni e ritorni

Nessuna firma DRC aggiunta o spostata per UUID, tipo, gravità, coordinate e molteplicità. Restano 86 warning. Sole rimozioni via_dangling su LPDDR4_A1_B. Entrambe le vie conservano identità, rete, posizione, geometria e strati. In ciascun caso il contatto preesistente su F.Cu è ora unito a B.Cu. KiCad vede entrambi i pad U1.A18 e U2.P2 da ciascuna via sia sul candidato sia col selettore USB. Evidenza in verifica.json e drc-delta.json.

- 6154642e-2f67-4566-9650-503d4d84c4cf a (44,850 13,500) mm. Ritorno comune a 1,589025 mm.
- 7365480a-4f7a-4c8d-8879-f9bf121f7642 a (26,800 10,300) mm. Ritorno comune a 0,588863 mm.

Percorso B.Cu, In2.Cu e B.Cu con piste da 76,2 µm fra i due lanci esistenti. PTH da 450/200 µm a (23,470 7,980) e (43,078 5,402) mm con ritorni a 0,870014 e 1,225923 mm. Nessuna distanza pregressa peggiora. In1 e In4 con un contorno ciascuno, 346 vie GND comuni. 3.883 proiezioni identiche sul selettore, nessun incremento di area scoperta oltre gli antipad locali. TX1_N invariata anche per vertici. Quattro collegamenti USB verificati e stesse firme del candidato.

## Alimentazioni e margini residui

Due vie +1V1_LPDDR4 conservano gli anelli attivi. Per 34ccd1f6 restano F e In3, per 27d7c273 F, In2 e In3. La rimozione dei soli anelli inutilizzati riapre il piano a nord. Su 34ccd1f6 KiCad non elenca più i contatti periferici di f7b3647d e 0d150b95. Resta la sovrapposizione geometrica rispettivamente di 9,488 e 49,636 µm, oltre al raccordo diretto al centro della via su ciascun lato. Su 27d7c273 il contatto laterale di 56f53978 è ora portato dal tronco 7331b460 da 600 µm fino al centro di 34ccd1f6. Conservate le connessioni fra pad su tutti gli strati attivi. Il ramo si accorcia di 142,746 µm. Restano 433,785 µm nel budget. L'alimentazione EMMC_3V3 su In2 resta larga 350 µm e scende da 7,365607 a 7,318468 mm fra i raccordi estremi invariati.

3.437 verifiche di sezione, incluse le tre catene di alimentazione per erosione. Resta un margine di 51,181 µm sui 30,4 mm del percorso NPU, di 97,522 µm sui 31,5 mm di DQ15_B. CKE0_A invariata. Distanza residua dalle riserve G9 e T9 rispettivamente 4,016898 e 2,2619 mm. Residui H8103 e H8104 di 201,307 e 30,548 µm, bordo nord 43,9 µm oltre 250.

Minimi in µm da cam.json e guard.json. Pista verso rame 6,812511, pista verso foro 7,9, fra anelli e rame 31,038507, foro verso piazzola 40,644207, foro verso foro 250, anello oltre 100 pari a 25. Foro verso piano GND 0,499396 oltre i 250 µm, sia nominale sia tracciato. Il residuo submicrometrico richiede revisione CAM.

## Prove e limiti

3.018 tagli distinti ereditati, cinque oggetti preesistenti ritoccati. Singolarmente i 35 nuovi oggetti del percorso A1_B e le due vie recuperate ripristinano la partizione del padre al taglio. Ciascuno dei quattro nuovi tratti di EMMC_3V3 isola gli stessi pad del tratto originale. Dettagli in inherited.json, local.json, percorso.json ed electrical.json.

A1_B misura 42,641822 mm di piste inclusi i lanci, esclusi i barilotti. Il giro nord allunga il percorso rispetto alle altre linee di comando. Restano da qualificare ritardi e skew del canale B, integrità del segnale, alimentazioni sotto carico e tolleranze di fabbricazione. La verifica geometrica non certifica la temporizzazione o la produzione.
