# J3-GND-PARALLEL-RETURNS-MAC

Su copia privata del checkpoint LCSC, due piste GND F.Cu da 0,40 × 0,20 mm
uniscono in parallelo i lanci J3.11–13 e J3.12–14. I ponti vanno da x65,70
a x66,10 mm alle ordinate y1,45 e y4,15 mm, con estremi coincidenti con
quelli delle piste GND preesistenti. Si riusano l'API nativa KiCad e le
verifiche layout/USB Phoenix.

Dopo salvataggio, reload e refill, sottrarre le due piste dal file
normalizzato restituisce il PCB padre byte per byte, comprese le geometrie
di In1 e In4. Il DRC conserva tutte le 121 firme per tipo, severità, UUID e
XY, con zero nuove violazioni. Le aperture per rete restano 289 su 189 reti.
Gli estremi scelti dal ratsnest possono cambiare, anche a parità di conteggio
per rete. Passano 917 coppie di layout e quattro del selettore USB. Entrambi
i ponti, le piste donatrici e i rispettivi pad J3 appartengono alla stessa
isola GND. I pad J3.1, J3.7, J3.19 e J3.21 restano isolati da tale isola.

Ogni ponte offre un percorso parallelo locale, senza nuovi fori. La
resistenza stimata del singolo segmento è 0,985 mΩ a 20 °C con rame da
35 µm. Il valore esclude contatti e resistenza di espansione. Impedenza
del ritorno e ripartizione delle correnti restano da verificare a banco.
Saldo delle chiusure candidate e adottate pari a zero.

## Riproduzione

Dalla radice del feature, con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/j3-gnd-parallel-returns-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il PCB ricaricato e riempito è in `run/refill-candidate/phy-joint.kicad_pcb`.
Hash, UUID delle piste e risultati attesi sono in [evidence.json](evidence.json).
