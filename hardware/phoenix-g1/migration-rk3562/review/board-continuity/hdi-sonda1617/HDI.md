# Phoenix HDI · U4.49

Il candidato di sviluppo unisce U4.49 al gruppo PMIC_SLEEP di U10.A1 e U1.AF23. Le aperture scendono da dieci a nove. Il PCB ricaricato e la copia con selettore conservano tutte le 1.200 coppie precedenti e verificano la nuova unione. Restano invariati i quattro controlli USB e l’avviso via_dangling su DM1_B.

U4.48 mantiene il collegamento a C415.1. I due raccordi in rame F.Cu appartengono alle rispettive reti, con l’impostazione già presente su PMIC_VREF e PMIC_1V8A. La sezione trasversale dal centro delle calotte parte da 0,15 mm e raggiunge le piste da 0,20 mm. La distanza minima locale di 0,20 mm non offre riserva sul nominale. Nessuna impronta o regola è cambiata. Le 910 piste da almeno 0,60 mm restano in sede.

Sul ponte L1 il riempimento di L2 conserva il riferimento delle piste WIFI_ANT e EXP_UART_RX. La superficie persa su L2 rispetto al padre è 10,369 mm², su L5 è 0,011 mm². Rivedere i ritorni, le alimentazioni, il disaccoppiamento e le discontinuità indicate nello [studio](studio.json). La stima XY del ramo aggiunto dal centro calotta al nodo presso U10 è 135,674 ps, con tre intervalli L1–2 e due L2–3 da aggiungere sullo stack reale.

Il [controllo geometrico](process.json) misura i bordi dei fori di via e le distanze dai segmenti. I raccordi poligonali sono misurati separatamente nello studio. Il filtro dei dischi e le proiezioni su strati disgiunti richiedono revisione CAM. Lo stack nominale da 1,6 mm non è qualificato. Restano 123 intervalli laser L3–4. Sviluppo soltanto, nessun ordine.
