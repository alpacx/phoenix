# Banco LPDDR4 di U1 e ritorno di 1E11

U1.1D11 raggiunge U1.1E10 sul fronte con un ramo largo 0,240 mm e lungo 0,919 mm. Il banco locale comprende ora dieci ball. Rimane aperto verso la distribuzione principale a 1,1 V. Il nuovo ramo GND da 0,200 mm fra 1E11 e 1D12 raggiunge U4.69. Gli estremi del rame GND di 1D10 e VDD_GPU di 1E12 arretrano conservando rispettivamente 0,03184 e 0,04370 mm² di sovrapposizione ai land. [Geometria e margini per oggetto](margini.json)

Sul padre layout-auto-232-0bb10da7.json, commit 509a486f9bba6b716232ec6dc82ad9cb1485640b, la sola fusione tra isole porta le aperture da 232 a 231 su 172 reti. Verificati 979 collegamenti cumulativi, 160 controlli locali e di banco e quattro USB. Sono identiche tutte le 121 firme DRC per UUID e coordinate, le forature e le geometrie dei due piani GND. Le distanze delle 469 vie verso il ritorno comune restano identiche. Il rame cambiato resta coperto dal riferimento. I residui minimi sono +13,363 µm pista–rame e +25,000 µm pista–foro estraneo. La verifica è geometrica. Caduta di tensione e impedenza del banco richiedono la distribuzione completa e la qualifica elettrica. [Verifica](verifica.json) · [Selettore USB](selector.json)

SHA-256 del PCB 0381591e97de00bc8d1cd08882efb92cf30e3ab018459a8011986b24bc161aae. [Replay dal padre ufficiale](../replay-mem-1d11-e10.sh)
