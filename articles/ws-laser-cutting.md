---
technology: ws-laser-cutting
revision: A
date: 2026-12-29
facts:
  use: {text: "A computer-controlled CO2 laser cuts or engraves timber, plywood, acrylic and card sheet.", cite: "s1, Table 1 - Common Laser Cutter Emissions by Substrate"}
  capacity: {text: "Vendor charts rate CO2 cutting from about 3 mm of plywood at 40 W to 15 mm at 130-150 W; ISO 9013 covers classification of thermal cuts including laser cutting.", cite: "s10, CO2 Laser Cutting Power, Thickness, Speed Chart; s2, ISO standard abstract"}
  dependencies: {text: "Safe operation requires attended use, working air assist, ventilation of at least 15 air changes per hour, fume extraction and a suitable extinguisher.", cite: "s1, fire safety and ventilation requirements; s12, Laser Engraver Fire Safety at Home"}
  maintenance: {text: "Sooted optics are the most common cause of lost power; clean optics every 8-16 operating hours when cutting plywood or MDF.", cite: "s5, CO2 Laser Maintenance Costs"}
  limits: {text: "Water-cooled CO2 tubes should not run below about 15°C, and freezing can crack a water-filled tube.", cite: "s3, Laser Machine Maintenance in the Winter; s4, Laser Winter Protection"}
references:
  s1:
    title: "Laser Cutter Safety Guideline rev.12 - Carnegie Mellon EHS"
    url: "https://www.cmu.edu/ehs/Guidelines/ehs-guideline-laser-cutter-safety-v.11.pdf"
    type: manual
  s2:
    title: "ISO 9013:2017 Thermal cutting - Classification of thermal cuts"
    url: "https://www.iso.org/standard/60321.html"
    type: standard
  s3:
    title: "Laser Machine Maintenance in the Winter - xTool Academy"
    url: "https://www.xtool.com/blogs/xtool-academy/laser-maintenance-in-winter"
    type: web
  s4:
    title: "Laser Winter Protection: Why You Shouldn't Use Antifreeze - Laser-Crafting"
    url: "https://laser-crafting.com/en/laser-winter-protection-why-you-shouldnt-use-antifreeze"
    type: web
  s5:
    title: "CO2 Laser Maintenance Costs: How to Prevent Pricey Tube and Lens Repairs - LaserMen"
    url: "https://lmlasercnc.com/article/co2-laser-maintenance-costs-how-to-prevent-pricey-tube-and-lens-repairs"
    type: web
  s6:
    title: "Laser Chiller Condensation: Setpoints and Dew Point - US Liquid Cooling"
    url: "https://usliquidcooling.com/guides/laser-chiller-condensation-dew-point"
    type: web
  s7:
    title: "CO2 Laser Tube Replacement: Cost, Warning Signs, and Swapping - Redsail Laser"
    url: "https://www.redsaillaser.com/archives/6115.html"
    type: web
  s8:
    title: "CO2 Laser Tube: How It Works, Lifespan and Replacement - OneLaser"
    url: "https://www.1laser.com/blogs/topic/co2-laser-tube"
    type: web
  s9:
    title: "xTool S1 3mm Pine Plywood Laser Settings - MachinesForMakers"
    url: "https://www.machinesformakers.com/laser-settings/s1/3mm-pine-plywood"
    type: web
  s10:
    title: "CO2 Laser Cutting Power, Thickness, Speed Chart - iGoldenLaser"
    url: "https://www.igoldenlaser.com/co2-laser-cutting-power-thickness-speed-chart"
    type: web
  s12:
    title: "Laser Engraver Fire Safety at Home: Five Non-Negotiables - Redsail Laser"
    url: "https://www.redsaillaser.com/archives/6130.html"
    type: web
  s13:
    title: "xTool Prices 2026 - EngraverPicker"
    url: "https://engraverpicker.com/guides/xtool-prices"
    type: web
---

A focused laser beam on a computer-controlled gantry cuts or engraves thin sheet. CO2 laser machines cut timber, plywood, acrylic and card [@s1, Table 1 - Common Laser Cutter Emissions by Substrate], and the process is covered by the ISO 9013 standard for thermal cuts [@s2, ISO standard abstract].

## How it works

The beam is focused to a small spot and moved by a computer-controlled gantry, vaporising a narrow kerf. ISO 9013:2017 classifies thermal cuts, including laser cutting [@s2, ISO standard abstract]. Vendor charts give starting power settings: about 3 mm of plywood at 40 W rising to 15 mm at 130-150 W, while MDF lags plywood by about twice the thickness at equal power [@s10, CO2 Laser Cutting Power, Thickness, Speed Chart]. One enclosed 40 W diode machine is rated to cut 3 mm pine plywood in one pass at 5 mm/s at full power [@s9, xTool S1 3mm Pine Plywood Laser Settings]. Open-source control software such as [[dfab-meerk40t|MeerK40t laser control]] can drive these machines within the [[cap:ws-digital-fabrication|digital fabrication]] capability and [[ws-cnc-control|CNC control systems and retrofits]].

## Choosing a machine

List prices for household machines ranged from $499 for a 10 W diode unit to $6,599 for an 80 W CO2 machine, with fire-safety, air-assist and extraction add-ons priced separately [@s13, xTool Prices 2026]. Cutting speed falls steeply with thickness: the vendor chart lists 10 mm plywood at about 1,100 mm/min and 2 mm acrylic at about 1,000 mm/min, with a kerf of 0.4-0.5 mm on card [@s10, CO2 Laser Cutting Power, Thickness, Speed Chart]. These are reference values only, so settings should be re-verified on the machine in use [@s10, CO2 Laser Cutting Power, Thickness, Speed Chart].

## Hazards and limits

Fire is the dominant risk. University safety guidance names fire as a primary laser-cutter risk and requires the machine to be attended at all times, with a documented pre-run check, working air assist, ventilation of at least 15 air changes per hour and a CO2 or dry-powder extinguisher present [@s1, fire safety and ventilation requirements; @s12, Laser Engraver Fire Safety at Home]. A small flame in the corner of a job can become a bed fire in under thirty seconds [@s12, Laser Engraver Fire Safety at Home]. The internal laser is Class 3B/4 even when the enclosure is Class 1, so direct, diffuse or specular-reflected exposure can cause permanent eye injury [@s1, laser safety class and eye protection]. Cutting wood, MDF and plywood produces soot, benzene, formaldehyde, acrolein and ultrafine particles [@s1, Table 1 - Common Laser Cutter Emissions by Substrate]. PVC and vinyl emit chlorine gas and ABS can melt, ignite and emit cyanide gas, so these materials must not be cut [@s1, prohibited materials and emissions].

Water-cooled CO2 tubes should not be operated below about 15°C: the gas does not activate properly, output drops and condensation can form inside the tube, and a water-filled tube exposed to freezing is likely to crack [@s3, Laser Machine Maintenance in the Winter; @s4, Laser Winter Protection]. Condensation risk is set by dew point rather than chiller setpoint: any surface below the surrounding air's dew point will collect moisture [@s6, Laser Chiller Condensation: Setpoints and Dew Point].

## Use and maintenance

Glass CO2 tube life is quoted variously at 1,500-3,000 hours [@s8, CO2 Laser Tube: How It Works, Lifespan and Replacement] and about 4,000-8,000 hours [@s7, CO2 Laser Tube Replacement: Cost, Warning Signs, and Swapping], with the spread reflecting coolant temperature, current and optics cleanliness. Sooted optics, not tube age, are the most common cause of lost power: a clean 100 W tube delivers about 92-95 W at the cut line, while heavily sooted optics drop that to about 66 W [@s5, CO2 Laser Maintenance Costs]. Clean optics every 8-16 operating hours when cutting plywood or MDF, every 30-50 hours for acrylic or paper, and about three times as often on machines without air assist [@s5, CO2 Laser Maintenance Costs]. Running the tube at 80-90% of rated power, keeping coolant below 30°C and using distilled or deionised water extends tube life; overdriving the tube to compensate for dirty optics cuts its life by 20-35% [@s5, CO2 Laser Maintenance Costs; @s8, CO2 Laser Tube]. Replacement glass tubes cost roughly $80-150 at 40 W up to $250-600 at 80-100 W [@s7, CO2 Laser Tube Replacement], and a maintained machine can reserve $1.00-1.50 per operating hour for tube and optics [@s5, CO2 Laser Maintenance Costs]. Antifreeze guidance is contested: one specialist guide forbids windshield antifreeze and permits only automotive glycol-based radiator coolant if freeze protection is needed [@s4, Laser Winter Protection: Why You Shouldn't Use Antifreeze].
