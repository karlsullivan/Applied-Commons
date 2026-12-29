---
technology: ws-fdm-printing
revision: A
date: 2026-12-29
facts:
  use: {text: "Thermoplastic filament is melted and laid down layer by layer from a sliced model", cite: "s1, lead section"}
  energy: {text: "Average consumption is 80 W printing PLA and 120 W ABS on MK-series printers (users measure 45-65 W bed-off or PLA and 120 W ABS, with 180-290 W heat-up spikes); a 4-hour print uses about 0.3-0.5 kWh, calculated from these averages", cite: "s16, FAQ power consumption; s17, user power measurements"}
  capacity: {text: "A current open-source printer sells at USD 709 as a kit or 999 assembled; PLA filament medians USD 19.99/kg with a budget tier near USD 14/kg", cite: "s15, product pricing; s19, filament price survey"}
  maintenance: {text: "Average maintenance interval is about 800 print hours, with the nozzle the most frequent replacement part", cite: "s16, FAQ maintenance interval"}
  limits: {text: "Recycled PLA loses about 10.9% of tensile strength with more variability, and pressure-bearing PETG fittings were verified only at 4.551 MPa hydrostatic with 100% infill and an elastomer gasket", cite: "s8, recycled PLA mechanical results; s27, hydrostatic test results"}
references:
  s1: {title: "Fused filament fabrication - Wikipedia", url: "https://en.wikipedia.org/wiki/Fused_filament_fabrication", type: web}
  s2: {title: "New Wohlers Report 2026 Values Additive Manufacturing Market at $24.2B - Wohlers Associates", url: "https://wohlersassociates.com/press-releases/new-wohlers-report-2026-values-additive-manufacturing-market-at-24-2b/", type: web}
  s4: {title: "Woern, McCaslin, Pringle, Pearce (2018) - RepRapable Recyclebot: Open source 3-D printable extruder for converting plastic to 3-D printing filament. HardwareX…", url: "https://www.hardware-x.com/article/S2468-0672(18)30020-8/pdf", type: paper}
  s6: {title: "Stefaniak et al. (NIOSH + North-West University, 2025) - Recycling Plastic Bags into Filament: Emissions during Melting, Extrusion, and 3-D Printing. ACS Chemi…", url: "https://pubs.acs.org/doi/10.1021/acs.chas.5c00138", type: paper}
  s7: {title: "Sanassee & Henrage (2024) - Production of 3D printing filament from plastic bottles waste using a low-income settings extruder (Mauritius / SIDS). Journal of M…", url: "https://link.springer.com/article/10.1007/s10163-024-02005-6", type: paper}
  s8: {title: "Mechanical Properties of Specimens 3D Printed with Virgin and Recycled PLA (2016). 3D Printing and Additive Manufacturing (SAGE).", url: "https://journals.sagepub.com/doi/10.1089/3dp.2016.0054", type: paper}
  s14: {title: "Prusa3D Forum: What is a good diameter tolerance and how important is it? (Prusament +/-.02mm; measure-and-enter-in-slicer guidance).", url: "https://forum.prusa3d.com/forum/english-forum-general-discussion-announcements-and-releases/what-is-a-good-diameter-tolerance-and-how-important-is-it/", type: web}
  s15: {title: "Original Prusa MK4S 3D Printer - official product page, US store (kit $709 / assembled $999 USD)", url: "https://www.prusa3d.com/product/original-prusa-mk4s-3d-printer/", type: web}
  s16: {title: "Prusa Knowledge Base FAQ: average power consumption 80 W PLA / 120 W ABS on MK-series; ~800 print-hour maintenance interval, nozzle most frequent replacement", url: "https://help.prusa3d.com/article/faq-frequently-asked-questions_1932", type: web}
  s17: {title: "Prusa3D forum: user power measurements for MK3 (65 W PLA, 45-55 W bed-off, 120 W ABS, 180-290 W heat-up spikes)", url: "https://forum.prusa3d.com/forum/original-prusa-i3-mk3s-mk3-general-discussion-announcements-and-releases/power-consumption-of-mk3/", type: web}
  s19: {title: "3DPCC News, 11 June 2026: PLA median $19.99/kg (2.0 c/g), budget tier $13.59-14.49/kg, Prusament $30.92 (3.1 c/g); 2.5 c/g planning number incl. waste/failures", url: "https://3dpcc.news/filament-price-per-gram", type: web}
  s23: {title: "RepRap - Wikipedia: self-replication (Darwin 48% of parts), RecycleBot filament-from-waste, mechanical properties of PLA/ABS prints, 'preliminary study claimed…'", url: "https://en.wikipedia.org/wiki/RepRap", type: web}
  s24: {title: "Prusa Research - Wikipedia: open-source history, kit-form pricing, structural components 3D-printed, 2023 partial move away from open source", url: "https://en.wikipedia.org/wiki/Prusa_Research", type: web}
  s27: {title: "Fini, Brooks, Romani, Straatman, Pearce (2025). Parametric Design of Easy-Connect Pipe Fitting Components Using Open-Source CAD and Fabrication Using 3D Printi…", url: "https://www.mdpi.com/2504-4494/9/2/65", type: paper}
---

Fused-filament printing melts thermoplastic filament and lays it down layer by layer from a sliced model [@s1, lead section]. It is the most common process among hobbyist machines, and a 2026 Wohlers report puts the additive manufacturing market at $24.2 billion [@s2, press release body market size and segment shares paragraph]. Open-source designs such as RepRap and Prusa can print much of their own structure [@s23, self-replication history; @s24, open-source history].

## How it works

A continuous filament is fed through a heated extruder head and deposited layer by layer under g-code control from a slicer [@s1, lead section]. Filament can also be made locally from plastic waste: the open-source RepRapable Recyclebot builds for about $671, extrudes 0.4 kg/h using 0.24 kWh/kg, and holds 1.75 mm filament within ±4.6% diameter variation [@s4, Recyclebot specifications and results], while a low-income-settings extruder turned PET bottles into 1.80 mm filament with −0.03/+0.04 mm tolerance [@s7, filament extrusion results]. Because within-spool diameter variation causes under- and over-extrusion, the practical control is to caliper-measure the spool average and enter it as the filament diameter in the slicer, then calibrate flow [@s14, diameter tolerance guidance].

## Choosing and performance

Printer cost is the dominant capital line: the Original Prusa MK4S sells at $709 as a kit or $999 assembled [@s15, product pricing], and imported PLA filament medians $19.99/kg with a budget tier at $13.59–14.49/kg and a premium brand at $30.92/kg (June 2026) [@s19, filament price survey]. Energy is the smallest running cost: average consumption is 80 W printing PLA and 120 W ABS on MK-series printers, with user measurements of 45–55 W bed-off, about 65 W for PLA and 120 W for ABS, and 180–290 W spikes only during heat-up — so a 4-hour print uses about 0.3–0.5 kWh, calculated from these averages [@s16, FAQ power consumption; @s17, user power measurements].

## Hazards and limits

Printing emits ultrafine particles, highest with ABS, so ventilation and not locating printers in bedrooms or living rooms is the documented control [@s1, emissions section]. Measurements on recycled HDPE found particle emissions of 5.6–560 nm during 3D printing, with the particle yield per gram of plastic 2–3 orders of magnitude higher during printing than during filament making [@s6, emissions during printing versus extrusion]. Recycled feedstock costs mechanical property: one PLA study found tensile strength down about 10.9% after recycling, with more variability [@s8, recycled PLA mechanical results]. Pressure-bearing parts need design compensation: a pressure-bearing PETG fitting passed hydrostatic tests at 4.551 ± 0.138 MPa only with 100% infill, a flow multiplier and a deformable elastomer gasket, and larger diameters lower the achievable pressure [@s27, hydrostatic test results].

> **Safety (advisory).** Do not leave heated printers unattended; use thermal-runaway protection. Provide ventilation for VOC emissions and do not assume food-contact or medical certification.

## Use and maintenance

The maker's FAQ puts the average maintenance interval at about 800 print hours, with the nozzle the most frequent replacement [@s16, FAQ maintenance interval]. Because structural printer parts are themselves 3D-printed — the RepRap Darwin made 48% of its own parts — a workshop can print its own wear parts [@s23, self-replication history; @s24, open-source history]. The process sits within [[cap:ws-digital-fabrication|digital fabrication]]; see also [[dfab-reprap-prusa|the RepRap / Prusa i3 open FDM printer]] and [[dfab-ose-d3d|the OSE D3D 3D printer]].
