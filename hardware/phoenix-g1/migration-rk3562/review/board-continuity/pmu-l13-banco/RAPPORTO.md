# VCCA1V8_PMU da U1.1L13 al banco C1631 e C1632

**140 aperture su 128 reti**. La sfera L13 entra nel gruppo dei due condensatori del SoC. Rimangono da raggiungere U4.5 e C467, riservato al bypass del regolatore. Il ramo non è ancora alimentato dal PMIC.

## Origine e riproduzione

Padre di registro `8d73e3beecee07c9e51a87e272a63ec4de0bf70d`, `layout-auto-141-cfc2195f.json`, SHA-256 del manifest `92188a08ae421457f82e5a75082d407bce57cb2baea25f3ffc9a8b0637c4b072`. PCB padre `cfc2195f5ce9f4d7344f2a574d3069ae433c9d922db8eeca72b554a3544e42b6`. PCB ricaricato `b14ae1c131763c38d64b8f8029173de201169794742edd5c3a241e92d59125b1`.

Da `review/board-continuity` eseguire `PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash replay-pmu-l13-banco.sh`. Ricostruzione e ricarica su copia in TMPDIR. Il [percorso](route.json) specifica dodici riposizionamenti e il delta per UUID con 74 elementi tolti, sei modificati e 90 aggiunti. Regole, progetto e riferimenti alle librerie conservati. Il replay controlla 106 identificatori riservati, le finestre AON, U2 e l’area di H8105.

## Geometria

- Accesso da 200 µm sul fronte al foro passante 0,45/0,20 mm in (46,019 · 21,717). Sul retro due raccordi da 350 µm raggiungono i positivi. Il rame planare cumulato della rete misura 1,921322 mm. Le distanze in pianta da L13 scendono da 10,4726 a 0,7920 mm per C1631 e da 9,7532 a 0,9494 mm per C1632.
- La via di +3V3_PMU passa a (44,717 · 21,715). Lancio a 350 µm fra L11 e L12 in luogo dei 500 µm iniziali, stesso calibro del ramo su In3. PMIC_SDA e VDDA0V9_PMU restano a 200 µm sugli strati interni. VDDA_0V9 resta a 300 µm.
- La diramazione +1V1_LPDDR4 fra (46,120 · 23,380) e (47,385 · 21,800) passa da 900/800 a 970/960/880/800 µm. La somma geometrica di lunghezza divisa per larghezza passa da 2,35610 a 2,34643, senza attribuire al rapporto una misura di resistenza. Dati e clock DDR invariati.
- Ruotano C1606 e i quattro condensatori analogici vicini al banco. TP1 va nella sede liberata sul retro. Restano 800 µm per VDD_CPU, 300 e 380 µm per VDD_LOGIC e 500 µm per i raccordi posteriori +3V3_IO. C1681 e C1682 traslano di 320 µm verso est per consentire il ritorno di C1643 fra C1632 e C1682. USB_AVDD_1V8 rimane a 300 µm sul retro. Il ramo dati USB è invariato.

## Verifiche

La [ricarica](verifica.json) verifica 2.008 piazzole, 1.070 coppie e 1.114 controlli, inclusi i raccordi pregressi del reset e della protezione termica. Le isole passano da 426 a 425 con l’unica fusione dichiarata. Eliminando su copie diverse il foro o il lancio da L13 si ripristinano tutte le 426 isole di partenza. Il [delta DRC](drc-delta.json) conserva le 121 firme pregresse per UUID e posizione. Tra le indicazioni di apertura 35 scompaiono e 34 compaiono, con saldo per rete pari a −1 solo su VCCA1V8_PMU. L’[overlay USB](selector.json) ripete i quattro controlli e restituisce lo stesso saldo per rete e le stesse firme.

I [32 controlli di sezione](vincoli.json) verificano fra l’altro la continuità del nuovo percorso dopo erosione di 99 µm su F e 174 µm su B. Il massimo raggio intero continuo verificato fino a 125 µm varia sui contatti seguenti.

| Sfere | Padre, µm | Candidato, µm |
|---|---:|---:|
| GND K13–J13 | 123 | 89 |
| +3V3_PMU L11–L12 | 107 | 101 |
| +3V3_IO H14–M14 | 48 | 99 |

La riduzione su K13 è concentrata alla sfera fra i due fori, il corpo del raccordo di massa supera 99 µm. Riesaminare quel contatto con le tolleranze del fabbricante.

| Residuo minimo da Gerber, Excellon e courtyard | µm |
|---|---:|
| Pista verso rame | 1,148593 |
| Pista verso foro | 1,586392 |
| Piazzola spostata verso rame | 6,205149 |
| Piazzola spostata verso foro | 7,004181 |
| Corona via verso rame | 1,000768 |
| Foro via verso rame | 0,499002 |
| Foro via verso piazzola | 0,934869 |
| Foro verso foro | 201,000768 |
| Anello oltre 100 µm | 25 |
| Courtyard di C1634 e R1602 | 7,094638 |

[Misure per oggetto](margini.json). In1 e In4 restano ciascuno un poligono con perdita di 0,739758 mm² e recupero di 0,354690 mm². Nessuna proiezione scoperta oltre gli antipad propri sulla nuova rete, su DDR, USB o Wi-Fi. Sulle piste coinvolte restano fino a 162,19 µm² su VDDA0V9_PMU, 78,47 su +3V3_PMU e 3,29 su PMIC_SDA. La piazzola L11 preesistente ha 2.678,6 µm² oltre il proprio antipad.

Restano 321 vie GND comuni ai piani. La via di L13 dista 1,041 mm dalla massa più vicina. Fra 569 vie non GND pregresse cambia in peggio solo +3V3_PMU, da 0,6583 a 0,7990 mm rispetto alla stessa massa. Restano aperte le qualifiche CAM, assemblaggio, alimentazione, integrità del segnale e ritorni ad alta frequenza. I residui sotto il micron sono valori nominali.
