// Revised PPH Skeleton with 4‑Arm Star Port
// Parameters (mm)
Dz = 56.5; // outer diameter
L  = 100.0; // segment length
Dw = 49.5; // star‑arm outer tip diameter
Dd = 34.0; // central open core diameter
E  = 10.0; // slot width of each arm
Rf = 2.0; // fillet radius
r_outer = Dz/2;
r_tip   = Dw/2;
r_core  = Dd/2;

module arm_2d() {
    polygon(points=[
        [r_core, -E/2],
        [r_tip , -E/2],
        [r_tip ,  E/2],
        [r_core,  E/2]
    ]);
    minkowski() {
        children();
        circle(r=Rf,$fn=30);
    }
}

module star_port_void() {
    cylinder(h=L, r=r_core, $fn=120);
    for (i = [0:3]) {
        rotate(i*90)
            linear_extrude(height=L, convexity=10, $fn=120)
                arm_2d();
    }
}

difference() {
    cylinder(h=L, r=r_outer, $fn=180);
    star_port_void();
}
