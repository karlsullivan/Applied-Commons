---
technology: ws-sheet-metal-forming
revision: A
date: 2026-12-29
facts:
  use: {text: "Modern power presses are electric-motor or hydraulic combinations with CNC controls, used with shears, brakes and ironworkers to cut and form sheet and plate.", cite: "s4, History and Safety sections"}
  capacity: {text: "AISI RP98-1 gives measured minimum inside bend radii for cold bending: 1.5t for A36 and most structural grades up to 3/4 in thick, rising to 2.0-3.5t above 2 in, multiplied by 1.5 when the bend line is parallel to the rolling direction.", cite: "s7, AISI RP98-1 Fabrication Guidelines for Cold Bending"}
  limits: {text: "6061-T6 aluminum at 16 ga needs about a 4T inside radius with the grain (about 3T across it) and can crack past about 86 degrees in 0.25 in plate; bends within roughly twice the thickness of a sheared or punched edge crack unless the edge is dressed.", cite: "s9, Bending aluminum 101: How to bend 6061-T6 aluminum; s8, Prevent edge cracking in sheet metal bending"}
  maintenance: {text: "A burr is a raised edge left on a workpiece after cutting, and manual deburring with files, stones and abrasives is the most common removal process.", cite: "s3, Burr (edge) article, Deburring section"}
references:
  s1:
    title: "OSHA 29 CFR 1910.212 General requirements for all machines"
    url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.212"
    type: standard
  s2:
    title: "OSHA 29 CFR 1910.95 Occupational noise exposure"
    url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.95"
    type: standard
  s3:
    title: "Wikipedia: Burr (edge)"
    url: "https://en.wikipedia.org/wiki/Deburring"
    type: web
  s4:
    title: "Wikipedia: Machine press"
    url: "https://en.wikipedia.org/wiki/Power_press"
    type: web
  s5:
    title: "USDA Farmers' Bulletins collection - UNT Digital Library (public-domain mirror)"
    url: "https://digital.library.unt.edu/explore/collections/USDAFB/"
    type: web
  s6:
    title: "Why Cold Steel Is Brittle - Knife Steel Nerds"
    url: "https://knifesteelnerds.com/2018/12/21/why-cold-steel-is-brittle/"
    type: web
  s7:
    title: "AISI RP98-1 Fabrication Guidelines for Cold Bending (1998, repub. 2022)"
    url: "https://www.cfsei.org/assets/docs/research_report/AISI%20RP98-1%20Fabrication%20Guidelines%20for%20Cold%20Bending.pdf"
    type: paper
  s8:
    title: "Prevent edge cracking in sheet metal bending - The Fabricator"
    url: "https://www.thefabricator.com/thefabricator/article/bending/prevent-edge-cracking-in-sheet-metal-bending"
    type: web
  s9:
    title: "Bending aluminum 101: How to bend 6061-T6 aluminum - The Fabricator"
    url: "https://www.thefabricator.com/thefabricator/article/bending/bending-aluminum-101-how-to-bend-6061-t6-aluminum"
    type: web
  s10:
    title: "Sheet Metal Minimum Bend Radius Chart - RivCut"
    url: "https://www.rivcut.com/resources/bend-radius-chart"
    type: web
  s11:
    title: "Bend Radii & Minimum Bend Sizes - Protocase"
    url: "https://www.protocase.com/resources/bend-radii/"
    type: web
  s14:
    title: "Sheet metal brake capacity - Practical Machinist forum"
    url: "https://www.practicalmachinist.com/forum/threads/sheet-metal-brake-capacity.91277/"
    type: web
  s15:
    title: "Hand Brake Trouble Shooting Tips - Empire Machinery (reprint of SNIPS articles)"
    url: "https://empire-machinery.com/wp-content/uploads/2021/07/Hand-Brake-Trouble-Shooting-Tips.pdf"
    type: manual
  s16:
    title: "Klein Tools Bulldog straight-cutting aviation snips"
    url: "https://www.kleintools.com/catalog/aviation-snips/bulldog-straight-cutting-aviation-snip"
    type: web
---

Guillotines, bench shears, notchers and nibblers cut sheet, while brakes, slip rolls, bead rollers, the English wheel and shrinker-stretchers form it, and an ironworker punches and shears bar and plate. Metal forming by hammer dates to antiquity: the steam hammer was described by Watt in 1784 and built by Nasmyth in 1840, and by 1891 a Bethlehem Iron Company steam hammer delivered a 125-ton blow [@s4, History and Safety sections]. These machines serve the [[cap:ws-metal-cutting-forming|Cut, drill and form metal]] capability.

## How it works

Shearing and punching cut sheet and plate with guided blades or punch-and-die pairs, and bending and rolling form it cold between a punch and die or between rolls; modern presses are electric-motor or hydraulic combinations with CNC controls [@s4, History and Safety sections]. Structural plate such as A36 is cold-bent to a minimum inside radius of 1.5 times its thickness up to 3/4 in thick, rising to 2.0-3.5t above 2 in, and the values are for bend lines perpendicular to the rolling direction — multiplied by 1.5 when the bend line is parallel to rolling [@s7, AISI RP98-1 Fabrication Guidelines for Cold Bending].

## Choosing tools and settings

Aluminum tempers dominate cold-bend cracking: 6061-T6 at 16 ga needs about a 4T inside radius bending with the grain (about 3T across it) and can crack at bend angles past about 86 degrees in 0.25 in plate without annealing, which needs about 500F, while 5052-H32 takes a 1T radius at the same thickness; cold-rolled mild steel 16 ga takes 1T with the grain and 0.5T across it, and the RivCut, Fabricator and Protocase charts are consistent [@s9, Bending aluminum 101: How to bend 6061-T6 aluminum; @s10, Sheet Metal Minimum Bend Radius Chart - RivCut; @s11, Bend Radii & Minimum Bend Sizes - Protocase]. Hand brakes are widely over-rated: a field thread reports that brakes rated 4 ft/16 ga deliver full-width 16 ga only on 1-ton+ machines, while typical 4 ft brakes do 4 ft of 20 ga well and only a couple of feet of 16 ga, with leaf deflection opening the radius mid-span [@s14, Sheet metal brake capacity - Practical Machinist forum]. Brakes also ship set to maximum capacity, and capacity drops 4 gauges when the angle bar is removed [@s15, Hand Brake Trouble Shooting Tips]. Aviation snips are gauge-limited too: Klein's Bulldog snips are marketed for up to 16 ga cold-rolled and 18 ga stainless, though the same maker's spec table lists 18 ga steel and 22 ga stainless [@s16, Klein Tools Bulldog straight-cutting aviation snips].

## Hazards and limits

OSHA requires guarding that keeps every part of the body out of the danger zone during the operating cycle — against point-of-operation hazards, ingoing nip points, rotating parts, and flying chips and sparks — and lists guillotine cutters and shears among the machines that usually require point-of-operation guarding [@s1, 1910.212(a)(1), (a)(3)(ii)-(iv)]. Shears, brakes and ironworkers are loud machines that implicate the occupational noise exposure limits [@s2, Table G-16; @s2, 1910.95(c)(2)]. Cut, sheared or punched stock carries sharp edges and burrs, a laceration hazard that needs deburring before handling [@s3, Burr (edge) article, Deburring section]. Edge condition is a primary bending failure mode: cracks appear when the bend line lies within roughly twice the thickness of a sheared or punched edge, from tooling marks or galling, or from cold stock, and the remedies are deburring and dressing sheared edges, keeping bend lines at least 2t from cut edges, and using larger radii [@s8, Prevent edge cracking in sheet metal bending]. A hand-brake guide adds that bend lines too close to a shear edge cause part bow from residual stress [@s15, Hand Brake Trouble Shooting Tips]. Low-carbon steel's ductile-to-brittle transition lies at about -75C, far below any winter shop temperature, so cold-bending plain mild steel in an unheated shop is not itself a cracking risk — though yield strength rises as temperature falls and cold work needs more force [@s6, Why Cold Steel Is Brittle - Knife Steel Nerds].

## Use and maintenance

USDA Farmers' Bulletins document galvanized sheet iron work for farm buildings — gauge selection, fastening and roofing [@s5, USDA Farmers' Bulletins collection - UNT Digital Library]. Deburring with files, stones and abrasives is the most common edge-preparation process [@s3, Burr (edge) article, Deburring section].
