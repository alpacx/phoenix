# ADDON-5V-FCU-FEED-MAC

Il candidato allarga da 0,30 a 0,39 mm il tratto F.Cu +5V_ADDON
`a1f5a5ec-cc41-45b8-86e2-782cf1776594`, lungo 1,550 mm a x62,500 fra
y0,450 e y2,000 mm. Il padre Git è `999fe0b8948e1b1d5cc02651159e8e82b7d3e8d6`.
Gli hash del PCB LCSC e del candidato sono in [evidence.json](evidence.json).
Il confronto testuale dopo refill, ripristinando nel testo la larghezza
iniziale, verifica tutti gli altri oggetti e il rame dei piani In1/In4.

A 0,45 mm la clearance dal bordo y=0 scende a 0,225 mm contro il minimo
di 0,250 mm. Il [DRC della prova respinta](rejected-045.json) identifica
pista e bordo per UUID e posizione. A 0,39 mm la clearance calcolata dalla
geometria è 0,255 mm, con 5 µm sopra la regola CAD. A 20 °C e con rame
assunto di 35 µm la resistenza stimata del solo tratto passa da 2,545 a
1,958 mΩ (−23,1%). Corrente, temperatura e tolleranza di fabbricazione
del margine al bordo restano da qualificare.

Dopo refill e ricarica si conservano le 121 firme DRC per tipo, severità,
UUID e posizione, 289 aperture su 189 reti, 917 coppie del checkpoint e
quattro del selettore USB. Il tratto, U8101.5, C8102.1 e gli otto pad di
alimentazione J3 condividono la stessa isola del padre. I sei pad GND J3
conservano la propria isola di ritorno, separata dall'alimentazione.
Zero chiusure candidate e adottate.

## Riproduzione

Dalla root del feature, con KiCad 10.0.7 su macOS. Il replay deriva da
ADDON-5V-IN3-WIDTH-MAC e riusa pcbnew, kicad-cli e il verificatore Phoenix
della continuità con selettore USB.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/addon-5v-fcu-feed-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il candidato ricaricato è in `run/refill-candidate/phy-joint.kicad_pcb`.
Per riprodurre la violazione al bordo, passare `0.45` come secondo argomento
su un nuovo percorso di output e leggere `candidate/drc.json`.
