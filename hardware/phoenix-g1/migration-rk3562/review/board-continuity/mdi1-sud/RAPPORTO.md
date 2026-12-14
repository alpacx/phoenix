# MDI1 a sud di H8105

**136 → 134 aperture, 125 → 123 reti.** Sulla copia del PCB mdi0-varco del registro `77a6de68ba14bcf84b91a08ecef277bc15146a65`. SHA-256 del padre `80528f3d0a519ab5bd55c008afc196d09cd1952e4defb957f989181770d7e513`. Manifest layout-auto-136-80528f3d.json con SHA-256 `8f0aab41e5d20b896be53b221ce7d42cb62d767b3e360128a1ccd89c4a60df56`.

Candidato `32f74f069f29b3c697a6c8a29ca16feda705aee571819bdadc885128c8610f1c`. Dalla radice del worktree, con TMPDIR impostata, eseguire

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-mdi1-sud.sh

Il replay estrae scheda, progetto, librerie, regole e strumenti dai riferimenti storici. Ricostruisce actions.json in µm sul padre ufficiale. Dopo il riempimento riapre e confronta scheda, manifest, misure e controlli. I delta DRC usano tipo, severità e multinsieme degli oggetti con UUID e posizione.

## Segnali e alimentazioni

Per entrambe le polarità MDI1 il percorso principale passa da U5 sul fronte a In3 con una PTH 0,45/0,20 mm e resta su In3 fino al foro di J2. Il secondo via 0,45/0,20 alimenta il ramo posteriore verso U22. Piste da 0,20 mm. La tabella riporta lunghezze geometriche in mm fra centri sui segmenti ricaricati, senza profondità delle forature.

| Polarità | Fronte | In3 fino alla derivazione | Derivazione a U22 | Derivazione a J2 | U5 a J2 | U5 a U22 |
|---|---:|---:|---:|---:|---:|---:|
| P · U5.4, U22.4, J2.P4 | 1,397417 | 22,018640 | 1,212286 | 10,644351 | 34,060409 | 24,628343 |
| N · U5.5, U22.5, J2.P7 | 2,139203 | 21,276855 | 1,212286 | 10,644351 | 34,060408 | 24,628343 |

Lo spostamento a ovest dei via MDI0 per mantenere la sezione di alimentazione di U5.3 comporta circa +0,374 mm per linea, compensati fra fronte e In2. Il retro e i rami da 0,577 mm restano intatti. U5–J2 ora misura 26,148561 e 26,148562 mm. MDI2 e MDI3 mantengono le lunghezze per strato entro 1 nm. La ricostruzione delle otto linee comprende ogni pista, le derivazioni, le transizioni e le prove di erosione di raggio 99 µm. Il limite di 5 nm di scarto nel modello per le lunghezze accoppiate serve a riprodurre le geometrie. La differente ripartizione tra gli strati richiede una verifica dei ritardi.

C512 si sposta di (−60 · +767) µm, C520 di (−295 · +35) e R528 di (−150 · +15). Fermi U5, la via nel pad esposto U5.41 e la via nel pad C518.1. Spostati i raccordi di configurazione, i ritorni, le transizioni di PHY_TXD2, I²C e WiFi. Lunghezze aggregate PHY_TXD2 +1,140 mm, WIFI_HOST_WAKE e +3V3_PMU +1,052, WIFI_REG_ON +0,198, PHY_XIN −0,124. I dettagli sono in margini.json, inclusi gli anelli non connessi rimossi su undici via, fra cui PHY_RSET, a forature invariate.

- La dorsale da 1,55 mm su In3 raggiunge il primo foro di U5.3 con sovrapposizione di 105,901 µm. Raccordi da 0,60 e 0,55 mm verso i due centri con erosione verificata di 274 µm. Sul ramo di U5.8 le due vie 0,60/0,30 incontrano il rame da 1,55 mm su In3 e retro con almeno 212,519 µm di sovrapposizione geometrica al disco del foro. I raccordi su entrambe le facce di quel ramo reggono 299 µm di erosione fino ai centri senza usare gli anelli dei via. Su In2 il tronco da 1,05 mm di +3V3_PHY incontra il foro di C518 per 171,311 µm e il raccordo è da 0,56 mm.
- Tagli singoli e doppi sui due rami da 1 V e sulla distribuzione a 3,3 V, incluso il taglio separato di C518. Verificate anche le partizioni complete dei pad rispetto al padre dopo il taglio simultaneo delle vie di U5.3, di U5.8 e di entrambe le coppie. Tagliando la derivazione a U22 la presa rimane collegata al PHY. Interrompendo il ramo MDI1 alla presa si conserva il collegamento al clamp. Esiti in tagli.json.

## Controlli e margini residui

- KiCad 10.0.7, 2.008 pad, 421 → 419 gruppi. Le sole fusioni sono U5.4 con U22.4 e U5.5 con U22.5. Quattro tagli doppi ripristinano l'intera partizione di partenza e otto singoli preservano la polarità opposta. Verificate le 1.074 coppie precedenti, le due nuove e 1.167 controlli di banco e locali, oltre ai quattro USB sul selettore alternativo. Le 121 firme via_dangling coincidono. Sulle aperture 36 marcatori rimossi e 34 aggiunti per il ricalcolo delle linee d'aria, con conteggi invariati per tutte le altre reti. Dati per oggetto in drc-delta.json. Invariati progetto, librerie, regole e riserve di terzi.
- In1 e In4 con un solo contorno di massa ciascuno, 322 → 324 vie comuni. Su ciascun piano perdite locali di 3,098606 mm² e recuperi di 3,502408 mm². Intersezioni con le perdite rispettivamente 21 e 40. Nessuna nuova lacuna fuori dagli antipad propri. Per 019469cf e 3564a27a di +5V_MAIN la differenza di circa 0,030 µm² ricade interamente nell'antipad della stessa rete. La finestra ereditata di 6.733,1998475 µm² è geometricamente identica nelle due direzioni di sottrazione. Per ciascuna configurazione 484 proiezioni uguali, comprese tutte le MDI e i due lati dei fori di J2. Nessuna area scoperta oltre gli antipad locali in queste proiezioni.
- Distanze dal ritorno comune più vicino per MDI1, in mm dal PHY alla derivazione, P 1,793 e 1,893, N 1,450 e 1,989. Con le due cuciture aggiunte le distanze di 3c9f8f5f e 33fdd01a scendono rispettivamente da 2,496 a 1,989 e da 0,812 a 0,645 mm. Sei distanze pregresse aumentano, con il caso peggiore e84e0042 su PHY_CFG_LDO1 da 1,499 a 1,772 mm. Limiti per UUID verificati in margini.json.
- In vincoli.json 83 prove di erosione e margini Gerber ed Excellon. Minimi in µm oltre regola sulle modifiche, pista–rame 0, pista–foro 1,327, pad–rame 2,000, pad–foro 1,564, anello–rame 0,896, foro–rame 0,499, foro–pad 1,961, foro–foro 126,494. Anello nominale minimo 125 µm. Rame a limite presso U5 e U22. Su In3 MDI1 resta almeno 1,799 µm oltre il minimo fra reti. Minimo tra courtyard 145,001 µm. Distanza dal cerchio riservato H8105 di raggio 2,711 mm per il rame cambiato 68,377 µm. Resta il margine più stretto di circa 8,164 µm su MDI0_N ereditato dal padre.

Restano aperte le qualifiche CAM, corrente e risposta dei bypass, accoppiamento, impedenza, ritardi differenziali e RGMII, ritorni ad alta frequenza, ESD, oscillatore e temperatura. Nessuna qualifica di produzione.
