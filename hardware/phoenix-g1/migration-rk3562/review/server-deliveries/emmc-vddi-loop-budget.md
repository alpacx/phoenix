PRONTO  
C8001.2 confermato a massa. DRC e selettore USB verificati. C8001.1–U8001.C2 e i ritorni C4, N2 e N5 restano aperti, con 0/4 chiusure CAD nel lotto in sola lettura.

- Sullo stack 7628, con andata In3 e ritorno In4 via C4, la posa vicina riduce la resistenza stimata da **65,89 a 49,52 mΩ**, l’induttanza da **4,69 a 3,67 nH** e la caduta da **30,49 a 24,59 mV** nello scenario da 50 mA, 10 ns e 1 µF efficace. Sul 3313 la stessa posa arriva a **25,63 mV**, a fronte di un budget ipotetico di 25 mV. Per il prossimo lotto FLASH, la posa vicina va studiata insieme alla fuga di C2 e al ritorno C4. [Relazione e modello riproducibile](hardware/phoenix-g1/migration-rk3562/review/emmc-vddi-loop-budget/README.md)
- KiCad 10.0.7 ha riprodotto **121 firme DRC e 289 aperture**. Il selettore USB ha verificato **917 coppie del layout e 4 proprie**, con zero nuove segnalazioni. Gli hash del PCB LCSC e del padre coincidono con i manifest. [Verifica nativa](hardware/phoenix-g1/migration-rk3562/review/emmc-vddi-loop-budget/native-verification.json)

Gli artefatti restano locali in `review/`, senza modifiche al PCB adottato, al registro o ai lock. Nessun commit o push.