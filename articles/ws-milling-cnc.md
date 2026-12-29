---
technology: ws-milling-cnc
revision: A
date: 2026-12-29
facts:
  use: {text: "A CNC milling machine has its axes driven by motors under a computer running a part program, from desktop machines to production machining centres.", cite: "s1, lead + Machine architecture sections"}
  capacity: {text: "CNC machining centres evolved from milling machines, and 2.5-axis path-control machines up to 80% of all mechanical parts; the range runs from desktop-class machines to production machining centres.", cite: "s4, Milling machine types / CNC section"}
  dependencies: {text: "LinuxCNC, a common open-source controller for retrofits, began as NIST's Enhanced Machine Controller (EMC), whose early versions controlled a large milling machine.", cite: "s3, Origin section"}
  maintenance: {text: "CNC shops in cold climates converge on a 40-85F operating window; way lube turns very thick when cold so machines cannot run on full rapid without servo alarms, and water-based coolants can freeze.", cite: "s9, Acceptable temperature range in a CNC shop thread; s10, Winter Shop Heating and CNC (PM 167025); s11, Keeping coolant from freezing thread"}
  limits: {text: "Thermal expansion bounds what a home shop can hold: a field report describes daily expansion and contraction of four thousandths of an inch in a hot-humid unconditioned shop, invalidating work held to one thousandth of an inch.", cite: "s13, PM 325319"}
references:
  s1:
    title: "CNC machining - Wikipedia"
    url: "https://en.wikipedia.org/wiki/CNC_machining"
    type: web
  s2:
    title: "29 CFR 1910.212 - OSHA"
    url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.212"
    type: standard
  s3:
    title: "Origin - LinuxCNC documentation"
    url: "https://www.linuxcnc.org/docs/html/common/emc-history.html"
    type: web
  s4:
    title: "Milling (machining) - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Milling_machine"
    type: web
  s5:
    title: "Computer numerical control - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Numerical_control"
    type: web
  s6:
    title: "Machine tools in an unheated garage (Practical Machinist forum thread)"
    url: "https://www.practicalmachinist.com/forum/threads/machine-tools-in-an-unheated-garage.416310/"
    type: web
  s7:
    title: "Preparing a shop for sub-zero temperatures (Hobby-Machinist forum thread)"
    url: "https://www.hobby-machinist.com/threads/preparing-a-shop-for-sub-zero-temperatures.72963/"
    type: web
  s8:
    title: "Use in unheated shop - Onefinity CNC forum"
    url: "https://forum.onefinitycnc.com/t/use-in-unheated-shop/19442"
    type: web
  s9:
    title: "Acceptable temperature range in a CNC shop - Practical Machinist"
    url: "https://www.practicalmachinist.com/forum/threads/acceptable-temperature-range-in-a-cnc-shop.230214/"
    type: web
  s10:
    title: "Winter Shop Heating and CNC - Practical Machinist"
    url: "https://www.practicalmachinist.com/forum/threads/winter-shop-heating-and-cnc.167025/"
    type: web
  s11:
    title: "Keeping coolant from freezing - Practical Machinist"
    url: "https://www.practicalmachinist.com/forum/threads/keeping-coolant-from-freezing.239715/"
    type: web
  s13:
    title: "Shop climate control - at what point is it necessary? - Practical Machinist"
    url: "https://www.practicalmachinist.com/forum/threads/shop-climate-control-at-what-point-is-it-necessary.325319/"
    type: web
  s16:
    title: "Shop Temp Question - Shapeoko 5 Pro - Carbide 3D Community Site"
    url: "https://community.carbide3d.com/t/shop-temp-question/110357"
    type: web
---

A CNC milling machine is a milling machine whose axes are driven by motors under a computer running a part program, from desktop machines to production machining centres [@s1, lead + Machine architecture sections]. It belongs to [[cap:ws-machining|the precision machining capability]], with control covered by [[ws-cnc-control|CNC control systems and retrofits]] and a desktop example in [[mach-milo-v2|the Millennium Machines Milo V2 desktop CNC mill]].

## How it works

CNC machining uses pre-programmed computer software to control machinery; motor-driven axes execute a G-code/M-code part program [@s1, lead + Machine architecture sections]. CNC machining centres evolved from milling machines, with terminology overlapping since the 1960s; 2.5-axis path-control machines produce up to 80% of all mechanical parts, and CNC 4/5-axis mills have made gang milling obsolete [@s4, Milling machine types / CNC section]. The first NC machines were developed in 1949-1959 by Parsons Corporation and the MIT Servomechanisms Laboratory, which received the National Medal of Technology in 1985 [@s5, History section]. LinuxCNC, a common open-source controller for retrofits, began as NIST's Enhanced Machine Controller (EMC), created by the National Institute of Standards and Technology; early versions controlled a large milling machine [@s3, Origin section].

## Choosing and performance

Household-scale CNC acquisition cost bands from field reports: a DIY ballscrew conversion of a Harbor Freight mini-mill to an X2-class CNC running LinuxCNC cost around $1,200 total; a used Vectrax CNC knee mill with a working Fanuc 0M control sold for $2,000; a used Syil X4+ ran $2,500 plus about $500 for a stand [@s6, Machine tools in an unheated garage thread; @s7, Preparing a shop for sub-zero temperatures thread].

Thermal stability bounds what a home shop can hold for accuracy. A field report from PM 325319 describes a machine in a hot-humid unconditioned shop expanding and contracting by four thousandths of an inch throughout the day — not good when trying to hold one thousandth of an inch [@s13, PM 325319]. At 90F a 3.0000 in aluminium part has expanded about 0.0015 in while a steel gauge expands about 0.0008 in; subtracting the gauge expansion from the part expansion gives a calculated difference of seven ten-thousandths of an inch, invalidating +/-0.0005 in work [@s13, PM 325319].

## Hazards and limits

> **Safety.** The inherited parent hazards of milling apply: hands near the rotating cutter, loose clothing caught by it, a workpiece pulled from vice or table, and hot sharp swarf and flying chips requiring eye protection [@s2, 1910.212(a)(1)]. OSHA requires one or more methods of machine guarding to protect operators from the point of operation, ingoing nip points, rotating parts, flying chips and sparks [@s2, 1910.212(a)(1)]. A program or setup error can cause a tool/machine crash — bent guide rails, broken ballscrews, a scrapped part, ejected tool fragments — and the machine will repeat the same error until an operator intervenes, so first-article inspection and single-block/dry-run practices are the mitigation. Setup-time access — changing tools, fixturing and clearing jams — is when the point-of-operation hazard is highest, not during the automated cycle.

## Use and maintenance

CNC shops in cold climates converge on a 40-85F operating window: most CNC machines are happy between 40-85F, with drive-cabinet thermal trips reported near 90F and 68F as the metrology reference temperature [@s9, Acceptable temperature range in a CNC shop thread]. Vendor guidance agrees — Onefinity recommends operating above 40F [@s8, Use in unheated shop]. Cold-specific failure modes include way lube that turns very thick when cold so machines cannot run on full rapid without servo alarming out [@s10, Winter Shop Heating and CNC (PM 167025)], and condensation on drive electronics and controls from large temperature swings [@s8, Use in unheated shop].

Coolant freeze protection in an unheated shop has a band of options: a coolant tank can form a skin of ice overnight at around 0F; a stock-tank heater at about $36 substitutes for $200-400 industrial tank heaters, livestock-water-trough heaters run about $60, and 15-30 W aquarium heaters suit small tanks; RV antifreeze costs about $5/gallon as a one-off — but a tank heater won't protect pipework and controls, so the whole loop must stay above freezing [@s11, Keeping coolant from freezing thread].

A working cold-shop procedure for desktop CNC exists with field evidence: a Wisconsin owner runs a Shapeoko in an unheated detached garage with frequent temperatures below 0F, enclosing the table with a tarp and a small space heater for 15-20 minutes before each session, then machining with no further heat [@s16, Shop Temp Question thread]; another owner ran the machine all winter at about 40F/50%RH with spindle warm-ups and zero problems [@s8, Use in unheated shop].
