# ERC e parità schema–PCB LCSC

**Zero divergenze di rete sui pad comuni.** KiCad 10.0.7 conferma tutte le **285 reti nominate** dello schema nel catalogo PCB e sui pad. Il confronto include 2.008 istanze fisiche di pad su 378 footprint. Sui 373 riferimenti comuni risultano 2.003 istanze e 1.989 chiavi distinte, di cui 1.987 numerate. La parità riguarda le assegnazioni di rete. Il checkpoint contiene ancora collegamenti da instradare. [Inventario per pad](pad-reconciliation.tsv) · [Esito e SHA-256](verification.json)

## Selezione dello schema

La base è il PCB LCSC `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il riferimento più aggiornato compatibile fra gli integrati esaminati è `runs/schematic-mdio/integrated/phoenix-g1.kicad_sch`, con i fogli della revisione MDIO e il progetto/librerie dell'integrato eMMC. L'export ripete i 1.996 nodi del seed eMMC e include le correzioni di variante componente, fra cui R514 a 1,5 kΩ, R8101 e L501/C511/C515. U22/U23 risultano `C138714` e U26 `C43590`, in accordo coi campi LCSC del PCB. [Revisione storica schema–PCB](../../experiments/phy-power-parallel/routed-schematic-review.md) · [Schema MDIO](../../experiments/phy-power-parallel/runs/schematic-mdio/integrated/phoenix-g1.kicad_sch)

Il foglio Ethernet ESD e il simbolo del coupon U22 a due coppie, esportati insieme su un'altra copia, cambiano **solo U22.6**, da NC generato a `ETH_MDI1_N`. Nel PCB LCSC U22.6 è privo di rete. Il coupon introduce quindi una divergenza sul checkpoint LCSC e resta un riferimento sperimentale. [Evidenza della variante U22](../../experiments/phy-power-parallel/runs/u22-320-two-jack-pairs-transfer/schematic-and-phy-parity.json)

## Eccezioni di parità

| Caso | Esito |
| --- | --- |
| 314 chiavi comuni con rete sintetica KiCad `unconnected-(…)` | Una sola occorrenza per gruppo sintetico, corrispondente a rete vuota sul pad PCB. Entrambi i valori restano leggibili nell'inventario. |
| DS1, solo schema | Mancano tutti i 13 terminali del display sul PCB. Dieci sono assegnati a reti funzionali e tre sono NC. È la stessa assenza già registrata nel confronto storico. |
| H8101–H8105, solo PCB | Cinque riferimenti meccanici senza rete. |
| J2, U6, J3 | Sei chiavi comuni sono prive di nodo e di rete, corrispondenti a otto istanze fisiche. J2 e U6 hanno due piazzole senza numero ciascuno, J3 quattro piazzole MP1–MP4. |
| Identità e footprint | I 12 riferimenti con differenze di campo coincidono con l'audit storico. Gli otto C230x e U2 hanno il nome di footprint senza prefisso. J3, R201, R8101 e U2 conservano differenze testuali nel valore. |

## Risultato ERC e limiti

Con il tavolo librerie del progetto eMMC, l'export MDIO segnala 17 errori `power_pin_not_driven`, l'avviso `isolated_pin_label` su `USB_SHIELD` e tre avvisi di tabella footprint per L501, C511 e C515. Nella copia con i percorsi locali di `Phoenix_Compact` e della libreria KiCad `Capacitor_SMD` presenti, spariscono i soli tre avvisi di tabella. Non sono stati ritoccati simboli, connessioni o severità della variante MDIO selezionata.

Rimangono i **17 errori storici di ingresso alimentazione senza driver riconosciuto** e l'**avviso storico USB_SHIELD**. I 18 eventi coincidono con l'ERC eMMC archiviato per foglio, tipo, severità e coordinate. Il report riporta i singoli riferimenti, le reti ERC e i quattro controlli già ignorati dal progetto. I 17 errori richiedono verifica del modello delle sorgenti e delle alimentazioni prima dell'uso produttivo. La parità di rete da sola non risolve l'ERC né l'assenza del footprint DS1. [ERC storico](../../experiments/emmc-system/system/review/integrated-erc.json)

## Riproduzione

Dalla radice del worktree, con l'installazione macOS KiCad 10.0.7. I file nativi `mdio-resolved.xml` e `mdio-resolved-erc.json` e gli export di controllo restano nella directory temporanea. La verifica riproducibile normalizza percorso assoluto e data dell'header XML e usa foglio, tipo, severità e XY per confrontare l'ERC. La firma canonica della netlist e l'inventario preservano tutte le assegnazioni.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/3.9/bin/python3"
r=hardware/phoenix-g1/migration-rk3562/review/erc-lcsc-parity
scratch=$(mktemp -d)
export KICAD10_SYMBOL_DIR="$k/SharedSupport/symbols"
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
export XDG_CACHE_HOME="$scratch/cache"
mkdir -p "$XDG_CACHE_HOME"
"$p" -B "$r/reconcile.py" "$scratch"
cmp "$scratch/verification.json" "$r/verification.json"
cmp "$scratch/pad-reconciliation.tsv" "$r/pad-reconciliation.tsv"
```
