# Ripresa SECTION-POWER

**Sospeso. Copia privata 287 → 287 aperture su 189 reti, zero chiusure ammissibili. PCB adottato 287 → 287, zero adozioni.** Il [combinato salvato](combinato-usb.kicad_pcb) comprende il checkpoint e la fixture USB. Nessuna delle nuove ipotesi è passata dallo screening a un delta di rame.

## Presa in carico e base

Il file BACKLOG del worktree operativo e il blob di `origin/hardware` a `8af2eb515eca41931226a9a6680fc00309795a19` coincidono byte per byte. SECTION-POWER è In lavorazione per `phoenix-server` su `feature/section-power`. I lock SECTION-POWER e zona-sezione-POWER riportano lo stesso titolare, il worktree corrente e il padre `1a3195c49906544357f3d59a88b3617e63b91744`. La verifica usa il riferimento remoto disponibile localmente. Il PCB estratto dal commit padre, il manifest C1612+R1503 e la copia privata concordano sullo SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. Il commit `1448b6e` conserva la consegna precedente.

I tre approfondimenti sono screening su copia privata. I lotti storici C1638, C1607 e C1613/C1615 figurano come sospesi e le loro riserve sono tuttora presenti. Le prove rispettano i perimetri di quelle finestre e non presumono una riattivazione delle deleghe di rame. PWR, U4, escape U1, ETH/PHY, memoria, storage e le altre riserve rimangono in capo ai rispettivi titolari. [Inventario di sezione con XY, strati e UUID](../inventario.json) · [Geometria degli oggetti di partenza sui tre sottogruppi riprovati](geometria-padre.json).

## Esiti per gruppo

| Gruppo | Aperture | Causa del blocco |
|---|---:|---|
| io-c1638 | 2 | Sei nuove pose, comprese quattro rotazioni oblique, con piste B.Cu da 0,25 mm e ritorno candidato da 0,30 mm. Due pose trovano il raccordo GND nello screening. Nessuna trova una sede PTH legale raggiungibile da U1.1M4 o dalla dorsale In2, anche nel sondaggio ottimistico che omette il passivo. |
| io-u1 | 1 | La transizione F.Cu/B.Cu presso (46,575; 22,025) resta fuori dalla delega storica per U1.1M4. |
| vdda-feed | 2 | Richiesta aperta sulle due sedi di C462, sul lancio U4.20 e sull'innesto B.Cu. Serve ripristinare C462.2 preservando C1629/C1630. |
| vdda-u1 | 2 | Le sfere U1.1M11 e 1M13 richiedono un lancio quotato sotto la riserva escape U1. |
| cpu-c1607-sorgente | 1 | Con rame e ritorno fissi, griglia da 12,5 µm e pista da 0,20 mm, nessun percorso diretto B.Cu né PTH comune B.Cu–In3. Distanza minima tra frontiere 10,047 mm. +5V_MAIN e GND delimitano il lato C1607; +1V0_PHY e GND delimitano il lato L1001. |
| cpu-bypass-sud | 2 | C1605–C1607 resta nella riserva Mac sospesa dopo due pose con 4 e 6 nuove violazioni. C1607–C1606 entra nella riserva escape U1. |
| cpu-c1608 | 1 | Manca una sede B.Cu autorizzata presso (36,90; 17,70) per ricostruire insieme il ramo e C1608.2. |
| cpu-c1014 | 1 | Manca la nuova sede autorizzata al confine ETH/PWR e un riassetto locale che conservi il ritorno C1014.2 e il margine da CPU_SW. |
| gpu-carico | 2 | Riserva del lotto Mac. Due prove con 41 e 29 nuove firme DRC e margini foro–land 0,040 e 0,000 mm contro 0,250 mm. Serve un sito PTH compatibile con DDR e FLASH. |
| gpu-banco | 1 | Il feed L402.2–C432.1 richiede un corridoio coordinato PWR/U4/IO-J3. La finestra del ramo U1 e quella della compensazione non coprono il feed. |
| gpu-compensazione | 2 | Corti VDD_GPU–VDD_GPU_COM nelle pose est e ovest. Courtyard in conflitto con C442, sotto riserva IO/J3. |
| logic-u1 | 2 | U1.1G10–C1609.1 e l'innesto del banco C1612 richiedono accesso quotato a escape U1 e preservazione del ramo +3V3_IO. |
| logic-bypass | 2 | Nessuna sede individuale o coppia di sedi entro 4 mm da L401.2 su F.Cu o B.Cu, griglia 50 µm e rotazioni di 15°. Gli ingombri principali sono L401, J2 e L403 sul fronte e C1011, U25 e J2 sul retro. Restano fissi i ritorni dedicati e il banco C1612. |
| logic-dorsale | 1 | La finestra L401.2 consente il rilancio locale. Manca un perimetro concordato per la dorsale fino al banco B.Cu. |
| logic-compensazione | 1 | Il lancio U4.13 verso (82,43; 18,75) ricade nella riserva PMIC e sul lato di espansione. |
| pmic-u4 | 4 | +3V3_PMU, U4.12–L401.1 e U4.9–L402.1 sono interfacce PWR/U4. Il riassetto interessa i nodi di commutazione e i ritorni PMIC. |

## Verifiche e riproduzione

Refill e reload riproducono byte per byte il padre. Il replay USB ricostruisce la stessa copia privata della consegna storica e raggiunge lo SHA-256 `4491871b58188673531ad40e8d122bef1299cd3f50f7900afd51817ff3e99ee1`. I DRC con librerie risolte preservano tutte le 121 firme per tipo, severità, UUID e XY e i conteggi delle 189 reti aperte. Rispetto al DRC archiviato, nel replay cambiano 34 rappresentanti delle aperture a parità di conteggio per rete. L'audit nativo verifica 917 coppie pregresse, quattro C1612/R1503, quattro USB e le due coppie locali U1.1M4–U1.1K3 e C1638.2–U4.69. Sul padre ricaricato l'inventario dei 53 pad coincide byte per byte. Il primo DRC nella sottodirectory di refill aveva 199 segnalazioni di libreria, risolte puntando la tabella privata alle librerie del checkpoint prima di ripetere il DRC. Passano i tre test del comparatore DRC. [Verifica del combinato](verifica-combinato.json).

Usare la [ricetta del lotto precedente](../README.md#verifiche-e-riproduzione) con KiCad 10.0.7. Registrare la geometria con `geometria-padre.py PCB`. Per la ripresa CPU eseguire lo script storico con `12500 200000 200000 PCB`. Per IO sostituire la riga `poses=` con la seguente e avviare lo script storico con `PCB 12500 --survey-tap`.

```python
poses=[(39650000,23225000,180),(39975000,23525000,180),(40125000,23450000,45),(40350000,23400000,135),(40600000,23175000,-45),(39925000,22975000,-135)]
```

Per LOGIC eseguire lo script storico con `PCB 50000 15 MANIFEST`. [Prova IO](screen-io.json) · [Prova CPU](screen-cpu.json) · [Prova LOGIC](screen-logic.json).

## SECTION-MEMORY

Riletta la nota di riapertura di `0b471cf`. La prova F3 isolata in directory nuova è già consegnata in `eda94c1` e la riga corrente su `origin/hardware` e nel registro operativo è Sospeso. Il lock punta al worktree MEMORY. La ripresa POWER non ha eseguito una seconda prova MEMORY. Le evidenze già consegnate distinguono F3 isolato, 287 → 286 con un solo nuovo foro e margine nominale di 15,389 µm sul minimo foro–land verso U2.G3, dal combinato F3+U3, 287 → 285 con margine U3 di 3,892 µm. F3 scende a 240,389 µm di distanza foro–land sotto uno scostamento radiale simulato di 25 µm. F3 e combinato restano in attesa CAM. Zero adozioni.
