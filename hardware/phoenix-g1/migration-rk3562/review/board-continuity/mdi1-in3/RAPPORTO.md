# MDI1 fra U22 e J2

Dal padre mdi1-varco ae1c8b7c915d1b502adac579ce6cf6c38d2b0d1b. Dalla radice con TMPDIR impostata eseguire

```bash
PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-mdi1-in3.sh
```

U22.5 raggiunge J2.P7 da B.Cu attraverso la PTH 0,45/0,20 mm a (74,12 / 26,53) e In3. EXP_I2C_SDA aggira la via a est e rientra prima di SHIELD1. MDI1 P compensato sul retro. Tutte le nuove piste sono larghe 0,20 mm. La ricarica conferma la sola fusione prevista, 1015 coppie precedenti e una nuova, 1220 controlli e quattro USB. Restano 194 aperture su 167 reti. Nessuna variazione delle 121 firme per oggetto. Regole, progetto e tabella delle librerie invariati. Hash in verifica.json.

Residui minimi in µm sulle piste modificate rispetto ai 200 di rame e 250 verso foro estraneo.

| Rete | Rame | Foro |
|---|---:|---:|
| MDI1 N | 13,630 | 117,419 |
| MDI1 P | 20 | 450 |
| EXP_I2C_SDA | 5,761 | 107,540 |

Resta il margine nullo sul lancio P ereditato. Anello verso rame 21,269 µm residui, foro verso rame estraneo e land 96,269 µm residui. La prima via a (73,94 / 25,89) toglieva riferimento a U22.5. Nella posa finale tutti i pad di U22, U23 e C2002 restano coperti. La perdita di 0,572058 mm² su ciascun piano interessa solo il nuovo ramo al suo antipad. B.Cu e In3 condividono In4. Via comune di massa più vicina a 2,496 mm, nessuna distanza precedente peggiora.

MDI1 P 11,171270 mm e N 10,828038 mm, scarto planare 0,343232 mm escluso il barilotto. EXP_I2C_SDA passa da 95,979745 a 96,233675 mm. Restano i rami lato PHY, la verifica di skew elettrico, impedenza, accoppiamento, protezione ESD e tolleranze CAM.
