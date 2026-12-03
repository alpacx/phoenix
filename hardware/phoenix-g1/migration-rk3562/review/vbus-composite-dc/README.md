# Caduta resistiva del delta VBUS nella composizione PWR/P10

La composizione `6f156b6250b25c01c083b206f4655a04ba134b34` ha PCB SHA-256 `caa47a4070fc4df3a657b366643086547f7de85ae94e68b13e292a3d28040ffc`. Il replay verifica che i quattro segmenti frontali aggiunti o sostituiti coincidano, per UUID e geometria, con il donor VBUS `94de18ae1486a50e8cc37344a18ae46bf847712bbb700d60c3c44b952598f6d9`. Ho riletto questi quattro segmenti dal PCB donor verificato per SHA-256. I tagli diagnostici della composizione distinguono le sezioni presso U24 dal ramo U15, che dispone di rame parallelo. [Evidenza della composizione](https://github.com/alpacx/phoenix/blob/6f156b6250b25c01c083b206f4655a04ba134b34/hardware/phoenix-g1/migration-rk3562/review/chassis-p10-pwr-vbus/evidence.json)

Le stime usano la resistività del rame a 20 °C di 1,724 × 10⁻⁸ Ω·m, lo stesso valore del modello donor. Per ogni tratto rettangolare si calcolano R = ρL/(wt), ΔV = IR e P = I²R. Il rame esterno documentato nello stackup candidato JLC06161H-3313 è **35 µm**. I **15,2 µm** documentati per gli strati interni servono qui solo come sensibilità ipotetica allo spessore. Le piste VBUS modificate sono tutte esterne. [Stackup candidato](../../../review/stackup-3313-candidate.json)

Ogni coppia sotto indica **mV / mW** sul solo tratto indicato. Le correnti sono imposte separatamente per il calcolo. La riga totale suppone la stessa corrente in tutti e tre i tratti.

| Spessore | Tratto dopo l’allargamento | R (mΩ) | 0,9 A | 1,5 A | 3 A |
|---|---|---:|---:|---:|---:|
| 35 µm | VBUS_RAW verso U24.9–13, 2,159 × 0,70 mm | 1,519 | 1,367 / 1,231 | 2,279 / 3,419 | 4,558 / 13,675 |
| 35 µm | VBUS_PROTECTED da U24.4–8, 1,600 × 0,70 mm | 1,126 | 1,013 / 0,912 | 1,689 / 2,533 | 3,378 / 10,133 |
| 35 µm | VBUS_PROTECTED a U15.3/4, 0,870 × 0,70 + 0,200 × 0,50 mm | 0,809 | 0,728 / 0,655 | 1,214 / 1,821 | 2,428 / 7,283 |
| 35 µm | Somma a corrente uguale | 3,455 | 3,109 / 2,798 | 5,182 / 7,773 | 10,364 / 31,091 |
| 15,2 µm | VBUS_RAW verso U24 | 3,499 | 3,149 / 2,834 | 5,248 / 7,872 | 10,496 / 31,488 |
| 15,2 µm | VBUS_PROTECTED da U24 | 2,592 | 2,333 / 2,100 | 3,889 / 5,833 | 7,777 / 23,332 |
| 15,2 µm | VBUS_PROTECTED a U15 | 1,863 | 1,677 / 1,509 | 2,795 / 4,193 | 5,590 / 16,770 |
| 15,2 µm | Somma a corrente uguale | 7,955 | 7,159 / 6,443 | 11,932 / 17,898 | 23,864 / 71,591 |

A 35 µm la somma geometrica scende da 4,758 a 3,455 mΩ. Per 3 A imposti in tutti i tratti il risparmio è 3,909 mV e 11,727 mW. La perdita del sistema completo comprende anche il resto del rame, i contatti, le vie, le protezioni e le diramazioni.

## Collo U15 e bilancio di alimentazione

Il collo U15 è lungo 0,200 mm e largo 0,50 mm. A 35 µm pesa 0,197 mΩ, pari al 24,3% della resistenza geometrica del raccordo. Con 3 A su quel collo la stima è 0,591 mV e 1,773 mW. Allargarlo idealmente a 0,70 mm risparmierebbe altri 0,056 mΩ, circa 0,169 mV a 3 A. Il donor documenta 0,250 mm di distanza da U15.9 GND alla sezione stretta. La prova larga fino al pad scendeva a 0,150 mm e violava la regola da 0,200 mm. Il taglio della sola sezione larga non interrompe U15.3/4 da C1902.1, mentre il taglio di entrambe le sezioni interrompe il collegamento. Il modello non assegna una corrente effettiva al collo o al rame parallelo. [Geometrie e prove del donor](calculations.json)

U24 è a monte sia di U15 sia dei carichi sempre alimentati. Applicando il caso di screening da 1,5 A su U24 e 1,2 A su U15, il rame modificato contribuisce per 4,939 mV e 7,117 mW a 35 µm, contro 6,820 mV e 9,851 mW prima. In questo modello la caduta stimata sugli interruttori a caldo è 159,6 mV, con 64 mΩ per U24 e 53 mΩ per U15. A 4,75 V in ingresso e per VIN ≥ VOUT + 1 V con VOUT radio di 3,584 V, restano circa 6,4 mV dopo i soli interruttori e 1,46 mV includendo questi tratti di rame. Restano da includere gli altri tratti e le tolleranze. Questo confronto riguarda la condizione di specifica del regolatore e non determina il dropout. [Screening a 1,5 A](../../README.md#ingresso-usb-c-da-15-a-sul-checkpoint-c468)

L’allargamento non cambia la soglia elettrica di U24, programmata a circa 2,68 A tipici, né la selezione o la soglia del ramo U15. Lo screening combinato a 4,75 V e 1,5 A lascia 1,32–1,74 W per SoC, PHY e perdite escluse dal modello dell’ingresso. Per il limite inferiore U15 ipotizzato con R1201 da 1,62 kΩ il residuo a valle è già −0,252…+0,161 W. Il risparmio calcolato di 2,733 mW nello scenario ripartito non risolve il budget. Il delta VBUS non varia la topologia dei rail PMIC o PWR/P10 nel confronto di connettività. Il profilo standard resta associato all’annuncio 3 A. L’ammissione 1,5 A è una variante di banco. I punti 0,9 e 3 A in tabella restano calcoli imposti sui singoli tratti e non dimostrano né abilitazione né portata continua. [Configurazione del selettore e bilancio](../../README.md#ingresso-usb-c-da-15-a-sul-checkpoint-c468)

I risultati sono stime DC a rame uniforme e temperatura fissata. Resistenze delle protezioni, perdite dell’intero percorso, transitori, ripartizione delle correnti, efficacia dei ritorni e temperatura locale richiedono verifica sul prototipo.

## Riproduzione

Eseguire `estimate.py` con il Python di KiCad e passare, nell’ordine, `evidence.json` della composizione, il PCB donor VBUS e `stackup-3313-candidate.json`. Lo script verifica il digest del donor e stampa i dati di [calcolo](calculations.json).
