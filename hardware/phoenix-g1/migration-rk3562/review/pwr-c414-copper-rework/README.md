# PWR-C414-COPPER-REWORK

Il candidato chiude C414.1–U4.44 su PMIC_1V8A, ripristina C414.2–U4.40 e conserva il ramo +3V3_SYS verso C424.1. Le aperture passano da 289 a 288 sulla copia verificata. Saldo sul PCB adottato 0. Ore effettive non tracciate.

## Base e modifiche

La prenotazione `e1e080fd60cc79ad51b621f2e3e2d5694f4e3f91` coincide con il riferimento locale `origin/hardware` e con il worktree del registro. Il padre Git è `83ddf11af450ad32dec38b0e46870795a1a84e32`. Il manifest LCSC ha SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe` e il PCB ha SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il lotto e le due zone autorizzano la coesecuzione. I lock storici PWR e zona-U4-PMIC restano al titolare. Sono state rilette le prove precedenti in `5c8fb436` e `3a4994a3`.

C414 passa a (64,625; 9,750) mm sul fronte, ruotato di −90°. U4, C415 e L403 conservano posa e land. Il terminale positivo raggiunge il raccordo sagomato attraverso 0,954 mm di piste da 0,20 mm. La sagoma è un poligono di rame F.Cu assegnato alla rete come estensione locale del land. La sua larghezza trasversale passa da 0,15 mm, pari a quella del land, a 0,20 mm. La distanza geometrica minima del poligono dai land ovali adiacenti U4.43/U4.45 è 0,200726 mm. La quota deriva dalla distanza tra il vertice a x63,725 e il centro del semicircolo a x63,705, sottratto il raggio di 0,075 mm. Vale per quella coppia di ostacoli e lascia circa 0,73 µm sopra il nominale di 0,20 mm.

Il nuovo ritorno GND frontale misura 1,110 mm. Il collo da 0,15 mm su U4.40 usa la regola di progetto esistente per RK809; i due segmenti successivi sono larghi 0,20 mm. Del sito remoto si rimuove il solo segmento `796c1f27-8d96-4a3d-8194-b3edae7f89b1`. Il via `e6bfce13-fa9b-4e8d-b20f-65e807a4083d` e i riempimenti di massa In1/In4 sono conservati. Le altre modifiche di rame ricadono in F.Cu x60–66, y7–12 mm. Il delta elenca gli UUID e le coordinate di ogni oggetto.

## Ipotesi provate

| Ingresso o ritorno | Geometria provata | Esito |
|---|---|---|
| Controllo tondo da est | Traccia da 0,20 mm con inizio a (63,842; 8,650) | Contatto nominale 0,002771 mm², area zero a 20 e 25 µm. |
| Accesso da ovest | Traccia da 0,20 mm da (62,980; 8,650) a (63,200; 8,650) | Il test locale raggiunge U4.44, ma la distanza da U4.69 è 0,130 mm contro 0,200 mm richiesti. |
| Zona con vincolo di spessore | Zona F.Cu da 0,20 mm minimo, clearance 0,20 mm, pad pieni, sul profilo sagomato di prova | Il refill non raggiunge U4.44. Restano 289 aperture. |
| Ritorno GND storico | Traccia da 0,20 mm terminata a (63,850; 10,050) | Contatto nominale 0,001958 mm², area zero a 20 e 25 µm. Sostituito dal raccordo con collo RK809. |

## Verifiche

Il confronto KiCad 10.0.7 sul PCB ricaricato conserva le 121 firme ereditarie per tipo, severità, UUID e posizione. Sono verificate 917 coppie pregresse, la nuova coppia, cinque controlli locali e le quattro coppie del selettore USB in una copia combinata. La prova in memoria senza il poligono riapre C414.1–U4.44 e preserva i controlli pregressi e locali. Il DRC della copia combinata conserva 288 aperture e le 121 firme.

Il JSON elenca l’area di ogni intersezione della catena, erodendo separatamente entrambi i contorni di 20 e 25 µm. I piani GND In1/In4 hanno delta geometrico nullo dopo refill. In1 copre il nuovo rame frontale nel modello poligonale e il controllo delle riserve di montaggio non trova nuovi conflitti.

La sezione comune riposata di +3V3_SYS passa da 6,958 a 6,734 quadrati. A 35 µm e 20 °C la stima scende da 3,427 a 3,317 mΩ. La stima usa la somma lunghezza/larghezza delle piste della sezione e non comprende vie, pad o resistenze di contatto. Le regole di progetto sono quelle del padre. Il collo del poligono di alimentazione da 0,15 mm, la clearance nominale e il margine di erosione richiedono conferma CAM del fabbricante. Restano aperte impedenza del bypass e prove elettriche sotto carico.

## Riproduzione

Eseguire dalla root con `pcbnew` e `kicad-cli` 10.0.7 e librerie KiCad installate. Lo script crea due progetti privati con regole e librerie del padre. Il percorso di destinazione deve essere nuovo.

```sh
LOT=hardware/phoenix-g1/migration-rk3562/review/pwr-c414-copper-rework
REPLAY_ROOT=$(mktemp -d)
PYTHONDONTWRITEBYTECODE=1 python3 "$LOT/replay.py" "$REPLAY_ROOT/c414" > "$REPLAY_ROOT/verification.json"
cmp "$LOT/verification.json" "$REPLAY_ROOT/verification.json"
cmp "$LOT/candidate.kicad_pcb" "$REPLAY_ROOT/c414/phy-joint.kicad_pcb"
```

[Delta](delta.json) · [Candidato separato](candidate.kicad_pcb) · [Verifiche](verification.json)
