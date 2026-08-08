// OpenSCAD script generated for 3D STL export
//----------------------
// 1. USER‑DEFINED PARAMETERS
//----------------------
Dz   = 56.5;          // Outer diameter (mm)
L    = 100.0;         // Segment length (mm)
PPH  = "Polypropylene"; // Material (informational)

// Star port geometry
N    = 5;             // Number of arms
Dw   = 49.5;          // Outer tip diameter (mm)
Dd   = 34.0;          // Inner core/valley diameter (mm)
E    = 10.0;          // Arm slot width (mm) – total, 5 mm each side
Rf   = 2.0;           // Valley fillet radius (mm)

// Mechanical lock grooves
groove_depth   = 0.5; // Groove depth (mm)
groove_spacing = 20.0; // Axial spacing (mm)

// Draft angle for pocket walls
draft_angle_deg = 0.5; // Draft angle (degrees)

// Bottom mixing diaphragm
base_outer_thick = 10.0; // Thickness at outer wall (mm)
base_inner_thick = 3.0;  // Thickness at star port boundary (mm)
fillet_R         = 3.0;   // Fillet radius (mm)

//----------------------
// 2. DERIVED VALUES
//----------------------
r_outer      = Dz/2;
r_inner      = r_outer - base_outer_thick;         // Inner radius at outer wall
r_star_inner = Dd/2;                              // Inner core radius
arm_len      = (Dw - Dd)/2;                        // Length of each arm (mm)
arm_width    = E;                                 // Width of each arm (mm)
draft_angle  = draft_angle_deg * PI/180;           // Draft angle (radians)
r_top        = r_outer + L*tan(draft_angle);     // Top radius after draft

//----------------------
// 3. MODULES
//----------------------
module star_port_2d() {
    // Base inner circle with fillet
    difference() {
        circle(r = r_star_inner + Rf, $fn=120);
        circle(r = r_star_inner, $fn=120);
    }
    // Arms
    for(i = [0:N-1]) {
        rotate(i*360/N)
            translate([r_star_inner + arm_len/2, 0])
                square([arm_len, arm_width], center = true);
    }
    // Fillet intersections
    minkowski() {
        children();
        circle(r = Rf, $fn=60);
    }
}

module outer_cylinder() {
    cylinder(h = L, r1 = r_outer, r2 = r_top, $fn = 180);
}

module locking_grooves() {
    n_grooves = floor(L / groove_spacing);
    for(i = [0:n_grooves-1]) {
        translate([0,0,i*groove_spacing + groove_spacing/2])
            cylinder(h = 0.2, r1 = r_top - groove_depth, r2 = r_top - groove_depth, $fn = 120);
    }
}

module mixing_diaphragm() {
    r_inner_outer = r_outer - base_outer_thick;
    r_inner_star  = r_star_inner + base_inner_thick;
    hull() {
        translate([0,0,0]) cylinder(h = 0.1, r = r_inner_outer, $fn=120);
        translate([0,0,0]) cylinder(h = 0.1, r = r_inner_star,  $fn=120);
    }
    // Fillet to outer wall
    translate([0,0,0])
        cylinder(h = 0.1, r1 = r_outer, r2 = r_inner_outer, $fn = 120);
}

//----------------------
// 4. ASSEMBLY
//----------------------
difference() {
    outer_cylinder();
    // Subtract star port
    translate([0,0,0])
        linear_extrude(height = L, convexity = 10, $fn = 120)
            star_port_2d();
    // Subtract grooves (cut from interior)
    // grooves are already carved via difference when added later
}

// Add grooves
union() {
    locking_grooves();
}

// Add mixing diaphragm
union() {
    mixing_diaphragm();
}
