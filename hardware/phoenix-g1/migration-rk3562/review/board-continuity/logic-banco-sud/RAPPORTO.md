# VDD_LOGIC da 1J10 al banco C1615 e C1613

Il nuovo ramo posteriore da 0,30 mm misura 10,116990 mm fra la via in (44,55 20,35) e C1615.1. Raggiunge anche C1613.1. Il tratto da U1.1J10 alla via passa da 0,20 a 0,50 mm. Sulla rete restano separati il banco C1610/C1611/C1612/C1614 e l’uscita di L401.

Padre `layout-auto-179-c0513473.json` in `cc3725631932594772d047b7fc95c41c3ea74ed9`. SHA-256 manifest `4ed7331818c972c22f6c70a140b0451d17c51b2dff86ee2bab2345ca03eef99e`. PCB `7c7531770cbf8f0139d9b4e0ab01e135e22e215eb037f8b5b46f4e8ac871efd4`. Replay isolato dalla root con TMPDIR impostata

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-logic-banco-sud.sh

KiCad 10.0.7, refill e ricarica. Da 179 a **178 aperture su 156 reti**. Unica fusione su 2.008 pad, da 464 a 463 gruppi. Tre tagli distinti del raccordo ripristinano ciascuno la partizione precedente. Superate 1.031 coppie pregresse, quella nuova, 456 controlli locali e quattro controlli aggiuntivi sul selettore USB. Identiche le 121 firme per tipo, gravità, UUID e posizione, il progetto, le regole, le librerie e le impostazioni DRC.

## Ritorni e disposizione

La dorsale CPU conserva 0,80 mm e il tratto riposato misura 4,491 mm. Passa la prova di erosione a 399 µm, contro 149 µm sul nuovo ramo LOGIC e 249 µm sull’uscita frontale. C1601, C1621, C1625 e TP1 restano su B.Cu. La via GND da 0,45/0,20 mm comune a R5 e R6 del SoC passa a (41,355 24,755). Conservate tutte le 301 vie comuni ai piani. Zero guadagno e perdita di superficie nei poligoni In1 e In4. Nessuna scopertura del rame variato fuori dagli antipad propri. Per le vie di alimentazione e segnale la distanza dal ritorno più vicino non aumenta. Dal land GND di C1621 cresce da 0,543 a 0,579 mm, scende a 1,319 per C1601, 0,614 per C1625 e 0,795 per TP1.

Il pull-up R2103 da 47 kΩ passa sul retro vicino a J3. Il raccordo CS0 da 0,20 mm misura 0,830 mm. Il ramo del pull-up da +3V3_PMU misura 13,716 mm e mantiene 0,35 mm. Lo sviluppo totale della rete cresce di 8,013 mm. Controllare in qualifica il bias remoto, l’accesso a TP1, i ritorni, le cadute sotto carico e l’efficacia del banco di disaccoppiamento.

| Margine minimo sul rame o sui fori modificati | Residuo |
|---|---:|
| Pista verso rame estraneo, LOGIC verso I²C | +10,954 µm |
| PMU verso ADDON_DVDT | +13,988 µm |
| Pista verso foro estraneo | +85,954 µm |
| Land verso rame estraneo | +26,114 µm |
| Land verso foro | +35,565 µm |
| Foro spostato verso rame estraneo | +43,339 µm |
| Foro verso foro | +45,025 µm |
| Anello nominale oltre 100 µm | +25 µm |
| Tra courtyard TP1 e C1626 | 79,586 µm |
| Dal cerchio circoscritto alla riserva meccanica H8102 | 106,626 µm |

Le distanze sono nominali. Tolleranze CAM e funzionamento elettrico restano da qualificare.

[Manifest](manifest.json) · [Controlli e tagli](verifica.json) · [DRC per oggetto](drc-delta.json) · [USB](selector.json) · [Gerber e margini](margini.json)
