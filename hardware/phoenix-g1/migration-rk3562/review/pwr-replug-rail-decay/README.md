# PWR-REPLUG-RAIL-DECAY

Sul checkpoint LCSC, **+3V3_SYS è il primo candidato da misurare per il reset PMIC**. Ha 160 µF nominali sull'isola di TP4 e il suo decadimento determina la tensione disponibile agli ingressi del PMIC. +3V3_IO può diventare limitante con retroalimentazione dall'espansione o dalle periferiche. +5V_MAIN può diventarlo se il carico scompare quando U15 si disabilita o se l'ingresso rimane alimentato. Un ritardo fisso è sufficiente solo se tutti i nodi che governano reset e riarmo attraversano le rispettive soglie e vi restano per il tempo richiesto in ogni condizione d'uso. Il checkpoint ha ancora aperture sul circuito di avvio. Il risultato del lotto è un criterio condizionale e riproducibile, con **0 unioni nette chiuse**.

## Perimetro e punti di misura

Prenotazione phoenix-server in sola lettura, branch `feature/pwr-replug-rail-decay`, padre Git `1445745c78a91d8bb9df880c540e7c17c1da3c4f`. Riga pubblicata e lock di lotto concordi, senza risorse rame riservate. Manifest LCSC SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`, PCB `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il grafo copre x0–90 e y0–40 mm su tutti e sei gli strati Cu. Conteggi per strato, piste/vie con geometrie e UUID, aperture e hash di progetto sono in [topology.json](topology.json). Le due zone riempite sono GND su In1 e In4. I barrel delle vie contribuiscono agli attraversamenti anche dove manca un percorso orizzontale del rail sullo strato.

| Pad | XY nominale, mm | Riscontro in CAD |
|---|---|---|
| TP1.1 GND | 42,00 / 26,50 | Ritorni J1.A1, U15.8 e U4.69 nello stesso gruppo |
| TP3.1 +5V_MAIN | 45,00 / 34,00 | U15.5 e C1203.1 raggiunti. 32 primitive sul ramo verso C1203.1 |
| TP4.1 +3V3_SYS | 55,50 / 38,50 | L1301.2 e C1304.1 raggiunti. 39 primitive verso C1304.1 |
| TP6.1 +3V3_IO | 33,40 / 37,40 | U4.55 e U25.22 raggiunti. 370 primitive verso U25.22 |

B.Mask mostra quattro aperture nominali Ø1,00 mm. TP1, TP3 e TP6 si contattano al centro. Su TP4 posare una punta sull'anello a (55,716412; 38,775162) mm entro il disco utile nominale Ø0,296302 mm, oppure usare la faccia piana Ø0,45 mm che scavalca il PTH Ø0,40 mm secondo lo studio dima `d0a8b90245c39`. Le coordinate sono in vista PCB. Su TP6 le due isole di ball U1 e C1638.1 restano aperte dal TP. La tensione su quelle isole va verificata ai rispettivi nodi dopo completamento del routing.

## Modello e ipotesi distinte

| Rail | C nominale diretta | Carico minimo modellato | Carico massimo modellato |
|---|---:|---|---|
| +5V_MAIN | 67,2 µF | 10 kΩ equivalente ipotetico. R1803 va a DS1, privo di footprint, e U15 TPS259531 è privo di QOD | 100 Ω equivalente, 50 mA a 5 V |
| +3V3_SYS | 160,0 µF | R410 + R411, 280 kΩ verificati verso massa. C410 da 100 nF sul punto medio introduce un transitorio di circa 6,4 ms con TP4 rigido. Il modello lento usa il ramo DC | 200 Ω equivalente, 16,5 mA a 3,3 V |
| +3V3_IO | 17,5 µF | R1505 + R1506, 1,1 MΩ verificati verso massa. Altri pull-up dipendono dallo stato dei pin | 200 Ω equivalente, 16,5 mA a 3,3 V |

Ogni capacità diretta ha entrambi i terminali verificati rispetto a TP del rail e TP1. Sul rail IO, R530 e R8007 montate a 0 Ω aggiungono nel modello fino a 10,9 µF nominali dai banchi PHY ed eMMC. Il ramo lento usa il 100% del nominale diretto più tali banchi. Il ramo veloce usa il 35% del diretto come scenario di capacità differenziale con polarizzazione e link assenti. Il 35% è una scelta di sensibilità. C(V,T), tolleranze, correnti effettive di spegnimento e popolamento vanno misurati. Le resistenze equivalenti del caso veloce descrivono un carico residuo che scende con la tensione. In particolare i convertitori possono cambiare stato e lasciare una coda più lenta.

A monte U24 TPS25940A blocca la corrente verso VBUS_RAW secondo il comparatore inverso, lasciando possibile energia su VBUS_PROTECTED. U15 non offre QOD in questa variante. Il transito inverso attraverso U15, da SYS verso MAIN tramite lo stadio U17 e da IO verso SYS attraverso U4/SWOUT1 va verificato a spegnimento. Lo schema porta inoltre VBAT di U25 a U26 e VDDIO a TP6, e J3.36 al gruppo TP6. Una periferica ancora alimentata può sostenere IO attraverso i suoi pin. R2202/R2203 costituiscono un carico verificabile sul nodo Wi-Fi a monte di FB2001, che può trattenere U17.EN attraverso il pull-up di PG finché lo stato di U26 lo consente. Questi percorsi attraversano componenti. Il grafo di rame stabilisce i terminali, mentre l'audit elettrico sul campione deve stabilire direzione, livello e durata.

Il caso di sensibilità a corrente inversa persistente applica 100/5/2 µA a MAIN/SYS/IO con gli stessi parametri del caso lento. Sono correnti ipotetiche da serbatoi o sorgenti esterne. Producono pavimenti rispettivamente di 1,0/1,4/2,2 V. Il quarto caso lascia MAIN con carico nullo, per rappresentare l'assenza di una conduttanza minima documentata dopo lo spegnimento. [Curve tensione–tempo](curves.csv) · [Parametri, attraversamenti e scariche](model.json).

## Soglie e decisione

- **Riarmo ingresso.** A U24.14 il TPS25940 specifica 0,92 V tipici in discesa e 0,99 V in risalita. R1901/R1902 da 35,7/10 kΩ riportano nominalmente 4,204/4,524 V su TP2 VBUS_RAW. Misurare il ramo protetto su C1902.1 o U15.IN. A U15.2 il TPS259531 richiede EN sotto 1,03 V per oltrepassare con margine tutta la banda di disabilitazione e sopra 1,27 V per riabilitare. Il suo UVP interno su IN è 2,33–2,53 V in discesa e 2,44–2,64 V in risalita. Queste soglie appartengono a IN ed EN. TP3 misura OUT. [TPS25940 §9.3.1 e caratteristiche elettriche](../../../reference/tps25940-official.pdf) · [TPS2595 §7.5 e §8.3](../../../reference/tps2595.pdf).
- **Consenso AON.** U12 TPS3808G33 sorveglia +3V3_AON con CT aperto, configurazione da 20 ms nominali dopo il ripristino di SENSE. U19 richiede anche il consenso di corrente USB. Acquisire AON_READY e il consenso Type-C insieme a U15.EN per allocare il tempo di rilascio dopo il reinserimento. [TPS3808, configurazioni del ritardo CT](../../../reference/tps3808.pdf).
- **Riavvio PMIC.** La variante RK809-5 riporta VB_OK nominale di 3,0 V. VDC richiede il fronte sopra 0,55 V con qualificazione di 140 ms nella sequenza documentata. A regime il partitore su TP4 equivale a 1,54 V per VDC = 0,55 V, soltanto dopo ripristino del percorso U4.61. Sul PCB il partitore è separato da U4.61 e U4.67 è separato da TP9.1 e U1.1P12. Registrare VDC e RESETB direttamente sui nodi PMIC. VB_OK e la soglia crescente VDC consentono di verificare le rampe. Il livello di scarica che garantisce il riarmo e la permanenza minima sotto quel livello richiedono una caratterizzazione. [RK809 Rev. 2.3 §4.1.2 e tab. 4-4](../../../reference/RK809-5-C2939628.pdf) · [Audit avvio](../erc-boot-sources/README.md).
- **IO e periferiche.** Non c'è una soglia di riarmo documentata per l'intero gruppo TP6. Annotare la tensione di TP6 insieme a reset, stato WLAN, VBAT e stato dei dispositivi collegati a J3. Un calo di +3V3_IO al di sotto del minimo di esercizio di un dispositivo lascia ancora da verificare il suo reset. [AP6256](../../../reference/wifi-ap6256.pdf) · [TPS6213x](../../../reference/tps62130.pdf).

| Soglia e scenario | TP3, ms | TP4, ms | TP6, ms |
|---|---:|---:|---:|
| 3,0 V, carico veloce | 1,201 | 1,067 | 0,117 |
| 3,0 V, carico lento | 343 | 4.270 | 2.977 |
| 0,5 V illustrativi, carico veloce | 5,416 | 21,135 | 2,312 |
| 0,5 V illustrativi, carico lento | 1.547 | 84.541 | 58.952 |
| 0,5 V illustrativi, corrente inversa persistente | Mai | Mai | Mai |

Per TP4 il passaggio a 1,54 V si ottiene dopo 8,536 ms o circa 34.144 ms nei casi veloce e lento. È un confronto sul partitore a regime. Ad esempio un budget di 100 ms a 0,5 V, con il caso lento e senza retroalimentazione, richiederebbe resistenze aggiuntive massime di 691 Ω, 332 Ω e 1,87 kΩ rispettivamente su MAIN, SYS e IO. Il caso con corrente inversa modellata le riduce a 655 Ω, 331 Ω e 1,86 kΩ. Il valore per MAIN senza conduttanza residua sarebbe 646 Ω. Valori puramente di studio. Prima di scegliere uno scarico va distinta una sorgente esterna ancora attiva da un carico residuo debole. Va anche verificata la dissipazione (V²/R se permanente) e il possibile impatto sulle rampe.

Per una soglia di discesa `V*`, con V0 alla fine dell'alimentazione attiva e unità SI, il modello risolve `C dV/dt = Irev − G V`. L'attraversamento vale `1000 C/G × ln[(V0 − Irev/G)/(V* − Irev/G)]` ms se `V* > Irev/G`. Con G nullo e corrente inversa nulla non avviene alcuna discesa. Per un budget di decadimento `D` in ms senza corrente inversa, usare `Greq = 1000 C ln(V0/V*)/D`. Quando `Greq > G`, `Rscarica,max = 1/(Greq − G)`. Con corrente inversa, sostituire `G` con `G + 1/Rscarica` nell'equazione e risolvere per uguagliare D, come fa lo script. Il tempo di scollegamento minimo è il massimo, fra tutti i nodi obbligatori, di ritardo prima del decadimento + attraversamento + permanenza sotto soglia, includendo i consensi a monte. I 140 ms di qualificazione VDC appartengono al fronte di accensione successivo.

## Prova che chiude la decisione

1. Su un campione con i percorsi di avvio e reset completati, acquisire simultaneamente TP3, TP4 e TP6 rispetto a TP1 con sonde ad alta impedenza. Usare TP2 come trigger di disconnessione fisica. Correlare VBUS_PROTECTED, U15.EN/FLT, U17.EN o U26.PG, VDC e RESETB; se i canali sono insufficienti usare acquisizioni ripetute con trigger comune. Misurare anche il riavvio a freddo come riferimento.
2. Variare la pausa di reinserimento, iniziando dagli ordini di grandezza delle curve. Ripetere con carico minimo e massimo, ingressi periferici alimentati e scollegati, e ai limiti termici e di alimentazione ammessi. Misurare la coda fino a stabilizzazione. La differenza fra due acquisizioni con carichi di sonda noti aiuta a distinguere una coda ad alta impedenza da una sorgente sostenuta. Sul caso lento anche 1 MΩ di strumento vale quasi quanto il partitore di TP6. Registrare l'impedenza della sonda e includerla nel modello.
3. Per ogni tentativo, registrare tempo da TP2 a ogni attraversamento discendente, livello minimo, permanenza sotto soglia, rilascio del reset, nuovo consenso e completamento dell'avvio. Isolare i percorsi inversi confrontando periferiche e Wi-Fi attivi e disattivi. Accettare un intervallo fisso se per tutti i casi si osservano riarmo e riavvio ripetibile entro il budget con margine per dispersione e misura. Se un plateau supera la soglia richiesta o il caso peggiore sfora il budget, rimuovere prima l'eventuale retroalimentazione e quantificare la conduttanza aggiuntiva necessaria sul rail che rimane limitante.

## Riproduzione

Dalla radice del worktree, KiCad 10.0.7. Impostare `kicad_python` al Python che importa pcbnew. La preparazione usa l'audit del lotto flying probe dal commit `17814a2439ef18a858fc27c6e1fccbf5f58fb191`. Le simulazioni di interruzione sono in memoria sulla copia privata. Tutti i 19 tagli a campione sono stati ripristinati e ricontrollati.

```sh
r=hardware/phoenix-g1/migration-rk3562/review/pwr-replug-rail-decay
w=$(mktemp -d)
python3 "$r/prepare.py" "$w"
kicad-cli pcb drc --format json -o "$w/drc.json" "$w/phy-joint.kicad_pcb"
kicad-cli pcb export gerbers -l F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,Edge.Cuts \
  -o "$w/cam/" "$w/phy-joint.kicad_pcb"
kicad-cli pcb export drill --excellon-separate-th --excellon-zeros-format decimal \
  -o "$w/cam/" "$w/phy-joint.kicad_pcb"
"$kicad_python" -B "$w/predecessor.py" "$w" > "$w/audit.json"
"$kicad_python" -B "$w/topology.py" "$w" > "$w/topology.json"
python3 "$r/decay.py" "$w"
for file in topology.json model.json curves.csv; do cmp "$w/$file" "$r/$file"; done
```

DRC ricaricato con 121 firme e 289 aperture preesistenti. Confermate le 917 coppie del checkpoint, 743 fori PTH e 7 NPTH. La replica di `verify_layout_delta.py` sulla copia del selettore ha confermato 917 + 4 coppie, 289 aperture e zero nuove firme DRC, risolvendo le librerie footprint nella copia privata. I risultati numerici sono scenari e criteri di prova. Il riavvio elettrico del campione resta da verificare.
