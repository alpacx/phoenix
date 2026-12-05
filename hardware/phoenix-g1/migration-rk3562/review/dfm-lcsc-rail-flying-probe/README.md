# DFM-LCSC-RAIL-FLYING-PROBE

Le tre coppie sono continue sul checkpoint LCSC prima delle simulazioni. I sei pad bastano per rilevare tutte le 41 interruzioni singole che separano i capi rispettivi. Servono **zero contatti aggiuntivi** per questo obiettivo. L'audit è in sola lettura e chiude **0 unioni di routing**.

| Rail e coppia | Tagli rilevati sul ramo | Tagli che separano i capi rilevati | Con contatti alternativi sul ramo | Diametro utile minimo della coppia |
|---|---:|---:|---:|---:|
| +5V_MAIN · TP3.1–C1203.1 | 7/32 | 7/7 | 9/32 | 0,558 mm |
| +3V3_SYS · TP4.1–C1304.1 | 11/39 | 11/11 | 15/39 | 0,296302 mm |
| +3V3_IO · TP6.1–U25.22 | 23/370 | 23/23 | 33/370 | 0,498 mm |

Il denominatore del ramo conta le primitive su almeno un percorso semplice fra i due pad nel grafo a sei strati. In 25/32, 28/39 e 347/370 casi rispettivamente sopravvive un percorso tra i capi, compreso il rame sovrapposto in parallelo. Le coppie alternative vedono una parte di questi guasti perché misurano verso derivazioni separate. Nel modello con sola perdita del collegamento verticale di una via e anelli conservati, separano i capi rispettivamente 1, 1 e 2 vie. Sono le stesse vie che separano i capi con la rimozione dell'intera via.

| Rail | Tutte le primitive nell'isola dei capi | Copertura di continuità con test ancorati al TP originale | Contatti aggiuntivi minimi con questo schema | Diametro minimo fra le coppie proposte |
|---|---:|---:|---:|---:|
| +5V_MAIN | 274 | 59/274 | 11 | 0,196286 mm |
| +3V3_SYS | 226 | 109/226 | 23 | 0,148 mm |
| +3V3_IO | 612 | 124/612 | 20 | 0,148 mm |

Per +3V3_IO ci sono tre isole già aperte verso TP6.1. Una contiene U1.1K3, U1.1L3, U1.1L5 e U1.1M4. Una contiene U1.1G15, U1.1H14 e U1.1M14. L'ultima è C1638.1. I guasti ulteriori nelle due isole U1 sono misurabili con altri contatti della stessa isola e figurano nella copertura dell'intera rete, 135/623. Il taglio della via +3V3_IO `72bdf5f0-5f43-4f64-865e-31757705e544` a (69,800, 5,850) mm lascia sei primitive senza accesso di sonda e senza pad. La continuità fra i capi e fra gli altri contatti superstiti rimane.

Il centro utile di TP4.1 sul retro è (55,716412, 38,775162) mm. Il foro PTH occupa il centro nominale (55,500, 38,500) mm. TP3.1 e TP6.1 usano il centro nominale sul retro. C1203.1 e C1304.1 sono sul fronte, U25.22 sul retro. Le prime due coppie richiedono quindi accesso alle due facce. I diametri sono limiti geometrici nominali per dischi interamente appoggiati su rame esposto, calcolati con ricerca a griglia e arrotondamento conservativo. Restano da verificare registrazione, dimensioni e corsa della punta, finitura, capacità a due facce e ripetibilità sulla macchina del fabbricante.

## Evidenze

- [audit.json](audit.json) elenca tutti i 1.123 tagli, con UUID, XY, strati, geometria, osservabilità e isole senza contatto. `on_terminal_path` delimita il ramo. `detected_by_original_pair` identifica la copertura della coppia prenotata. `detectable_by_any_continuity_pair` identifica i tagli osservabili tra punti già continui. `proposed_pairs` include faccia, XY, diametro utile della coppia e UUID rilevati. Il diametro utile di una coppia è il minore dei due.
- Il grafo interseca le forme di rame sullo stesso strato dopo aver sottratto i fori e collega gli strati tramite le metallizzazioni. Le due zone riempite sono GND su In1 e In4. Le aperture sono lette direttamente dai Gerber F.Mask e B.Mask. Il modello richiede un disco su rame sopravvissuto e misura aperture a una primitiva per volta. Per le vie confronta la perdita completa della primitiva con la perdita della sola metallizzazione verticale. Tagli parziali di pista, variazioni resistive e guasti simultanei sono fuori dal modello.
- KiCad 10.0.7 conferma le partizioni dei pad prima dei tagli e in 19 rimozioni a campione, scelte per tipo di primitiva ed effetto. Ogni campione viene ripristinato e ricontrollato prima del successivo. Il DRC nativo riproduce 121 firme e 289 aperture preesistenti, con lo stesso conteggio per rete. Verificate 917 coppie del manifest, 743 fori PTH e 7 NPTH.
- Il registro e il lock del lotto indicano il padre Git `dfdd191c74d1190a80d58e622534e21de0569243`. Manifest LCSC SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`, PCB LCSC `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`, PCB precedente `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. Gli hash del progetto e delle regole sono nel risultato. PCB adottato, registro e lock sono rimasti intatti.

## Riproduzione

Dalla radice del repository, con il CLI e il Python di KiCad 10.0.7. Impostare `kicad_python` al percorso del Python che importa `pcbnew`.

```sh
review=hardware/phoenix-g1/migration-rk3562/review/dfm-lcsc-rail-flying-probe
work=$(mktemp -d)
python3 "$review/prepare.py" "$work"
kicad-cli pcb drc --format json -o "$work/drc.json" "$work/phy-joint.kicad_pcb"
kicad-cli pcb export gerbers -l F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,Edge.Cuts \
  -o "$work/cam/" "$work/phy-joint.kicad_pcb"
kicad-cli pcb export drill --excellon-separate-th --excellon-zeros-format decimal \
  -o "$work/cam/" "$work/phy-joint.kicad_pcb"
"$kicad_python" "$work/audit.py" "$work" > "$work/audit.json"
cmp "$work/audit.json" "$review/audit.json"
```
