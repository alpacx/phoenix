# DFM-EMMC-XRAY-ANGLES

Studio geometrico di sola lettura sul checkpoint LCSC, prenotato su
`feature/dfm-emmc-xray-angles` con padre Git
`0f0ef9d9f8308130d5cd8fad98951c1f314e0bf2`. La riserva nel BACKLOG indica
la finestra x = 27–49 mm, y = 0–20 mm. Il datum è il centro U8001
(38,00; 9,00) mm. Sono fissi PCB, piazzole, fori, componenti e reti.
L'unica variabile di ricerca è la direzione del fascio.

## Esito dello studio

Con fori metallizzati e anelli a quote separate, tre pose coprono
**144 dei 153 pad**. Il margine minimo dei pad coperti è **0,108774 mm**,
già al netto della registrazione. A incidenza normale passano 127 pad.
Le tre pose fanno riferimento allo stesso datum.

| Vista | Inclinazione θ | Azimut α | Pad sopra soglia nella vista |
|---|---:|---:|---:|
| 1 | 6° | 15° | 132 |
| 2 | 12° | 305° | 128 |
| 3 | 14° | 115° | 119 |

La [mappa per pad](pads-plated_annuli.csv) riporta i margini di ogni vista,
l'ostacolo limitante con coordinate e la miglior posa della griglia.
I nove pad restano sotto soglia per l'anello B.Cu della rispettiva via.
I 2.161 orientamenti per scenario includono 160 giunti U2 su F.Cu nella
finestra, 413 giunti frontali e 218 posteriori in totale, e 227 vie
metallizzate. L'[inventario](study.json) riporta anche gli ingombri Fab
e gli oggetti Cu distinti per strato.

| Ipotesi | Pad coperti nell'unione | Pad coperti nella vista normale |
|---|---:|---:|
| Land e diametro nominale dei fori | 153 | 137 |
| Giunti, metallizzazione e anelli separati per strato | 144 | 127 |
| Giunti e inviluppo delle vie esteso per tutta la profondità | 144 | 127 |
| Giunti maggiorati e inviluppo delle vie esteso | 126 | 125 |

## Modello e criteri

- Il fascio parallelo forma un'inclinazione θ dalla normale +Z (fronte).
  L'azimut α parte da +X verso +Y nelle coordinate KiCad. La direzione dal
  datum verso il rilevatore è (sin θ cos α, sin θ sin α, cos θ). La coppia
  (θ, α) quota la posa di studio senza presupporre la cinematica della macchina.
  Si esaminano normale e θ = 2–60° a passo 2°, con α = 0–355° a passo 5°.
- Il piano del rilevatore usa u = `cos θ (dx cos α + dy sin α) − z sin θ`
  e v = `−dx sin α + dy cos α`, con longitudini in mm alla scala dell'oggetto.
  Per i giunti si usa un inviluppo cilindrico a raggio pari al land più
  l'incremento dichiarato. Sui pad non circolari il raggio è quello del
  cerchio circoscritto. Proiettare l'intervallo Z e dilatarlo del raggio
  pieno produce una capsula conservativa rispetto all'ellisse del disco
  proiettato. Il confronto include i giunti sullo stesso lato, sul fronte
  opposto e i fori metallizzati. Il margine con segno sottrae entrambi i
  raggi e 0,05 mm di registrazione **relativa** proiettata. Passa se è
  almeno 0,10 mm.
- Il PCB LCSC dichiara 1,60 mm senza una costruzione stratificata esplicita.
  Le quote dei sei piani mediani Cu sono prese come proporzioni dallo studio
  locale 3313 e riscalate alla distanza nominale fra F.Cu e B.Cu.
  Il modello estrae piste, pad, anelli delle vie e poligoni riempiti dei
  piani. Per ogni vista quotata e per ogni pad, il CSV riporta quanti
  oggetti Cu intercetta il raggio centrale su ciascuno strato. Per i pad
  si usa lo stesso inviluppo circolare. Le vie usano l'inviluppo dell'anello
  lungo gli strati attraversati. La mappa dei corpi riporta le intersezioni
  fra i rettangoli F.Fab/B.Fab e l'inviluppo XY del raggio nel tratto di
  altezza modellato (0,80 mm U8001, 1,00 mm ipotetico per gli altri).
  Rame e corpi possono schermare anche con separazione geometrica positiva.
  I conteggi sul raggio centrale e i rettangoli Fab sono indicatori di
  sovrapposizione, senza una stima dell'assorbimento o della leggibilità.
- `land_bore` usa il diametro CAD del land, Z sulla superficie e il
  diametro nominale di foro. `plated_annuli` aggiunge 0,025 mm al raggio del
  land, distribuisce il giunto tra 0,05 e 0,15 mm fuori dalla superficie,
  aggiunge 0,025 mm radiali al foro come ipotesi di metallizzazione e
  considera l'anello CAD a ciascuna quota di rame attraversata.
  `nominal` ripete quel modello dei giunti estendendo cautelativamente
  l'anello CAD per la profondità del foro. `enlarged` aumenta l'incremento
  radiale dei giunti a 0,05 mm e usa l'intervallo 0,025–0,20 mm. Sono
  ipotesi fisse confrontate in esecuzioni distinte, con geometria CAD
  identica. La separazione dipende da diametro e altezza dopo rifusione,
  spessore di metallizzazione, contrasto del rame e ottica del sistema.
- I candidati sono scelti massimizzando l'unione dei pad sopra soglia su
  gruppi di al massimo tre pose della griglia. Per ciascuno scoperto la
  mappa identifica l'ostacolo nella migliore posa scelta e nella migliore
  posa di tutta la griglia. Un residuo inferiore al criterio in tutta la
  griglia indirizza a una sezione tomografica o a una prova su un campione
  con quote misurate. La griglia discreta lascia aperte le pose intermedie
  e la verifica di collisione e campo utile sulla macchina.

## Riproduzione

Dalla radice del repository, con Python 3.9 o successivo e libreria standard:

```sh
studio=hardware/phoenix-g1/migration-rk3562/review/dfm-emmc-xray-angles
copia=$(mktemp -d)
python3 "$studio/study.py" --output "$copia"
for file in "$studio"/*.csv "$studio"/study.json; do
    cmp "$file" "$copia/${file##*/}" || exit 1
done
```

Il programma verifica SHA-256 del manifest e dei PCB LCSC e padre, legge
il PCB da una copia privata e controlla di nuovo l'hash del checkpoint al
termine. Le evidenze già archiviate e associate all'hash PCB attestano
917 coppie di continuità, quattro verifiche USB, 121 firme
`via_dangling` e 289 unioni aperte su 189 reti. Il lotto chiude zero
unioni elettriche. KiCad CLI/pcbnew non erano disponibili nell'ambiente,
quindi le prove native archiviate sono state controllate per identità e
conteggi. La simulazione geometrica è stata eseguita sul PCB verificato.

## Limite analitico dei nove pad scoperti

Nel modello `plated_annuli`, l'anello B.Cu della via indicata per ogni pad
impone un limite indipendente dalla griglia. La distanza dei centri
proiettati non supera la distanza 3D fra il centro dell'anello e il punto
più vicino in quota sull'asse del giunto. Il margine della capsula è quindi
al massimo `hypot(d_xy, 0.05) − (r_land + 0.025) − r_anello − 0.05`,
dove d_xy si misura alle coordinate KiCad del CSV e r_anello è metà
di `size` nel PCB per l'UUID indicato. Questo limite vale per la
dilatazione a raggio pieno usata nello studio.

| Pad U8001 | Limite superiore del margine (mm) |
|---|---:|
| E7 | −0,018798 |
| G5 | −0,018798 |
| H5 | +0,027907 |
| H10 | −0,018798 |
| J5 | +0,079975 |
| J10 | +0,051970 |
| K5 | −0,021113 |
| K8 | −0,018798 |
| P4 | +0,028115 |

Per questi pad aggiungere un'angolazione non può portare l'inviluppo
modellato a 0,10 mm. Una sezione tomografica può distinguere in profondità
il giunto dall'anello B.Cu. La verifica su campione serve a stabilire se
un'immagine 2D reale può sfruttare la forma e il contrasto dei giunti.
