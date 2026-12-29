---
technology: ws-mechanical-testing
revision: A
date: 2026-12-29
facts:
  use: {text: "Tension, compression and indentation tests are standardized methods for measuring strength, stiffness and hardness (ASTM E8/E8M, E9, D143).", cite: "s1, Universal testing machine, lead section and References; s12, Wood Handbook Chapter 5: Mechanical Properties of Wood"}
  capacity: {text: "An open-hardware tester can be built for about $300 with about 200 lbf (90 kgf) capacity and 0.195 lbf force resolution.", cite: "s2, TestrBot: the $300 Universal Test Machine"}
  dependencies: {text: "DIY rig sensing uses a strain-gauge load cell read through an HX711 amplifier breakout costing about $5-10.", cite: "s3, Load Cell Amplifier HX711 Breakout Hookup Guide"}
  maintenance: {text: "DIY rigs are not checked against a calibrated machine; their readings are comparative only.", cite: "s2, TestrBot: the $300 Universal Test Machine; s6, Mechanical Testing 3D Printed Parts: Results and Recommendations"}
  limits: {text: "Wood properties are reported at 12% moisture content and are strongly moisture-dependent; below fibre saturation, drier and colder wood tests stronger.", cite: "s12, Wood Handbook Chapter 5: Mechanical Properties of Wood; s7, Gerhards 1982"}
references:
  s1:
    title: "Universal testing machine"
    url: "https://en.wikipedia.org/wiki/Universal_testing_machine"
    type: web
  s2:
    title: "TestrBot: the $300 Universal Test Machine (Instructables, engineerdog)"
    url: "https://www.instructables.com/TestrBot-The-300-Universal-Test-Machine/"
    type: web
  s3:
    title: "Load Cell Amplifier HX711 Breakout Hookup Guide (SparkFun)"
    url: "https://learn.sparkfun.com/tutorials/load-cell-amplifier-hx711-breakout-hookup-guide/all"
    type: web
  s4:
    title: "Laser Cut 3mm MDF Compression Testing Jig (Thingiverse, dtengineering)"
    url: "https://www.thingiverse.com/thing:4748005"
    type: web
  s5:
    title: "Inexpensive Homemade Materials Testing Jigs (Kidizen Science)"
    url: "https://kidizenscience.com/2020-12-06/inexpensive-homemade-materials-testing-jigs"
    type: web
  s6:
    title: "Mechanical Testing 3D Printed Parts: Results and Recommendations (EngineerDog)"
    url: "https://engineerdog.com/2015/09/02/mechanical-testing-3d-printed-parts-results-and-recommendations"
    type: web
  s7:
    title: "Gerhards 1982: Effect of moisture content and temperature on the mechanical properties of wood: an analysis of immediate effects, Wood & Fiber Science 14(1):4-…"
    url: "https://wfs.swst.org/index.php/wfs/article/download/501/501"
    type: paper
  s8:
    title: "Effect of moisture content and temperature on mechanical properties of clear southern-pine specimens (ASTM D143-22) (Auburn University electronic thesis)"
    url: "https://etd.auburn.edu/handle/10415/9474"
    type: paper
  s9:
    title: "Janka hardness test (Wikipedia)"
    url: "https://en.wikipedia.org/wiki/Janka_hardness_test"
    type: web
  s10:
    title: "Janka Hardness (The Wood Database)"
    url: "https://www.wood-database.com/wood-articles/janka-hardness"
    type: web
  s11:
    title: "Green/Begel/Nelson 2006: Janka hardness using nonstandard specimens, Research Note FPL-RN-0303 (USDA Forest Products Laboratory, public domain)"
    url: "https://research.fs.usda.gov/download/treesearch/23824.pdf"
    type: paper
  s12:
    title: "Wood Handbook Chapter 5: Mechanical Properties of Wood (USDA FPL-GTR-190, 2010)"
    url: "https://www.precisebits.com/PDF/USFS_mechanical_properties_of_wood.pdf"
    type: book
---

A sample is loaded to failure in tension or compression, or indented with a hardness ball, to measure strength, stiffness or hardness. These are standardized engineering methods, including ASTM E8/E8M for tension, ASTM E9 for compression and ASTM D143 for wood [@s1, Universal testing machine, lead section and References; @s12, Wood Handbook Chapter 5: Mechanical Properties of Wood].

## How it works

In the Janka hardness test, the load pushes an 11.28 mm (0.444 in) steel ball to half its diameter into wood, averaged over radial and tangential faces [@s9, Janka hardness test; @s10, Janka Hardness]. Full-standard loading is about 11.24 kN (2,535 lbf), which exceeds household fixtures, so small-ball or lever-indentation approximations are the practical workshop route [@s9, Janka hardness test; @s11, Janka hardness using nonstandard specimens, FPL-RN-0303]. The standard specimen is 2 x 2 x 2 in with controlled grain direction [@s11, Janka hardness using nonstandard specimens, FPL-RN-0303].

## Do-it-yourself rigs

A complete open-hardware tension/compression machine can be built for about $300 from 3D-printed structural parts, hardware-store fixings and an Arduino with a strain-gauge load cell, giving about 200 lbf (90 kgf) capacity, 0.195 lbf force resolution and 0.00014 in displacement resolution [@s2, TestrBot: the $300 Universal Test Machine]. The sensing stage is a cheap standard part: a strain-gauge load cell read through an HX711 24-bit amplifier breakout costing about $5-10 [@s3, Load Cell Amplifier HX711 Breakout Hookup Guide]. Lever jigs need no powered actuator: a laser-cut 3 mm MDF jig loads a specimen to about 75 N (17 lbf) with weights on a moment arm, and other home-built jigs use a bucket of weights for three-point bending, a falling weight for impact and a pendulum for a Charpy-style test [@s4, Laser Cut 3mm MDF Compression Testing Jig; @s5, Inexpensive Homemade Materials Testing Jigs].

## Wood moisture and temperature

Wood properties are reported at 12% moisture content and are strongly moisture-dependent [@s12, Wood Handbook Chapter 5: Mechanical Properties of Wood]. Below the fibre saturation point (about 30% MC), strength and stiffness increase as moisture content falls towards 5%, and increase as temperature falls below about 20°C; moisture has the greatest effect on compression strength parallel to grain and the least on tension strength and elasticity parallel to grain [@s7, Gerhards 1982: Effect of moisture content and temperature on the mechanical properties of wood]. At extreme cold, frozen wood is stronger, not weaker: wood at -185°C showed 160-325% of its 20°C strength at low moisture content [@s7, Gerhards 1982]. Replication on southern yellow pine small clear specimens to ASTM D143-22 found properties mostly decreased at high moisture content and increased at low moisture content, consistent with the earlier literature [@s8, Effect of moisture content and temperature on mechanical properties of clear southern-pine specimens]. Hardness readings are robust to specimen thickness from 0.5 to 2 in, but 1 x 1 in specimens split badly in some species, so reliable readings need wider and deeper specimens [@s11, Janka hardness using nonstandard specimens, FPL-RN-0303]. Grain slope also reduces strength: a 1-in-5 grain slope gives about 55% of the modulus of rupture [@s12, Wood Handbook Chapter 5: Mechanical Properties of Wood, Table 5-12].

## Hazards and limits

> **Safety.** For tension and compression testing, a specimen can fail violently through sudden fracture or buckling and eject fragments; keep guards and shielding around the test zone.

Rigs of this type are not checked against a calibrated machine in absolute terms, and their builders state that the readings are comparative only [@s2, TestrBot: the $300 Universal Test Machine; @s6, Mechanical Testing 3D Printed Parts: Results and Recommendations]. Test samples at a known moisture content, using air-dry wood at about 12% as the reference, and expect cold wood to test stronger than warm dry wood [@s12, Wood Handbook Chapter 5: Mechanical Properties of Wood; @s7, Gerhards 1982]. Related open hardware includes the [[appropedia-rope-tensile-jig|open-source tensile testing jig for rope and flexible materials]], within the [[cap:ws-materials-quality|inspect and accept materials and parts]] capability.
