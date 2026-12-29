---
technology: cold-vapour-compression
revision: A
date: 2026-12-29
facts:
  use: {text: "Vapour-compression refrigeration is the ordinary fridge, freezer and cold room: a compressor circulates refrigerant between an evaporator in the store and a condenser outside to keep perishable food and vaccines at safe temperatures.", cite: "s5, Recommended storage temperature and Refrigerators sections"}
  dependencies: {text: "Safe operation depends on the refrigerant chosen and on working protective devices: hydrocarbon refrigerants R-290 and R-600a are Class A3 highly flammable, ammonia R-717 is Class B2L, and safety cutout switches must be tested periodically.", cite: "s1, refrigerant safety section and characteristics table; s2, preventive-maintenance discussion"}
  maintenance: {text: "Condenser coils must be kept clean and safety cutout switches periodically tested or protective devices fail silently; a failed low-oil-pressure cutout let a compressor tear itself apart in a documented 1996 cold-storage incident.", cite: "s2, 1996 incident description and preventive-maintenance discussion"}
  limits: {text: "Temperature-control failure is a food-safety limit: bacterial growth is fastest in the 40-140 F Danger Zone, with some bacteria doubling every 20 minutes, and Listeria monocytogenes multiplies even at refrigeration temperatures.", cite: "s4, Danger Zone definition paragraph"}
references:
  s1:
    title: "Refrigerant - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Refrigerant"
    type: web
  s2:
    title: "EPA Chemical Safety Alert: Hazards of Ammonia Releases at Ammonia Refrigeration Facilities (Update)"
    url: "https://www.epa.gov/sites/default/files/2013-11/documents/ammonia.pdf"
    type: manual
  s3:
    title: "OSHA 3836: Hazards during the Repair and Maintenance of Refrigeration Systems on Vessels"
    url: "https://www.osha.gov/sites/default/files/publications/OSHA3836.pdf"
    type: manual
  s4:
    title: "USDA FSIS: 'Danger Zone' (40F - 140F)"
    url: "https://fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/danger-zone-40f-140f"
    type: web
  s5:
    title: "Vaccine storage - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Vaccine_storage"
    type: web
---

Vapour-compression refrigeration moves heat out of a store by circulating a refrigerant: a compressor drives it between an evaporator inside the cooled space and a condenser outside, as in the ordinary fridge, freezer and cold room. It keeps perishable food chilled or frozen and vaccines potent [@s5, Recommended storage temperature and Refrigerators sections], but refrigerant leaks, flammable charges and temperature-control failures are the hazards that matter [@s2, hazard sections].

## How it works

The refrigerant chosen determines the hazard profile. Hydrocarbon refrigerants such as propane (R-290) and isobutane (R-600a) are Class A3 highly flammable, while ammonia (R-717) is Class B2L — toxic and mildly flammable, under the ANSI/ASHRAE Standard 34 classification [@s1, refrigerant safety section and characteristics table].

## Choosing and performance

Vaccines illustrate the performance requirement: most must be kept within a recommended storage range of about 2-8 °C, excessive heat degrades them and freezing causes irreversible potency loss, so temperature logging and outage plans are required controls [@s5, Recommended storage temperature and Refrigerators sections]. Food safety sets the other end of the range: bacteria grow most rapidly between 40 and 140 F, doubling in number in as little as 20 minutes, and *Listeria monocytogenes* multiplies even at refrigeration temperatures [@s4, Danger Zone definition paragraph].

## Hazards and limits

> **Safety.** Ammonia exposure limits are strict: OSHA PEL 50 ppm (8-hr TWA), NIOSH IDLH 300 ppm, and 2000+ ppm potentially fatal after a few breaths; halocarbon vapours displace oxygen and can cause asphyxiation, with central-nervous-system depression and cardiac arrhythmia at high exposure [@s2, hazard sections and exposure limits]. Halocarbons contacting hot surfaces or flames decompose into hydrochloric acid, hydrofluoric acid and carbonyl halides, toxic at very low concentrations, so hot work must stop during a refrigerant leak [@s3, hazard sections on refrigerant decomposition]. Liquid refrigerant contact causes frostbite and chemical burns — ammonia boils at -28 F at atmospheric pressure [@s2, hazard sections on liquid ammonia contact].

Equipment failures have released refrigerant on a large scale: in a 1996 cold-storage warehouse incident a low-oil-pressure cutout switch failed to shut down the compressor, which then tore itself apart, and in a 1992 meat-packing-plant incident a forklift struck and ruptured a pipe carrying ammonia for refrigeration, causing an explosion [@s2, 1996 cold storage warehouse incident description; @s2, 1992 meat packing plant incident description].

## Use and maintenance

Maintenance is the main control: keep condenser coils clean and test safety cutout switches periodically, because protective devices can fail silently — the 1996 compressor failure followed an untested cutout [@s2, 1996 incident description and preventive-maintenance discussion]. Temperature logging and an outage plan are the standard controls for vaccine and cold-chain storage [@s5, Refrigerators section].

See also [[cap:off-grid-cold-storage|keeping food chilled and frozen off-grid]], [[cold-solar-cold-rooms-handbook|solar cold rooms handbook and design tool]] and [[cold-smartfridge-esphome|SmartFridge refrigerator control]].
