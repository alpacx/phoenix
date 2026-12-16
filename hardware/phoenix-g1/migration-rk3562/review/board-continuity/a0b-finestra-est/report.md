# LPDDR4_A0_B fra U1.B18 e U2.R2

Dalla root eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-a0b-finestra-est.sh`. Commit 35ae3a1e138fcb6709fe583be659518acf8d4b38, layout-auto-102-55244837.json. SHA-256 manifest bef4e96cd7c2a24f30af3bc8b75fe8036560f539b4773c67e715238b6d5790de. PCB padre 552448374e9a436b8190eae277c0c4aa2eb8cc5067fc4f70d69ba4208541ebe9.

Candidato 0d9dc2ea5bb0a789b00e7a31b317756f3cdfa2c17d1989f2e732da1afbef5e88. Restano 101 aperture su 92 reti. Con KiCad 10.0.7 ricaricati 2.008 pad, 387 gruppi prima e 386 dopo. Una sola unione, tutte le 1.108 coppie pregresse e la nuova confermate, 3.357 controlli complessivi, inclusi CS0, DQ5_A e A1_B. Progetto, regole, librerie, posizioni dei componenti e fori esistenti invariati.

## DRC, selettore e tagli

Nessuna firma aggiunta o spostata per tipo, gravità, UUID, coordinate e molteplicità. Rimosse due sole via_dangling di LPDDR4_A0_B con identità, rete, posizione e geometria invariate. Entrambe le vie hanno ora contatti diretti su due strati. Da ciascuna KiCad raggiunge U2.R2 e U1.B18 anche dopo sovrapposizione del selettore. Evidenza in verifica.json e drc-delta.json.

- 16b5a003-bd01-4b83-afe1-cb13fbb622eb a (26,800 10,950) mm unisce F.Cu e In3.Cu. Ritorno comune a 0,810 mm.
- c39c2f4f-f580-4924-a467-af1ec37382f6 a (43,750 13,050) mm unisce F.Cu e In2.Cu. Ritorno comune a 1,306 mm.

Il selettore conferma le 84 firme residue del candidato e le quattro coppie USB. Il delta di tutti gli oggetti del selettore coincide con quello della sovrapposizione rigenerata sul padre, inclusa la posizione di CC_OUT2_N. Le 3.911 proiezioni coincidono fra le configurazioni, nessun incremento di area scoperta oltre gli antipad locali e TX1_N invariata anche nei vertici.

3.063 tagli distinti ereditati. I tre tratti ritoccati di A1_B conservano i risultati del taglio singolo. Ogni taglio singolo dei 33 nuovi oggetti A0_B e delle due vie recuperate ripristina i gruppi di pad del padre. Verifica e ripristino in local.json, inherited.json e percorso.json.

## Geometria e margini residui

A0_B passa per In3, F, B, F, B e In2 a 76,2 µm fra i lanci esistenti. Cinque PTH da 450/200 µm con ritorni a 1,229, 1,444, 1,408, 0,859 e 1,794 mm. In1 e In4 con un solo contorno ciascuno, 346 vie di massa comuni. Nessun peggioramento delle distanze pregresse. A1_B conserva l'ordine del percorso e si accorcia di 2,799 µm. I 44 oggetti del clock eMMC restano invariati a 26,356226 mm di piste. Invariati anche SOC_EMMC_CLK, EMMC_3V3, +1V1_LPDDR4 e la finestra M6.

3.474 verifiche di sezione incluse le sei catene nuove per erosione. Restano 51,181 µm sui 30,4 mm del percorso NPU e 97,522 µm sui 31,5 mm di DQ15_B. CKE0_A invariata. Le riserve G9 e T9 distano almeno 4,246 e 2,261 mm. Residui H8103 e H8104 rispettivamente 279 e 455 µm. Bordo nord 43,9 µm oltre i 250.

Minimi in µm da cam.json e guard.json. Pista verso rame 10,7, pista verso foro 11,9, anelli verso rame 60,8, foro verso piazzola 12, foro verso foro 142,486287 e anello oltre 100 pari a 25. Foro verso piano 0,499113 oltre i 250 µm, nominale e tracciato. Il residuo submicrometrico richiede revisione CAM.

Le piste di A0_B misurano 50,868665 mm, quelle di A1_B 42,639023 mm, con i lanci ed esclusi i barilotti. Resta uno scarto geometrico di 8,229642 mm e un numero diverso di cambi strato. Ritardi, skew, integrità del segnale e processo di fabbricazione restano da qualificare.
