---
technology: grow-gantry-robot
revision: A
date: 2026-12-29
facts:
  use: {text: "A CNC gantry over a raised bed that sows, waters and weeds to a schedule, controlled through a web app.", cite: "s1, homepage and Genesis product page"}
  dependencies: {text: "Must be plugged into a 110 or 220 V outlet and depends on a network connection for its standard web-app control.", cite: "s1, homepage and Genesis product page"}
  energy: {text: "The official solar retrofit (100 W panel, charge controller, 12 V 35 Ah battery) is priced at $234 without options and yields about 500 Wh/day at five usable sun-hours.", cite: "s15, Power FarmBot with Solar"}
  maintenance: {text: "Battery-powered operation should discharge no more than about 60% of battery capacity per cycle and use deep-cycle rather than car batteries.", cite: "s18, 12V solar forum thread (2018)"}
  limits: {text: "The vendor states that running the machine completely offline is not a targeted use case and that offline-only setups are likely to encounter bugs.", cite: "s3, Running Servers Offline"}
references:
  s1: {title: "FarmBot (vendor documentation, homepage)", url: "https://farm.bot/", type: "web"}
  s3: {title: "Running Servers Offline (FarmBot Developer Docs v15)", url: "https://developer.farm.bot/v15/docs/web-app/running-servers-offline.html", type: "manual"}
  s7: {title: "Forum: move towards offline mode / less dependence on the web API (roryaronson, jsimmonds; 2024)", url: "https://forum.farmbot.org/t/move-towards-less-dependencies-on-the-web-api-for-basic-called-and-more-towards-and-offline-mode-for-daily-operations/9149", type: "web"}
  s15: {title: "Power FarmBot with Solar (FarmBot Genesis v1.8 documentation)", url: "https://genesis.farm.bot/v1.8/extras/mods/power-farmbot-with-solar.html", type: "manual"}
  s16: {title: "Electricity bill / switching on off (FarmBot forum thread, 2020-2021: masze measured v1.5 standby 580-590 Wh/day; Marc official PSU figures; Ascend idle optimi…", url: "https://forum.farmbot.org/t/electricity-bill-switching-on-off/6690", type: "web"}
  s18: {title: "Working on 12V only: solar power and battery directly into Farmduino (FarmBot forum, 2018: 60% depth-of-discharge guidance, bank sizing, battery longevity)", url: "https://forum.farmbot.org/t/working-on-12v-only-solar-power-and-battery-directly-into-farmduino/3517", type: "web"}
  s20: {title: "Going solar: 12V or 24V? (FarmBot forum, 2020: roryaronson confirms v1.4+/Express need 24V, converter required)", url: "https://forum.farmbot.org/t/going-solar-12v-or-24v/6163", type: "web"}
  s26: {title: "FarmBot Genesis v1.1 bill of materials ($2,255.49 / 900 parts; category subtotals)", url: "https://raw.githubusercontent.com/FarmBot-Docs/farmbot-genesis/main/v1.1/Reference-Docs/bill-of-materials.md", type: "web"}
  s30: {title: "FarmBot Kits - getfarmbot.shop (Genesis v1.8 $5,995 / $2,098.25)", url: "https://getfarmbot.shop/collections/farmbot-kits", type: "web"}
---

A gantry garden robot is a CNC frame spanning a raised bed that sows, waters and weeds to a schedule, serving the [[cap:food-sowing-transplanting|sowing and establishing of crops]] at small-bed scale. A well-known example is [[grow-farmbot|FarmBot]], whose vendor documentation describes a machine that needs power, a network and maintenance [@s1, homepage and Genesis product page].

## How it works

The gantry carries tools over the bed under computer control: seeding, watering and weeding tools are positioned by the machine's motion system, and the operator programs sequences through a web app [@s1, homepage and Genesis product page]. The standard control path runs through the vendor's cloud service, so in its default configuration the machine depends on a network connection [@s1, homepage and Genesis product page].

## Power and connectivity

Mains dependency is explicit: the machine must be plugged into a 110 or 220 V outlet [@s1, homepage and Genesis product page]. The documented solar retrofit uses a 100 W monocrystalline panel, a charge controller and a 12 V 35 Ah deep-cycle SLA battery, priced at $234 without options ($284 with options); sized for a sunny climate, the panel yields about 500 Wh/day at five usable sun-hours, with a 460 Wh battery bank [@s15, Power FarmBot with Solar]. Newer Genesis v1.4+ and Express models run on 24 V, so a 12 V battery bank needs a 12-to-24 V converter [@s20, Going solar: 12V or 24V?].

Real-world consumption varies widely. One builder measured 580–590 Wh/day of standby on a v1.5 machine, several times the official table, while FarmBot moderators report under 30 W idle and about 5 W with peripherals off [@s16, electricity bill forum thread]. For battery care, community guidance is to discharge no more than about 60% of capacity per cycle, use deep-cycle (marine) batteries rather than car batteries, and wire batteries in parallel only [@s18, 12V solar forum thread].

A fully offline setup is possible but unsupported: the documented route is to self-host the web app and message broker on your own LAN and to host your own NTP server, since the control computer has no real-time clock [@s3, Running Servers Offline]. Even then, parts of the scripting environment still call the cloud API [@s7, offline-mode forum thread, 2024].

## Building and maintenance

The Genesis v1.1 bill of materials lists 900 parts at $2,255.49; about 52% of that cost ($1,182) falls in categories that basic local metalwork plus a hardware store can supply or substitute — plates and mounts, fasteners, tubing, miscellaneous parts and 3D-printed structural parts [@s26, v1.1 bill of materials]. Self-building is officially estimated at $2,700–$3,000 once hidden costs are added, against a discounted Genesis v1.8 kit price of $2,098.25 (list $5,995) [@s26, v1.1 bill of materials; @s30, FarmBot Kits]. Structural parts can be replaced with basic metalwork, but the electronics and wiring, motors, belts and tool PCB are import-only and cannot be made or credibly repaired with basic metalwork [@s26, v1.1 bill of materials].

> **Safety (advisory).** Keep people, pets and plants clear of moving gantries and rotary tools. Do not operate the machine unattended; ensure you have an e-stop and fail-safe restart procedure.

## Hazards and limits

The main limits are dependency and support: mains power is required in the standard setup, full offline operation is explicitly not a targeted use case and is likely to produce bugs [@s3, Running Servers Offline], and solar viability hinges on idle-draw management, because an undersized or unprotected battery system can leave the whole machine dead with no cloud communications [@s16, electricity bill forum thread].
