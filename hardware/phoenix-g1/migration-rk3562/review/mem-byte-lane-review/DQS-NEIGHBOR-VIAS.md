# Ricollocazione delle cinque vie U2 attorno alla deviazione DQS0_B

**Esito:** la deviazione In3 corrente richiede un riassetto più ampio del semplice spostamento delle cinque vie di segnale. Su 70.482 siti per profilo, DQ4, DQ5 e CS0N non hanno un sito compatibile con le due tracce DQS congelate. CKE0 e CLKP hanno siti geometrici per il barilotto, ma nessun raccordo F.Cu dalla rispettiva sfera entro il perimetro studiato. La configurazione simultanea si arresta quindi prima del confronto fra coppie di fanout sostitutivi.

Il calcolo parte da PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. Importa senza modificarle le polilinee N/P dal ramo U2 che conserva rail e massa, con sezione di uscita a x 30,600 mm. Il calcolo non rilancia la ricerca DQS. Il JSON registra l'hash del file sorgente delle polilinee. [Deviazione adottata nello studio](DQS-PAIRED-DETOUR.md) · [Dati e UUID](dqs-neighbor-vias.json)

## Fanout da mantenere

La connettività KiCad conferma che ciascuna delle cinque sfere U2 raggiunge una singola via passante con un solo raccordo F.Cu da 0,100 mm e lungo 0,515388 mm. I gruppi remoti U1 rimangono fissi. Gli UUID del pad, della pista e della via di ogni gruppo locale sono nel JSON.

| Rete | Sfera e centro (mm) | Via esistente (mm) | UUID della via |
| --- | --- | --- | --- |
| DQ4_B | U4 · (28,000, 12,575) | (28,400, 12,250) | `b1c08b49-54db-4267-b902-9c080b700536` |
| DQ5_B | V4 · (28,000, 13,225) | (28,400, 12,900) | `8965c486-2c6a-4514-8720-8f056b39cb2e` |
| CS0N_B | R4 · (28,000, 11,275) | (28,400, 10,950) | `80dc1f40-649a-45be-95b7-6d5afe8ea6b4` |
| CKE0_B | P4 · (28,000, 10,625) | (28,400, 10,300) | `273fe446-3ea5-456e-a9f7-64675513c199` |
| CLKP_B | P8 · (31,200, 10,625) | (30,800, 10,300) | `55ea583d-0b7a-41fd-9bae-babd368ab1c4` |

## Ricerca congiunta e sensibilità

Per ogni net si esamina una griglia da 0,025 mm su ±1,500 mm per asse attorno alla via originale, con distanza centro sfera–centro via fra 0,300 e 2,400 mm. Il barilotto conserva 0,450/0,200 mm. Il raccordo conserva 0,100 mm su F.Cu e viene testato come retta, come due segmenti assiale/diagonale e, per tutti i siti del barilotto rimasti, come percorso a più svolte su griglia a otto direzioni lungo fino a 3,200 mm. Rame e fori fissi sono considerati su F.Cu, In2, In3 e B.Cu, con pad F.Cu e ingombro DQS proposto su In3. L'analisi calcola distanze fra segmenti e forme. Per pad non circolari usa anche il test della forma KiCad.

Il primo profilo applica margini da 0,200 mm verso rame estraneo, da 0,250 mm verso i fori e fra fori, con 0,0762 mm fra rame dei segnali DDR su F.Cu e 0,100 mm verso le sfere DDR. Sono soglie di screening della nuova geometria. Alcuni siti preesistenti hanno margini più stretti. Ad esempio, la via DQ4 è a 0,515388 mm dal centro di un land +1V1, contro 0,575 mm richiesti dal modello del primo profilo. Il secondo profilo consente di ripetere il margine già presente solo verso lo stesso oggetto e sulla stessa coppia di geometrie. Mantiene i margini pieni verso i nuovi ostacoli, comprese entrambe le tracce DQS. Serve come controllo di sensibilità della conclusione.

I conteggi sotto sono una stima favorevole alla ricollocazione. Tutti e cinque i vecchi fanout sono omessi dagli ostacoli consentiti durante la ricerca simultanea. I pad restano fissi e ciascun raccordo può toccare la propria sfera. In un tentativo isolato gli altri quattro fanout sarebbero ancora presenti e restringerebbero lo spazio.

| Rete | Siti esaminati per profilo | Primo profilo · siti via prima/dopo ingombro DQS | Margine esistente preservato · siti via prima/dopo ingombro DQS | Fanout completi in entrambi i profili |
| --- | ---: | ---: | ---: | ---: |
| DQ4_B | 14.096 | 2 / 0 | 31 / 0 | 0 |
| DQ5_B | 14.096 | 1 / 0 | 10 / 0 | 0 |
| CS0N_B | 14.096 | 0 / 0 | 3 / 0 | 0 |
| CKE0_B | 14.097 | 203 / 201 | 232 / 201 | 0 |
| CLKP_B | 14.097 | 20 / 20 | 46 / 20 | 0 |

## Ostacoli che delimitano il riassetto

- **DQ4_B e DQ5_B.** DQS0P assorbe tutti i siti che superano i controlli contro il rame fisso. Per DQ4, a (28,300, 12,700), l'unico ostacolo del sito è la traccia P e mancano 0,390836 mm al margine fra centri. Un sito più a est a (29,900, 12,225), valido per il passaggio DQS, manca di 0,050 mm contro la pista GND fra (29,500, 12,750) e (30,625, 12,750), UUID `b1e6389f-e30e-4003-a637-1616dedbfd58`. Il rail alla sfera adiacente occupa parte dell'area fra i due terminali.
- **CS0N_B.** Nessun sito passa i margini nuovi contro il solo rame fisso. Nel profilo a margine preesistente, i tre siti sono (28,400, 10,950), (28,375, 10,975) e (28,350, 11,000). DQS0N li esclude tutti. Nel terzo sito la distanza minima fra centri è 0,178885 mm contro 0,525 mm. Una possibile uscita in direzione opposta verso (28,175, 10,575) occupa il pad P4 di CKE0.
- **CKE0_B.** Il barilotto ha 201 siti compatibili con le due tracce In3, ma i percorsi da U2.P4 restano bloccati. Il migliore tentativo diretto o a una svolta, scegliendo prima meno ostacoli, arriva a (28,025, 9,025). Attraversa la pista GND fra (28,000, 9,875) e (28,870, 9,005), UUID `e35fb16f-0793-47a3-a948-9aa92b767a48`, e il margine della sfera GND a (28,000, 9,975).
- **CLKP_B.** Il barilotto ha 20 siti compatibili con le tracce DQS. Il raccordo più favorevole nel confronto a una svolta o diretto, verso (32,000, 9,050), si scontra con due piste GND, il pad adiacente e la via CLKN_B a (31,600, 10,300), UUID `334cb3ff-5cf3-4021-b174-12aa6f1f7eca`. Il ramo clock richiede la coppia P/N insieme, mantenendo assegnazione delle polarità e ripetendo il controllo dei ritardi.

## Conseguenza per la prova successiva

La deviazione U2 studiata resta un riferimento geometrico per la coppia. Prima di aprire CAD occorre riservare un'area con DQS, i due DQ, CS0N, CKE0 e la coppia CK. Verificare per primi i siti di DQ4/DQ5/CS0N, poi l'accesso frontale per CKE0 e CK. Il confronto identifica le piste e i ritorni da proteggere. Qualsiasi spostamento delle piste GND, del rail o del ramo CK richiede ripristino esplicito, ricarica, confronto dei gruppi connessi e nuova verifica dei piani In1/In4 dopo riempimento. Non è stato generato un nuovo antipad. La prova geometrica mantiene i piani salvati come riferimento, senza attribuire a un ripiazzamento non realizzato la copertura già misurata per DQS.

La conclusione vale per il passo, gli interassi, gli strati, le geometrie di via e la finestra provata. I pad B.Cu e le zone riempite non entrano nella ricerca dei nuovi siti; imporre questi ulteriori vincoli non può rendere validi i siti già esclusi. La validazione nativa di una futura combinazione richiede un nuovo candidato PCB.

## Riproduzione

Dalla root del worktree, KiCad 10.0.7 su macOS.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dqs_neighbor_vias.py" > "$scratch"
cmp "$scratch" "$d/dqs-neighbor-vias.json"
```

Zero collegamenti chiusi. Il checkpoint del PCB conserva il proprio hash.
