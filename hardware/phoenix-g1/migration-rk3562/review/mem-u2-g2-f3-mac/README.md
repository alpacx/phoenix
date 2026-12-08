# MEM-U2-G2-F3-MAC

Due pose reali da 0,20 mm su F.Cu, in copia privata del checkpoint LCSC
`8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
La finestra x25,95–27,55 e y5,05–6,50 mm lascia fissi land, fori, segnali
e componenti. G2 raggiunge già L403.2 sul padre, mentre F3 è isolato.

| Posa | Lunghezza | Aperture dopo reload | Nuove segnalazioni DRC |
|---|---:|---:|---|
| Diagonale diretta | 1,031 mm | 288 | 1 incrocio con la pista DQ3_A `56e35d49-820f-4fac-b715-5ea77a2bcbc5` |
| Deviazione a sud di DQ3_A | 1,350 mm | 288 | 6, tra cui corto a U2.G3 e clearance foro della via DQ3_A `74317f14-1783-411f-a21e-62a1a2da173a` |

La deviazione lascia 0,0109 mm dal rame della via contro 0,0762 mm
richiesti e 0,2348 mm dal foro contro 0,2500 mm richiesti. La distanza
dalla pista GND `09917c04-8448-4f4d-981f-e461f8be4fd7` è 0,0667 mm
contro 0,2000 mm richiesti. Per riprendere la soluzione frontale, coordinare
una riposa del lancio DQ3_A e del ritorno di G3 o una geometria fuori
dalla finestra. Questo replay non dimostra l'impossibilità di altre pose.

Ogni PCB ricaricato conserva 121 firme DRC preesistenti per tipo, gravità,
UUID e XY, le 917 coppie pregresse e le quattro coppie del selettore USB.
F3 risulta topologicamente connesso a G2 e L403.2 in entrambe le prove.
L'intersezione dei poligoni GND salvati su In1 e In4 dà 0 mm² guadagnati
e 0 mm² persi. Le regressioni DRC respingono entrambe le pose. Il PCB
adottato resta a 289 aperture e il saldo adottato è zero. Caduta sul rail
sotto carico, integrità DDR e fabbricazione restano da qualificare.
Tempo effettivo di progettazione non registrato separatamente.

## Riproduzione

Dalla root del feature branch, eseguire con KiCad 10.0.7. Il replay
riutilizza gli strumenti del progetto per inventario del rame e
composizione del selettore USB. I file PCB generati, gli hash e le firme
DRC permettono il confronto con [evidence.json](evidence.json).

```sh
p=hardware/phoenix-g1/migration-rk3562
out=$(mktemp -d)
ki_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$ki_python" "$p/review/mem-u2-g2-f3-mac/trials.py" \
  "$p/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc" "$out" > "$out/evidence.json"
```
