---
technology: elec-battery-system
revision: A
date: 2026-12-27
facts:
  use: {text: "Stores electricity in a battery bank and supplies loads from storage, keeping critical loads served through an outage.", cite: "s7; s3"}
  capacity: {text: "Typical packs run at 350-400 V DC; global battery storage deployment more than doubled year on year, utility-scale projects leading.", cite: "s3; s7"}
  energy: {text: "A bank stores DC energy and the inverter delivers it to AC loads; stored energy itself is a shock hazard.", cite: "s3"}
  dependencies: {text: "Needs a charge controller (PWM or MPPT), a battery management system, and an inverter; grid-connected units need islanding-prevention compliance.", cite: "s3; s4"}
  maintenance: {text: "Fuses must be fitted to every battery box; the BMS must stay functional; charge-voltage and temperature limits must be watched.", cite: "s3; s6"}
  limits: {text: "Above 50 V DC the shock hazard is regulated; overcharge can drive thermal runaway, gas venting, ejection and re-ignition.", cite: "s3; s6"}
references:
  s1: {title: "IEC 62109-1:2026 - PV power systems - Safety - Part 1 (IEC Webstore)", url: "https://webstore.iec.ch/en/publication/86154", type: standard}
  s2: {title: "IEC 62109-1 Ed 2.0 (2026-11) preview PDF (VDE)", url: "https://assets.vde-verlag.de/iec-normen/preview-pdf/info_iec62109-1%7Bed2.0%7Den.pdf", type: standard}
  s3: {title: "openinverter.org wiki - High Voltage Safety", url: "https://openinverter.org/wiki/High_Voltage_Safety", type: web}
  s4: {title: "IEC 62116:2014 - Test procedure for islanding prevention (iTeh catalog)", url: "https://standards.iteh.ai/catalog/standards/iec/2b5c475e-9411-4462-b00b-e4232a001464/iec-62116-2014", type: standard}
  s5: {title: "OpenInverter schematics and instructions", url: "https://openinverter.org/wiki/Schematics_and_Instructions", type: web}
  s6: {title: "OSHA Lithium-ion Battery Safety - Hazards", url: "https://www.osha.gov/lithium-ion-battery-safety/hazards", type: web}
  s7: {source: "https://www.iea.org/reports/batteries-and-secure-energy-transitions/executive-summary"}
---

A battery storage system with charge control and inverter is a battery bank charged through a charge controller from the supply or local generation, protected by a battery management system, and feeding loads through an inverter. It stores electricity when supply or generation is available and delivers it to the loads that need it [[cap:elec-battery-storage]]. The energy stored in the bank is itself a hazard: the pack voltages and the DC bus can kill, and a failed cell can enter thermal runaway [@s3].

## How it works

The charge controller takes power from the supply or from local generation and charges the battery bank at a controlled voltage and current. The battery management system (BMS) monitors cell voltages and temperatures and is mandatory in a healthy installation [@s3]. The inverter converts the bank's DC into the AC the loads use. Power conversion equipment of this kind is safety-critical: the standard for it requires protection against electric shock and energy hazards, mechanical hazards, excessive temperature, spread of fire, chemical hazards, and liberated fluids, gases and explosion hazards [@s1].

In a grid-connected installation the inverter must not feed the grid when the grid is down. Islanding prevention is a tested requirement under IEC 62116 [@s4]. Inside the inverter, the power stage must be switched in a controlled way: current must never flow through both switches of a leg at once, or the stage fails uncontrolled [@s5].

## When to choose it, against its alternatives

Choose this system when you must store electricity and supply loads from storage, and keep critical loads served through an outage [[cap:elec-battery-storage]]. It suits installations that already have supply or local generation to charge from and loads that need AC power [@s7].

Against its alternatives: a standalone inverter or inverter-charger converts but does not store [[elec-inverters]]. A charge controller alone regulates charging but stores nothing. A battery management system alone protects a bank but does not charge it or feed loads [[elec-libresolar-bms-c1]]. The full system is the combination of the three [@s3].

Grid scale confirms the choice: battery storage deployment more than doubled year on year, with utility-scale projects leading the additions [@s7].

## Performance and limits

Typical packs run at 350-400 V DC [@s3]. Above 50 V DC the shock hazard is the regulated threshold; that is the level at which live parts must be treated as lethal [@s3]. The bank's stored energy is a hazard in its own right, and the current edition of the safety standard carries a dedicated clause for protection against shock from stored energy [@s2].

Charging outside the battery's window is a limit of the system. An inadequate charge controller can deep-discharge the bank or charge it outside its window, which is an improper-charging trigger for thermal runaway [@s6]. The BMS enforces charge-voltage and temperature limits [@s6].

Grid-connected units are limited by interconnection rules: reverse current or voltage backfeed to the grid or mains when grid-connected is a hazard, and islanded operation can destabilise the grid [@s4].

## Hazards and safe use

> **Safety.** The DC bus of a high-voltage pack can kill. Shorting high-voltage conductors can lead to fire, sparks or a plasma arc. Fuse every battery box. Never work on live parts above the 50 V DC threshold [@s3].

Thermal runaway is the central battery hazard. Overcharge can drive a cell into a chain reaction of self-heating: the pack vents flammable gases, and cells can be ejected and re-ignite [@s6]. Triggers include internal short-circuit, mechanical damage and extreme heat [@s6]. Improper charging is a listed trigger, so the charge controller and BMS are safety equipment, not conveniences [@s6].

Venting releases toxic gases. In an enclosed installation, gas build-up creates an explosion hazard; the current edition of the safety standard documents gas build-up and explosion hazards in enclosed installations as a distinct design concern [@s2]. Arc faults and earth faults in the power conversion equipment are addressed by the requirements of IEC 62109-1:2026 [@s2].

In the inverter, an uncontrolled power-stage failure (shoot-through) destroys the equipment: if there is current flow on the DC bus when it should be zero, something is wrong and must be corrected before continuing [@s5].

## Use

Commission in this order. First fit a fuse to every battery box [@s3]. Then connect the BMS and confirm it monitors cell voltages and temperatures [@s3]. Set the charge controller's charge voltage and temperature limits to the battery's stated window, so neither overcharge nor deep discharge is possible [@s6]. Only then connect loads through the inverter [@s3].

For a grid-connected installation, confirm the inverter's islanding prevention before energising: the connection must not backfeed the grid when the grid is down [@s4]. Before switching the power stage on, check that there is no current flow on the DC bus when it should be idle; if there is, correct the fault before continuing [@s5].

Keep the installation accessible for inspection. Enclosed installations need attention to gas build-up, because a venting event can fill an enclosure with flammable gas [@s2].

## Maintenance

The BMS is the standing check. Its charge-voltage and temperature limits are the barrier against the improper-charging trigger for thermal runaway, so a BMS that has failed or been bypassed must be treated as a fault, not deferred [@s6]. Fuses on every battery box must be present and correctly rated; a missing fuse leaves a shorted box unprotected [@s3].

Watch for the signs of abuse: a bank that has been deep-discharged or charged outside its window has been abused even if it still works, because improper charging is a thermal-runaway trigger [@s6]. Any sign of venting, ejecting cells, or gas odour means the pack is entering or has entered runaway; treat it as the fire and toxic-gas event it is and keep people away [@s6].

In enclosed installations, check that gas build-up cannot reach an explosive concentration, since the standard treats this as a distinct hazard of the enclosure [@s2]. After any fault in the power stage, verify the DC bus is idle before returning the inverter to service; current where it should be zero means the fault is not yet corrected [@s5].
