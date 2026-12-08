# Revisione distinta e approvvigionamento RK3562 — batch13-pwr-local

Al **30 novembre 2026**, il PCB contiene **359 siti per componenti**. Di questi, **354** hanno un MPN e un codice JLCPCB associati nello schema candidato, inclusi tre siti con un conflitto nei metadati PCB. Cinque passivi dell’alimentazione accessori restano senza MPN. Il display DS1 ha un MPN nello schema e nessuna impronta sul PCB. La distinta serve alla revisione tecnica. L’export per assemblaggio resta bloccato.

## Parità con il checkpoint

Il confronto parte dal [checkpoint PWR](../experiments/phy-power-parallel/layout-batch13-pwr-local.json), SHA-256 `750e92678362151ab986f7998f6e4f35aeaacca0d2d714ff8fcd9d0afc1aaf37`, e dalla [netlist del candidato MDIO](../experiments/phy-power-parallel/runs/schematic-mdio/netlist.xml), SHA-256 `cbf2d416b60a5f9b58bd1d92e9066dc76a25ceb5aebcf27c855715c61e77f523`. La variante MDI con U22.6 connesso a ETH_MDI1_N appartiene a [uno studio separato](../experiments/phy-power-parallel/runs/u22-320-two-jack-pairs-transfer/schematic-and-phy-parity.json). In batch13-pwr-local U22.6 è senza rete e la netlist MDIO riproduce questa assegnazione.

- I **378 footprint** si ripartiscono in 359 siti per componenti, 14 test point esclusi dalla BOM e i cinque fori H8101–H8105 gestiti come lavorazioni del PCB. Lo schema contiene 374 riferimenti, inclusi i 14 test point e DS1. Il confronto verifica 2.003 istanze di piazzola sui 373 riferimenti comuni, con 1.987 identificativi numerati distinti. Nomi di rete concordanti, trattando le etichette KiCad `unconnected-*` come terminali senza rete. Restano senza pad dieci terminali funzionali e tre NC di DS1.
- Il confronto con batch13 conferma gli stessi riferimenti, valori, ID footprint, attributi, campi `LCSC Part` e geometrie locali di pad. Si spostano C415 e C424. C415 resta CL05A105KA5NQNC (C52923, 0402), C424 resta CL21A226MOCLRNC (C398815, 0805).
- U2 e C2301–C2308 perdono il prefisso di libreria nell’ID del PCB. L’audit confronta geometria e strati di ogni pad con la libreria locale, applicando la specchiatura per i componenti sul retro. U2 ha 200 pad concordanti. U2 e J3 riportano suffissi di maturità diversi nei valori, con MPN identificato nei campi dello schema. R201 e R8101 differiscono nel testo di qualifica e conservano rispettivamente 240 Ω e 2,1 kΩ. Il datasheet, il land pattern e la qualifica produttiva rimangono riferimenti distinti.

| Riferimenti | Eccezione | Conseguenza |
|---|---|---|
| U22, U23 | Schema e valore PCB indicano TPD4E05U06DQAR (C138714). Il campo `LCSC Part` vale C90627, che identifica TPD4EUSB30DQAR assegnato a U7/U8/U9. | Riconciliare il campo prima degli export. Quotazione del modello previsto nella distinta di revisione. |
| U26 | Schema e valore PCB indicano TPS62130RGTR (C43590). Il campo `LCSC Part` vale C81563, che identifica TPS62132RGTR assegnato a U17. | Riconciliare il campo prima degli export. Quotazione del modello previsto nella distinta di revisione. |
| C8101, C8102, C8103, R8102, R8103 | Cinque footprint 0402, valori 1 µF, 1 µF, 22 nF, 100 kΩ e 100 kΩ. Campi MPN `UNQUALIFIED`. | Selezione elettrica e approvvigionamento aperti, esclusi dal subtotale. |
| DS1 | N096-1608TBBIG11-H13 (C2890616), flex a 13 contatti da 0,70 mm. | Serve la controparte FPC compatibile con spessore, lato di contatto e piega nell’assieme. Il prezzo riguarda solo il display. [Revisione schema e flex](../experiments/phy-power-parallel/routed-schematic-review.md) |
| J2, J3 | J2 HR911130A è passante. J3 si riferisce al solo connettore sulla scheda base. | Confermare il processo di assemblaggio per J2 e la distinta separata della figlia per la controparte DF40. [Quote e interferenze](mechanical-batch13-pwr-local.md) |

## Configurazioni e scostamento dalla distinta del 18 novembre

| Riferimento | Distinta del 18 novembre | Batch13-pwr-local |
|---|---|---|
| L501 | ANR4030T2R2M (C6364806) | AFE252012S2R2MBT (C22459322), corpo 2,5 × 2 mm. Il candidato porta la DCR massima da 39 a 65 mΩ. |
| C511 | CL05A475MP5NRNC (C23733, 0402) | CL10A475KP8NNNC (C1705, 0603). |
| C515 | CL05A475MP5NRNC (C23733, 0402) | CL10A475KO8NNNC (C19666, 0603, 16 V). |
| R514 | RC0402FR-071K8L (C163481, 1,8 kΩ) | RC0402FR-071K5L (C114759, 1,5 kΩ). |
| R8101 | MPN aperto | 0402WGF2101TCE (C25877, 2,1 kΩ, 1%). |
| U8101 | TPS259531DSGR (C2155674) | Stesso MPN e codice, ricavato dal footprint `Import_C2155674` e confermato dal catalogo. Quantità totale C2155674 pari a due con U15. |

I tre componenti del convertitore PHY del candidato sono già nelle posizioni e nelle impronte del checkpoint, con qualifica elettrica ancora aperta. C513 rimane 100 nF 0402 C1525. Il [coupon C513 bulk 16 V](../experiments/phy-power-parallel/load-c513-16v-checkpoint.json) è fuori dalla distinta. La [variante selettore USB](../experiments/usb-current-selector/verification.json) aggiunge due siti 0402 per lo stesso MPN 0402WGF0000TCE (C17168). La configurazione geometrica di prova prevede R1104 montato per l’ammissione a 3 A e R1105 DNP. La prova a 1,5 A usa R1105 in luogo di R1104, sempre un solo ponticello. Se si qualifica il selettore per adozione, la voce C17168 passa da cinque a sei pezzi montati. I due siti sono assenti dal PCB base. [Distinta storica](../../reports/bom-2026-11-18/BOM-attuale.md) · [Revisione convertitore Ethernet](../experiments/phy-compact-inductor/component-review.json) · [Prova di coesistenza USB](../experiments/phy-power-parallel/runs/batch13-pwr-local/usb.json)

## Prezzi e disponibilità pubblici JLCPCB

Lettura diretta di **83 pagine prodotto**, dalle 15:14:10 alle 15:15:34 UTC. Il [prospetto a 83 righe](bom-batch13-pwr-local-jlc.tsv) raccoglie MPN, riferimenti, quantità, package dichiarato, prima fascia di prezzo, `initialPrice`, campi inventario, minimi esposti e URL per ogni codice. Gli MPN coincidono con i modelli delle pagine. Il package pubblicato è un riscontro di catalogo. Pitches, geometria dei terminali, orientamento e montaggio richiedono i disegni specifici. Il valore `pcb_qty` è il numero di siti nel checkpoint, inclusi quelli con metadati da correggere.

| Riferimento | Codice | USD unitari, fascia 1+ | Prevendita | Overseas |
|---|---|---:|---:|---:|
| U1 RK3562 | [C29779896](https://jlcpcb.com/partdetail/C29779896) | 11,9075 | 65 | 70 |
| U2 LPDDR4 | [C2912103](https://jlcpcb.com/partdetail/C2912103) | 25,1275 | 84 | 87 |
| U8001 eMMC | [C499918](https://jlcpcb.com/partdetail/C499918) | 20,5125 | 94 | 161 |
| U25 AP6256 | [C5248079](https://jlcpcb.com/partdetail/C5248079) | 8,3015 | 4.952 | 5.033 |
| U4 RK809-5 | [C2939628](https://jlcpcb.com/partdetail/C2939628) | 2,3970 | 1.189 | 1.218 |
| U5 RTL8211F-CG | [C187932](https://jlcpcb.com/partdetail/C187932) | 1,1829 | 65.920 | 66.371 |
| J1 USB-C | [C565324](https://jlcpcb.com/partdetail/C565324) | 1,8605 | 9.982 | 10.037 |
| J2 RJ45 | [C54408](https://jlcpcb.com/partdetail/C54408) | 2,4692 | 21.266 | 27.753 |
| L501 | [C22459322](https://jlcpcb.com/partdetail/C22459322) | 0,0393 | 5.863 | 5.870 |
| U12 supervisore | [C43698](https://jlcpcb.com/partdetail/C43698) | 0,4594 | **0** | 60 |
| R1905 33,2 kΩ | [C185338](https://jlcpcb.com/partdetail/C185338) | 0,0031 | **0** | 2.873 |

Tutti i record hanno `stockCount: null` e `assemblyComponentFlag: false`. Lo stock immediatamente allocabile per PCBA rimane non verificato per tutti gli 83 codici. Per U12 e R1905 la disponibilità nel canale di prevendita è zero malgrado il conteggio overseas positivo. U1, U2 e U8001 sono i tre codici di maggiore valore e mostrano 65, 84 e 94 unità in prevendita. Eventuali disponibilità effettive, minimi, scarti e processo THT vanno confermati con una quotazione per il lotto.

**Subtotale teorico di listino 1+ per i 354 siti con codice sul PCB: 94,8035 USD.** Aggiungendo il display fuori PCB, si arriva a 96,6443 USD per 355 componenti identificati. Sono inclusi i prezzi di listino di U12 e R1905 anche con prevendita a zero. Per questi due codici `initialPrice` differisce dalla prima fascia esplicita, perciò il calcolo usa `prices[].productPrice` della fascia che parte da 1. Il subtotale esclude i cinque passivi senza selezione, controparte display e figlia, selettore USB, meccanica, PCB, assemblaggio, commissioni, spedizione e imposte. I 92,9121 USD del [18 novembre](../../reports/bom-2026-11-18/BOM-attuale.md) sono un dato storico ottenuto con una distinta e una lettura di listino diverse. In particolare, l’eMMC è passata da 17,7750 a 20,5125 USD.

## Riproduzione

Dalla root del repository con KiCad 10.0.7. L’audit legge PCB, netlist e librerie, controlla gli hash dei PCB e produce JSON su stdout.

```sh
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
REVIEW=hardware/phoenix-g1/migration-rk3562/review
"$PY" "$REVIEW/audit-bom-batch13-pwr-local.py" > /tmp/phoenix-bom-batch13.json
```

Per ripetere una lettura pubblica senza scrivere nelle directory di sourcing, richiamare `fetch` dal lettore esistente. I codici da aggiornare sono nel campo `groups` del JSON e nel prospetto. Per il subtotale, moltiplicare `usd_1plus` per `pcb_qty` e sommare. Usare `qty` per includere il display.

```sh
PYTHONPATH=hardware/phoenix-g1/tools python3 - <<'PY'
import datetime
from jlc_public_part import fetch

code = "C29779896"
item = fetch("https://jlcpcb.com/partdetail/" + code)
assert item["componentCode"] == code
print(datetime.datetime.now(datetime.timezone.utc).isoformat())
for key in ("componentModelEn", "componentSpecificationEn", "canPresaleNumber",
            "overseasStockCount", "stockCount", "assemblyComponentFlag"):
    print(key, item.get(key))
print(next(p["productPrice"] for p in item["prices"] if p["startNumber"] == 1))
PY
```
