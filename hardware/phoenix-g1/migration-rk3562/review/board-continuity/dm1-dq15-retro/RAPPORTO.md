# Due passaggi sul retro per la stessa byte lane LPDDR4

**118 aperture su 108 reti.** U1.A2 raggiunge U2.C10 su DM1_A e U1.B3 raggiunge U2.B9 su DQ15_A. Le due connessioni sfruttano i barili esistenti e due corsie fra le sfere di U8001. Le [48 piste nuove](actions.json) sono su B.Cu, larghe 76,2 µm. Tutti i componenti, i fori e i conduttori preesistenti restano identici. Le vecchie soluzioni dm-198 e dq15-est richiedevano vie intermedie e, per DM1, la riposa di R8005. Qui R8005 e i rami eMMC restano fermi.

## Riproduzione

| Riferimento | SHA-256 o commit |
|---|---|
| origin/hardware alla lettura del README | dde3ed5b6a0e3605a0d425cfab03ca67893e8328 |
| layout-auto-120-3dee941f.json | 62539bd796948d1051e3875a75187ded20ea076285b5b64add739d86219815e6 |
| cs0-varco | 3dee941f5c49456db871d040448fbabb15988b46c9e3ee997fb9347754edb188 |
| Azioni in µm | 8dc2f20eb2a243f2e0b590b56ed008380528c2644feadd8cd3b774e173238a74 |
| [PCB](phy-joint.kicad_pcb) | 5ab291259fe3bd946610b12d7c0bb906f6d2b69a4002fe36f7cdedf3e42f39e7 |
| [Copia USB](selector.json) | 6d752dcd65afe26e538ba69dc967f488625b4896eb05932c5a49834a29cbdee4 |

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server.

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dm1-dq15-retro.sh

Il [replay](../replay-dm1-dq15-retro.sh) riparte dal padre registrato, estrae librerie e controlli dai riferimenti storici, ricarica il PCB e confronta gli artefatti. Progetto, regole e tabella delle librerie invariati.

## Connettività e firme

La [verifica KiCad](verifica.json) ricostruisce le isole dei pad con rete prima e dopo, da 405 a 403. Controlla l'identità di 2.008 pad, 1.090 coppie del padre, le due nuove, 2.201 controlli locali e quattro coppie aggiuntive USB. Sia il [DRC nativo](drc.json) sia il selettore conservano le 115 firme superstiti per tipo, severità, UUID, coordinate e molteplicità. Il [delta](drc-delta.json) ha quattro sole rimozioni via_dangling. Nessuna firma nuova o spostata, nessun errore. Si confrontano per rete i conteggi delle aperture e separatamente le partizioni dei pad, dato che gli estremi virtuali scelti da KiCad possono variare.

Per ogni riga IsConnectedOnLayer e le piste direttamente connesse passano dalla sola F.Cu a F.Cu e B.Cu. GetConnectedItems trova entrambi i pad della relativa coppia, anche sul selettore. UUID, rete, XY, tipo, pila, anelli Ø450 µm, foro Ø200 µm e strati rimangono invariati. [Prova delle vie e delle cuciture](percorso.json).

| Rete e pad | UUID della via | XY mm | Via di massa e distanza mm |
|---|---|---|---|
| DM1_A U2.C10 | 3ca8962b-d9c0-48fa-b163-7f409392747a | 32,40 · 3,80 | de36809b · 1,030776 |
| DM1_A U1.A2 | f7422d4f-71ca-49ce-aa10-c88e72305728 | 36,65 · 13,00 | 3b25ac06 · 2,025617 |
| DQ15_A U2.B9 | c848a81a-227c-462c-81af-c0d3a72310b4 | 31,60 · 3,15 | de36809b · 1,300000 |
| DQ15_A U1.B3 | 2d3b4f85-e890-4c7d-b493-e26bcb5a19e1 | 37,25 · 13,05 | 3b25ac06 · 1,428504 |

## Ritorni, geometria e margini residui

| Rete | Tratti B | B mm | F mm | Totale mm | Svolta massima | Residuo rame µm | Residuo foro µm |
|---|---:|---:|---:|---:|---:|---:|---:|
| DM1_A | 18 | 12,444356 | 1,125716 | 13,570072 | 43,682° | 7,618915 | 7,616588 |
| DQ15_A | 30 | 19,163753 | 1,570610 | 20,734364 | 44,501° | 10,244051 | 11,380166 |

I [residui CAM](cam.json) sono oltre i rispettivi limiti di regola. Vicino a U8001 il margine teorico al centro di un varco da 250 µm è di 10,7 µm per lato. Sul passaggio più stretto di DM1_A, presso la via GND 24e3b1ee, il foro limita la geometria. La [finestra di EMMC_CLK](margini.json) conserva 3,732725 µm oltre il limite di rame. La riserva G9 dista 0,382100 mm e T9 dista 2,884044 mm. Il controllo geometrico comprende AON, RF, vincoli termici e meccanici e tutte le otto sezioni future dei rail In3. Poiché gli interventi sono esclusivamente sul retro e non cambiano fori, anelli o piste In3, si riconfermano anche i testimoni del padre per quei rail.

In1 e In4 invariati per differenza poligonale in entrambi i versi. Sul percorso B.Cu il piano In4 copre tutto il rame fuori dagli antipad propri. Le [3.194 proiezioni](projection.json) coincidono sulle due configurazioni. Sono identiche le distanze di tutte le 624 vie di segnale e alimentazione alle 339 cuciture comuni. Superati i [19 limiti espliciti di ritorno](budget.json) e riconfermate le [2.445 sezioni](sections.json). Sul selettore la via CC_OUT2_N specifica della configurazione si confronta con il selettore del padre.

Il replay ripete [1.908 tagli distinti già registrati](inherited.json) e [le prove recenti](local.json), incluse le vie e i segmenti CS0. Ogni nuova pista è interrotta da sola e insieme a una dell'altra rete. Le 60 prove singole mantengono l'altra coppia. Le 30 doppie ricostruiscono esattamente il padre. Si ripete il taglio singolo sulle quattro vie. Al ripristino tutte le isole tornano allo stato verificato.

Rimangono da qualificare la tolleranza di incisione e maschera fra le sfere, il ritorno di 2,025617 mm a U1.A2, le impedenze e il timing dell'intera byte lane con DQS. Lo scarto geometrico di 7,164292 mm esclude i barili e i ritardi interni dei package. Restano aperte le qualifiche CAM, SI, potenza e assemblaggio del padre, compreso il residuo nominale foro-piano di 0,499396 µm presso il reset eMMC.
