# MDI-CLAMP-FANOUT-TOL

Studio in sola lettura su MDI0 (U5.1/2, U22.1/2, J2.P2/P3) e MDI1
(U5.4/5, U22.4/5, J2.P4/P7). La prenotazione `phoenix-server` sul
branch `feature/mdi-clamp-fanout-tol` corrisponde al lock del lotto e al
padre Git `a5511834cd1206e68777726cb25c25c74b253cf0`. La riserva ETH e
quella della zona U5-PHY coprono un'area condivisa. L'autorizzazione di questo
lotto mantiene fissi tutti gli oggetti CAD. Il manifest punta al PCB LCSC di
SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.

## Geometria

- Il DRC KiCad 10.0.7 archiviato ha quattro unioni aperte per coppia e 289
  totali su 189 reti. Il confronto delle coordinate dei pad con il DRC
  verifica le otto aperture MDI. La verifica archiviata associata allo stesso
  SHA registra 121 avvisi `via_dangling`, 917 coppie di layout e quattro
  coppie USB. L'audit di questo lotto rilegge questi artefatti e le board in
  copie temporanee. KiCad CLI e pcbnew sono assenti dall'ambiente.
- Nel rettangolo x60–78, y17–38 mm, il conteggio conservativo per riquadro di
  pista da F.Cu a B.Cu è 490 / 5 / 67 / 73 / 0 / 181. L'inventario rileva 60
  centri di via e nove pad forati. I quattro PTH del segnale attraversano i sei
  strati e hanno foro da 0,90998 mm. In1 e In4 contengono i riempimenti GND.
  L'inventario identifica i vincoli di attraversamento. La distanza dei
  percorsi candidati dai bordi di rame, gli antipad e la continuità del
  riferimento richiedono un percorso CAD completo.
- Il [coupon storico](../../experiments/phy-power-parallel/mdi-353-u22-flowthrough-ground-cleanup.json)
  fornisce per MDI0 8,851/10,414 mm su B.Cu, In3 e In2 con due vie per gamba.
  Per MDI1 fornisce 3,955/5,240 mm su B.Cu senza vie. Le lunghezze seguono le
  mezzerie orizzontali. Nei dati, le vie contano come transizioni di lunghezza
  elettrica zero. U22 è sul retro del coupon, con U22.6 assegnato alla rete
  negativa di MDI1. Il checkpoint ha U22 sul fronte e la variante di pad 6
  resta fuori perimetro.
- Il [trasferimento successivo](../../experiments/phy-power-parallel/mdi-320-u22-mdi01-cumulative-transfer.json)
  coincide come hash con la variante salvata, ma contiene, per esempio, un
  segmento da (76,25; 18,90) sul pad U22.1 etichettato PMIC_SDA. Per
  riprodurre le lunghezze sono stati usati i percorsi effettivamente assegnati
  alle reti ETH_MDI nel coupon precedente.

## Modello

Due linee senza perdite, ciascuna con impedenza pari a metà dell'impedenza
differenziale, porte singole da 50 Ω. Il clamp è una capacità a massa per
polarità. In linea la capacità è in parallelo alla dorsale. Nella variante a
T si trasforma la sua ammettenza con la matrice ABCD della derivazione e si
inserisce il risultato in parallelo alla dorsale. Le medie delle riflessioni
delle due gambe danno Sdd11 e Sdd22. Le semidifferenze di riflessione e
trasmissione danno Scd11, Scd22 e Scd21. La rete è reciproca per gamba, quindi
Scd12 coincide con Scd21. Si tratta di uno screening a piccoli segnali.
Accoppiamento modale esplicito, perdite, capacità dei pad, induttanza dei
ritorni, vie, barilotti del jack e magnetiche richiedono modelli ulteriori.

Il [datasheet TI](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf) dà 0,5 pF
tipici per il package DQA, a 1 MHz e 2,5 V. Sono state provate capacità uguali
da 0,3/0,5/0,8 pF e coppie 0,3/0,4 e 0,7/0,8 pF. Sono scenari di sensibilità
e il divario di 0,1 pF è un'ipotesi. La banda 1–500 MHz, con confronto a
250 MHz, è una scelta prudenziale per osservare la sensibilità oltre il
contenuto principale di un segnale Gigabit a 125 MBd. Le soglie interne
Sdd ≤ −15 dB e Scd ≤ −30 dB sono ipotesi di screening.

I parametri derivano dal [modello elettrostatico locale](../../experiments/phy-power-parallel/outer-pair-impedance-simulation.json).
Per 3313, larghezza 0,20 mm e gap 0,25 mm danno circa 81,84 Ω. Il campione
3313 da 0,13 mm e circa 100 Ω è sotto il minimo di 0,20 mm della regola non
DDR. Per 7628 si prova una larghezza di 0,24 mm con gap 0,25 mm e tre valori
di permittività del substrato, con impedenza differenziale fra circa 98 e
103 Ω. Entrambe le geometrie sono rappresentate con parametri equivalenti
uniformi. Le lunghezze interne del coupon sono trattate come linee di
riferimento, senza assegnare loro l'impedenza reale dei singoli strati.

La variante in linea a pad fissi usa le corde U5–U22 e U22–J2, che
costituiscono limiti inferiori delle lunghezze. Per la T su dorsale
rettilinea, ogni giunzione è proiettata sul segmento U5–J2. Le T corte e la
ricerca dei limiti usano una dorsale equalizzata alla maggiore somma delle
due corde passanti per il clamp, con giunzione nominale al centro. La
posizione della giunzione sulla dorsale rettilinea è un'ipotesi geometrica
2D. La T corta rappresenta una dorsale deviata verso U22.

Nella ricerca si aggiunge lo sbilanciamento a una delle polarità prima
oppure dopo la giunzione e si costruisce la seconda derivazione sottraendo
lo sbilanciamento alla prima, fino al minimo di zero. Si prova
indipendentemente ciascuna polarità per la dorsale più lunga e per la
derivazione più lunga. La griglia di 0,25 mm riporta il punto prima del
primo fallimento sulla griglia campionata in frequenza. I massimi sui due
assi valgono separatamente. La verifica congiunta copre il rettangolo con
skew da 0 a 0,50 mm. Valori più negativi in dB indicano meno riflessione o
conversione.

## Esito dello screening a 500 MHz

| Coppia e ipotesi | 3313 Sdd / Scd (dB) | 7628 Sdd / Scd (dB) |
| --- | ---: | ---: |
| MDI0 in linea, corde | −17,75 / −48,45 | −23,16 / −48,06 |
| MDI0 T su dorsale rettilinea | −15,64 / −39,99 | −18,84 / −39,85 |
| MDI0 T simmetrica 0,75 mm | −17,17 / −48,29 | −22,29 / −48,09 |
| MDI1 in linea, corde | −17,06 / −30,08 | −23,03 / −30,02 |
| MDI1 T su dorsale rettilinea | −15,12 / −34,28 | −18,57 / −34,18 |
| MDI1 T simmetrica 0,75 mm | −16,25 / −48,37 | −22,11 / −48,08 |

I valori di tabella sono i massimi distinti sui campioni, comprese le
capacità disuguali e, per 7628, le tre permittività.

| Coppia | Stack | Ramo max con skew zero (mm) | Skew max con ramo zero (mm) | Ramo max con skew fino a 0,50 mm |
| --- | --- | ---: | ---: | ---: |
| MDI0 | 3313 | 4,25 | 2,75 | 4,25 mm |
| MDI0 | 7628 | 11,00 | 2,75 | 11,00 mm |
| MDI1 | 3313 | 2,75 | 3,00 | 2,75 mm |
| MDI1 | 7628 | 10,75 | 2,75 | 10,75 mm |

I limiti a 500 MHz si riferiscono alla posizione di giunzione del modello
equalizzato al centro. Per 7628 si prende il minimo su tutte e tre le
permittività. Sono limiti elettrici della griglia. Una derivazione lunga
rimane soggetta alla geometria e alla prestazione ESD del ritorno. Il limite
a 250 MHz è più ampio per ciascuna coppia e stack. Il quadro dei limiti usa
500 MHz come banda di progetto per questo confronto.

- **MDI0**. Preferire il passaggio sui pad U22.1/2. Le somme delle corde
  differiscono di soli 0,054 mm. La T rettilinea richiede derivazioni
  geometriche da 4,72 e 4,92 mm e conserva solo 0,64 dB di margine sulla
  riflessione con 3313. Con 7628 aumenta il margine di entrambe le topologie.
- **MDI1**. Preferire la T corta e simmetrica come ipotesi per il routing,
  con dorsale equalizzata e punti di diramazione da ricavare vicino a U22.4/5.
  Il passaggio sui pad con le corde minime comporta circa 2,96 mm di
  differenza complessiva, quasi tutto tra U22 e J2. Il suo margine Scd
  minimo è 0,02 dB. La T da 0,75 mm porta il margine Scd a circa 18 dB
  nel modello. Una T sulla dorsale rettilinea richiede invece 5,06 e
  5,16 mm e sfiora il limite di riflessione con 3313. L'ipotesi in linea
  rimane praticabile nel modello se si riesce a compensare il ritardo sul
  PCB. Pareggiando ciascuna sezione sulle corde più lunghe, lo stesso
  modello dà Scd ≤ −48,06 dB sui due stack.

Il vincolo elettrico che decide MDI0 è il margine di riflessione con la
larghezza minima del progetto su 3313. Per MDI1 decide il bilanciamento di
fase attraverso gli accessi al jack. Il vincolo geometrico che resta da
dimostrare è la presenza di due punti di diramazione vicini al clamp con
piani di riferimento continui e clearance dai PTH e dal rame dei sei
strati. Le preferenze valgono per la revisione del percorso. Le otto
unioni del checkpoint restano aperte e il saldo del lotto è zero chiusure.

## Riproduzione

Dalla directory di questo rapporto eseguire `python3 study.py` e
`python3 plot.py`. I casi analitici nel primo comando controllano una linea
adattata senza clamp, uno shunt capacitivo simmetrico e lo scambio delle
polarità. [CSV](curves.csv) con campioni a 1 MHz e poi ogni 5 MHz da 5 a
500 MHz. [Grafico](curves.svg) con inviluppi peggiori dei valori di
capacità e permittività provati. [Dati e limiti](geometry-and-budgets.json)
con coordinate, aperture, foratura, lunghezze e risultati per stack.

Verifica incrociata a passi di 1 MHz sui limiti assiali, sul campione
successivo e sul bordo della regione congiunta. Tutti i limiti assiali
riportati passano e il campione assiale immediatamente successivo supera
una soglia. Controllati anche 20.200 campioni nel CSV e la validità XML
dell'SVG.
