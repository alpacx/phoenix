# Ultimo ramo di EMMC_IO_1V8, da C6 a M4

Il PCB cumulativo `c0513473873a85960ce6a826ed7207bf9d0f3c769b495c7107fc4f03725bece5` riunisce i 16 pad di EMMC_IO_1V8. Da 181 a **179 aperture su 156 reti**. Padre ufficiale `layout-auto-181-377ef118.json` in `c66fb20ed9788778d97c5bd7778ccf62b0911a60`, SHA-256 manifest `e7a69862ea24ee11fd12a9568f24e627d16f67c1ea33404758ca0acf7d0eed14`. Per riprodurre le due tappe da root con TMPDIR impostata

    d=hardware/phoenix-g1/migration-rk3562/review/board-continuity
    bash "$d/replay-emmc-io-f14.sh"
    bash "$d/replay-emmc-io-c6.sh"

Il [primo passaggio](../emmc-io-f14/RAPPORTO.md) collega il SoC e lascia 180 aperture. Il secondo conserva le 133 modifiche precedenti e collega U8001.C6 a U8001.M4. La pista da 0,25 mm sul retro misura 0,585030 mm e quella da 0,35 mm su In2 misura 3,648181 mm. Il raccordo EMMC_3V3 tra E6 e J10 passa sul fronte, sempre da 0,25 mm. Il suo sviluppo planare complessivo si riduce di 0,739065 mm. Una via passante da 0,45/0,20 mm aggiunta per ciascuna alimentazione. Conservati tutti i pad, le impronte, il tracciato dello strobe e la DDR.

## Verifiche su copia ricaricata

KiCad 10.0.7 conferma 466, 465 e 464 gruppi sui 2.008 pad nelle tre fasi. Il taglio separato della via C6 o del primo tratto In2 ripristina i 465 gruppi intermedi. Sul PCB finale passano le 1.029 coppie del padre, le due nuove, 434 controlli locali e i quattro controlli aggiuntivi su copia col selettore USB. Le 121 firme DRC coincidono per tipo, gravità, UUID e posizione col padre ufficiale e con la tappa intermedia. Impostazioni, progetto, librerie e regole invariati.

Restano 301 vie comuni ai piani GND. Nel secondo passaggio nessuna via di segnale o alimentazione preesistente aumenta la distanza dal ritorno più vicino. La via dello strobe passa da 1,001 a 0,964 mm. Le nuove vie C6 ed E6 distano rispettivamente 1,574 e 0,709 mm dal ritorno. R8005.2 si collega a G5 ed E7 sul fronte con una biforcazione da 0,40 mm continua a 199 µm di erosione. I due rami sul retro tengono 149 µm. Il centro di E7 passa da 0,403 a 0,734 mm dalla via GND e C6 da 1,471 a 1,847 mm. I piani conservano un contorno ciascuno, con perdita di 0,776376 mm² su In1 e 0,776330 mm² su In4. Nessuna nuova scopertura fuori dagli antipad propri in questa tappa.

| Residuo minimo nominale | Tappa C6 | Catena |
|---|---:|---:|
| Pista verso rame estraneo | +9,017 µm | +3,864 µm |
| Pista verso foro estraneo | +84,017 µm | +5,999 µm |
| Foro verso land | +49,598 µm | +3,067 µm |
| Foro verso foro | +258,865 µm | +10,977 µm |
| Foro verso bordo del piano nell’antipad | +0,499 µm | +0,499 µm |
| Anello nominale oltre 100 µm | +25 µm | +25 µm |

I margini geometrici richiedono riscontro CAM. Restano da qualificare alimentazioni sotto carico, disaccoppiamento, ritorni e timing. Il bus dati eMMC resta incompleto.

[Manifest](manifest.json) · [Partizioni e tagli](verifica.json) · [DRC per oggetto](drc-delta.json) · [USB](selector.json) · [Gerber, fori, piani ed erosione](margini.json)
