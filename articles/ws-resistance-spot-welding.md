---
technology: ws-resistance-spot-welding
revision: A
date: 2026-12-29
facts:
  use: {text: "Overlapping conductive sheets, or battery tabs, are joined at spots by a short high current pulsed between two copper-alloy electrodes, melting a local nugget in a fraction of a second.", cite: "s3, Process description; s4, Guidelines for Resistance Spot Welding"}
  capacity: {text: "Small-scale welders deliver roughly 1,000-1,700 A — enough for thin sheet up to about 0.5-1 mm and battery tabs (nickel strap to about 0.3 mm, copper about 0.15 mm per pulse), but well below the kiloampere currents of structural sheet welding.", cite: "s8, Specifications; s9, Product specifications"}
  dependencies: {text: "The process needs an electric supply able to deliver the weld current and a pair of shaped copper-alloy electrodes; external weld-initiating control circuits must operate at low voltage.", cite: "s1, 1910.255(b)(1) Voltage; s4, Equipment guidance"}
  maintenance: {text: "Electrode tips foul from vaporized coating material and may need cleaning and dressing every fourth or fifth weld, dressed back to the original tip diameter; galvanized or plated steels need more frequent attention.", cite: "s4, Electrode maintenance guidance"}
  limits: {text: "Too little energy does not melt the metal; too much ejects molten material and makes a hole, and expulsion gives a thinner, weaker weld. Weld quality is controlled mainly by current (55.9% of shear-strength variation), then clamping force (22.4%) and time (5.6%).", cite: "s3, Weld quality section; s5, Results and discussion"}
references:
  s1: {title: "OSHA 29 CFR 1910.255 - Resistance welding", url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.255", type: standard}
  s2: {title: "Welding Digest: The Evolution of Steel in the Automotive Industry (AWS, July 2024)", url: "https://www.aws.org/magazines-and-media/welding-digest/2024/july/wd-jul-24-the-evolution-of-steel-in-the-automotive-industry", type: web}
  s3: {title: "Wikipedia: Spot welding (Resistance spot welding)", url: "https://en.wikipedia.org/wiki/Resistance_spot_welding", type: web}
  s4: {title: "Guidelines for Resistance Spot Welding, Miller/ITW doc 003335E", url: "https://me.itwwelding.com/wp-content/uploads/2026/07/Guidance-Resistance-spot-welding.pdf", type: manual}
  s5: {title: "Weldability and Monitoring of Resistance Spot Welding of Q&P and TRIP Steels, Metals 2016, 6, 270 (MDPI, open access)", url: "https://www.mdpi.com/2075-4701/6/11/270", type: paper}
  s8: {title: "kWeld Complete Kit - keenlab (open-source energy-controlled battery spot welder)", url: "https://www.keenlab.de/index.php/product/kweld-complete-kit", type: web}
  s9: {title: "Ultimate DIY Super Capacitor Spot Welder - batteryhookup", url: "https://batteryhookup.com/products/ultimate-diy-super-capacitor-spot-welder", type: web}
---

Resistance spot welding joins overlapping sheets — or battery tabs to cell terminals — at discrete spots: a short, high current passes between two copper-alloy electrodes that clamp the work, melting a small nugget by Joule heating in milliseconds [@s3, Process description; @s4, Guidelines for Resistance Spot Welding]. It has been a mainstay of automotive sheet-metal welding for over a hundred years [@s2, Automotive joining section]. It serves the capability of joining metal parts permanently [[cap:ws-metal-fabrication-welding|Join metal parts permanently]].

## How it works

The electrodes clamp the sheets while a large current pulse melts a localized nugget in roughly 10-100 ms; typical sheet thickness is 0.5-3 mm, with weld times of 0.01-0.63 s depending on thickness, electrode force and tip diameter [@s3, Process description; @s4, Weld schedule guidance]. At small scale the electrode voltage is only about 1.5 V at weld start, falling to about 1 V as the faying interface melts, while transformer open-circuit voltages are typically 5-22 V [@s4, Electrical parameters guidance].

## Choosing equipment and performance

For battery work the short pulse is preferred to soldering because the cell does not heat up as it would with a soldering iron; machines in this class weld nickel strap up to about 0.3 mm and copper about 0.15 mm per pulse [@s9, Product specifications; @s8, Product page]. A commercial supercapacitor DIY kit was listed at USD 89.99, and the open-source kWeld kit at EUR 169-177 plus a separate power source, delivering about 1,200 A [@s9, Product page; @s8, Product page]. Industrial structural welding runs at several kiloamperes: on 1.0+1.0 mm high-strength sheet the safe window starts at about 6 kA, and an analysis of Q&P and TRIP steels attributes 55.9% of shear-strength variation to welding current, 22.4% to clamping force and 5.6% to welding time [@s5, Results and discussion].

## Hazards and limits

OSHA requires low-voltage external weld-initiating control circuits, interlocked doors and access panels to keep people away from live parts, point-of-operation guarding where fingers could be under the weld, and foot switches [@s1, 1910.255(b)(1); @s1, 1910.255(b)(3); @s1, 1910.255(b)(4); @s1, 1910.255(b)(6)]. Flying sparks and spatter can burn eyes and skin and start fires. Weld expulsion ejects a spray of molten droplets and yields a thinner, weaker weld, so the process window ends where expulsion becomes significant [@s3, Weld quality section; @s5, Results and discussion].

## Use and maintenance

A simple workshop quality check is the peel test: clamp one side of the sample in vice jaws, force the weld apart, and confirm it pulls loose with a metal button extension of the proper diameter [@s4, Peel test guidance]. Dress electrode tips back to their original top diameter rather than grinding them away, and clean them more often when welding coated steels [@s4, Electrode maintenance guidance].
