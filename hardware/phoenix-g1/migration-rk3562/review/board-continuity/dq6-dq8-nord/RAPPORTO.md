# DQ6_A da U2.C4 a U1.A6 con deviazione DQ8_A

**Una nuova unione, da 114 a 113 aperture su 103 reti.** DQ6_A passa fra le file di U8001 dopo aver attraversato In3 e In2. DQ8_A lascia il canale fra le colonne 13 e 14 per passare a est della eMMC e del suo clock. Conservati tutti gli oggetti precedenti. Cambiano nove segmenti e la transizione già funzionante di DQ8_A, lontana dai marker DRC. I due lanci anteriori per ciascuna rete e tutti i passivi restano fissi.

## Riproduzione

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server, eseguire

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq6-dq8-nord.sh

| Input o risultato | Commit o SHA-256 |
|---|---|
| origin/hardware alla lettura del README | 918d3daec3738d01fb2451fd1c73d242f49df8e3 |
| layout-auto-114-eb587804.json | 788cd3fc1ffe359be384d2460234ccc0d876c65a50aee8a2b1762a0880e4ff59 |
| Padre dq8-fila-g | eb58780479da675cef9e8f4bf564bf66789f09629112fa61531d3396ac4995de |
| [Azioni in µm](actions.json) | 7a3f7c97a1bc30e9b96087e3fc19075fdea8b33d837ab73acdee7d0449abc6dd |
| [PCB](phy-joint.kicad_pcb) | f4b68305c3473d0c18445ae85cae1f9d1af2d78a5b1eb87860cfe6ff9293a58b |
| [Copia USB](selector.json) | 545c71faf9803e2ac80fca1724ab74cc3a427b0bfd6c54acc05eb38d763525eb |

Il [replay](../replay-dq6-dq8-nord.sh) estrae dal registro il padre, i moduli storici e le librerie del progetto, ricostruisce il PCB, esegue il refill e confronta i risultati dopo ricarica. Progetto, regole e tabella delle librerie invariati. [Verifica nativa](verifica.json) su 2.008 pad, 399 → 398 isole con l'unica fusione dichiarata, 1.096 coppie precedenti, una nuova e 2.208 controlli locali e di banco. Sul selettore anche le quattro coppie USB. Confermati i conteggi aperti per rete e le 105 firme del candidato in entrambe le configurazioni. [Delta DRC](drc-delta.json) per tipo, severità, UUID, coordinate e molteplicità, senza errori, nuove firme o traslazioni.

## Risoluzioni, prove di interruzione e ritorni

| Via e UUID | Centro XY mm | Contatti diretti da KiCad | Distanza da GND comune mm |
|---|---|---|---:|
| DQ6_A a565e466-2d94-439a-b635-f4fa52044d2d | 28,400 · 3,800 | F → F e In3 | 1,210372 |
| DQ6_A bb915513-84fa-4415-9308-a3043f041214 | 39,100 · 13,350 | F → F e B | 0,583631 |
| DQ6_A e5ca278b-eed2-5b82-8abf-850ee928c95c | 34,960 · 2,570 | Nuova, In3 e In2 | 0,905055 |
| DQ6_A 9b111c19-134d-5d74-bfd5-ddefad30d410 | 41,495 · 5,010 | Nuova, In2 e B | 1,012978 |
| DQ8_A 54f2e6b1-82ee-5907-be4e-c6a092201018 | 40,926 · 4,785 | In2 e B | 0,594728 |

Le prime due righe risolvono i soli via_dangling scomparsi. UUID, rete, XY, tipo, pila, strati, diametro 450 µm, foro 200 µm e modo di conservazione degli anelli coincidono con il padre. GetConnectedItems trova per ciascuna via sia U1.A6 sia U2.C4. GetConnectedTracks e IsConnectedOnLayer confermano i contatti reali anche sul selettore. [Prova di percorso](percorso.json) distinta dagli anelli geometrici.

Delle 626 distanze di ritorno preesistenti, 625 invariate e una migliorata da 0,652763 a 0,594728 mm sulla transizione DQ8_A. Controllate le 339 cuciture comuni e separatamente CC_OUT2_N sul selettore. [Tagli ereditati](inherited.json) e [controlli locali](local.json) con 2.145 prove pregresse distinte, tagli del padre e dei dieci oggetti riposati. Interrompere a turno ciascuno dei 19 nuovi segmenti, una delle due nuove transizioni o uno dei due barili originari ripristina le isole del padre.

## Margini residui misurati

| Modifica | Segmenti | Larghezza µm | Oltre regola rame µm | Oltre regola foro µm |
|---|---:|---:|---:|---:|
| DQ6_A In3 | 4 | 76,2 | 16,958042 | 16,936758 |
| DQ6_A In2 | 3 | 76,2 | 80,659733 | 121,297725 |
| DQ6_A B | 12 | 76,2 | 9,105749 | 13,008714 |
| DQ8_A In2 | 1 | 76,2 | 200,416473 | 151,616473 |
| DQ8_A B | 8 | 76,2 | 73,260721 | 24,460721 |

[Gerber ed Excellon](margini.json) con 1.000 lavorazioni conservate, una spostata e due aggiunte. [Residui minimi](cam.json) in µm per le tre transizioni misurate. Anello verso rame 68,527669, fra fori 144,727669, foro verso land 115,325117, corona oltre 100 µm pari a 25. Il minimo nominale foro verso rame dei piani è appena 0,499338 µm oltre regola. Restano 3,732725 µm nella finestra M6 del clock. [2.499 sezioni](sections.json), otto riserve dei rail e [19 limiti di ritorno](budget.json) verificati. Distanza minima da G9 di 1,900324 mm e da T9 di 6,101932 mm. Nessuna modifica alle riserve di terzi o alla meccanica.

Su ciascuno dei piani In1 e In4 la perdita è 0,911506 mm² con recupero di 0,151518 mm². Nessuna perdita sul rame fisso. I due antipad vicini a P14 condividono una zona senza piano di 2.483,950411 µm² esterna alle singole aperture. Nessuna traccia o piazzola la interseca. Residuo geometrico di 0,23417 µm² fuori dall'inviluppo di controllo, inferiore a 1 µm². Tutte le tracce modificate hanno area scoperta nulla al netto dei soli antipad propri. Le [3.308 proiezioni](projection.json) coincidono sulle due schede.

Inclusi i lanci, DQ6_A misura 24,327606 mm e DQ8_A passa da 25,781360 a 27,300441 mm. Svolte massime di 43,362° e 39,707° per eccesso. DQ8_A supera DQ9_A di 9,028973 mm. L'aumento di 1,519081 mm e le due transizioni aggiunte sulla nuova linea richiedono verifica di timing con DQS, impedenza, stub e diafonia. Tolleranze CAM, montaggio e qualifica elettrica restano aperti.
