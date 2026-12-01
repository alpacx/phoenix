# Corridoio Ethernet U1.W2 sul checkpoint dello strap

Il checkpoint dello strap resta a **292 unioni aperte su 190 reti**. La verifica della copia con il selettore USB ripete 914 coppie del layout e quattro del selettore. Il PCB conserva l'hash del checkpoint integrato. Le prove hanno individuato aperture locali sperimentali, senza una chiusura adottabile. [Checkpoint](../../experiments/phy-power-parallel/layout-eth-rxd2-strap.json) · [Evidenza](evidence.json)

## Siti W2

- **VDD_NPU e LCD_CS_N.** Attorno a x = 36,525 mm e y = 22,975 mm, otto posizioni su griglia ricostruiscono deviazioni di prova da 0,50 mm su In2 e 0,20 mm su In3. L'uscita frontale W2 richiede la rimozione dei cinque tratti di ETH_TXCLK. Tre siti danno una copia ricaricata con la sola nuova segnalazione della via W2 pendente. Gli altri cinque introducono anche conflitti di foro o rame. In tutti gli otto siti il ripristino di U1.Y2–R506.1 fallisce su griglia da 25 e 12,5 µm e al tentativo multistrato. Negli altri tre approfondimenti sono provate otto pose di R506 per sito e il ramo dalla via verso R509.1. Nessuno dei due passaggi si chiude.
- **Ritorno e dimensionamento NPU.** Sulle tre copie con la sola via pendente, il confronto di 914 coppie rileva una sola perdita, U1.Y2–R506.1. In1 e In4 perdono circa 0,572 mm² per piano attorno alla nuova via. Il confronto poligonale non rileva perdite sotto piste estranee rimaste invariate. Nel primo sito la parte sostituita del rail passa da 3,779 a 5,030 mm a larghezza invariata, da 7,558 a 10,060 quadrati geometrici. Una larghezza di deviazione pari a 0,60, 0,70 o 0,75 mm chiude almeno un terminale nel modello. La caduta sotto carico e il timing restano da qualificare.
- **+3V3_IO e VDD_GPU.** A x = 34,725 mm e y = 24,125 mm il ramo +3V3_IO da 0,25 mm trova una deviazione su In2. Il ramo GPU da 0,80 mm trova il terminale originale bloccato. Gli attacchi alternativi alla dorsale GPU da 0,60 mm a y = 22,90, 23,10, 23,35, 24,70 e 25,00 mm restano bloccati o senza percorso sul retro. Anche il fronte richiederebbe liberare il rame di ETH_TXD0 oltre al clock.
- **RXD3 indipendente.** Il rilascio del tratto iniziale e, separatamente, della derivazione frontale da 0,20 mm verso C514 non apre una via utile fra U5.22 e R510.2. I dodici tentativi coprono F.Cu, F.Cu/B.Cu e i quattro strati instradabili, con due guardie per le vie. Il rail +1V0_PHY resta nella geometria del checkpoint.

## Riproduzione

Dalla root con KiCad 10.0.7 su macOS. Lo script legge il checkpoint integrato e stampa le geometrie della ricerca senza salvare PCB.

```sh
K=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
T=hardware/phoenix-g1/tools/screen_eth_w2_corridors.py
"$K" "$T" gpu front
"$K" "$T" gpu tee --tee-y 24.7
"$K" "$T" npu assemble --center 36.525 22.975
"$K" "$T" npu width --rail-width 0.70
```

Le coordinate, i segmenti sostituiti, i profili dei router, i DRC per oggetto e i confronti dei ritorni delle copie sono conservati nel rapporto. [Risultati di prova](evidence.json)
