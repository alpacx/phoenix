# J3-5V-SPOKES-MAC

Il candidato allarga gli otto raccordi F.Cu da 0,695 mm dei pad
J3.1–J3.8 su +5V_ADDON. Conserva gli assi dei raccordi e le connessioni
alle due barre. Il rame aggiunto si trova in x63,55–65,05 mm e nelle fasce
y0,30–1,30 e y3,70–4,70 mm. La modifica usa l'API nativa di KiCad e gli
strumenti Phoenix di verifica del layout e del selettore USB.

La prima prova a larghezza uniforme di 0,22 mm ha prodotto due
violazioni di clearance da 0,190 mm rispetto al minimo di 0,200 mm
verso le piste GND `8e661ce4-6b66-4f22-ae3b-e075c82a373a` e
`7d465124-ce47-4797-b09c-5ec838dbd790`. Il candidato porta a
0,18 mm i due raccordi a x64,9 mm e a 0,22 mm gli altri sei.
L'arretramento del bordo rame di 0,020 mm nei due punti contestati
porta la distanza nominale a circa 0,210 mm. I land da 0,230 mm
conservano la geometria di rame, maschera e pasta.

| Larghezza | Resistenza stimata del singolo tratto |
|---|---:|
| 0,15 mm, padre | 2,282 mΩ |
| 0,18 mm, due raccordi | 1,902 mΩ (−16,7%) |
| 0,22 mm, sei raccordi | 1,556 mΩ (−31,8%) |

La stima usa rame da 35 µm a 20 °C e la sezione rettangolare del
singolo tratto. Corrente disponibile al connettore, ripartizione tra
i contatti, caduta complessiva e temperatura restano da misurare.

Dopo salvataggio, reload e refill si conservano le 121 firme DRC
per tipo, severità, UUID e XY, con 289 aperture su 189 reti. La variante
USB verifica 917 coppie pregresse e quattro coppie del selettore.
U8101.5 raggiunge gli otto pad di alimentazione di J3 e C8102.1.
J3.9–J3.14 sono continui tra loro e isolati dall'alimentazione.
Il confronto integrale dei PCB, annullando le sole otto variazioni
di larghezza, conferma la parità byte per byte dopo refill, inclusi
rame GND e piani In1/In4. Le chiusure candidate e adottate sono zero.
Tempo osservato nel registro, dalla prenotazione alla consegna.

## Riproduzione

Dalla radice del feature su macOS con KiCad 10.0.7:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/j3-5v-spokes-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il PCB ricaricato e riempito è in
`run/refill-candidate/phy-joint.kicad_pcb`. Gli UUID, le larghezze e
gli SHA-256 sono in [evidence.json](evidence.json).
