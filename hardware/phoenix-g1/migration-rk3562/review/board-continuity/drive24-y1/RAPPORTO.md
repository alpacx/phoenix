# R1501.2 verso Y1 e C1502.1

Dal padre b3adf4c9166dfa2bc3edf9b59e089ca777fbe134, layout-auto-211-656c0ff0.json. Dalla root eseguire bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-drive24-y1.sh con TMPDIR impostata e PHOENIX_REGISTRY sul registro. SHA-256 74c03e8d9711e2e9a0c2d473ad8c3e3664bf7543495501a5331ffa283b95cf09.

Y1 traslato di 0,18 mm a sud. La pista F.Cu da 0,20 mm passa a nord del pad GND. Il ritorno da 0,30 mm usa la nuova via GND 0,45/0,20 a (34,42 / 31). In1 e In4 senza perdita di riferimento, nessun ritorno pregresso peggiorato nella misura verso la via comune più vicina.

210 aperture su 170 reti. Unica fusione dichiarata, 1204 verifiche comprese 999 coppie pregresse e la nuova, quattro controlli USB separati. 121 firme DRC invariate per oggetto. Progetto, regole e tabella librerie invariati.

Residui minimi in µm sulle modifiche secondo margini.json, arrotondati per difetto. Pista–rame 11,126 e pista–foro estraneo 97,083. Via–rame 55, foro–rame estraneo 130, foro–land 120, foro–foro 1000,833. Restano i residui ereditati PMIC_SDA di 10 e 2,134 µm verso rame e foro. XIN24M e XOUT24M verso U1 aperti. Da qualificare CAM, SI, capacità di carico e avviamento.
