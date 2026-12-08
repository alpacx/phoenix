# VDD_LOGIC C1614.1–C1612.1 su B.Cu

Tre pose in rame largo 0,20 mm sul checkpoint LCSC `8718a38e`, nella
finestra x50,70–53,60 e y19,30–22,55 mm. Il raccordo parte da
C1614.1 (52,89; 19,88) e arriva a C1612.1 (50,98; 22,00).
Il replay aggiunge esclusivamente piste B.Cu e confronta il rame
preesistente per UUID. Il refill è eseguito su copie separate,
con un refill del padre come riferimento.

| Posa | Lunghezza | Nuove firme DRC per UUID e XY | Copertura del centro pista su GND In4 |
|---|---:|---:|---:|
| Diretta | 2,854 mm | 1 | 138/286 |
| Est | 4,212 mm | 2 | 251/425 |
| Ovest | 3,345 mm | 8 | 213/339 |

La diretta interseca la pista +3V3_IO da 0,50 mm
`9192f66c-5e20-4718-9830-98a79760851f`, da (51,30; 21,20) a
(49,40; 21,20). La posa est intercetta il raccordo +3V3_IO
`7c7e6fa6-e240-44bb-9bc1-3ecf8af7f9ec` e passa a 0,050 mm dal
segmento `52d2e696-8c0b-4a43-aaba-48307cc06b2b`, a fronte di 0,200 mm
richiesti. La posa ovest incontra +3V3_IO e C1614.2 (GND).
La via di aggiramento a sud del cap del segmento da 0,50 mm a
(51,70; 22,30) richiederebbe una mezzeria almeno a y22,85 mm per
il passaggio sulla verticale di quell'estremo. Il limite del corridoio
per la mezzeria è y22,45 mm. Per una ripresa, estendere il corridoio
sud previo coordinamento oppure autorizzare il riassetto locale di
+3V3_IO e verificare nuovamente entrambe le reti. Le tre pose non
esauriscono tutte le geometrie possibili.

Il DRC dopo reload conserva tutte le 121 firme del padre e riporta
289→288 aperture grezze per posa. Il refill conserva gli stessi
conteggi e gli stessi incrementi DRC. Il replay verifica la nuova
continuità locale C1614.1–C1612.1 e le 917 coppie pregresse, anche
dopo refill. La copia combinata verifica anche le quattro coppie del
selettore USB. I piani GND In1/In4 mostrano zero area persa o guadagnata
rispetto alla rispettiva base. Il riferimento locale è discontinuo
nei campioni riportati in tabella.

La resistenza geometrica del tratto aggiunto è 7,03–10,37 mΩ
con rame da 35 µm a 20 °C. Restano da qualificare corrente, caduta,
risposta del disaccoppiamento e continuità del rail a monte.
Le violazioni respingono tutte le pose. Il saldo sul PCB adottato
è zero chiusure.

## Riproduzione

Dalla radice del feature, con KiCad 10.0.7 ARM64 e il Python incluso.
Il replay deriva dal lotto Mac U2.K3 e usa il DRC KiCad e le routine
di verifica e composizione USB già presenti in Phoenix. Il JSON
registra SHA-256, UUID, coordinate, geometria e violazioni. Le copie
PCB scritte nella directory di output sono provini respinti.

```sh
p=hardware/phoenix-g1/migration-rk3562
r="$p/review/vdd-logic-c1614-c1612-mac"
out=$(mktemp -d /tmp/phoenix-logic.XXXXXX)
ki_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$ki_python" "$r/replay.py" \
  "$p/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc" "$out" > "$out/evidence.json"
cmp "$r/evidence.json" "$out/evidence.json"
```

## Ripresa verso sud

Due provini aggiungono piste da 0,20 mm su B.Cu nella finestra estesa
fino a y23,60 mm. Componenti, fori e rame preesistente sono fissi.

| Attraversamento | Lunghezza | Nuove firme DRC prima e dopo refill | Copertura del centro pista su GND In4 | Resistenza stimata a 35 µm e 20 °C |
|---|---:|---:|---:|---:|
| y22,90 mm | 5,938 mm | 5 | 390/599 | 14,62 mΩ |
| y23,45 mm | 6,985 mm | 5 | 476/704 | 17,20 mΩ |

L'estremo a (51,70; 22,30) individuato nella prima prova è una
giunzione del tronco +3V3_IO. Da lì il rame da 0,50 mm continua
fino a y24,00 mm e oltre il bordo sud della finestra. Il passaggio
richiede 0,55 mm fra le mezzerie con clearance da 0,20 mm.
Il DRC associa i corti rispettivamente al raccordo
`d56022ab-4893-447d-ae47-cec540eac8cd` e ai raccordi
`2c40c37f-706c-4626-8ca4-243fff40126e` e
`a3a274d4-fc39-466e-8f3e-e4602a429f5c`. La via WIFI_HOST_WAKE
riduce inoltre il margine a 0,0113 e 0,1821 mm nelle due pose,
rispetto a 0,20 mm richiesti.

Dopo il salvataggio e la ricarica, entrambe le pose conservano
121 firme DRC per UUID e XY, 917 coppie pregresse e le quattro
verifiche USB sulla copia composta. La nuova continuità
C1614.1–C1612.1 riduce le aperture grezze da 289 a 288 in ciascun
provino. In1 e In4 conservano i poligoni GND anche dopo refill,
con riferimento locale discontinuo come indicato in tabella.
I corti e le violazioni di distanza respingono entrambe le pose.
Saldo adottato zero. Per riprendere serve coordinare un riassetto
del tronco +3V3_IO o un passaggio su un altro strato. La qualifica
di corrente, caduta e disaccoppiamento resta aperta.

Per riprodurre le due pose, aggiungere `--south` dopo la directory
di output nel comando sopra e confrontare con `evidence-south.json`.
