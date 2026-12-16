# Ponte di massa C24–C25 con uscita a ovest di B20

Il [PCB](phy-joint.kicad_pcb) ricaricato in KiCad 10.0.7 passa da 93 a **92 aperture su 86 reti**. La sola nuova unione è U1.C24–U1.C25. DQ0_B rimane aperta verso U2.AA2. Il [manifest](manifest.json) riporta 1.118 coppie verificate.

| Riferimento | Identificatore |
|---|---|
| origin/hardware dal registro | 8aa5303a8789d155621ac983de0dcd5b9b6a2be0 |
| layout-auto-93-c59c101b.json | 10eb686e974ce45a4ec86c3b98405c7e204742b5bd847092e9ea9bd7877d339e |
| d2-fila-libera | c59c101b7ba36f2677eb116344230cf9729e4f26c29d749e937f4fafc046db71 |
| Candidato | fe8e321ea5a1bd84206d71d325cb0ad5c6c4bf9f869e1e27a9473c426adc56c5 |
| [Con selettore](selector.json) | 321af69dae8de77b04fde30e22a8085a42d475a7861af448960d9cdb9f2f1cfe |

## Rame e componenti

Il segmento 625fd6d7 da 200 µm sul fronte di U1 va da (48,048 · 14,500) a (48,452 · 14,500) mm. Il suo taglio ripristina i gruppi del padre. Le [azioni](actions.json) modificano 136 piste, otto vie e due passivi. Si aggiungono 17 piste e una PTH 450/200 µm. Il [percorso](route.json) identifica suddivisioni, tagli e controlli locali.

- I 37 segmenti da U1.B22 passano a ovest di B20. La nuova PTH d0f04d21 a (45,291 · 13,063) mm porta DQ0_B da F.Cu a In3.Cu. Otto segmenti interni raggiungono dcc7a183 a (48 · 15) mm. La via preesistente mantiene posizione, net, foro e sei anelli. Il contatto unico passa da F.Cu a In3.Cu. La via 69cc9a27 di U2.AA2 resta ferma con il suo tratto F.Cu. Su ciascuna estremità KiCad trova un solo pad. Nessuna risoluzione di via_dangling dichiarata.
- Riposizionati su B.Cu C8002 da (45,500 · 11,000) a (45,540 · 10,900) mm e R8001 da (45,200 · 12,200) a (45,282 · 11,840) mm. Orientamenti invariati e 20 µm fra i rispettivi courtyard. La via 8574f52a di EMMC_D0 conserva il contatto su In2.Cu e B.Cu e raggiunge tutti e tre i pad.
- Sul fronte, quattro tratti di EMMC_CLK diventano sei tra due estremi fissi. La larghezza resta di 200 µm, la lunghezza totale di 26,356226 mm alla risoluzione del budget. Scarto locale inferiore a 1 nm. La deviazione massima in questo tratto scende da 56,405° a 42,968°. Restano invariati finestra M6, accesso posteriore e via 27b0e44d.
- Rimangono tutti i 349 ritorni comuni a In1 e In4. Nessuna delle 660 distanze precedenti peggiora. La cucitura 16a61bc1 passa da (46,525 · 12,896) a (46,563 · 12,975) mm. Raggiunge 597 pad di massa e mantiene entrambi i contatti di piano. La via principale di A16, 54a13c8e, resta ferma e diventa il ritorno più vicino di 6154642e. Verificati singolarmente gli 11 ritorni che usavano queste due vie. Il [nuovo ritorno](return.json) di DQ0_B misura 1,275040 mm verso 16a61bc1, con 524,960 µm residui sul limite di 1,80 mm.

## Verifiche e margini

- [Continuità](verifica.json) sui 2.008 pad, da 378 a 377 gruppi. Le 1.117 coppie del padre, la nuova unione e 2.261 controlli locali e di banco passano sia sulla copia sia col selettore, insieme alle quattro coppie USB. [Recuperi](continuita.json) con CS0 confermata e 12 delle 14 unioni di dq5-dm. Restano B1–E11 e B2–F11 presso G9.
- [Delta per oggetto](drc-delta.json) con gli stessi 72 avvisi via_dangling per tipo, gravità, UUID, posizione e molteplicità. Zero errori, firme aggiunte, rimosse o spostate. Il selettore conserva le firme del candidato. Identico il delta degli oggetti USB rispetto alla sovrapposizione sul padre. Progetto, regole e librerie invariati.
- [Interruzioni](local.json) con 3.576 insiemi distinti ereditati, 144 prove sugli oggetti ritoccati e 13 sui tratti aggiunti o suddivisi. La rimozione della nuova via o di ciascun segmento interno di DQ0_B separa dcc7a183 dal pad B22 senza cambiare la partizione dei pad. Verificate le 12 cuciture indipendenti e [4.545 prove di sezione](sections.json).
- [Piani](projection.json) con 4.383 proiezioni uguali nelle due configurazioni, nessuna nuova lacuna su USB_TX1_N. Dopo la correzione di A1_B nessuna area scoperta oltre gli antipad propri sui tratti modificati e nessuna nuova perdita sugli altri.
- [Riserve](guard.json) con distanze minime in mm di 6,073924 da G9, 6,291001 da T9, 30,575485 da AON West e 3,983455 oltre il vincolo al foro a (53 · 4) mm. Preservati gli oggetti riservati e verificate le maggiorazioni future dei rail.
- [Rame e CAM](cam.json) su 153 piste, nove vie e quattro pad, compresi Gerber ed Excellon. Residui minimi in µm di 0,580380 pista–rame, 0,675074 pista–foro, 0,499396 foro–rame, 125,841992 foro–foro, 6 foro–land, 0,499747 anello–rame, 0,678254 pad–rame e 25 sull’anello minimo. I valori sotto il micrometro sono geometrici nominali.

| Rete | Variazione in µm | Residuo di crescita in µm |
|---|---:|---:|
| GND | −16,982 | 69,373 |
| +1V8_SYS | +21,989 | 688,195 |
| EMMC_D0 | −226,416 | 403,279 |
| EMMC_IO_1V8 | −337,368 | 354,423 |
| EXP_GPIO1 | −159,767 | 1.504,514 |

I [margini ereditati](budget.json) restano non negativi. Il ponte NPU resta di 30,345105 mm con 54,895 µm residui sul limite di 30,4 mm. DQ15_B conserva 22,380 µm sul limite di 31,5 mm e DQ5_A 70,218 µm sul ritorno di 1,80 mm.

Nei [percorsi misurati](electrical.json) la lunghezza complessiva dei due tronconi aperti di DQ0_B passa da 2,636374 a 7,077304 mm esclusi i barilotti. Le riduzioni in µm sulle altre DDR ritoccate sono 90,506 su A0_B, 2,000 su A1_B, 109,753 su DQ1_B, 68,748 su DQ2_B, 2,765 su CS0N_A e 0,209 su DM0_A. Deviazione angolare massima DDR inferiore a 44,649°. Restano da qualificare processo di fabbricazione, ritardi, skew e integrità del segnale.

## Riproduzione

Dalla radice del worktree, con TMPDIR e runtime KiCad del server disponibili, eseguire

```bash
export PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo"
bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-c24-varco-b20.sh
```

Il replay ricostruisce il PCB su copia dal commit indicato, confronta file CAD ed evidenze e rigenera il DRC del padre e delle due configurazioni. I riferimenti storici recuperano le dipendenze del controllo.
