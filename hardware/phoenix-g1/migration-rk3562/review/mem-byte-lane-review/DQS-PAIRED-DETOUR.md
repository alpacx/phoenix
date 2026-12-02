# Deviazione accoppiata DQS0_B su In3 a U2 fermo

Il riassetto precedente ha individuato la via `+1V1_LPDDR4` (29,875, 10,600) come ostacolo dei raccordi rettilinei da U2. Questo studio calcola due polilinee distinte intorno a quell'ostacolo e misura il loro costo prima di aprire un candidato CAD. L'analisi usa PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. [Raccordi precedenti](DQS-LAUNCH.md) · [Percorsi completi, UUID e misure](dqs-detour.json)

Il calcolo conserva le vie di partenza e fa avanzare insieme le due polarità. Usa una griglia da 0,025 mm, avanzamento monotono X, un'apertura interna comune e un'apertura terminale di 0,800 mm fra centri. Cerca una somma corta delle due lunghezze mantenendo 0,200 mm fra i bordi delle piste da 0,200 mm. Un secondo controllo calcola la distanza esatta fra tutte le coppie di segmenti. La clearance verso gli oggetti fissi è 0,200 mm dal rame e 0,250 mm dai fori, misurata contro piste rettilinee e vie del PCB. Le ricerche tengono fissi, in sequenza, tutti gli oggetti, il rail insieme a GND, oppure il solo rail. L'ultimo livello restituisce un percorso di studio e l'elenco degli oggetti estranei da riassestare.

La copertura In4 è una misura planare sulla mezzeria con campioni a distanza massima di 0,020 mm, sul riempimento GND salvato. Include i vuoti presso i lanci e le vie esistenti. Dopo un eventuale riassetto sono necessari nuovo riempimento, copertura a larghezza finita, verifica dei ritorni e verifica di impedenza.

## U2 · ramo a Y minore, con rail e massa fissi

La coppia parte dalle vie originali N (27,600, 12,900) e P (27,600, 13,550). Il primo cambio di pendenza comune avviene a x = 27,950 mm, con N a y = 12,200 e P a y = 13,100 mm. Nel tratto che aggira la via da 1,1 V a y = 10,600 mm, la coppia passa sul lato a Y minore. Fra x = 29,800 e 29,950 mm, N corre a y = 9,175 e P a y = 10,075 mm. La coppia raggiunge la sezione del detour originale a x = 30,600 mm, con N a y = 9,475 e P a y = 10,275 mm.

| Misura locale | DQS0N_B | DQS0P_B |
| --- | ---: | ---: |
| Lunghezza su In3 | 5,2779 mm | 5,0214 mm |
| Margine dal rame della via +1V1 | 0,6487 mm | 0,2000 mm |
| Margine dal foro della via +1V1 | 0,7737 mm | 0,3250 mm |
| Copertura In4 alla mezzeria | 81,11% | 66,32% |
| Lunghezza aggregata senza In4 | 0,9970 mm | 1,6913 mm |
| Vuoto In4 continuo massimo | 0,6374 mm | 1,1752 mm |

Il gap minimo fra bordi della coppia è **0,2022 mm**. Il costo totale è **+1,3049 mm** rispetto ai due raccordi diretti con gli stessi terminali. Lo scarto geometrico locale fra polarità è 0,2565 mm. La traccia P prende il margine minimo del rail al limite dello screening. Il rail resta fisso nel calcolo, così come le vie GND. La via di alimentazione ha UUID `ac97cda0-7067-4825-95fa-b18d7d7940da`.

Il percorso presuppone il riassetto delle cinque vie estranee sotto. DQ4 compare sotto entrambe le polarità, con il caso peggiore indicato in tabella. I margini negativi indicano sovrapposizioni geometriche. Le vie dei segnali restano da ripristinare insieme ai rispettivi raccordi.

| Segnale dell'ostacolo | Centro via (mm) | UUID | Peggior margine rame / foro (mm) |
| --- | --- | --- | ---: |
| DQ4_B | (28,400, 12,250) | `b1c08b49-54db-4267-b902-9c080b700536` | −0,3026 / −0,1776 |
| DQ5_B | (28,400, 12,900) | `8965c486-2c6a-4514-8720-8f056b39cb2e` | −0,0120 / 0,1130 |
| CS0N_B | (28,400, 10,950) | `80dc1f40-649a-45be-95b7-6d5afe8ea6b4` | −0,1685 / −0,0435 |
| CKE0_B | (28,400, 10,300) | `273fe446-3ea5-456e-a9f7-64675513c199` | 0,1308 / 0,2558 |
| CLKP_B | (30,800, 10,300) | `55ea583d-0b7a-41fd-9bae-babd368ab1c4` | −0,1234 / 0,0016 |

Allungare il raccordo fino a x = 31,600 e portarne il centro a y = 10,150 mm permette un secondo ramo, sul lato a Y maggiore della via +1V1. Il gap è 0,3963 mm e il costo aggiuntivo complessivo scende a 0,1125 mm rispetto alle rette della sua finestra. Il vuoto massimo P scende a 0,6164 mm, con 0,6959 mm su N. Questa geometria richiede però spazio occupato da sette vie, incluse due GND a (29,820, 11,450) e (29,500, 12,750), UUID `4b16744a-fa86-44ce-a039-deaa85be8088` e `57673257-422f-4a4e-a1ab-ec7655fdd0a1`. La variante nella stessa finestra con GND fisse torna al lato a Y minore, aumenta il costo a 2,7405 mm e conserva ancora il vuoto P di 1,1752 mm. Nessuna delle finestre ha restituito una coppia con tutti gli oggetti fissi.

## U1 · ipotesi indipendente a vie originali

L'alternativa lato SoC conserva P a y minore di N, usando le vie originali a x = 46,100 mm. Il raccordo su In3 punta a x = 44,400, con P a y = 13,850 e N a y = 14,650 mm. Le lunghezze N/P sono 2,2492 / 2,3851 mm, gap minimo 0,2950 mm, costo aggiuntivo 0,0654 mm e vuoti In4 continui massimi 0,3475 / 0,3752 mm. Cambiare la sezione di uscita a x = 43,600 mm amplia il gap a 0,3963 mm, ma aumenta gli ostacoli distinti da cinque a otto.

La soluzione corta richiede il riassetto di due ritorni GND, `2a5445b9-9a6c-4f3a-b7b8-c5f44798c50d` a (44,625, 15,100) e `97fdc90b-fff4-4713-938b-3a9b30e4159b` a (45,500, 14,950), oltre a CKE0_B, A2_B e DQ3_B. I test tenendo fisse le vie GND falliscono in entrambe le finestre U1. L'ordine di questa famiglia U1 rimane opposto al ramo U2 misurato qui. Usarla richiederebbe un riordino in un'altra sezione del corridoio. Per questo il riordino locale U1 del [confronto precedente](DQS-LAUNCH.md) rimane l'ipotesi da accoppiare al raccordo U2, subordinata ai propri conflitti di lancio e al controllo continuo nel tronco.

## Sequenza per una futura prova CAD

1. Riservare il ramo U2 che conserva rail e massa. Prima di consumare la sezione utile, trovare uscite sostitutive per le cinque vie che interferiscono, includendo il clock come coppia.
2. Ricostruire il lancio a ordine invertito sul lato U1. Proteggere le connessioni e i ritorni del SoC e verificare che la coppia attraversi tutto il tronco fra le sezioni terminali, con copertura In4 anche sul ramo P.
3. Rieseguire riempimento, ricarica e confronto DRC/connettività. Accertare il ripristino di DQ4_B, DQ5_B, CS0N_B, CKE0_B, CLKP_B e dei percorsi GND e +1V1 adiacenti. Misurare lunghezza, impedenza e separazione della coppia completa prima della valutazione di timing.

Riproduzione dalla root del worktree con KiCad 10.0.7 su macOS.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dqs_detour.py" > "$scratch"
cmp "$scratch" "$d/dqs-detour.json"
```

Il DRC del PCB salvato conferma 289 unioni aperte e le 121 firme del checkpoint. Zero collegamenti chiusi. I percorsi di studio sono salvati come coordinate, con il file PCB invariato.
