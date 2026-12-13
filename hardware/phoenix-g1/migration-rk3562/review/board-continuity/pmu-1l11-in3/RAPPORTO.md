# +3V3_PMU fra U1.1L11 e C1626

Uniti 1L11 e 1L12 del SoC al gruppo di undici pad che include C1625, C1626 e R2103. Resta separato U4.31. Il percorso usa due nuove PTH da 0,45/0,20 mm in (45,296 21,728) e (40,62 27,47). Larghezza 0,35 mm per 7,655 mm su In3 e 0,753 mm sul retro verso C1626. Il foro di arrivo tocca anche la pista preesistente da 0,25 mm del banco.

Registro `ef76befb164bc0b6f482ff4fa642cbc5b3313e9a`, manifest `layout-auto-173-b8d1e09d.json` SHA-256 `6f15ee670c186f1d4cd663603edc4f6918894943966ef7a6a0f8a21fbb6d6299`. Padre `b8d1e09d51426dafd04949707d6a295b01c4def577fb23d39ea4036213d1651c`. Candidato `5af9cf2a72b315397208c8ce28a49d07208170246a6b336b802147479e54a162`. Dalla root con TMPDIR impostata e il registro in PHOENIX_REGISTRY

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-pmu-1l11-in3.sh

## Verifica su copia ricaricata

KiCad 10.0.7, refill e DRC nativo. **172 aperture su 153 reti**. Un solo accorpamento su 2.008 pad, da 458 a 457 gruppi, confermato da quattro tagli indipendenti. Passano le 1.037 coppie pregresse, la nuova, 597 controlli locali e quattro controlli USB aggiuntivi. Invariate le 121 firme via_dangling per UUID, posizione, tipo e gravità, anche sovrapponendo il selettore USB. Impostazioni, progetto, librerie e regole invariati.

- C1629 ruota a 45°, C1643 a 188°. VDDA_0V9 si accorcia di 0,297 mm e VDDA0V9_PMU di 0,384. PMIC_SDA si allunga di 0,619 mm conservando 0,20 mm di larghezza. Su In2 l’innesto di +1V1_LPDDR4 si allunga di 0,103 mm con larghezze 1,40 e 0,90 mm. I rami paralleli mantengono le erosioni indipendenti di 239 e 469 µm. Segnali DDR, USB e zona di U2 invariati.
- Il raccordo di massa sul retro aggira la via del SoC. Il nuovo tratto da 0,72 mm è lungo 2,233 mm e raggiunge la PTH di ritorno con 0,237 mm a 0,56 mm. Sostituisce un tratto diretto da 0,85 e i raccordi sovrapposti. Il percorso comune ai quattro condensatori conserva 279 µm di erosione. Per +3V3_PMU sono 107 µm sul fronte e 174 µm su In3 e retro.
- I due piani restano ciascuno in un poligono di massa con le stesse 302 vie comuni. I nuovi antipad tolgono 0,79585 mm² per piano. L'unico rame interessato è della stessa rete, entro i propri antipad. Tutti i tratti e land modificati restano riferiti fuori dagli antipad propri. Distanze delle due nuove vie dalla massa comune più vicina 0,658 e 0,809 mm. Nessun aumento sulle vie precedenti.
- Margini minimi residui su sei Gerber ed Excellon in µm oltre i limiti applicabili. Pista–rame 8,532, pista–foro 8,575, land–rame 8,375, land–foro 7,467, anello–rame 8,335, foro–foro 208,335 e foro–rame 0,499 sui piani riempiti. Minimo radiale 125 e distanza minima tra courtyard 30,032. Da valutare tolleranze CAM, montaggio, carico e caduta sul ramo, transitori e ritorni ad alta frequenza sullo stackup reale. Nessuna qualifica per la produzione.
