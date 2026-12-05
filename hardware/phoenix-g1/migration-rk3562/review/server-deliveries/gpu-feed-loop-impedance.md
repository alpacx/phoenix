PRONTO  
Completato lo studio in sola lettura di L402.2, C1616.1 e del tronco VDD_GPU. Verificati gli hash, le due aperture e 54 scenari riproducibili. Zero chiusure CAD.

- **Topologia da approfondire:** alimentazione diretta da L402.2 al tronco, con C1616.1 in derivazione. Nello scenario esterno a 0,25 A la caduta DC stimata scende da 12,705 a 11,905 mV. Il vantaggio transitorio si annulla quando C1616 eroga l’intero gradino.
- **Verifiche:** il confronto copre quattro strati e due ipotesi di transizione PTH. Tutte le corde campionate intersecano rame estraneo. Il DRC salvato conferma entrambe le aperture. KiCad era assente nell’ambiente, quindi il DRC nativo resta da ripetere su un eventuale candidato.
- **Evidenze:** formule, limiti condizionati in mΩ e nH e istruzioni di riproduzione nel [rapporto](hardware/phoenix-g1/migration-rk3562/review/gpu-feed-loop-impedance/README.md), con [dati](hardware/phoenix-g1/migration-rk3562/review/gpu-feed-loop-impedance/comparison.json) e [script](hardware/phoenix-g1/migration-rk3562/review/gpu-feed-loop-impedance/study.py). Il JSON è stato rigenerato byte per byte.

Le modifiche sono locali e circoscritte alla cartella di review.