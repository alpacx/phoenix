PRONTO  
TP3.1–C1203.1, TP4.1–C1304.1 e TP6.1–U25.22 sono continue sul checkpoint LCSC. Simulati 1.123 tagli singoli e verificati 19 campioni in KiCad con ripristino dopo ogni prova. Zero unioni di routing chiuse.

| Ramo | Coppia originale | Con contatti alternativi | Diametro utile minimo della coppia originale |
|---|---:|---:|---:|
| +5V_MAIN | 7/32 | 9/32 | 0,558 mm |
| +3V3_SYS | 11/39 | 15/39 | 0,296 mm |
| +3V3_IO | 23/370 | 33/370 | 0,498 mm |

Le coppie originali rilevano **41/41 guasti che separano i capi**, con **zero contatti aggiuntivi** per questo obiettivo. Su +3V3_IO risultano tre isole preesistenti e un taglio di via che lascia sei primitive senza accesso di sonda.

La replica su una seconda copia privata ha prodotto lo stesso JSON byte per byte. Il DRC ha riprodotto 121 segnalazioni e 289 aperture preesistenti. I diametri sono geometrici nominali e la capacità della macchina resta da verificare. PCB adottato, registro e lock sono intatti. La consegna è locale, senza commit o push.

- [Rapporto e istruzioni di riproduzione](/home/francesco/.local/state/phoenix-queue/jobs/feature/dfm-lcsc-rail-flying-probe/hardware/phoenix-g1/migration-rk3562/review/dfm-lcsc-rail-flying-probe/README.md)
- [Tagli per UUID, XY e strato, contatti e coperture](/home/francesco/.local/state/phoenix-queue/jobs/feature/dfm-lcsc-rail-flying-probe/hardware/phoenix-g1/migration-rk3562/review/dfm-lcsc-rail-flying-probe/audit.json)