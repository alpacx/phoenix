# DQ2-first · uscita nord e deviazione selettiva EXP_GPIO1

La prova assegna prima un sito a DQ2_A a nord della posizione corrente, poi prova contemporaneamente DQ1_A e DM0_A con vie standard. Confronta il tratto EXP_GPIO1 su In2 intatto e la sua omissione virtuale. Per ciascuna configurazione di interesse verifica se EXP può essere ripristinata con gli stessi estremi e senza cambiare strato.

Il calcolo parte da PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La via attuale di DQ2_A è a (39,900, 13,350) mm. Per la nuova ricerca si considera un sito verso nord se ha Y ≤ 13,100 mm. Le sfere A8, B8 e B7, il fanout remoto U2, GND e i rail restano fissi. [Studio precedente DQ1/DQ2/DM0](DQ1-U1-FANOUT-RESTORE.md) · [Dati e UUID](dq2-first-north.json)

## Margini e ripristino del ramo di espansione

Le tre vie segnale conservano Ø 0,450/0,200 mm. I fanout F.Cu mantengono 0,0762 mm e vengono cercati a passo 0,025 mm su ±1,800 mm per asse. Lo screening conserva 0,0762 mm fra rame dei segnali DDR su F.Cu, 0,200 mm verso gli altri oggetti e verso il rame interno e 0,250 mm dai fori e fra fori. Le geometrie originali di DQ2 e DM possono trasferire un margine preesistente soltanto verso lo stesso oggetto. Per verificare la coesistenza dei nuovi lanci si usano distanze esatte via–via, via–pista opposta e pista–pista.

EXP_GPIO1 corre da (38,875, 12,450) a (47,700, 12,450) mm su In2, a larghezza 0,200 mm, UUID `58877b57-bd40-4857-90e0-ca1e703fd44f`. Nel test di ripristino il raccordo sostituisce solo (38,875, 12,450)–(42,250, 12,450) mm. La coda fino a x = 47,700 resta alla coordinata originale. Le prove a nord e a sud conservano larghezza, strato, estremi e margini da 0,200 mm verso rame estraneo e 0,250 mm dai fori. In1 è il riferimento del ramo EXP su In2.

## Configurazione congiunta con la deviazione EXP

| Geometria EXP | Siti DQ2 verso nord | Siti DQ1 / DQ2 / DM0 individuali | Coppie di siti DQ2–DQ1 compatibili | Terne DQ2–DQ1–DM0 compatibili |
| --- | ---: | ---: | ---: | ---: |
| Inalterata | 88 | 56 / 208 / 62 | 0 | 0 |
| Omissione selettiva virtuale | 877 | 626 / 997 / 585 | 141.422 | 338.418 |

Il calcolo confronta i raccordi frontali con ciascun barilotto standard, poi misura distanze via–via, via–pista opposta e pista–pista tra le tre uscite. Le terne in tabella precedono il ripristino di EXP. La selezione successiva testa le quattro terne con minore spostamento fra le migliori di ciascuna coppia di siti DQ2/DQ1. **Tre su quattro** danno un ripristino EXP verso nord conservando il riferimento In1 alla mezzeria. Nessuna delle quattro passa dal lato sud.

| Segnale nella terna di minore spostamento | Sfera U1 | Nuova via standard (mm) | Lunghezza del raccordo F.Cu |
| --- | --- | --- | ---: |
| DQ2_A | A8 | (40,975, 12,475) | 1,428858 mm |
| DQ1_A | B8 | (39,900, 13,000) | 1,165685 mm |
| DM0_A | B7 | (39,375, 12,750) | 1,301777 mm |

Il ripristino EXP della stessa terna su In2 segue (38,875, 12,450) → (39,175, 12,250) → (40,825, 11,950) → (41,175, 11,950) → (42,250, 12,450) → (47,700, 12,450) mm. Il rame da 0,200 mm misura **9,023197 mm** contro 8,825000 mm prima della deviazione. Il nuovo tratto mantiene copertura In1 alla mezzeria nel riempimento salvato. Anche nella configurazione di ripristino che accorcia maggiormente EXP fra le tre riuscite, la lunghezza rimane 9,005564 mm e la proiezione In1 conserva la copertura campionata.

## Controllo dell'accesso In3 DM0 e margini residui

Nelle tre terne con ripristino EXP, la nuova via DM0 raggiunge il punto (34,200, 12,050) mm del raccordo pubblicato. Il percorso In3 è (39,375, 12,750) → (38,825, 12,425) → (34,200, 12,050) mm. Misura **5,279024 mm**, rispetto ai 5,763773 mm del ramo U1 precedente. La nuova mezzeria dispone di In4 per tutta la tratta campionata sul riempimento precedente. Il gap verso la coppia DQS riservata è **0,200000 mm**. Questo cambia l'accesso locale DM presso U1. L'altro capo verso U2 resta aperto. [Raccordo DM U1 precedente](DM0-U1-ACCESS.md) · [Blocco DM presso U2](DM0-U2-CA1.md)

| Vincolo sulla terna di minore spostamento | Distanza misurata | Soglia usata |
| --- | ---: | ---: |
| Via DQ2 verso mezzeria del raccordo DQ1 | 0,388909 mm | 0,388100 mm |
| Centri delle vie DQ1 e DM0 | 0,581485 mm | 0,575000 mm |
| Rame EXP verso rame della via DQ2 | 0,200000 mm | 0,200000 mm |
| Foro DQ2 verso bordo rame EXP | 0,325000 mm | 0,250000 mm |
| Gap minimo fra le tracce F.Cu delle tre uscite | 0,170021 mm | 0,076200 mm |

La riserva via DQ2–pista DQ1 è di 0,000809 mm e il rame EXP è esattamente sul margine da 0,200 mm. Il raccordo DM su In3 si avvicina al ramo EXP su In2 fino a **0,003913 mm in proiezione XY**. Sono motivi misurati per verificare tolleranze, nuovi antipad, return path e accoppiamento fra strati prima di adottare il candidato. Il percorso DM In3 usa la soglia sperimentale DDR già adottata nello studio U1; rail, GND e fori mantengono i margini più larghi.

Per una futura prova CAD, mantenere il lock U1 e gli oggetti effettivi fino a quando il candidato può essere realizzato su copia dedicata. Verificare insieme le tre connessioni sfera–via e il ripristino EXP fra i due estremi del tratto. Poi ricaricare il PCB, riempire i piani e verificare DRC, continuità, rame/fori/maschera, transizione del nuovo DM0 e riferimenti In1/In4. La misura di proiezione attuale e le coordinate non sono una realizzazione CAD né un esito di fabbricabilità.

## Controllo indipendente · DQ2 fra le vie originali

A geometria originale, è stata provata DQ2_A fra le vie standard U2 (26,800, 5,100) e U1 (39,900, 13,350) mm. Lo screening usa 0,200 mm dal rame e 0,250 mm dai fori in entrambi i casi.

| Strato | Ultimo punto raggiungibile più vicino a U1 | Residuo | Ostacoli della corda residua |
| --- | --- | ---: | --- |
| In2 | (32,900, 15,300) mm | 7,266533 mm | +3V3_IO, EXP_GPIO1, eMMC e fanout SoC |
| In3 | (27,125, 5,325) mm | 15,086459 mm | +1V1_LPDDR4, GND e vie DDR lato memoria |

In2 permette a DQ2 di avanzare più vicino a U1, ma la stessa via passante attraverserebbe comunque l'ingombro su In2. Il confronto non trova una tratta completa né un nuovo riferimento da qualificare.

## Riproduzione

Dalla root del worktree, KiCad 10.0.7 su macOS con NumPy nel Python di KiCad.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dq2_first_north.py" > "$scratch"
cmp "$scratch" "$d/dq2-first-north.json"
```

Zero collegamenti chiusi. Il checkpoint del PCB conserva il proprio hash.
