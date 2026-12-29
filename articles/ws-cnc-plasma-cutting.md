---
technology: ws-cnc-plasma-cutting
revision: A
date: 2026-12-29
facts:
  use: {text: "A plasma arc or oxy-fuel torch on a computer-controlled gantry cuts sheet and plate to a drawn profile; plasma cutting uses ionized gas to cut electrically conductive materials.", cite: "s1, lead section"}
  capacity: {text: "Hand-held torches cut up to 38 mm steel plate and computer-controlled torches cut much thicker; commercial systems run from 130 to 800 A.", cite: "s1, article body; s1, lead and article body"}
  dependencies: {text: "A complete CNC table can be sold without the plasma source or compressor: the entry WELDINGER CUT600 set (605x605 mm cutting area) lists at EUR 2,200 without them.", cite: "s5, CNC-Plasmaschneidtisch CUT600 Komplettset von WELDINGER ohne Plasmaschneider"}
  maintenance: {text: "Consumables are the recurring cost: Finnish retail lists Hypertherm wear parts such as shields at about EUR 30-33, swirl rings at about EUR 39, 5-packs of nozzles at EUR 65-67 and 5-packs of electrodes at EUR 88, while a complete manual Sherman torch costs about EUR 197.", cite: "s14, Hypertherm X-Cell 45A consumables (Protools); s12, Hypertherm Powermax SYNC consumable kits; s9, Plasmalõikur CUT110 Sherman - AN Tehnika"}
  limits: {text: "Published recommended cutting speeds for a 65 A class Powermax: 20 mm at 500 mm/min, 25 mm at 250 mm/min, severing 32 mm at 125 mm/min, and piercing up to 16 mm.", cite: "s12, Hypertherm Powermax 65/85/105 SYNC + consumable kits - Pienkone Center"}
references:
  s1:
    title: "Plasma cutting - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Plasma_cutting"
    type: web
  s2:
    title: "OSHA: Welding, Cutting, and Brazing - Hazards and Solutions"
    url: "https://www.osha.gov/welding-cutting-brazing/hazards-solutions"
    type: web
  s3:
    title: "Powermax Plasma Cutting and Gouging Systems - Hypertherm"
    url: "https://www.hypertherm.com/solutions/about-our-products/powermax-plasma-cutting-and-gouging-systems/"
    type: web
  s4:
    title: "The evolution of plasma cutting - The Fabricator"
    url: "https://www.thefabricator.com/thefabricator/article/plasmacutting/the-evolution-of-plasma-cutting"
    type: web
  s5:
    title: "CNC-Plasmaschneidtisch CUT600 Komplettset von WELDINGER ohne Plasmaschneider, 2.200,00 EUR"
    url: "https://www.hausundwerkstatt24.de/CNC-Plasmaschneidtisch-CUT600-Komplettset-von-WELDINGER-ohne-Plasmaschneider"
    type: web
  s6:
    title: "Plasmalõikur Spartus ProCUT 145 CNC komplekt - Alve (Estonia)"
    url: "https://www.alve.ee/toode/plasmaloikur-spartus-procut-145-cnc-komplekt/"
    type: web
  s7:
    title: "Spartus Procut 85 CNC plasmalõikur - Meld (Estonia)"
    url: "https://meld.ee/tooted/keevitus/keevitusseadmed/plasmaloikurid/spartus-procut-85-cnc-plasmaloikur/"
    type: web
  s8:
    title: "CNC plasmalõikurid - RPARTS (Estonia)"
    url: "https://www.rparts.ee/kategooria/keevitusseadmed/plasmaloikurid/cnc-plasmaloikurid"
    type: web
  s9:
    title: "Plasmalõikur CUT110 Sherman - AN Tehnika OÜ (Estonia)"
    url: "https://www.antehnika.ee/toode/1905/plasmaloikur-cut110-sherman"
    type: web
  s11:
    title: "Plasmaleikkuri PMX30 AIR Hypertherm - Virtasen Kauppa (Finland)"
    url: "https://www.virtasenkauppa.fi/plasmaleikkuri-pmx30-air-hypertherm-52306"
    type: web
  s12:
    title: "Hypertherm Powermax 65/85/105 SYNC + consumable kits - Pienkone Center (Finland)"
    url: "https://pienkonecenter.fi/product/hypertherm-powermax-65-sync-400v-76m-poltin/"
    type: web
  s13:
    title: "Plasmaleiklaite Hypertherm Powermax 85 SYNC - Rauman Nakku (Finland)"
    url: "https://www.raumanakku.fi/plasmaleik-laite-hypertherm-pmx85523514"
    type: web
  s14:
    title: "Hypertherm X-Cell 45A consumables (electrode P120404, nozzle S029484) - Protools (Finland)"
    url: "https://www.protools.fi/Hypertherm-Kulutusosat-Powerma/ekauppa/pHX12040/"
    type: web
  s15:
    title: "JASIC ProCut 1200 CNC Bord + plasma - FAGON AB (Sweden)"
    url: "https://www.fagon.se/produkt/jasic-procut-1200-cnc-bord-plasma/"
    type: web
---

A plasma arc or oxy-fuel torch on a computer-controlled gantry cuts sheet and plate to a drawn profile. Plasma cutting uses ionized gas (plasma) to cut electrically conductive materials [@s1, lead section]. The process serves the [[cap:ws-metal-cutting-forming|Cut, drill and form metal]] capability, with motion control covered by [[ws-cnc-control|CNC control systems and retrofits]] and an open-source example in the [[fab-ose-cnc-torch-table|OSE CNC torch table]].

## How it works

Plasma cutting was developed in the late 1950s by Union Carbide, and CNC was applied to plasma machines in the late 1980s-1990s [@s4, The evolution of plasma cutting; @s1, lead and article body]. Hand-held torches cut up to 38 mm steel plate and computer-controlled torches cut much thicker [@s1, article body]. Commercial systems run from 130 to 800 A [@s1, lead and article body]. ISO 9013:2017 classifies the geometrical product specification and quality tolerances of thermal cuts, including plasma and oxy-fuel [@s1, article body]. Systems are sold through dealer networks as portable and professional-grade, in manual and automated/CNC variants [@s3, Powermax Plasma Cutting and Gouging Systems - Hypertherm].

## Choosing a system

Dealer list prices show the tiers. A complete entry CNC table — the WELDINGER CUT600 set with a 605x605 mm cutting area, all-steel frame, linear rails and stepper motors — lists at EUR 2,200 but without the plasma source or compressor [@s5, CNC-Plasmaschneidtisch CUT600 Komplettset von WELDINGER]. CNC-ready plasma sources start around EUR 2,080 for a 65 A / 40 mm unit (Spartus Procut 85 CNC) and EUR 5,537.84 for a 125 A / 60 mm unit (Spartus ProCUT 145 CNC) [@s7, Spartus Procut 85 CNC plasmalõikur - Meld; @s6, Plasmalõikur Spartus ProCUT 145 CNC komplekt - Alve]. Estonian dealers list a Sherman CUT 130 CNC cutter at EUR 1,725 and a Jasic PRO-CUT 1200 CNC table at EUR 10,900 [@s8, CNC plasmalõikurid - RPARTS], and a Swedish package of the Jasic ProCut 1200 table with EP-100 plasma runs SEK 143,012-158,738 excluding VAT [@s15, JASIC ProCut 1200 CNC Bord + plasma - FAGON AB]. Hypertherm Powermax sources list from EUR 2,990 for the Powermax30 AIR up to EUR 9,098.75 for the Powermax 105 SYNC [@s11, Plasmaleikkuri PMX30 AIR Hypertherm - Virtasen Kauppa; @s12, Hypertherm Powermax 65/85/105 SYNC + consumable kits - Pienkone Center; @s13, Plasmaleiklaite Hypertherm Powermax 85 SYNC - Rauman Nakku]. The manual tier is cheaper: a Sherman CUT110 at EUR 1,160 and a CUT 70 at EUR 790 [@s9, Plasmalõikur CUT110 Sherman - AN Tehnika OÜ]. Published recommended cutting speeds for a 65 A class machine are 20 mm at 500 mm/min, 25 mm at 250 mm/min and severing 32 mm at 125 mm/min, with piercing up to 16 mm [@s12, Hypertherm Powermax 65/85/105 SYNC + consumable kits - Pienkone Center].

## Hazards and limits

OSHA documents the health hazards of welding, cutting and brazing: metal fume including hexavalent chromium and manganese, ultraviolet radiation that damages eyes and burns skin, and occupational noise exposure as a related hazard [@s2, Welding, Cutting, and Brazing - Hazards and Solutions]. Electric shock, burns, cuts and crushed toes and fingers from cutting operations are also documented hazards [@s2, Welding, Cutting, and Brazing - Hazards and Solutions]. Sparks and hot metal can ignite flammable liquids, materials and gases, so hot-work authorization and fire-prevention duties apply [@s1, article body; @s2, Welding, Cutting, and Brazing - Hazards and Solutions]. The plasma arc additionally generates ozone and nitrogen oxides, and in confined spaces ventilation and oxygen deficiency from shielding gases become hazards.

## Use and maintenance

Consumables are the recurring cost of plasma cutting. Finnish retail lists Hypertherm wear parts: a hand-cutting shield at EUR 29.87, a gouging shield at EUR 33.26, a swirl ring at EUR 38.91, a protective cap at EUR 63.38, 5-pack nozzles at EUR 65.26-67.14 and 5-pack electrodes at EUR 87.85, with a Powermax SYNC consumable cartridge kit of 5 pieces at EUR 351.40 [@s14, Hypertherm X-Cell 45A consumables - Protools; @s12, Hypertherm Powermax 65/85/105 SYNC + consumable kits - Pienkone Center]. For a manual Sherman torch the wear parts are small change — a swirl ring at EUR 7, heat shields at EUR 12-17 and a distance holder at EUR 3 — while a complete 6 m torch assembly costs about EUR 197 [@s9, Plasmalõikur CUT110 Sherman - AN Tehnika OÜ].
