# Compatibilità CHASSIS-P10 con PHY_CFG_EXT

Il replay produce lo stesso SHA-256 del coupon pubblicato `7d997ef992278bea65184404c62c781164b73146ec4f90c9f4bf5aaa6c5c1cee` dal checkpoint adottato `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La sola aggiunta al rame è il segmento frontale CHASSIS da 0,40 mm fra J2.P10 e J2.SHIELD0. J2.SHIELD1 resta isolata. La prova di rimozione in memoria del segmento riapre P10–SHIELD0.

| Coppia di PCB controllata | Firme DRC | Aperture | Archi di apertura aggiunti / rimossi |
| --- | ---: | ---: | ---: |
| Padre e coupon pubblicato | 121 identiche | 289 → 288 | 30 / 31 |
| Padre e coupon rifillati separatamente | 121 identiche | 289 → 288 | 6 / 7 |
| Padre e coupon combinati col selettore USB | 121 identiche | 289 → 288 | 58 / 59 |

Le firme confrontano tipo, severità, UUID e coordinate. I numeri degli archi minimi differiscono dal replay Linux pubblicato. Il confronto delle partizioni trova una sola fusione, P10–SHIELD0, sia sui PCB ricaricati sia sui combinati USB. Il candidato conserva le 917 coppie ereditate, verifica la nuova coppia e conserva le quattro coppie del selettore.

La verifica indipendente sulle forme KiCad misura 0,12512 mm² di sovrapposizione conservativa della nuova pista con l'anello P10 e 0,09228 mm² con l'anello SHIELD0, esclusi i fori. La pista misura 9,652 quadrati nominali lungo l'asse. L'intero rame aggiunto ricade nel courtyard J2. Il bordo PCB dista almeno 12,060 mm dal nuovo rame. La riserva meccanica più vicina è H8102 a 8,920 mm.

L'intersezione esatta della pista con GND proiettato misura 0,651001 mm² su ciascuno dei piani In1 e In4. Nel confronto padre–coupon, entrambi i piani hanno perdita e guadagno poligonale nulli, anche dopo il riempimento diretto di entrambi i PCB. Rimane quindi una sovrapposizione fra strati. L'isolamento conduttivo nel CAD, il DRC e il margine meccanico bidimensionale lasciano da qualificare il comportamento EMC, ESD, surge e del contenitore.

## Riproduzione

Usare `screen_p10.py` e la procedura di replay del lotto sorgente `review/gnd-chassis-p10`. Questo controllo ha usato il CLI KiCad 10.0.7 su macOS e un adattamento in scratch per `itertools.pairwise` e `Counter.total` nell'interprete Python 3.9. Le entrate erano i PCB padre e coupon e le tabelle libreria del padre risolte rispetto alla directory originale. Le copie USB sono state scritte e riaperte con i due flag interni di `verify_layout_delta.py`. Il checkpoint temporaneo candidato includeva anche la coppia P10–SHIELD0.

Per ripetere il controllo geometrico dalla radice del worktree, passare al Python di KiCad le due copie:

```sh
export PYTHONPATH="$PWD/hardware/phoenix-g1/tools"
R=hardware/phoenix-g1/migration-rk3562/review/chassis-p10-compatibility
"$K" -B "$R/geometry.py" "$before" "$after"
```

Per ripetere la verifica dopo refill, riempire ciascuna copia con `pcbnew.ZONE_FILLER` in un processo distinto, salvare e rieseguire la verifica geometrica e il DRC. Il coupon e il checkpoint usati come sorgenti restano invariati.
