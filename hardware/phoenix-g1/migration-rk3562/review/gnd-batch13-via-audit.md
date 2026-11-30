# Audit delle vie segnalate dal DRC del batch 13

Il DRC segnala **121 vie di segnale LPDDR4 su 63 reti** e **zero vie GND**. Ciascuna via è passante da F.Cu a B.Cu, con diametro rame/foro nominale di 0,45/0,20 mm sul fronte, e ha un contatto elettrico rilevato solo su F.Cu. Il rame raggiunge una sola piazzola della rete, sul SoC U1 o sulla memoria U2. Le vie sono estremità dei raccordi locali di fanout, con un collegamento fra U1 e U2 ancora aperto per ciascuna delle 63 reti.

| Funzione osservabile | Vie | Riscontro |
| --- | ---: | --- |
| Fanout del SoC U1, contatto diretto con la piazzola | 38 | La connettività KiCad trova sia la piazzola U1 sia rame di pista a contatto con la via. |
| Fanout del SoC U1, contatto tramite pista | 20 | Il gruppo di rame della via raggiunge la piazzola U1 attraverso pista. |
| Fanout della memoria U2, contatto tramite pista | 63 | Il gruppo di rame della via raggiunge la piazzola U2 attraverso pista. |
| Cucitura o ritorno GND | 0 | Gli UUID segnalati appartengono tutti a reti LPDDR4. |

Su 58 reti entrambe le estremità hanno una via segnalata. Su cinque reti la via segnalata è presente solo sul ramo U2 e il terminale opposto U1 rimane scollegato da quel ramo. Le cinque reti sono `LPDDR4_DQ1_A`, `LPDDR4_DQ8_B`, `LPDDR4_DQ13_A`, `LPDDR4_DQ14_A` e `LPDDR4_DQ14_B`. Il DRC riporta una sola unione aperta per ciascuna delle 63 reti, su 295 unioni aperte complessive.

Come riscontro separato, il PCB contiene 290 vie GND. Per tutte 290 KiCad indica rame della via su In1.Cu e In4.Cu e il centro ricade in entrambi i poligoni GND salvati. Il test puntuale caratterizza le cuciture fra i piani senza misurare copertura, impedenza o percorso della corrente di ritorno.

La funzione riportata deriva dalla topologia del batch 13. L'instradamento finale, il riuso delle singole vie e l'idoneità SI/PI o di fabbricazione restano da verificare. Un'eventuale rimozione di una via di segnale richiede la revisione del relativo fanout. La ricerca di candidati alla pulizia GND richiede un inventario indipendente di quelle vie.

## Evidenza per UUID

Le coordinate sono quelle del PCB in millimetri. «Contatto diretto» indica che `GetConnectedPads(via)` include la piazzola locale. «Piste del gruppo» conta gli oggetti pista distinti nel gruppo di rame locale, senza contare la via. Tutte le righe condividono F.Cu come unico strato connesso alla via.

| Rete | UUID della via | X, Y (mm) | Piazzola locale | Contatto diretto | Piazzola opposta aperta | Piste del gruppo |
| --- | --- | --- | --- | --- | --- | ---: |
| `LPDDR4_A0_A` | `e8e760e8-7d0d-46d1-9b51-54267f50433b` | 40.500000, 13.500000 | U1.B10 | via pista | U2.H2 | 1 |
| `LPDDR4_A0_A` | `e2ee3223-07f7-47fc-bd9f-7ec56db5cfd8` | 26.800000, 7.050000 | U2.H2 | via pista | U1.B10 | 1 |
| `LPDDR4_A0_B` | `c39c2f4f-f580-4924-a467-af1ec37382f6` | 43.750000, 13.050000 | U1.B18 | via pista | U2.R2 | 40 |
| `LPDDR4_A0_B` | `16b5a003-bd01-4b83-afe1-cb13fbb622eb` | 26.800000, 10.950000 | U2.R2 | via pista | U1.B18 | 1 |
| `LPDDR4_A1_B` | `6154642e-2f67-4566-9650-503d4d84c4cf` | 44.850000, 13.500000 | U1.A18 | sì | U2.P2 | 1 |
| `LPDDR4_A1_B` | `7365480a-4f7a-4c8d-8879-f9bf121f7642` | 26.800000, 10.300000 | U2.P2 | via pista | U1.A18 | 1 |
| `LPDDR4_A2_A` | `66d3bd13-851b-48db-a213-70515d70eec4` | 41.000000, 14.650000 | U1.C10 | sì | U2.H9 | 1 |
| `LPDDR4_A2_A` | `72b33027-4e59-41c8-acbf-74712c962c1d` | 31.600000, 7.050000 | U2.H9 | via pista | U1.C10 | 1 |
| `LPDDR4_A2_B` | `ad3dbc77-ef8c-4125-a251-f8758431c5ad` | 45.000000, 14.650000 | U1.C18 | sì | U2.R9 | 1 |
| `LPDDR4_A2_B` | `0deb44db-30a5-4f9e-b57f-a0b4cdb7239d` | 31.600000, 10.950000 | U2.R9 | via pista | U1.C18 | 1 |
| `LPDDR4_A3_A` | `965ba9c2-ca24-420d-b333-e95c35baed89` | 41.549999, 15.450000 | U1.1A6 | sì | U2.H10 | 1 |
| `LPDDR4_A3_A` | `1411ad8a-092c-40cb-b8fe-e8c9c31cfb79` | 32.400000, 7.050000 | U2.H10 | via pista | U1.1A6 | 1 |
| `LPDDR4_A3_B` | `8bafe7f6-5386-4425-a627-574fb59a7075` | 44.150000, 15.450000 | U1.1A10 | sì | U2.R10 | 1 |
| `LPDDR4_A3_B` | `6974fe14-fe54-4bfb-a365-522c118d1694` | 32.400000, 10.950000 | U2.R10 | via pista | U1.1A10 | 1 |
| `LPDDR4_A4_A` | `aa769f34-e88b-4ba1-b76e-358d9d0d6755` | 42.850000, 16.100000 | U1.1B8 | sì | U2.H11 | 1 |
| `LPDDR4_A4_A` | `fd2d7720-008f-48c0-8d38-92df3174495a` | 33.200000, 7.050000 | U2.H11 | via pista | U1.1B8 | 1 |
| `LPDDR4_A4_B` | `bac6f921-91c9-462e-9214-56d8f5bf4eba` | 43.500000, 15.450000 | U1.1A9 | sì | U2.R11 | 1 |
| `LPDDR4_A4_B` | `6c53e1f0-e35e-4e89-b97b-c739e9a87479` | 33.200000, 10.950000 | U2.R11 | via pista | U1.1A9 | 1 |
| `LPDDR4_A5_A` | `9d10f549-f17a-4b02-b51f-d24c8cfb98ae` | 42.200000, 15.450000 | U1.1A7 | sì | U2.J11 | 1 |
| `LPDDR4_A5_A` | `b3e6a299-6989-42e8-98f3-6876ce823ef7` | 33.200000, 7.699999 | U2.J11 | via pista | U1.1A7 | 1 |
| `LPDDR4_A5_B` | `3301f0c1-a55c-40a2-b9ea-ee417f7a264e` | 42.850000, 15.450000 | U1.1A8 | sì | U2.P11 | 1 |
| `LPDDR4_A5_B` | `736bec16-71a4-4511-86a9-543f628ee8bc` | 33.200000, 10.300000 | U2.P11 | via pista | U1.1A8 | 1 |
| `LPDDR4_CKE0_A` | `aab5640e-50fc-4939-af1d-f4c10358c257` | 42.000000, 14.650000 | U1.C12 | sì | U2.J4 | 1 |
| `LPDDR4_CKE0_A` | `6dd809ab-eff2-41de-9c53-84164f8e5082` | 28.400000, 7.699999 | U2.J4 | via pista | U1.C12 | 1 |
| `LPDDR4_CKE0_B` | `6a758a7f-7d5f-4dce-bf57-46643248886b` | 44.000000, 14.650000 | U1.C16 | sì | U2.P4 | 1 |
| `LPDDR4_CKE0_B` | `273fe446-3ea5-456e-a9f7-64675513c199` | 28.400000, 10.300000 | U2.P4 | via pista | U1.C16 | 1 |
| `LPDDR4_CLKN_A` | `2cbaea33-3346-4204-9592-1dd1d66570c9` | 42.500000, 13.350000 | U1.A13 | sì | U2.J9 | 1 |
| `LPDDR4_CLKN_A` | `2e73e01c-3ebe-4516-a2df-25369402f97e` | 31.600000, 7.699999 | U2.J9 | via pista | U1.A13 | 1 |
| `LPDDR4_CLKN_B` | `61a418c3-840a-408a-a1c7-01e721384ded` | 43.350000, 13.500000 | U1.A15 | sì | U2.P9 | 1 |
| `LPDDR4_CLKN_B` | `334cb3ff-5cf3-4021-b174-12aa6f1f7eca` | 31.600000, 10.300000 | U2.P9 | via pista | U1.A15 | 1 |
| `LPDDR4_CLKP_A` | `a741c3bd-f47b-47eb-8bee-26fcab7c7a3a` | 43.000000, 13.000000 | U1.B13 | via pista | U2.J8 | 20 |
| `LPDDR4_CLKP_A` | `475b52ed-eae8-4004-b9a9-dd10401aedc3` | 30.800000, 7.699999 | U2.J8 | via pista | U1.B13 | 1 |
| `LPDDR4_CLKP_B` | `45cc55a9-7be5-4f98-8c42-3658a972536a` | 43.200000, 14.950000 | U1.B15 | via pista | U2.P8 | 19 |
| `LPDDR4_CLKP_B` | `55ea583d-0b7a-41fd-9bae-babd368ab1c4` | 30.800000, 10.300000 | U2.P8 | via pista | U1.B15 | 1 |
| `LPDDR4_CS0N_A` | `ce59aa49-a16f-4d05-8a7a-eda3545d92b4` | 41.500000, 13.850000 | U1.B11 | sì | U2.H4 | 1 |
| `LPDDR4_CS0N_A` | `3a2063fc-47da-489e-a21d-d5f0a4c45bbd` | 28.400000, 7.050000 | U2.H4 | via pista | U1.B11 | 1 |
| `LPDDR4_CS0N_B` | `8b68e721-0140-49da-9c11-92d4ae9cfa09` | 44.350000, 13.150000 | U1.B17 | via pista | U2.R4 | 1 |
| `LPDDR4_CS0N_B` | `80dc1f40-649a-45be-95b7-6d5afe8ea6b4` | 28.400000, 10.950000 | U2.R4 | via pista | U1.B17 | 1 |
| `LPDDR4_DM0_A` | `16e15de3-48a3-4595-9dc8-ee3f5b10897d` | 39.500000, 13.850000 | U1.B7 | sì | U2.C3 | 1 |
| `LPDDR4_DM0_A` | `3e227285-5d94-4ca1-80ac-056f7ef306d5` | 27.600000, 3.800000 | U2.C3 | via pista | U1.B7 | 1 |
| `LPDDR4_DM0_B` | `ceb2e8c2-0992-4889-ad15-724ca5d74efd` | 46.500000, 13.850000 | U1.B21 | sì | U2.Y3 | 1 |
| `LPDDR4_DM0_B` | `42b6e615-4079-404d-96a8-e6e6508437d0` | 27.600000, 14.200000 | U2.Y3 | via pista | U1.B21 | 1 |
| `LPDDR4_DM1_A` | `f7422d4f-71ca-49ce-aa10-c88e72305728` | 36.650000, 13.000000 | U1.A2 | via pista | U2.C10 | 1 |
| `LPDDR4_DM1_A` | `3ca8962b-d9c0-48fa-b163-7f409392747a` | 32.400000, 3.800000 | U2.C10 | via pista | U1.A2 | 1 |
| `LPDDR4_DM1_B` | `0233ce1c-4c58-4989-938f-3299b5c0b9af` | 49.350000, 13.000000 | U1.A26 | via pista | U2.Y10 | 1 |
| `LPDDR4_DM1_B` | `6a4b1478-1566-4a45-a6cf-b7352f35f94e` | 32.400000, 14.200000 | U2.Y10 | via pista | U1.A26 | 1 |
| `LPDDR4_DQ0_A` | `d4c5f20b-cf27-4183-8f2e-0eb16146e219` | 38.500000, 13.500000 | U1.B6 | via pista | U2.B2 | 1 |
| `LPDDR4_DQ0_A` | `e398de43-dd1f-4ee4-989a-f37dc7a20417` | 26.800000, 3.150000 | U2.B2 | via pista | U1.B6 | 1 |
| `LPDDR4_DQ0_B` | `dcc7a183-0219-4ddf-9679-59b7e8a608df` | 48.000000, 15.000000 | U1.B22 | via pista | U2.AA2 | 37 |
| `LPDDR4_DQ0_B` | `69cc9a27-0501-47e6-a249-e61b17299ba1` | 26.800000, 14.850000 | U2.AA2 | via pista | U1.B22 | 1 |
| `LPDDR4_DQ10_A` | `237a2388-a57e-4648-942f-70e2c67dcb47` | 36.050000, 15.250000 | U1.B1 | via pista | U2.E11 | 47 |
| `LPDDR4_DQ10_A` | `9f6bb881-fffc-4a90-b974-cd8abd69e671` | 33.200000, 5.100000 | U2.E11 | via pista | U1.B1 | 1 |
| `LPDDR4_DQ10_B` | `f89b2666-064d-48b3-821d-7c0439b8420c` | 50.000000, 14.000000 | U1.B27 | via pista | U2.V11 | 2 |
| `LPDDR4_DQ10_B` | `4951f674-df66-4b4b-85ae-af7a1096c2f9` | 33.200000, 12.900000 | U2.V11 | via pista | U1.B27 | 1 |
| `LPDDR4_DQ11_A` | `89739a91-9827-45f9-bc75-3a5ac27c07cd` | 36.050000, 13.750000 | U1.B2 | via pista | U2.F11 | 18 |
| `LPDDR4_DQ11_A` | `1bdcb438-fd45-480f-a66f-188cbfb746da` | 33.200000, 5.750000 | U2.F11 | via pista | U1.B2 | 1 |
| `LPDDR4_DQ11_B` | `d99820f0-d858-43bd-9b83-d93bbc1794fc` | 48.750000, 13.050000 | U1.B26 | via pista | U2.U11 | 18 |
| `LPDDR4_DQ11_B` | `6a70c9c3-8192-4373-983d-2a90bfb08de3` | 33.200000, 12.250000 | U2.U11 | via pista | U1.B26 | 1 |
| `LPDDR4_DQ12_A` | `66b8b933-35aa-4972-b9c5-30928affb3bf` | 37.950000, 13.300000 | U1.A4 | sì | U2.F9 | 1 |
| `LPDDR4_DQ12_A` | `9b320e69-ccd1-4cf2-9d00-233b006c0c0f` | 31.600000, 5.750000 | U2.F9 | via pista | U1.A4 | 1 |
| `LPDDR4_DQ12_B` | `b566056c-5783-4cb5-84db-c8b65c537954` | 47.850000, 13.350000 | U1.A24 | sì | U2.U9 | 1 |
| `LPDDR4_DQ12_B` | `d940b99d-dfd8-4fcb-9e71-8e692010e184` | 31.600000, 12.250000 | U2.U9 | via pista | U1.A24 | 1 |
| `LPDDR4_DQ13_A` | `f803a150-df94-4fba-b8c3-28a0a6765a90` | 31.600000, 5.100000 | U2.E9 | via pista | U1.B4 | 1 |
| `LPDDR4_DQ13_B` | `5b04fb4f-d17f-4cf2-9214-f0c9109154cc` | 48.000000, 15.650000 | U1.B24 | via pista | U2.V9 | 44 |
| `LPDDR4_DQ13_B` | `6cf21eec-f4b9-47f7-8f7c-f3a03cf56249` | 31.600000, 12.900000 | U2.V9 | via pista | U1.B24 | 1 |
| `LPDDR4_DQ14_A` | `db122e67-9a0a-4ed0-bc12-252fff264a93` | 31.600000, 3.800000 | U2.C9 | via pista | U1.A3 | 1 |
| `LPDDR4_DQ14_B` | `9f49fdaf-89e1-4af2-ab76-1eefc4b3341a` | 31.600000, 14.200000 | U2.Y9 | via pista | U1.A25 | 1 |
| `LPDDR4_DQ15_A` | `2d3b4f85-e890-4c7d-b493-e26bcb5a19e1` | 37.250000, 13.050000 | U1.B3 | via pista | U2.B9 | 18 |
| `LPDDR4_DQ15_A` | `c848a81a-227c-462c-81af-c0d3a72310b4` | 31.600000, 3.150000 | U2.B9 | via pista | U1.B3 | 1 |
| `LPDDR4_DQ15_B` | `9bec51ff-e8b5-44e3-bf2e-97d28dee2dda` | 48.250000, 12.700000 | U1.B25 | via pista | U2.AA9 | 18 |
| `LPDDR4_DQ15_B` | `1b797b8b-cf9e-4273-80f5-8486319afdc4` | 31.600000, 14.850000 | U2.AA9 | via pista | U1.B25 | 1 |
| `LPDDR4_DQ1_A` | `32cd8aa3-c7b4-490c-bd92-6b1ace5f1e00` | 26.800000, 3.800000 | U2.C2 | via pista | U1.B8 | 1 |
| `LPDDR4_DQ1_B` | `4e096641-af01-4f0c-9f20-f28a30abf226` | 45.500000, 13.500000 | U1.B20 | via pista | U2.Y2 | 1 |
| `LPDDR4_DQ1_B` | `34c47fed-acae-410b-a697-dfdfbdfb08cc` | 26.800000, 14.200000 | U2.Y2 | via pista | U1.B20 | 1 |
| `LPDDR4_DQ2_A` | `6c246d2e-85c3-4a14-ae56-ae1fee7ca2e6` | 39.900000, 13.350000 | U1.A8 | sì | U2.E2 | 1 |
| `LPDDR4_DQ2_A` | `84443181-31d0-43d3-8a9a-3d81e859bf17` | 26.800000, 5.100000 | U2.E2 | via pista | U1.A8 | 1 |
| `LPDDR4_DQ2_B` | `0712077c-a820-46ef-b75c-3875fc30db98` | 46.100000, 13.350000 | U1.A20 | sì | U2.V2 | 1 |
| `LPDDR4_DQ2_B` | `ec504dc0-5033-40b1-be72-99bce42b1e94` | 26.800000, 12.900000 | U2.V2 | via pista | U1.A20 | 1 |
| `LPDDR4_DQ3_A` | `5bbc61c5-9bf8-475e-9c74-ffa76a832d7d` | 40.030000, 14.646969 | U1.C8 | sì | U2.F2 | 1 |
| `LPDDR4_DQ3_A` | `74317f14-1783-411f-a21e-62a1a2da173a` | 26.800000, 5.750000 | U2.F2 | via pista | U1.C8 | 1 |
| `LPDDR4_DQ3_B` | `61ed9cf1-e8d8-47e8-8f46-5e08b6ce1cac` | 46.000000, 14.650000 | U1.C20 | sì | U2.U2 | 1 |
| `LPDDR4_DQ3_B` | `4df0707f-ab36-4828-9858-390a17d6953c` | 26.800000, 12.250000 | U2.U2 | via pista | U1.C20 | 1 |
| `LPDDR4_DQ4_A` | `74dc27ad-fed0-445c-b1d3-9023c046180c` | 38.500000, 14.650000 | U1.C5 | sì | U2.F4 | 1 |
| `LPDDR4_DQ4_A` | `c326dc36-c790-4cb1-be04-918f5ce42317` | 28.400000, 5.750000 | U2.F4 | via pista | U1.C5 | 1 |
| `LPDDR4_DQ4_B` | `6f7f3738-7468-4917-860b-43071e16b0c2` | 47.475000, 14.750000 | U1.C23 | sì | U2.U4 | 1 |
| `LPDDR4_DQ4_B` | `b1c08b49-54db-4267-b902-9c080b700536` | 28.400000, 12.250000 | U2.U4 | via pista | U1.C23 | 1 |
| `LPDDR4_DQ5_A` | `343243ff-4254-4254-8f86-cc1a0e9aeaa1` | 36.500000, 16.000000 | U1.B5 | via pista | U2.E4 | 55 |
| `LPDDR4_DQ5_A` | `e6a5dbed-c670-47e9-b59d-0f03435ccfeb` | 28.400000, 5.100000 | U2.E4 | via pista | U1.B5 | 1 |
| `LPDDR4_DQ5_B` | `7e65b016-9ddb-4ea0-8f11-96c1eea9a79d` | 47.425000, 13.750000 | U1.B23 | sì | U2.V4 | 1 |
| `LPDDR4_DQ5_B` | `8965c486-2c6a-4514-8720-8f056b39cb2e` | 28.400000, 12.900000 | U2.V4 | via pista | U1.B23 | 1 |
| `LPDDR4_DQ6_A` | `bb915513-84fa-4415-9308-a3043f041214` | 39.100000, 13.350000 | U1.A6 | sì | U2.C4 | 1 |
| `LPDDR4_DQ6_A` | `a565e466-2d94-439a-b635-f4fa52044d2d` | 28.400000, 3.800000 | U2.C4 | via pista | U1.A6 | 1 |
| `LPDDR4_DQ6_B` | `d2ffed99-3181-46f9-8d1d-a21ef0e462ac` | 46.900000, 14.800000 | U1.C22 | sì | U2.Y4 | 1 |
| `LPDDR4_DQ6_B` | `ebd15138-8aec-41d1-b09e-d1e5ce876f36` | 28.400000, 14.200000 | U2.Y4 | via pista | U1.C22 | 1 |
| `LPDDR4_DQ7_A` | `1a0b7632-efae-4585-b7bc-6398c77f3196` | 39.100000, 14.800000 | U1.C6 | sì | U2.B4 | 1 |
| `LPDDR4_DQ7_A` | `468f9b90-a47f-495a-a9f5-1ed06b7529c8` | 28.400000, 3.150000 | U2.B4 | via pista | U1.C6 | 1 |
| `LPDDR4_DQ7_B` | `6fd70686-6635-4fa7-b1b4-f14fd3293816` | 47.000000, 13.350000 | U1.A22 | sì | U2.AA4 | 1 |
| `LPDDR4_DQ7_B` | `a003725a-eeb6-4f96-bfee-8b5d28e9ce78` | 28.400000, 14.850000 | U2.AA4 | via pista | U1.A22 | 1 |
| `LPDDR4_DQ8_A` | `3ef459e2-9db7-4145-acb8-5d2f7ac61dd8` | 35.700000, 14.250000 | U1.C2 | via pista | U2.B11 | 18 |
| `LPDDR4_DQ8_A` | `1daba8df-5cb6-4ffe-8ac6-2f2b2395b85a` | 33.200000, 3.150000 | U2.B11 | via pista | U1.C2 | 1 |
| `LPDDR4_DQ8_B` | `7b40aa1e-ae6b-4cf7-b46b-7f80f9886936` | 33.200000, 14.850000 | U2.AA11 | via pista | U1.C26 | 1 |
| `LPDDR4_DQ9_A` | `120b67e2-a8ab-4e0a-825b-89b157bc26a1` | 36.150000, 14.650000 | U1.C1 | via pista | U2.C11 | 1 |
| `LPDDR4_DQ9_A` | `6eb3f56a-bff6-4a93-aa70-847213b7e899` | 33.200000, 3.800000 | U2.C11 | via pista | U1.C1 | 1 |
| `LPDDR4_DQ9_B` | `418602c2-fff1-458b-bc77-cf2f5d1f2c6f` | 49.500000, 14.650000 | U1.C27 | sì | U2.Y11 | 1 |
| `LPDDR4_DQ9_B` | `64cd09b4-7c46-4bea-9fc9-bd410da52bff` | 33.200000, 14.200000 | U2.Y11 | via pista | U1.C27 | 1 |
| `LPDDR4_DQS0N_A` | `87b312ca-3443-47d0-a66e-1ddd7723a98a` | 39.600000, 16.100000 | U1.1B3 | sì | U2.E3 | 1 |
| `LPDDR4_DQS0N_A` | `4150760d-d9ef-4212-aab7-4af319719a25` | 27.600000, 5.100000 | U2.E3 | via pista | U1.1B3 | 1 |
| `LPDDR4_DQS0N_B` | `291dd667-b53f-4101-9b69-89087274c777` | 46.100000, 16.100000 | U1.1B13 | sì | U2.V3 | 1 |
| `LPDDR4_DQS0N_B` | `67e527b1-c50d-47ff-b694-44bf1ba8765a` | 27.600000, 12.900000 | U2.V3 | via pista | U1.1B13 | 1 |
| `LPDDR4_DQS0P_A` | `2491beeb-7d38-4b45-8c75-2df1b93066bf` | 39.600000, 15.450000 | U1.1A3 | sì | U2.D3 | 1 |
| `LPDDR4_DQS0P_A` | `b840609f-c0dc-4f05-a792-05b180098a23` | 27.600000, 4.450000 | U2.D3 | via pista | U1.1A3 | 1 |
| `LPDDR4_DQS0P_B` | `5bd9cbd4-df3d-4ad5-b400-5f249794d25d` | 46.100000, 15.450000 | U1.1A13 | sì | U2.W3 | 1 |
| `LPDDR4_DQS0P_B` | `1b7af2fc-d411-4570-bd5e-70e92f48df68` | 27.600000, 13.550000 | U2.W3 | via pista | U1.1A13 | 1 |
| `LPDDR4_DQS1N_A` | `991ef768-f1a4-46d5-8d17-56e50a83c1d1` | 38.300000, 16.100000 | U1.1B1 | sì | U2.E10 | 1 |
| `LPDDR4_DQS1N_A` | `57501f16-a461-4438-864c-714379598eed` | 32.400000, 5.100000 | U2.E10 | via pista | U1.1B1 | 1 |
| `LPDDR4_DQS1N_B` | `bd011c4e-f7ef-47c0-827a-6d60ef7058ab` | 47.400000, 16.100000 | U1.1B15 | sì | U2.V10 | 1 |
| `LPDDR4_DQS1N_B` | `15ec3ce2-697d-4a68-8f44-b299662deee7` | 32.400000, 12.900000 | U2.V10 | via pista | U1.1B15 | 1 |
| `LPDDR4_DQS1P_A` | `e9659de3-acd4-411d-9020-9c2af7bce133` | 38.300000, 15.450000 | U1.1A1 | sì | U2.D10 | 1 |
| `LPDDR4_DQS1P_A` | `73b2e9af-9c31-4194-9c64-086f82be6269` | 32.400000, 4.450000 | U2.D10 | via pista | U1.1A1 | 1 |
| `LPDDR4_DQS1P_B` | `69a4f763-9627-4610-9ae3-b0d73e91af93` | 47.400000, 15.450000 | U1.1A15 | sì | U2.W10 | 1 |
| `LPDDR4_DQS1P_B` | `b61961b4-760e-4fbc-a117-044c4bd1af1b` | 32.400000, 13.550000 | U2.W10 | via pista | U1.1A15 | 1 |

## Riproduzione

Il [checkpoint](../experiments/phy-power-parallel/layout-batch13.json) identifica il [PCB](../experiments/phy-power-parallel/runs/batch13/phy-joint.kicad_pcb) con SHA-256 `c0f5cbd0d09839608ac64f4faee5bc33324c5e2d9c1dd30c5398b45004ef4d90`. Il [DRC salvato](../experiments/phy-power-parallel/runs/batch13/drc.json) ha SHA-256 `7e7bcb400162434e95fd6f526e2fa584341158e6d3f7daf7eddab0c44ecc1a41`. È stato ripetuto il DRC con KiCad 10.0.7, usando il riempimento salvato. I 121 elementi coincidono per UUID, coordinate e descrizione con il DRC salvato.

Dalla root del repository, su macOS con KiCad 10.0.7 installato nell'applicazione standard, copiare il blocco seguente per rigenerare le righe. I file temporanei sono creati fuori dalla directory del PCB. Lo script legge la scheda via `pcbnew`, ricostruisce in memoria la connettività ed emette la tabella.

```sh
d=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel/runs/batch13
k=/Applications/KiCad/KiCad.app/Contents
fresh=$(mktemp -t phoenix-batch13-drc)
"$k/MacOS/kicad-cli" pcb drc --format json -o "$fresh" "$d/phy-joint.kicad_pcb"
"$k/Frameworks/Python.framework/Versions/Current/bin/python3" - "$d" "$fresh" <<'PY'
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json, re, sys
import pcbnew as p

d = Path(sys.argv[1])
pcb = d / "phy-joint.kicad_pcb"
assert sha256(pcb.read_bytes()).hexdigest() == (
    "c0f5cbd0d09839608ac64f4faee5bc33324c5e2d9c1dd30c5398b45004ef4d90"
)
def warnings(path):
    markers = [x for x in json.loads(path.read_text())["violations"]
               if x["type"] == "via_dangling"]
    assert len(markers) == 121
    assert all(len(x["items"]) == 1 and x["severity"] == "warning" for x in markers)
    return {x["items"][0]["uuid"]: x["items"][0] for x in markers}

old, fresh = warnings(d / "drc.json"), warnings(Path(sys.argv[2]))
assert len(old) == 121 and old == fresh
b = p.LoadBoard(str(pcb))
b.BuildConnectivity()
c = b.GetConnectivity()
uid = lambda o: o.m_Uuid.AsString()
pad = lambda o: f"{o.GetParentFootprint().GetReference()}.{o.GetNumber()}"
vias = {uid(o): o for o in b.GetTracks() if isinstance(o, p.PCB_VIA)}
layers = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.In3_Cu, p.In4_Cu, p.B_Cu]
gnd_zones = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "GND"]
gnd_plane = {l: [z.GetFilledPolysList(l) for z in gnd_zones
                if z.HasFilledPolysForLayer(l)] for l in layers}
gnd_vias = [v for v in vias.values() if v.GetNetname() == "GND"]
gnd_bridges = [v for v in gnd_vias if all(v.IsOnLayer(l) and v.FlashLayer(l)
               and any(poly.Contains(v.GetPosition()) for poly in gnd_plane[l])
               for l in (p.In1_Cu, p.In4_Cu))]
assert not (old.keys() & {uid(v) for v in gnd_vias})
assert len(gnd_vias) == len(gnd_bridges) == 290
print("Vie GND con rame sui due piani:", len(gnd_bridges), file=sys.stderr)
fresh_report = json.loads(Path(sys.argv[2]).read_text())
saved_report = json.loads((d / "drc.json").read_text())
assert len(fresh_report["violations"]) == 121
assert len(fresh_report["unconnected_items"]) == 295
assert len(saved_report["unconnected_items"]) == 295
open_by_net = Counter()
for item in fresh_report["unconnected_items"]:
    nets = {m for x in item["items"] for m in re.findall(r"\[(LPDDR4_[^]]+)\]",
                                                         x["description"])}
    open_by_net.update(nets)
rows = []
for key, marker in old.items():
    v = vias[key]
    net = v.GetNetname()
    assert net == re.search(r"\[(.+?)\]", marker["description"])[1]
    assert all(abs(p.ToMM(x) - marker["pos"][a]) < 0.00011
               for x, a in zip(v.GetPosition(), "xy"))
    assert v.TopLayer() == p.F_Cu and v.BottomLayer() == p.B_Cu
    direct_pads = sorted(c.GetConnectedPads(v), key=pad)
    direct_tracks = list(c.GetConnectedTracks(v))
    seen = {}
    stack = [v]
    while stack:
        o = stack.pop()
        if uid(o) in seen:
            continue
        seen[uid(o)] = o
        stack.extend(c.GetConnectedPads(o))
        stack.extend(c.GetConnectedTracks(o))
    group_pads = sorted(pad(o) for o in seen.values() if isinstance(o, p.PAD))
    names = {o.GetNetname() for o in seen.values()}
    assert names == {net}
    direct_layers = sorted({b.GetLayerName(o.GetLayer()) for o in direct_tracks + direct_pads})
    dims = (v.GetWidth(p.F_Cu), v.GetDrillValue())
    missing = [pad(o) for f in b.GetFootprints() for o in f.Pads()
               if o.GetNetname() == net and uid(o) not in seen]
    seen_tracks = [o for o in seen.values() if isinstance(o,p.PCB_TRACK)
                   and not isinstance(o,p.PCB_VIA)]
    seen_vias = [o for o in seen.values() if isinstance(o,p.PCB_VIA)]
    assert net.startswith("LPDDR4_") and open_by_net[net] == 1
    assert direct_layers == ["F.Cu"] and dims == (450000, 200000)
    assert len(group_pads) == len(missing) == len(seen_vias) == 1
    assert {group_pads[0].split(".")[0], missing[0].split(".")[0]} == {"U1", "U2"}
    rows.append((net, key, *v.GetPosition(), tuple(direct_layers),
                 tuple(pad(o) for o in direct_pads), tuple(group_pads), tuple(sorted(missing)),
                 dims, len(seen_tracks), len(seen_vias), len(direct_tracks),
                 tuple(b.GetLayerName(l) for l in layers
                       if c.IsConnectedOnLayer(v,l))))
assert len({r[0] for r in rows}) == 63
assert all(r[12] == ("F.Cu",) for r in rows)
assert Counter((r[6][0].split(".")[0], bool(r[5])) for r in rows) == {
    ("U1", True): 38, ("U1", False): 20, ("U2", False): 63,
}
for net, key, x, y, _, direct, local, missing, _, ntrack, *_ in sorted(
        rows, key=lambda r: (r[0], r[6])):
    print(f"| `{net}` | `{key}` | {p.ToMM(x):.6f}, {p.ToMM(y):.6f} "
          f"| {local[0]} | {'sì' if direct else 'via pista'} | {missing[0]} | {ntrack} |")
PY
rm -f "$fresh"
```
