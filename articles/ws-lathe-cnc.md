---
technology: ws-lathe-cnc
revision: A
date: 2026-12-29
facts:
  use: {text: "A CNC lathe has its tool axes driven by motors under a computer running a part program, producing repeat and complex profiles, threads and tapers without hand feeding.", cite: "s1, Description and positioning-control sections"}
  capacity: {text: "A converted 7x10 mini lathe with ball screws and stepper drives has been built for roughly $1,160 in parts with a 15-25 hour build, claiming +/-0.001-0.002 in positioning accuracy.", cite: "s8, Converting a 7x10 Mini Lathe to CNC"}
  dependencies: {text: "CNC conversion of a manual lathe requires ball screws rather than the stock Acme leadscrew, NEMA 23 motors on both axes, and a spindle encoder for threading.", cite: "s5, Mini lathe CNC conversion thread; s8, Converting a 7x10 Mini Lathe to CNC"}
  maintenance: {text: "Grease-lubricated ballscrews need EP lithium-complex or polyurea grease every 500-1,000 operating hours or at least every six months; oil-lubricated systems need daily reservoir checks.", cite: "s12, CNC Ballscrew Maintenance"}
  limits: {text: "Open-loop stepper systems can lose position silently after a slip, so later moves cut in the wrong place; standard variable-frequency drives are typically rated only to -10C.", cite: "s10, Stepper Motor Losing Steps; s9, Selecting VFDs for Extreme Low-Temperature Applications"}
references:
  s1:
    title: "Wikipedia: Computer numerical control"
    url: "https://en.wikipedia.org/wiki/CNC_machining"
    type: web
  s3:
    title: "Condensation Problems - Practical Machinist forum"
    url: "https://www.practicalmachinist.com/forum/threads/condensation-problems.171049/"
    type: web
  s4:
    title: "Use in unheated shop - Onefinity CNC forum"
    url: "https://forum.onefinitycnc.com/t/use-in-unheated-shop/19442"
    type: web
  s5:
    title: "Mini lathe CNC conversion thread - chaski.org (partially login-gated; figures from search snippet and partial extract)"
    url: "https://www.chaski.org/homemachinist/viewtopic.php?t=99295"
    type: web
  s6:
    title: "Reasonable Accuracy - The Hobby-Machinist forum"
    url: "https://www.hobby-machinist.com/threads/reasonable-accuracy.108600/"
    type: web
  s7:
    title: "Cold CNC Machine Delivery: Check Cabinet Condensation Before Power-Up - CNC Media"
    url: "https://www.cncmedia.cc/article/cnc-cabinet-condensation-cold-delivery/"
    type: web
  s8:
    title: "Converting a 7x10 Mini Lathe to CNC: Stepper Drive Build Guide - Industrial Monitor Direct"
    url: "https://industrialmonitordirect.com/blogs/knowledgebase/converting-a-7x10-mini-lathe-to-cnc-stepper-drive-build-guide"
    type: web
  s9:
    title: "Selecting Variable Frequency Drives for Extreme Low-Temperature Outdoor Applications - Industrial Monitor Direct"
    url: "https://industrialmonitordirect.com/blogs/knowledgebase/selecting-variable-frequency-drives-for-extreme-low-temperature-outdoor-applications"
    type: web
  s10:
    title: "Stepper Motor Losing Steps: Causes and Fixes - JSS Motors"
    url: "https://www.jssmotors.com/stepper-motor-losing-steps-causes-fixes/"
    type: web
  s11:
    title: "How to Prevent Step Losses with Stepper Motors - Faulhaber tutorial"
    url: "https://www.faulhaber.com/en/know-how/tutorials/stepper-motor-tutorial-how-to-prevent-step-losses-with-stepper-motors/"
    type: web
  s12:
    title: "CNC Ballscrew Maintenance: Preventing Wear Before It Costs You - In-House CNC"
    url: "https://www.in-housecnc.com/cnc-ballscrew-maintenance-prevent-wear/"
    type: web
  s13:
    title: "Best CNC Lathe for Hobbyist: Top Picks from $400 to $4,000 - Print3DFlow"
    url: "https://print3dflow.com/guides/best-cnc-lathe-for-hobbyist.html"
    type: web
---

A CNC lathe is a lathe whose tool axes are driven by motors under a computer running a part program: repeat and complex profiles, threads and tapers are produced without hand feeding [@s1, Description and positioning-control sections]. It belongs to [[cap:ws-machining|the precision machining capability]], with control covered by [[ws-cnc-control|CNC control systems and retrofits]] and an open desktop example in [[mach-modulathe|the modulathe open desktop lathe]].

## How it works

CNC machining uses pre-programmed computer software to control the machine tool, with motorised axes executing a part program [@s1, Description and positioning-control sections]. A documented hobby conversion of a 7x10 mini lathe replaces the stock Acme leadscrew — whose backlash of several thousandths of an inch is unacceptable for CNC work — with ball screws, fits NEMA 23 stepper motors on both axes, and adds a variable-frequency drive for the spindle [@s8, Converting a 7x10 Mini Lathe to CNC; @s5, Mini lathe CNC conversion thread]. Threading requires a spindle encoder, and the e-stop must cut spindle motor power directly [@s5, Mini lathe CNC conversion thread]. Control software choices matter: GRBL lacks threading and spindle-rigid-tapping support, while LinuxCNC is mature with G76 threading cycles [@s5, Mini lathe CNC conversion thread].

## Choosing and performance

Household-scale CNC lathe prices range from about $400 for a mini lathe used as a conversion base, through $500-700 for a heavier 8x16 machine, to $850-1,100 for a CNC-designed Sherline that routinely holds +/-0.0005 in in aluminum [@s13, Best CNC Lathe for Hobbyist]. A complete DIY conversion of a 7x10 mini lathe itemises a bill of materials of roughly $1,160 — used donor lathe $300, ball screws $80, drive electronics $235, steppers $60, linear rail $80, power supply $25, VFD $220, e-stop and safety relay $80 — with a 15-25 hour build [@s8, Converting a 7x10 Mini Lathe to CNC]. The conversion guide claims +/-0.001-0.002 in positioning accuracy and +/-0.0005 in repeatability [@s8, Converting a 7x10 Mini Lathe to CNC]; a separate community measurement of a hobby CNC conversion of a benchtop 2HP mill — not lathe metrology — found gauge blocks reading consistently at 6.000 or 5.9998 inches with mechanical backlash of 0.0008-0.0012 inches [@s6, Reasonable Accuracy thread].

## Hazards and limits

Open-loop stepper systems can lose position silently after a slip, so later moves cut in the wrong place [@s10, Stepper Motor Losing Steps]. Step-loss diagnosis follows patterns: load-dependent loss indicates insufficient torque or acceleration too fast for the load, speed-dependent loss indicates supply or current limits, and random loss indicates signal or noise problems [@s10, Stepper Motor Losing Steps; @s11, How to Prevent Step Losses with Stepper Motors].

Cold shops create specific risks. Standard variable-frequency drives — the usual spindle-drive choice for a converted lathe — are typically rated -10C to +50C, limited by electrolytic DC-bus capacitors; cold-weather drive variants extend this to -20C or -25C [@s9, Selecting VFDs for Extreme Low-Temperature Applications]. Condensation can form inside the electrical cabinet even when the machine's exterior has warmed, so ambient temperature alone does not establish the condition of cabinet contents; the accepted procedure after cold delivery is to use the machine builder's approved check before power-up [@s7, Cold CNC Machine Delivery]. Hobby CNC owners in unheated shops reaching 32-45F report no problems, but the identified failure risk is condensation from temperature swings on electronics and touchscreens, mitigated by keeping machines covered, leaving the controller powered to self-heat, or placing a small bulb inside the enclosure [@s4, Use in unheated shop]. A production CNC shop in a non-airtight steel building replaced control cards multiple times before mitigating with dehumidification; its lathes hold +/-0.01 mm daily with a half-hour morning warm-up cycle [@s3, Condensation Problems thread].

## Use and maintenance

Grease-lubricated ballscrews take EP lithium-complex or polyurea grease every 500-1,000 operating hours or at least every six months; oil-lubricated systems (ISO VG 68 or equivalent) need daily reservoir checks and weekly inspection of distribution lines for clogged metering valves [@s12, CNC Ballscrew Maintenance]. Early wear symptoms are degraded surface finish with chatter marks or scalloping, and dimensional drift especially on axis direction changes [@s12, CNC Ballscrew Maintenance]. When shop temperature falls below 5C, ISO VG 68 way oil thickens enough that line pressure fails to reach the far end of long axes, causing servo overload faults; dropping to ISO VG 32-46 in winter and replacing mineral grease with synthetic low-temperature grease below 5C are the documented countermeasures [@s12, CNC Ballscrew Maintenance].
