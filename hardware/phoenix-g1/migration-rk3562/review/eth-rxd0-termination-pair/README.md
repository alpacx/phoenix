# R507 e R526 con clock di ricezione fisso

Il PCB di riferimento è PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. L'unione U5.25 verso il gruppo posteriore R507.2–R526.1 resta aperta.

Il test misura l'uscita U5.25 prima e dopo aver parcheggiato insieme R507 e R526 e rilasciato i quattro tratti locali incidenti, in memoria. Via e segmenti PHY_RXCLK, PHY_RXD1, rail residui e zona Wi‑Fi restano fissi. Le regioni frontali coincidono a ogni passo e con entrambe le guardie. Si ottengono 29 celle a 25 µm e 59 a 12,5 µm e zero centri di via passante da 0,45/0,20 mm. La rimozione diagnostica isola il limite del lancio prima di impegnare un ripristino delle resistenze sul retro.

La seconda prova valuta se una delle due resistenze possa stare sul fronte per ricevere direttamente U5.25 a rame locale rilasciato. L'altra resta parcheggiata nel modello. Per ogni resistenza vengono provate 194.000 pose, con passo 25 µm e 16 rotazioni. Solo 36 pose evitano gli altri ingombri, e nessuna rispetta la distanza dal rame estraneo. La finestra è x 61,900–65,000 mm e y 27,000–29,400 mm. I pad del componente esaminato mantengono le dimensioni originali.

Come ipotesi indipendente lato MAC, la prova con forme KiCad esamina lanci rettilinei da U1.W1 verso ovest, fino a 1,20 mm in X e 0,80 mm in Y, con passo 12,5 µm. A nord-ovest nessun sito rispetta i pad fissi. A sud-ovest 32 centri rispettano i pad, ma tutti richiedono di modificare almeno ETH_TXCLK, ETH_TXD0, LCD_CS_N e VDD_NPU. Ventuno interferiscono anche con VDD_GPU. Il risultato riguarda i lanci diretti nella finestra provata.

Nessuna geometria raggiunge la verifica nativa come candidato. Il PCB adottato e la verifica delle 917 coppie layout e quattro USB restano invariati al medesimo hash.

## Riproduzione

Dalla radice del worktree, con `$K` impostato al Python di KiCad:

```sh
D=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
R=hardware/phoenix-g1/migration-rk3562/review/eth-rxd0-termination-pair
T=hardware/phoenix-g1/tools
pcb="$D/runs/eth-cfg-ext/phy-joint.kicad_pcb"
export PYTHONPATH="$PWD/$T"
"$K" -B "$R/release.py" "$pcb" fixed
"$K" -B "$R/release.py" "$pcb" released
"$K" -B "$R/front_pose.py" "$pcb" R507
"$K" -B "$R/front_pose.py" "$pcb" R526
"$K" -B "$R/mac.py" "$pcb" W1
```
