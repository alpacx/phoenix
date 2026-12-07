SOSPESO  
U1.AC1–U5.13 resta aperto. Quattro prove su copie private hanno verificato DRC, continuità e riferimenti. Conservate 917 coppie e superati i 4 controlli USB sul padre. Zero chiusure, 289 aperture su 189 reti.

- Le ripose di TXD3 e PHY_RESET_N conservano tutte le connessioni pregresse e le 121 firme DRC del padre. Il lancio frontale va in corto sul reset fisso a x66,050 mm, fuori dalla finestra autorizzata.
- La via passante provata verso In2/In3, anche dopo refill, introduce otto violazioni, inclusi corti con +3V3_PHY e +1V0_PHY. La verifica geometrica conferma che il rame fisso impedisce sia l’uscita frontale sia un sito per la via nel rettangolo raggiungibile da U5.13.
- Evidenze locali e riproduzione nel [rapporto del lotto](/home/francesco/.local/state/phoenix-queue/jobs/feature/eth-mdc-ac1-u513-server/hardware/phoenix-g1/migration-rk3562/review/eth-mdc-ac1-u513-server/README.md). PCB adottato, registro e lock intatti. Nessun commit o push.