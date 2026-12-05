# DFM-J1-SHIELD-SOLDER-VOLUME

**Prevedere un passaggio separato per le quattro alette di J1 con il processo studiato.** F.Paste contiene 24 aperture SMD e zero aperture USB_SHIELD. Nello scenario conservativo l’intera finestra libera può fornire al massimo 2,625 mm³ di metallo contro 3,805 mm³ richiesti. Il deficit complessivo è almeno **1,181 mm³**.

| Centro foratura XY (mm) | Asola (mm) | Foro lordo (mm³) | Aletta interna (mm³) | Fabbisogno al 75% (mm³) | Margine attuale (mm³) | Apertura locale (mm²) | Metallo locale (mm³) | Margine locale (mm³) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,770 / 15,380 | 2,10 × 0,60 | 1,892 | 0,448 | 1,083 | −1,083 | 3,348 | 0,104 | −0,979 |
| 1,770 / 24,620 | 2,10 × 0,60 | 1,892 | 0,448 | 1,083 | −1,083 | 3,348 | 0,104 | −0,979 |
| 7,130 / 15,680 | 1,60 × 0,60 | 1,412 | 0,320 | 0,819 | −0,819 | 2,310 | 0,072 | −0,747 |
| 7,130 / 24,320 | 1,60 × 0,60 | 1,412 | 0,320 | 0,819 | −0,819 | 2,310 | 0,072 | −0,747 |

## Geometria e ipotesi

- Finestra PCB x0–9 e y15–25 mm. Le quattro asole vi rientrano interamente. I land ovali F.Cu/B.Cu e le relative aperture F.Mask/B.Mask coincidono nominalmente a margine zero. I land anteriori sono da 3,60 × 1,10 mm con il centro a x2,27 mm, per l’offset di +0,50 mm rispetto al foro. I land posteriori sono da 2,10 × 1,10 mm e concentrici al foro. [Inventario e UUID](verification.json)
- L’area dell’asola è w × (L − w) + π × (w/2)². Il nominale CAD vale come foro finito e lo spessore PCB è 1,60 mm. Il 75% si applica al volume libero dopo l’inserimento, ossia 0,75 × (Vforo − Valetta). Il modello assume una sezione rettangolare costante e trascura i filetti. Le alette misurano 1,40 mm davanti e 1,00 mm dietro lungo X. La lamiera da 0,20 mm è una stima dalla vista di estremità, da confermare sul pezzo. Con 0,15 mm i fabbisogni salgono a 1,167 e 0,879 mm³ per asola. [Disegno Molex rev. C, fogli 1–2](../../../reference/usb-C565324-sales-drawing-mirror.pdf)
- Il metallo trasferibile è area × spessore stencil × efficienza di trasferimento × frazione metallica in volume. Le ipotesi conservative sono 0,10 mm, 65% e 48%. Il modello accredita al foro tutto il metallo trasferito dall’apertura. Una stampa intrusiva con carica aggiuntiva nel foro richiederebbe misurare il deposito effettivo dopo l’inserimento. [Nota applicativa pin-in-paste](https://m.littelfuse.com/~/media/electronics_technical/application_notes/fuses/littelfuse_pin_in_paste_application_note.pdf#page=5)

## Verifica delle aperture

1. **F.Paste corrente.** Le quattro asole hanno volume da stencil pari a zero.
2. **Aperture locali.** Si provano i rettangoli di ingombro dei land, tagliati alla finestra. Davanti, x0,47–4,07 con y15,00–15,93 e y24,07–25,00. Dietro, x6,08–8,18 con y15,13–16,23 e y23,77–24,87. Ogni rettangolo copre l’intera foratura e resta ad almeno 0,270 mm dalle aperture SMD. Gli angoli possono estendersi oltre l’ovale, favorendo l’ipotesi di stampa locale. Per colmare i deficit conservativi servirebbero ancora 2,039 mm³ di pasta trasferita per ciascuna asola anteriore e 1,557 mm³ per ciascuna posteriore.
3. **Sovrastampa nell’intera finestra.** Le quattro aperture richiederebbero complessivamente 121,961 mm², inclusi 34,721 mm² per ciascuna anteriore e 26,259 mm² per ciascuna posteriore. L’area massima condivisa di 84,120 mm² esclude solo i 5,880 mm² dei 24 pad SMD e concede anche tutta la superficie mascherata, con ponti di larghezza zero e senza perdite verso il foro. È un limite superiore per quattro depositi simultanei. Anche con alette ipotetiche più grandi, da 0,30 mm di spessore e 0,25 mm in più di lunghezza, resta un deficit conservativo di 0,245 mm³. Nel caso di sensibilità da 0,12 mm, 75% e 50%, il deficit locale resta 0,933/0,715 mm³ per asola e il limite di tutta la finestra resta inferiore al fabbisogno nominale di 0,020 mm³. Quest’ultimo scarto dipende dalla geometria effettiva.

La decisione vale per lo stencil e le ipotesi modellate. Una carica aggiuntiva, uno stencil a gradino o un altro processo di rifusione richiedono dati di deposito, tolleranze del foro finito e una prova di assemblaggio. Bagnatura, filetti e riempimento reale restano da misurare.

## Riproduzione

Prenotazione phoenix-server sul branch feature/dfm-j1-shield-solder-volume, padre c8b9a1e67a15fe30c975f69c1ce85a1e4d773353. La riga in lavorazione coincide nel worktree hardware, nel riferimento locale origin/hardware e nella prenotazione del lotto. Il padre Git e il checkout hanno lo stesso manifest LCSC. SHA-256 manifest f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe. SHA-256 PCB 8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255.

Il replay usa Python 3 e legge una copia temporanea privata del PCB, con hash verificati prima e dopo l’analisi. Due esecuzioni hanno prodotto JSON identici byte per byte. KiCad CLI e pcbnew erano assenti. La verifica geometrica legge il checkpoint nativo senza un nuovo export CAM o DRC. Il lotto in sola lettura ha 0 chiusure elettriche e il manifest del checkpoint riporta 289 unioni minime aperte.

```sh
r=hardware/phoenix-g1/migration-rk3562/review/dfm-j1-shield-solder-volume
scratch=$(mktemp -d)
python3 -B "$r/replay.py" "$scratch/verification.json"
cmp "$r/verification.json" "$scratch/verification.json"
```
