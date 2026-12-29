---
technology: farm-shared-power-modules
revision: A
date: 2026-12-29
facts:
  use: {text: "One engine-driven power unit serves several machines: an engine coupled to a hydraulic pump delivers high-pressure fluid through quick-connect hoses, and a hydraulic motor harnesses high rotational torque for implements.", cite: "s3, Overview; s4, Overview"}
  capacity: {text: "The Open Source Ecology Power Cube is rated at 3000 PSI maximum pressure and 15.2 GPM maximum flow from a 28 HP gasoline engine.", cite: "s23, Power Cube VII specification table; s52, Power Cube v15.6 specifications"}
  dependencies: {text: "The approach rests on standardised commercial components: power take-off drives have documented hydraulic power service since 1919 with standardised mounting, and quick-action couplings are standardised parts.", cite: "s6, Lead section; s6, ISO 500 standardization and Type 4 PTO"}
  maintenance: {text: "No maintenance intervals are published for the rotary units: the Universal Rotor has no sustained-duty, thermal or wear-interval data, and field reports describe shaft slippage after 20 hours of axial testing and a sheared motor-shaft key.", cite: "s4, Universal Rotor page; s9, Universal Rotor Log; s7, LifeTrac 7 Universal Rotor Requirements"}
  limits: {text: "Pinhole leaks can inject hydraulic fluid through skin at about 100 psi (7 bar); this is a medical emergency where delayed surgery often leads to amputation.", cite: "s1, Case report and discussion; s5, Lead section"}
references:
  s1:
    title: "Verhoeven & Hierner 2008, High-pressure injection injury of the hand (PMC2291478)"
    url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC2291478/"
    type: paper
  s2:
    title: "Hydraulic fluid - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Hydraulic_fluid"
    type: web
  s3:
    title: "Power Cube - Open Source Ecology"
    url: "https://wiki.opensourceecology.org/wiki/Power_Cube"
    type: web
  s4:
    title: "Universal Rotor - Open Source Ecology"
    url: "https://wiki.opensourceecology.org/wiki/Universal_Rotor"
    type: web
  s5:
    title: "High pressure injection injury - Wikipedia"
    url: "https://en.wikipedia.org/wiki/High_pressure_injection_injury"
    type: web
  s6:
    title: "Power take-off - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Power_take-off"
    type: web
  s7:
    title: "LifeTrac 7 Universal Rotor - Requirements"
    url: "https://wiki.opensourceecology.org/wiki/LifeTrac_7_Universal_Rotor_-_Requirements"
    type: web
  s8:
    title: "Quick Connect Wheels"
    url: "https://wiki.opensourceecology.org/wiki/Quick_Connect_Wheels"
    type: web
  s9:
    title: "Universal Rotor Log (2012 RIT-ESW)"
    url: "https://wiki.opensourceecology.org/wiki/Universal_Rotor_Log"
    type: web
  s10:
    title: "Steel Order"
    url: "https://wiki.opensourceecology.org/wiki/Steel_Order"
    type: web
  s14:
    title: "15,000 Inch Pound Motor"
    url: "https://wiki.opensourceecology.org/wiki/15,000_Inch_Pound_Motor"
    type: web
  s16:
    title: "Universal Rotor / Research & Development"
    url: "https://wiki.opensourceecology.org/wiki/Universal_Rotor/Research_Development"
    type: web
  s23:
    title: "Power Cube VII - OSE wiki (v7 page; Frame Module, Files table, fabrication steps)"
    url: "https://wiki.opensourceecology.org/wiki/Power_Cube_VII"
    type: web
  s52:
    title: "Power Cube v15.6 (OSE wiki)"
    url: "https://wiki.opensourceecology.org/wiki/Power_Cube_v15.6"
    type: web
  s59:
    title: "Power Cube User's Manual - OSE Wiki"
    url: "https://wiki.opensourceecology.org/wiki/Power_Cube/User%27s_Manual"
    type: web
  s60:
    title: "Power Cube v15.6 Bill of Materials (CSV export)"
    url: "https://docs.google.com/spreadsheets/d/1ncYW6sCtBuj71nHp1o_hJvjoZYJWA-tSDTGV05P44kY/export?format=csv&gid=606109794"
    type: web
---

Shared hydraulic and rotary power units let one engine drive several machines: an engine coupled to a hydraulic pump provides power as high-pressure fluid through quick-connect hoses, and a rotary unit harnesses the high torque and speeds of a hydraulic motor [@s3, Overview; @s4, Overview]. The idea belongs to [[cap:mech-machine-power|providing mechanical, hydraulic and pneumatic drive power]].

## How it works

The Open Source Ecology Power Cube is a modular, interchangeable power supply — a gasoline engine coupled to a hydraulic pump, with power taken off through quick-connect hoses so that one engine serves several machines [@s3, Overview; @s4, Overview]. The Universal Rotor instead takes hydraulic-motor output as high rotational torque and speed for implements such as mowers, saws and augers [@s4, Overview]. The underlying interfaces are commercial standards: power take-off drives have documented hydraulic power service since 1919 with SAE mounting standards, and quick-action couplings are standardised components [@s6, Lead section; @s6, ISO 500 standardization and Type 4 PTO].

## Performance and specifications

The Power Cube's published rating is 3000 PSI maximum pressure and 15.2 GPM maximum flow on a 28 HP Briggs & Stratton gasoline engine, with a 7-gallon fuel tank and a frame of about 400 lb [@s23, Power Cube VII specification table; @s52, Power Cube v15.6 specifications]. The Universal Rotor's 15,000 in-lb figure is a nominal design torque: no sustained torque, speed or thermal limit is published, the design remains in prototyping, and field reporting describes outward shaft slippage after 20 hours of axial testing, a sheared motor-shaft key and a wheel-coupler failure [@s4, Universal Rotor page; @s14, 15,000 Inch Pound Motor page; @s16, Universal Rotor research page; @s9, Universal Rotor Log]. The best-documented implement, Quick Connect Wheels, has cut lists, fabrication drawings and a 20-hour axial-load field test, but still no stated machining tolerances or assembly procedure [@s8, Quick Connect Wheels page]. Published cost goals have not been met in realized parts orders: a $250 materials-and-motor goal for one rotor unit against a 2012 parts order totalling $2,738.70, in which four wheel motors alone cost $1,639.80 [@s7, LifeTrac 7 Universal Rotor Requirements; @s10, Steel Order parts list]. The v15.6 Power Cube documentation still carries the note that it is under development and not ready for 'prime time' fabrication [@s52, Power Cube v15.6 page].

## Hazards and limits

> **Safety.** Hydraulic injection injury is the classic shared-power hazard: pinhole leaks can inject fluid through skin at ejection pressures as low as about 100 psi (7 bar), and with hydraulic fluid this is a medical emergency where delayed surgical treatment often leads to amputation or death [@s1, Case report and discussion; @s5, Lead section]. Leaking hydraulic fluid near ignition sources can cause fire, and hot hydraulic oil causes burns when seals degrade or hoses rupture [@s2, Safety section]. Stored pressure, whipping hoses, dropped loads and rotating-tool entanglement add further hazards when one unit is moved between machines.

In the Open Source Ecology Power Cube documentation the only documented hydraulic safety component is a pressure relief valve added in October 2014; no hose whip restraints, burst sleeves or injection-injury guarding are documented, and the User's Manual 'Hydraulic hazards' section is an empty stub [@s59, Power Cube User's Manual; @s60, Power Cube v15.6 bill of materials; @s52, Power Cube v15.6 page].

## Use and maintenance

Because one unit moves between machines, coupling discipline and leak inspection are the standing maintenance tasks; the published designs do not yet define service intervals, so each user must set an inspection regime. See also the detailed records [[pwr-ose-power-cube|OSE Power Cube hydraulic power unit]] and [[pwr-ose-universal-rotor|OSE Universal Rotor]].
