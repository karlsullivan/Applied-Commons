---
technology: ws-tig-welding
revision: A
date: 2026-12-29
facts:
  use: {text: "Gas tungsten arc welding: an arc between a tungsten electrode and the work, shielded by inert gas, with filler added by hand; used for thin sections, stainless steel and aluminium.", cite: "s7, lead and Development section; s8, What is TIG Welding (GTAW)"}
  capacity: {text: "Argon shielding flow of 2-7 litres per minute suits material up to 6.3 mm thick and 5-10 litres per minute above that, with higher rates needed outdoors and at higher welding current.", cite: "s17, IS 2811:1987 clause 7.2"}
  energy: {text: "Argon fill or exchange costs about $2.50 per cubic foot for a 20 CF cylinder, falling to about $0.36 per CF at 330 CF in a September 2026 US benchmark.", cite: "s16, Genuinewelding gas cost by cylinder size; s15, Welders Supply argon tank sizes and prices"}
  dependencies: {text: "TIG depends on inert shielding gas (pure argon by default, 99.996-99.999 percent pure for aluminium), an HF arc starter that causes radio-frequency interference, and secure upright cylinder storage.", cite: "s9, Miller Guide to TIG Welding Basics; s12, Hobart porosity guide; s17, IS 2811 clauses 6.2.1-6.2.2; s15, Welders Supply argon tank sizes and prices"}
  maintenance: {text: "Tungsten electrodes must be kept clean and dressed by light grinding (pointed about 22 degrees for DCEN, balled for AC); contaminated tungsten causes arc instability and weld contamination, and gas lenses are recommended for laminar flow.", cite: "s17, IS 2811 clauses 5.3 and 6.2"}
  limits: {text: "Welding fumes and UV radiation from welding are IARC Group 1 carcinogens; OSHA sets a hexavalent chromium PEL of 5 µg/m³ (8-hour TWA) and limits manual arc-welding open-circuit voltage to 80 V AC and 100 V DC.", cite: "s3, Volume 118 announcement page; s4, arc eye and skin hazards sections; s1, Permissible exposure limit and Action level definitions; s2, 1910.254(b)(3)(i)"}
references:
  s1:
    title: "29 CFR 1910.1026 - Chromium (VI) (OSHA)"
    url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026"
    type: standard
  s2:
    title: "29 CFR 1910.254 - Arc welding, cutting and brazing (OSHA)"
    url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.254"
    type: standard
  s3:
    title: "IARC Monographs Volume 118: Welding, Molybdenum Trioxide, and Indium Tin Oxide (IARC)"
    url: "https://monographs.iarc.who.int/news-events/volume-118/"
    type: web
  s4:
    title: "CCOHS: Welding - Radiation and the Effects on Eyes and Skin"
    url: "https://www.ccohs.ca/oshanswers/safety_haz/welding/eyes.html"
    type: web
  s5:
    title: "29 CFR 1910.252 - General requirements (welding, cutting, brazing) (OSHA)"
    url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.252"
    type: standard
  s6:
    title: "Guha et al., Carcinogenicity of welding, molybdenum trioxide, and indium tin oxide, Lancet Oncol 2017"
    url: "https://www.thelancet.com/journals/lanonc/article/PIIS1470-2045(17)30255-3/fulltext"
    type: paper
  s7:
    title: "Gas tungsten arc welding - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Gas_tungsten_arc_welding"
    type: web
  s8:
    title: "Weld Guru: What is TIG Welding (GTAW)"
    url: "https://weldguru.com/tig-welding"
    type: web
  s9:
    title: "Miller: Guide to TIG Welding Basics"
    url: "https://www.millerwelds.com/en-us/resources/knowledge-hub/tig-welding/how-to/guide-to-tig-welding-basics"
    type: web
  s10:
    title: "Miller Electric, Welding and The World of Metals (1962)"
    url: "https://archive.org/details/Welding_The_World_of_Metals_Miller"
    type: book
  s11:
    title: "MIGAL.CO: Condensation when welding aluminium"
    url: "https://www.migal.co/en/service/welding-of-aluminium/condensation"
    type: web
  s12:
    title: "Hobart: Tips for reducing weld joint porosity"
    url: "https://www.hobartbrothers.com/resources/technical-guides/aluminum-welding-guide/problem-solving-tips-for-reducing-weld-joint-porosity"
    type: web
  s13:
    title: "Bancroft Engineering: TIG welding & RF interference"
    url: "https://bancrofteng.com/tig-welding-radio-frequency-interference"
    type: web
  s15:
    title: "Welders Supply: Argon Tank Sizes and Prices"
    url: "https://welders-supply.com/welding-consumables/shielding-gas/argon-tank-sizes-and-prices"
    type: web
  s16:
    title: "Genuinewelding: How Much Does Welding Gas Cost? Prices by Cylinder Size"
    url: "https://genuinewelding.com/how-much-does-welding-gas-cost"
    type: web
  s17:
    title: "IS 2811:1987 — Indian Standard: Code of practice for manual GTAW of austenitic stainless steel"
    url: "https://archive.org/details/gov.in.is.2811.1987"
    type: standard
  s18:
    title: "Boston Scientific: Arc Welding considerations (002-1376 Rev C, 2016)"
    url: "https://www.bostonscientific.com/content/dam/bostonscientific/quality/education-resources/english/US_ACL_ArcWelding_20160325.pdf"
    type: web
  s33:
    title: "Workshop size calculator / home welding shop planning guide - WorkshopCalc"
    url: "https://workshopcalc.com/workshop-size-calculator"
    type: web
---

Gas tungsten arc welding (TIG, or GTAW) strikes an arc between a tungsten electrode and the work, shielded by inert gas, with filler added by hand [@s7, lead; @s8, What is TIG Welding (GTAW)]. Developed at Northrop Aircraft in the early 1940s, it is now an established industrial process used for aerospace, stainless steel, aluminium and nuclear-cask welding [@s7, Development section]. The work belongs to [[cap:ws-metal-fabrication-welding|joining metal parts permanently]].

## How it works and where it fits

TIG welds more metals and alloys than any other arc process — steel, stainless, aluminium, magnesium, copper alloys and nickel alloys — with no spatter or slag, giving clean, high-quality welds on thin sections [@s7, lead; @s8, What is TIG Welding (GTAW); @s9, Guide to TIG Welding Basics]. Its limits are a slower deposition rate than MIG, sensitivity to drafts — any draft breaks the gas shield and produces porous, oxide-contaminated welds — and the need for two hands plus foot-pedal current control [@s17, IS 2811 clause 7.3; @s9, Guide to TIG Welding Basics].

## Gas, current and equipment

Indian Standard IS 2811 specifies argon flow rates of 2-7 litres per minute for material up to 6.3 mm thick and 5-10 litres per minute above that, with higher rates needed outdoors and at higher welding currents, and recommends a gas lens for laminar flow [@s17, IS 2811 clauses 5.3 and 7.2]. Pure argon is the default and can be used for all TIG applications; helium or specialty blends give deeper penetration in thicker work but can make arc starting harder [@s9, Guide to TIG Welding Basics; @s8, What is TIG Welding (GTAW); @s7, lead]. For aluminium, argon of 99.996-99.999 percent purity (helium 99.995 percent or more) is specified, because lower-purity gas raises porosity risk [@s12, Hobart porosity guide]. High-frequency arc starting superimposes high-frequency voltage to establish the arc without contaminating the tungsten, and this HF energy causes radio-frequency interference — audible buzz in nearby AM radios and a risk to nearby solid-state electronics [@s17, IS 2811 clauses 6.2.1 and 6.2.2; @s13, Bancroft Engineering RF interference]. Argon cylinders are filled to about 2,015-2,640 PSI, and argon is about 38 percent heavier than air, pooling in low spots and displacing oxygen, so cylinders must be secured upright [@s15, Welders Supply argon tank sizes and prices]. For comparison, a published home-shop guide gives a 200 A TIG welder a 30-40 A input on a 50 A/240 V circuit [@s33, Workshop size calculator / home welding shop planning guide]. Welders with implanted cardiac devices are advised to keep at least 24 inches (60 cm) from arc-welding equipment [@s18, Boston Scientific arc welding considerations].

## Cold workshops and porosity

Aluminium instantly forms a hygroscopic oxide film that absorbs atmospheric moisture; when it melts in the weld pool the moisture releases hydrogen, which is rejected on solidification and forms gas pores. Troubleshooting guides rank the causes as moisture or condensation on the workpiece or filler, dirty oxide, oil or grease on the joint, insufficient argon coverage, wrong gas purity and damp filler wire [@s12, Hobart porosity guide; @s11, MIGAL condensation]. Condensation forms on metal colder than the dew point of the surrounding air, so filler and consumables should be stored in sealed dry containers and cold cylinders and workpieces brought to room temperature before use — Hobart suggests about 24 hours of acclimatisation for cylinders [@s11, MIGAL condensation; @s12, Hobart porosity guide]. For aluminium, IS 2811 requires oxide, grease, moisture and dirt to be removed before welding, with the oxide film removed mechanically or chemically immediately before welding and kept dry; because aluminium's high thermal conductivity acts as a heat sink, thick sections need preheat [@s17, IS 2811 clause 8; @s10, Welding and The World of Metals].

## Running costs

A September 2026 US benchmark of 100 percent argon listings puts fill/exchange costs at about $50 for a 20 CF cylinder (about $2.50 per CF), falling to about $120 for a 330 CF cylinder (about $0.36 per CF), with Welders Supply's supplier table showing a similar spread; at a flow of 20 CFH a 20 CF cylinder works out to about one hour of arc time [@s16, Genuinewelding gas cost by cylinder size; @s15, Welders Supply argon tank sizes and prices].

## Maintenance

Tungsten electrodes must be clean and free of contamination and are dressed by light grinding — pointed at about 22 degrees for DCEN and balled for AC; contaminated tungsten causes arc instability and weld contamination. Gas lenses are recommended for laminar flow and better shielding efficiency, and the standard's troubleshooting tables tie porosity directly to inadequate or excessive gas flow, drafts and contaminated joints [@s17, IS 2811 clauses 5.3 and 6.2 and annex troubleshooting tables].

## Safety

IARC classified welding fumes as carcinogenic to humans (Group 1) in 2017, and welding stainless steel or high-alloy materials produces fumes containing hexavalent chromium and nickel that increase lung cancer risk [@s3, Volume 118 announcement page; @s6, Lancet Oncology summary of IARC Monograph Volume 118]. Ultraviolet radiation from the arc causes arc eye (photokeratitis), cataracts and skin cancer, and IARC classifies UV radiation from welding as a Group 1 carcinogen [@s4, arc eye and skin hazards sections]. OSHA sets a permissible exposure limit of 5 µg/m³ for hexavalent chromium as an 8-hour time-weighted average with an action level of 2.5 µg/m³ [@s1, Permissible exposure limit and Action level definitions], limits open-circuit voltage for manual arc welding to 80 volts AC and 100 volts DC [@s2, 1910.254(b)(3)(i)], requires combustibles within 35 feet of the work to be moved or protected, and states that ventilation is a prerequisite to work in confined spaces [@s5, Fire prevention and Ventilation sections].

> **Safety.** The arc also generates ozone and nitrogen oxides that irritate the respiratory tract, welding near chlorinated degreasing solvents produces phosgene and hydrogen chloride, and inert shielding gas can displace oxygen and cause asphyxiation in confined spaces.
