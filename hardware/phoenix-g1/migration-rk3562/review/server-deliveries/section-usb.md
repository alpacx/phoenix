SOSPESO
U6.16 e U6.17 raggiungono B.Cu. Ripristinata CC_OUT2_N fra U6.26, R604.2 e R1104.1. Dopo refill e reload passano 921 coppie pregresse e 4 controlli USB. **Nuove chiusure su copia 0, adottate 0. Restano 287 aperture su 189 reti.**

- **Ritorni.** La riposa rettilinea lasciava 1.020,844 µm² scoperti su In4 fuori dall’antipad. La piega del solo raccordo In3.Cu a (14,415; 18,185) mm porta l’area scoperta a zero. L’aggiunta del lancio N conserva il riferimento sotto tutte le 8.195 piste preesistenti, comprese le due testimoni CC_OUT1_N.
- **DRC e fabbricazione.** Il combinato conserva le 122 firme della copia P e aggiunge solo `via_dangling` sulla nuova corona N. Lo scarto fra i lanci è 0,160 µm. Sui sei strati i minimi misurati sono 200,499 µm corona–rame e 367,289 µm foro–land, contro soglie di 200 e 250 µm. Impedenza e tolleranze CAM restano da qualificare.
- **Blocco del corridoio.** Tra le 32 aperture USB-C e le due add-on, solo l’isola U6.16 entra nelle finestre autorizzate. C602.1 e C601.1 restano nel corridoio USB/STACK in attesa di delega. La relazione elenca pad e causa del blocco per ciascun gruppo.
- **Riproduzione.** Due replay in directory private nuove hanno restituito PCB, inversi, riepilogo e archivi identici byte per byte. Tempo CAD trascorso **0,2197 h**. Il lavoro è locale su `feature/section-usb`.

SHA-256 del combinato consegnato `f0a7fc5cb7202b672cbcce1faa1ccc0baa8586a5344408af72496fb54183665d`. Entrambi gli inversi riproducono la copia P iniziale `6e40a38080e1a3f8bad3db8d560e3e090bee33e234dac4b3806a35cb947cf71f`.

[PCB combinato verificato](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/cc-out2-antipad/combined/phy-joint.kicad_pcb) · [Relazione, classificazione e comando di replay](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/cc-out2-antipad/README.md)