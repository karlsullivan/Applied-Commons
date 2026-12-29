---
technology: ws-soldering-rework
revision: A
date: 2026-12-29
facts:
  use: {text: "IPC J-STD-001J is the globally recognized industry consensus standard for materials, methods and performance requirements for soldered electrical and electronic assemblies.", cite: "s6, Table of contents, scope and purpose sections"}
  capacity: {text: "Quality hand irons operate at 500-600°F tip temperature; small 25 W irons suit fine electronic work while large conductors require 65-100 W irons.", cite: "s17, NEETS Module 04"}
  limits: {text: "Below about 15 degrees C ambient, solder wets poorly and forms cold joints; preheat the workpiece to 50-60 degrees C and raise iron temperature 15-30 degrees C above normal settings.", cite: "s8, How Ambient Temperature Affects Electronic Soldering"}
  maintenance: {text: "NASA PRC-7001 requires 100% visual inspection of every solder joint and specifies Sn63Pb37 or Sn60Pb40 alloys for flight-grade work.", cite: "s7, NASA/JSC PRC-7001 Process Specification"}
references:
  s1: {title: "OSHA 1910.1025 Lead", url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1025", type: standard}
  s2: {title: "NIOSH Pocket Guide: Rosin core solder (pyrolysis products)", url: "https://www.cdc.gov/niosh/npg/npgd0547.html", type: web}
  s3: {title: "HSE INDG249 Controlling health risks from rosin (colophony)-based solder flux fume", url: "https://www.hse.gov.uk/pubns/indg249.pdf", type: manual}
  s4: {title: "Electrostatic discharge - Wikipedia", url: "https://en.wikipedia.org/wiki/Electrostatic_discharge", type: web}
  s6: {title: "IPC J-STD-001J Requirements for Soldered Electrical and Electronic Assemblies (TOC)", url: "https://www.electronics.org/TOC/IPC-J-STD-001J_TOC.pdf", type: standard}
  s7: {title: "NASA/JSC PRC-7001 Process Specification for the Soldering of Electrical Components", url: "https://www.nasa.gov/wp-content/uploads/2023/03/prc-7001-current.pdf", type: standard}
  s8: {title: "How Ambient Temperature Affects Electronic Soldering", url: "https://www.broquetas.com/en/how-ambient-temperature-affects-electronic-soldering/", type: web}
  s10: {title: "Moisture on Assemblies - ZESTRON", url: "https://www.zestron.com/en/know-how/applications-analytic/moisture-on-assemblies", type: web}
  s12: {title: "Thermal Fatigue Failure of Micro-Solder Joints (Materials 2024, 17(10):2365)", url: "https://www.mdpi.com/1996-1944/17/10/2365", type: paper}
  s14: {title: "AIM Solder Alloy Sn42/Bi58 Technical Data Sheet", url: "https://www.aimsolder.com/wp-content/uploads/alloy_sn42-bi58_tds.pdf", type: web}
  s17: {title: "Naval Electricity and Electronics Training Modules (NEETS), Module 04: Electrical Conductors, Wiring Techniques, and Schematic Reading", url: "https://archive.org/details/NEETSModules", type: manual}
---

Soldering and rework covers soldering irons and stations, hot-air rework, reflow ovens and static-safe handling for assembling and repairing circuit boards, within the capability of [[cap:ws-electronics-repair|making and repairing electronic assemblies]]. The work carries real hazards — lead exposure, rosin flux-fume exposure and electrostatic damage — so ventilation, static control and joint inspection are part of the process [@s1, 1910.1025 Table I / (d) PEL; @s3, Health risks section; @s4, Damage thresholds / EPA sections; @s7, NASA/JSC PRC-7001 Process Specification].

## How it works

IPC J-STD-001J (March 2024) is the globally recognized industry consensus standard for materials, methods and performance requirements for soldered assemblies, with dedicated electrostatic-discharge requirements (§1.15) and health and safety guidance (§1.14.3) [@s6, Table of contents, scope and purpose sections]. NASA's PRC-7001 process specification standardizes flight-grade alloys — Sn63Pb37 or Sn60Pb40 for regular operations — and requires 100% visual inspection of every solder joint [@s7, NASA/JSC PRC-7001 Process Specification]. For hand work, Navy training material specifies 500-600 °F tip temperatures, notes that thermal inertia rather than temperature alone determines suitability for joint size (25 W irons for fine work, 65-100 W for large conductors), specifies 60/40 SnPb solder for terminal lugs and connectors, and warns that motion during cooling causes fractured joints: hold parts still until solidification completes [@s17, NEETS Module 04]. For heat-sensitive components and rework, low-temperature Sn42/Bi58 solder with liquidus and solidus at 138 °C reduces thermal stress where higher-melting alloys would cause thermal damage [@s14, AIM Solder Alloy Sn42/Bi58 Technical Data Sheet].

## Choosing and performance

Solder joints are the dominant failure point of electronic devices: around 70% of failures originate in packaging and assembly interconnects, with cracks initiating along the intermetallic interface under cyclic thermal loading, and lead-free SAC alloys showing faster crack growth than leaded Sn63 under identical cycling [@s12, Thermal Fatigue Failure of Micro-Solder Joints]. Cold joints — insufficient wetting and a weak mechanical bond — result from low iron temperature, motion during solidification, or ambient temperature below the solder's working range [@s8, How Ambient Temperature Affects Electronic Soldering; @s17, NEETS Module 04].

## Hazards and limits

Leaded solder exposes hands and lungs to lead, and OSHA sets a permissible exposure limit for lead in workplace air [@s1, 1910.1025 Table I / (d) PEL]. Rosin (colophony) flux fume is a respiratory sensitiser that causes occupational asthma and skin conditions, with fume generation tripling at 250-400 °C; local exhaust ventilation is required [@s3, Health risks section], and NIOSH lists a recommended exposure limit of 0.1 mg/m³ (as formaldehyde) for rosin-core solder pyrolysis products [@s2, Exposure limits / REL row]. Electrostatic discharge damages components at voltages far below what a person can feel, so static-safe handling is a required control [@s4, Damage thresholds / EPA sections].

## Use and maintenance

Below about 15 °C ambient, solder wets poorly and forms cold joints unless the work is preheated: preheat the workpiece to 50-60 °C and raise iron temperature 15-30 °C above normal settings [@s8, How Ambient Temperature Affects Electronic Soldering]. Cold boards brought into a warm shop collect condensation when warm humid air contacts surfaces below the dew point; subsequent high humidity can drive electrochemical migration, with conductive filaments growing between conductors and causing leakage currents, intermittent shorts and eventually corrosion [@s10, Moisture on Assemblies]. Bring cold assemblies to room temperature before energizing [@s10, Moisture on Assemblies]. Inspect every joint: workmanship standards such as NASA PRC-7001 require 100% visual inspection of each solder joint [@s7, NASA/JSC PRC-7001 Process Specification].
