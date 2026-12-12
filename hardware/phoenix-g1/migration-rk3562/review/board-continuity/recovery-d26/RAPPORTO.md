# Ingresso RECOVERY_ADC del SoC

U1.D26 raggiunge R1504.1 e TP10.1. Dopo refill e ricarica KiCad conta 238 aperture su 173 reti, una in meno del padre. Il confronto integrale delle isole di pad trova soltanto la fusione prevista. Passano 972 coppie cumulative, 144 controlli locali e quattro coppie del selettore USB. Il DRC conserva tutte le 121 firme per tipo, gravità, UUID e posizione. Padre ufficiale `layout-auto-239-6f842366.json`. SHA-256 del candidato `85099056ed991a3084221011f3897259c0e85c2c58bec560a14466f20925082f`. [Continuità](verifica.json) · [Delta DRC](drc-delta.json) · [Selettore](selector.json)

La pista ADC da 0,20 mm misura 6,775 mm sul fronte e 1,333 mm sul retro. Una via passante da 0,45/0,20 mm in (54,59; 12,88) mm raccorda le facce. Sul fronte il ritorno di U1.E27 prosegue con un raccordo da 0,30 mm verso il ramo da 0,50 mm. E25, E26 ed E27 mantengono il ritorno a U4.69. Su In3 le deviazioni di EXP_I2C_SCL ed EXP_SPI_MOSI aggiungono rispettivamente 6,282 e 1,301 µm di sviluppo. R1504.2 raggiunge U4.3. Rimangono verificati J3.24–U1.AF16, il pull-up R2102 e J3.32–U1.AG19. [Ricetta CAD](../d26-rame.json)

| Misura nominale | Margine residuo |
| --- | ---: |
| Rame fra EXP_I2C_SCL ed EXP_SPI_CLK, 204,619 µm misurati sul Gerber | 4,619 µm oltre 200 |
| Pista modificata rispetto al foro estraneo più vicino, 258,051 µm | 8,051 µm oltre 250 |
| Corona della nuova via rispetto al rame estraneo, minimo su B.Cu | 56,237 µm |
| Foro della nuova via rispetto ai land, minimo su F.Cu presso L402 | 141,935 µm oltre 250 |

La via GND comune più vicina alla nuova PTH dista 2,147 mm. Le 467 vie pregresse di segnale e alimentazione conservano il rispettivo ritorno comune più vicino. La nuova apertura sottrae 0,388165 mm² su ciascun piano. Su entrambi interessa solo il raccordo ADC alla propria via. I rami GND rettificati hanno riferimento continuo e sulle piste interne la verifica confronta l’area fuori riferimento con quella del rame sostituito. [Misure Gerber e forature](margini.json)

Sul modello a piastre dello stack candidato (εr 4,1 e 0,0994 mm), i soli due tratti ADC aggiungono circa 0,59 pF. La stima esclude via, frange e accoppiamento laterale. Lo studio privato riproducibile al commit `9007f688676ebe526cae895c23c9f3b08160f3ed` dà una finestra di 12,49 pF per la sola ipotesi di contatto da 100 Ω stabile da 10 ns con sonda 10× e soglie illustrative. La capacità effettiva, la rampa VCCA, l’istante di campionamento del BootROM e la risposta al contatto restano da misurare sul banco.
