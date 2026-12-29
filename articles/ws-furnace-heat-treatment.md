---
technology: ws-furnace-heat-treatment
revision: A
date: 2026-12-29
facts:
  use: {text: "An electric muffle furnace or kiln with a thermocouple controller holds the hardening and tempering temperatures a steel's data sheet gives; parts are wrapped in stainless foil against scale and decarburisation, quenched in a medium suited to the steel, and tempered in the same furnace or an oven.", cite: "s3, Muffle furnace product page; s7, Stainless foil protection; s2, Steelworker ch. 2"}
  capacity: {text: "A commercial small blade oven equalises its chamber within about 15 minutes of preheat and holds floor and ceiling within about 3 degrees; a DIY 240V 3000-watt build reaches 1900F in about 15 minutes.", cite: "s5, EvenHeat uniformity test; s14, DIY oven build log"}
  energy: {text: "Household builds use 120V 1500-watt elements, which limit chamber size and recovery rate; commercial small ovens use 240V supplies with 3120-3600W elements.", cite: "s13, Household oven build; s11, Evenheat LB Series retailer listing; s12, LB 18 retailer product data"}
  dependencies: {text: "A thermocouple controller, stainless heat-treating foil (type 309 rated to 2240F or 321 to 2000F) with talc, and a quench tank; type K thermocouples have a standard tolerance of about +/-2.2 C or 0.75 percent.", cite: "s7, Foil protection; s9, Thermocouple replacement guidance"}
  maintenance: {text: "Thermocouples drift with age and use: check calibration against a reference periodically and replace at the supplier's rated life or when drift exceeds tolerance; diagnose 'not reaching temperature' as element, thermocouple, contactor or supply before assuming a burnt element.", cite: "s9, Thermocouple replacement guidance; s10, Heating-element failure diagnosis"}
  limits: {text: "An unverified controller can run about 200 degrees too high and destroy the load — one DIY build suffered massive grain growth near 2150F, a melted thermocouple and a deformed relay; the oven reading can also differ from an independent thermometer by 15-25F between 300 and 550F.", cite: "s14, DIY oven build log; s5, Oven temperature verification"}
references:
  s1:
    title: "CCOHS: Metalworking Machines - Heat-treating"
    url: "https://www.ccohs.ca/oshanswers/safety_haz/metalworking/heat_treating.html"
    type: web
  s2:
    title: "Steelworker, Volume 1 (NAVEDTRA 14250), Nov 1996"
    url: "https://everyspec.com/USN/NAVEDTRA/NAVEDTRA_14250_VOLUME-1_NOV1996_18385/"
    type: manual
  s3:
    title: "Muffle Furnace for Industrial Applications (National Element / Hoskins FD-204)"
    url: "https://www.nationalelement.com/muffle-laboratory-furnace/"
    type: web
  s5:
    title: "How Even is an EvenHeat? How to Operate Furnaces Effectively"
    url: "https://knifesteelnerds.com/2021/04/13/how-even-is-an-evenheat-how-to-operate-furnaces-effectively"
    type: web
  s7:
    title: "Introduction to Knife Steel Heat Treating from a Metallurgist"
    url: "https://knifesteelnerds.com/2024/09/17/introduction-to-knife-steel-heat-treating-from-a-metallurgist"
    type: web
  s8:
    title: "AMS 2750 (Pyrometry) compliance checklist"
    url: "https://bloorengineering.com/ams-2750"
    type: web
  s9:
    title: "When to Replace the Thermocouple in Your Heat Treat Furnace"
    url: "https://luciferfurnaces.com/resources/when-to-replace-the-thermocouple-in-your-heat-treat-furnace"
    type: web
  s10:
    title: "How to Diagnose Heating Element Failures Before Replacing"
    url: "https://www.gurdoo.com/heating-element-failure-troubleshooting"
    type: web
  s11:
    title: "Evenheat LB Series (LB 18, LB 22.5, LB 27) retailer listing"
    url: "https://www.irondungeonforge.com/LB-Series_c_15.html"
    type: web
  s12:
    title: "Evenheat Heat Treat Oven - LB 18 (retailer, product data)"
    url: "https://www.soulceramics.com/products/evenheat-heat-treat-oven-lb-18"
    type: web
  s13:
    title: "How To Make A Heat Treatment Oven"
    url: "https://ibuildit.ca/projects/heat-treatment-oven"
    type: web
  s14:
    title: "DIY Heat Treat Oven Build - BladeForums"
    url: "https://www.bladeforums.com/threads/diy-heat-treat-oven-build.1576402"
    type: web
  s15:
    title: "Building an oven, SSR confusion"
    url: "https://forum.allaboutcircuits.com/threads/building-an-oven-ssr-confusion.188004"
    type: web
---

Electric furnace heat treatment replaces colour judgment with control: a muffle furnace or kiln with a thermocouple controller holds the hardening and tempering temperatures that a steel's data sheet gives [@s3, Muffle furnace product page]. Parts are wrapped in stainless foil or coated against scale and decarburisation, quenched in a medium suited to the steel, and tempered in the same furnace or an oven, with the result checked by file or hardness test [@s7, Knife Steel Nerds heat treating introduction; @s2, Steelworker ch. 2]. It is the controlled route within [[cap:ws-heat-treatment|heat-treating metals]].

## Holding temperature

Catalog muffle furnaces come with microprocessor and thermocouple controllers as commodity equipment [@s3, FD-204 product page and specification tables]. A controlled test of a commercial small oven found the ceiling and floor thermocouple readings equalise within about 15 minutes of preheat and, after the door is closed, the spread between secondary and furnace thermocouples settles to about 4-6 degrees within 2 minutes and to about 3 degrees by 6 minutes [@s5, EvenHeat uniformity test]. Industrial practice formalises this: the AMS 2750 pyrometry standard sets furnace temperature-uniformity tolerances from +/-5F (Class 1) to +/-30F (Class 6), verified by a System Accuracy Test with a reference sensor placed within 3 inches of the furnace sensor and by a Temperature Uniformity Survey mapping the work zone [@s8, AMS 2750 compliance checklist].

An oven's own reading is the reference the load is calibrated to, but it can differ from an independent oven thermometer by 15-25F between 300 and 550F, the difference decreasing as temperature rises; check it against independent means such as pyrometric cones, temperature sticks or an oven thermometer, especially in the low tempering range [@s5, Oven temperature verification].

## Protecting the surface

Oxygen at austenitizing temperature causes scale formation and decarburization, which leaves a carbon-free soft surface layer: a measured cross-section of AEB-L steel heat treated in a furnace at 1925F without any protection showed a decarburized layer over 0.2 mm thick [@s7, Knife Steel Nerds heat treating introduction]. The standard small-scale mitigation is an envelope of stainless heat-treating foil — type 309 rated to 2240F, type 321 to 2000F — with talc to prevent sticking; at low-alloy steels austenitized below about 1600F the scale and decarb are minimal [@s7, Knife Steel Nerds heat treating introduction].

## Quenching and tempering

Identify the steel by its marking, or by spark and trial hardening for scrap; quench in a medium suited to the steel — generally carbon steels are water-hardened and alloy steels oil-hardened [@s2, Steelworker ch. 1 Metal Identification and ch. 2 Hardening]. Temper before the part is completely cold: all steel should be removed from the quenching bath and tempered promptly, because failure to temper correctly results in quick failure of the hardened part, and the manual identifies a 200 F-to-room-temperature cracking range [@s2, Steelworker ch. 2 TEMPERING].

## Controller and element faults

Thermocouples drift with age and use, so readings shift away from the true temperature: check calibration periodically against a reference, treat increased recalibration frequency as the end-of-life signal, and replace non-expendable thermocouples at the supplier's rated life or when drift exceeds tolerance; type K, the type used in small ovens, has a standard tolerance of about +/-2.2C or 0.75 percent [@s9, Thermocouple replacement guidance].

"Furnace not reaching temperature" is frequently misdiagnosed as element failure: it can equally come from thermocouple drift, SCR or contactor failure, connection resistance or an undersized supply. Diagnose with visual inspection, then measure the cold resistance of the suspect element against the manufacturer's rated value and the element's own commissioning baseline [@s10, Heating-element failure diagnosis]. An undersized solid-state relay is a documented small-furnace failure: three 1100-watt heating elements through a single 25-amp SSR burned up within minutes [@s15, SSR sizing discussion].

An unverified controller destroys loads: in one DIY oven build a calibration error ran the oven almost 200 degrees too high, the builder heat treated knives and coupons with massive grain growth (probably about 2150F), melted the thermocouple and deformed one of the solid-state relays [@s14, DIY oven build log].

## Cost

Commercial small blade ovens list at about $2,467 for the LB 18, $2,615 for the LB 22.5 and $2,911 for the LB 27 at one retailer, or $2,567.99 for the LB 18 at another against a $3,210 list; the LB 22.5 is a 240V, 15A, 3600W machine [@s11, Evenheat LB Series retailer listing; @s12, LB 18 retailer product data]. A documented household build with a firebrick chamber, 120V 1500-watt element, PID controller and thermocouple reached 1000F and 1900F setpoints, but the 120V/1500W class of supply limits chamber size and recovery rate [@s13, Household oven build]. Another DIY build at 240V and 3000 watts cost about $400 CAD plus tax (close to $500), reached 1900F in about 15 minutes, and came in at roughly one sixth the cost of a commercial oven [@s14, DIY oven build log].

## Safety

> **Safety.** Quench oils can be hot enough to cause burns on splashes or skin contact: use a face shield, gloves and heat-resistant protective clothing, keep quench tanks covered when not in use, and keep the oil free of water, because water contaminating hot oil can cause an explosion [@s1, CCOHS heat-treating fact sheet]. Quenching areas need enough ventilation to keep oil mists at recommended levels, and oil-soaked clothing or oily rags are a fire hazard [@s1, CCOHS heat-treating fact sheet]. Burns and quench-oil fires are the risks when parts move from furnace to quench [@s1, CCOHS safety precautions]. Molten salt carburising baths involve cyanide salts and carbon monoxide and must be well ventilated [@s1, CCOHS heat-treating fact sheet; @s2, Steelworker ch. 2 cyaniding].
