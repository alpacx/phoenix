// Ingombri proposta figlia, separati dal PCB. Millimetri, Z=0 sul fronte.
$fn=48;
show_reference_reserves = false;
color([0.11,0.28,0.23]) translate([0,0,-1.6]) linear_extrude(1.6) difference() {
  polygon([[90.0, -40.0], [0.0, -40.0], [0.0, -0.0], [90.0, -0.0]]);
  translate([53.0,-4.0]) circle(d=2.2);
  translate([83.0,-3.0]) circle(d=2.2);
  translate([21.0,-3.0]) circle(d=2.2);
  translate([20.25,-9.0]) circle(d=2.2);
  translate([70.2,-34.0]) circle(d=2.2);
  translate([1.77,-15.38]) rotate(270.0) hull() { translate([0.0, 0.75]) circle(d=0.6); translate([-0.0, -0.75]) circle(d=0.6); }
  translate([7.13,-15.68]) rotate(270.0) hull() { translate([0.0, 0.5]) circle(d=0.6); translate([-0.0, -0.5]) circle(d=0.6); }
  translate([7.13,-24.32]) rotate(270.0) hull() { translate([0.0, 0.5]) circle(d=0.6); translate([-0.0, -0.5]) circle(d=0.6); }
  translate([1.77,-24.62]) rotate(270.0) hull() { translate([0.0, 0.75]) circle(d=0.6); translate([-0.0, -0.75]) circle(d=0.6); }
  translate([78.7,-14.29]) circle(d=3.25);
  translate([78.7,-25.72]) circle(d=3.25);
  translate([83.59,-26.63]) circle(d=1.100024);
  translate([83.59,-24.09]) circle(d=1.100024);
  translate([83.59,-15.91]) circle(d=1.100024);
  translate([83.59,-13.37]) circle(d=1.100024);
  translate([69.81,-25.72]) circle(d=0.90998);
  translate([72.35,-24.44]) circle(d=0.90998);
  translate([69.81,-23.18]) circle(d=0.90998);
  translate([72.35,-21.9]) circle(d=0.90998);
  translate([69.81,-20.64]) circle(d=0.90998);
  translate([72.35,-19.36]) circle(d=0.90998);
  translate([69.81,-18.1]) circle(d=0.90998);
  translate([72.35,-16.82]) circle(d=0.90998);
  translate([69.81,-15.56]) circle(d=0.90998);
  translate([72.35,-14.28]) circle(d=0.90998);
  translate([75.64,-12.26]) circle(d=1.700022);
  translate([75.64,-27.74]) circle(d=1.700022);
  translate([59.0,-8.0]) circle(d=0.3);
  translate([59.0,-9.0]) circle(d=0.3);
  translate([59.0,-10.0]) circle(d=0.3);
  translate([60.0,-8.0]) circle(d=0.3);
  translate([60.0,-9.0]) circle(d=0.3);
  translate([60.0,-10.0]) circle(d=0.3);
  translate([61.0,-8.0]) circle(d=0.3);
  translate([61.0,-9.0]) circle(d=0.3);
  translate([61.0,-10.0]) circle(d=0.3);
}
color([0.33,0.65,0.87,0.84]) translate([0,0,3.5]) linear_extrude(1) difference() {
  polygon([[49.0, -1.0], [50.0, -0.0], [86.0, -0.0], [87.0, -1.0], [87.0, -9.5], [86.0, -10.5], [67.5, -10.5], [66.5, -11.5], [66.5, -21.5], [65.5, -22.5], [54.0, -22.5], [53.0, -21.5], [53.0, -10.0], [52.5, -9.5], [50.0, -9.5], [49.0, -8.5]]);
  translate([53.0,-4.0]) circle(d=2.2);
  translate([83.0,-3.0]) circle(d=2.2);
}
color([0.17,0.42,0.74]) translate([-0.18, -24.695, 0]) cube([8.3, 9.39, 3.71]);
color([0.87,0.30,0.10]) translate([68.29, -28.02, 0]) cube([21.3, 16.04, 13.5]);
color([0.2,0.68,0.44]) translate([62.74, -3.985, 0]) cube([9.52, 2.97, 1.14]);
// U1 · package superiore da disegno, montaggio escluso.
color([0.27,0.29,0.34]) translate([36.0, -27.0, 0]) cube([14.0, 14.0, 0.947]);
// U2 · package superiore da disegno, montaggio escluso.
color([0.27,0.29,0.34]) translate([24.95, -16.55, 0]) cube([10.1, 15.1, 1.0]);
if (show_reference_reserves) color([0.96,0.72,0.32,0.5]) translate([34, -29, 0]) cube([18, 18, 0.05]);
