# Phoenix RK3562 · Diagnosi delle uscite sul PCB a 89 aperture

[Studio del PMIC e dell’eMMC](phase5a-87/README.md) · [Confronto geometrico](phase5a-87/confronto.png) · [Controlli KiCad](phase5a-87/verifica-hdi.json) · [Piano di lavoro](../../PIANO-DI-LAVORO.md)

Il riferimento è il [checkpoint adottato a 89 aperture](../../experiments/phy-power-parallel/layout-auto-89-7cf1e0c7.json). Le due chiusure LPDDR4 della copia 4L portano a 87 aperture. Il [PCB sperimentale 5A](phase5a-87/studio-hdi/phy-joint.kicad_pcb) porta a 86 sulla sola copia con microvia HDI. L’integrazione richiede una decisione sulla tecnologia di fabbricazione. Il checkpoint adottato rimane invariato.

## Riproduzione in un ambiente separato

Usare la revisione del repository che contiene questo studio, con il checkpoint corrente ancora a `7cf1e0c7`, KiCad 10.0.7 per macOS e l’ambiente Python delle [prove LPDDR4](../../../tools/lpddr_search/README.md). La verifica rifiuta una base diversa. Dalla radice del repository eseguire il blocco seguente. La directory creata da `mktemp` consente di consultare i risultati dopo la prova senza sovrascrivere gli esperimenti locali.

```bash
(
  set -eu
  studio=hardware/phoenix-g1/migration-rk3562/review/diagnosi-89
  (cd "$studio" && shasum -a 256 -c SHA256SUMS)
  (cd "$studio/phase5a-87" && shasum -a 256 -c SHA256SUMS)
  prova=$(mktemp -d)
  echo "$prova"
  ln -s "$PWD/hardware" "$prova/hardware"
  tar -xf "$studio/fasi-1-4l.tar.xz" -C "$prova"
  cp -R "$studio/phase5a-87" "$prova/results/"
  cd "$prova"
  bash results/phase5a-87/verifica.sh
)
```

L’[archivio degli input](fasi-1-4l.tar.xz) conserva le estrazioni CAD, i programmi, i report e le copie delle fasi precedenti usati per il confronto. Esclude preferenze locali KiCad e log di esecuzione. I manifesti interni elencano solo i file inclusi. I percorsi storici `results/phase…` del piano sono relativi alla directory di prova. Il rapporto 4L è in `results/phase4l-87/README.md`. Gli ZIP locali delle singole iterazioni sono sostituiti dall’archivio cumulativo e dalla cartella 5A.
