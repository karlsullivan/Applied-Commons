---
technology: elec-engine-generation
revision: B
date: 2026-12-29
facts:
  use: {text: "An engine-driven generating set produces AC electricity from a petrol, diesel or gas engine.", cite: "iso, ISO catalog page for ISO 8528-1:2018; redcross, Using a Generator at Home section"}
  capacity: {text: "ISO 8528-1 defines application, rating and performance categories for engine-driven AC generating sets.", cite: "iso, ISO catalog page for ISO 8528-1:2018"}
  energy: {text: "Fuel supply and correct refuelling are part of safe operation.", cite: "generac, Fuel / Safety Rules; osha, Fire Hazards section"}
  dependencies: {text: "Safe use requires outdoor placement and suitable transfer equipment for premises wiring.", cite: "cdc, Portable generators; redcross, Using a Generator at Home section"}
  maintenance: {text: "The manufacturer's manual and hour meter govern inspection and scheduled maintenance.", cite: "generac, Maintenance Schedule / Add Engine Oil; generac, Hour Meter, Section 2"}
  limits: {text: "A portable set is not a substitute for a correctly installed standby supply or transfer switch.", cite: "redcross, Using a Generator at Home section; osha, Shock and Electrocution"}
references:
  iso: {title: "ISO 8528-1:2018 Reciprocating internal combustion engine driven alternating current generating sets — Part 1: Applications, ratings and performance", url: "https://www.iso.org/standard/68539.html", type: standard}
  generac: {title: "Generac GP Series Portable Generator Owner's Manual", url: "https://www.generac.com/globalassets/products/residential/portable-generators/owners-manual/gp-series-portable-generator-owners-manual.pdf", type: manual}
  osha: {title: "OSHA Fact Sheet 3286: Using Portable Generators Safely", url: "https://www.osha.gov/sites/default/files/publications/OSHA3286.pdf", type: web}
  redcross: {title: "American Red Cross: Generator Safety", url: "https://www.redcross.org/get-help/how-to-prepare-for-emergencies/types-of-emergencies/power-outage/safe-generator-use.html", type: web}
  cdc: {title: "CDC: Carbon Monoxide Poisoning Basics", url: "https://www.cdc.gov/carbon-monoxide/about/index.html", type: web}
---

An engine generator uses a petrol, diesel or gas engine to drive an alternator and produce AC electricity. Portable sets can feed selected loads through their own outlets; a fixed standby set can feed premises wiring only through suitable transfer equipment. [@iso, ISO catalog page for ISO 8528-1:2018; @generac, Know Your Generator; @redcross, Using a Generator at Home section]

## What it does

The engine provides mechanical power and the alternator provides electrical power. ISO 8528-1:2018 covers applications, ratings and performance of reciprocating engine-driven AC generating sets, including continuous, prime, standby and emergency rating categories and performance grades. The nameplate and the manufacturer's manual therefore matter more than a generic description of a generator's size. [@iso, ISO catalog page for ISO 8528-1:2018; @generac, Know Your Generator]

Portable and fixed sets also differ in how they are connected. A portable set may supply a few appliances through its outlets, while a standby installation may supply selected circuits through a transfer switch or a listed interlock. The transfer equipment keeps the utility and generator supplies separate; it is not an optional convenience when premises wiring is involved. [@redcross, Using a Generator at Home section; @osha, Shock and Electrocution]

## Choosing and sizing

Choose by fuel, duty category, required load, starting current, noise, maintenance access and the way the set will be connected. ISO 8528-1 provides the rating framework; the manufacturer's load and operating data provide the equipment-specific values. A load calculation should include motor starting current and the loads that must remain on during an outage. [@iso, ISO catalog page for ISO 8528-1:2018; @generac, Know Generator Limits]

Fuel choice affects storage, refuelling and operating practice. Gasoline, diesel and gas have different handling requirements, and a long outage also creates a fuel-supply dependency. Do not infer a universal runtime or fuel-degradation interval from a generic generator description; use the manual and the actual installation conditions. [@generac, Fuel / Safety Rules; @osha, Fire Hazards section]

## Safety

> **Safety.** Never run a generator indoors, in a garage, crawl space or basement. Carbon monoxide is odorless and can kill; CDC advises operating generators outdoors more than 20 feet from doors, windows and vents. [@cdc, Portable generators; @osha, Carbon Monoxide Poisoning section]

Never backfeed a building by plugging a generator into a wall outlet. Backfeed can electrocute utility workers and others. Premises wiring needs a properly installed transfer switch or listed interlock, with the generator connected through suitable equipment rather than a household socket. [@redcross, Using a Generator at Home section; @osha, Shock and Electrocution]

Generators also present fire, overload, hot-surface and wet-condition hazards. Keep fuel in approved containers outside occupied spaces, allow hot engine parts to cool before refuelling, keep the set dry and do not exceed its rated load. [@osha, Fire Hazards section; @redcross, Using a Generator at Home section]

## Operation and maintenance

Follow the owner's manual for starting, loading, grounding and shutdown. Generac's portable-generator manual calls for inspecting engine oil level prior to each use, or every 8 hours of operation, and provides an hour meter for scheduled maintenance. Use the manual for the actual model rather than treating those intervals as universal. [@generac, Maintenance Schedule / Add Engine Oil; @generac, Hour Meter, Section 2]

Keep exhaust and hot surfaces away from combustibles, and keep the set on a level, dry surface. Inspect fuel hoses, connections and guards as part of routine maintenance. A generator that is damaged, wet or operating unsafely should be isolated and serviced rather than pushed through an outage. [@generac, Fuel / Safety Rules; @osha, Fire Hazards section]

## Limits and related equipment

An engine generator is one part of a backup-power arrangement, not a complete electrical installation. Transfer switching, earthing, protective devices and the utility connection need separate assessment. [[elec-transfer-switching|Transfer switches and generator interlocks]] explains that boundary. [@redcross, Using a Generator at Home section; @osha, Shock and Electrocution]

The article does not provide a wiring design or a universal fuel-runtime figure. Those depend on the generating set, the connected loads, the installation and the applicable utility rules. [[cap:elec-local-generation|Generate electricity on site]] [@iso, ISO catalog page for ISO 8528-1:2018; @generac, Fuel / Safety Rules]
