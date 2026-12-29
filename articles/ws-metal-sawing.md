---
technology: ws-metal-sawing
revision: A
date: 2026-12-29
facts:
  use: {text: "Band saws and cold saws have mostly displaced power hacksaws in metalworking, and the horizontal bandsaw is an important part of the facilities in most machine shops.", cite: "s1, History and 'Metal fabrication shop and machine shop models' sections"}
  capacity: {text: "Vendor charts give starting cutting speeds: mild steel up to 1 in section at about 250 SFPM with 8-10 in/min feed, 1045 and above at about 200 SFPM, stainless 316 at about 90 SFPM with about 1 in/min feed, and hard tool steels at 80-150 SFPM.", cite: "s2, Band Saw Blade Speed and Feed Chart; s5, Metal Band Saw Blade Speed Chart: SFPM by Material"}
  dependencies: {text: "Cutting fluid matters: water-soluble coolant for steel and stainless, light mineral oil for aluminum and copper, and cast iron is cut dry.", cite: "s12, Cutting Fluid for Metal Band Saws"}
  maintenance: {text: "Blade tension runs 20,000-35,000 psi depending on blade width, and dry cutting needs the feed reduced to about 40-50% of the normal rate, which reduces blade life.", cite: "s3, Starrett Band Saw Blade Reference Guide, Bulletin 1037"}
  limits: {text: "For pipe and tube the blade is sized by wall thickness so at least three teeth stay in the cut; thin wall needs the feed reduced to 30-50%.", cite: "s13, Bandsaw Blade for Pipe Cutting | TPI by Wall Thickness"}
references:
  s1:
    title: "Bandsaw - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Bandsaw"
    type: web
  s2:
    title: "Band Saw Blade Speed and Feed Chart (sawblade.com)"
    url: "https://www.sawblade.com/tech-tips/band-saw-blade-speed-and-feed-chart"
    type: web
  s3:
    title: "Starrett Band Saw Blade Reference Guide, Bulletin 1037"
    url: "https://www.starrett.com/docs/default-source/user-guides/band-saw-blades/starrett-band-saw-blade-reference-guide_bulletin-1037.pdf"
    type: manual
  s5:
    title: "Metal Band Saw Blade Speed Chart: SFPM by Material (Iron Line Tools)"
    url: "https://ironlinetools.com/blogs/metalworking/metal-band-saw-blade-speed-chart-sfpm-guide-for-steel-aluminum-stainless-and-more"
    type: web
  s6:
    title: "Cold Saw vs Abrasive Chop Saw: Cutting Method Compared (SourceBySpec)"
    url: "https://www.sourcebyspec.com/news/cold-saw-vs-abrasive-chop-saw-cutting-method-compared.html"
    type: web
  s7:
    title: "20 Essential Band Saw Safety and Maintenance Checks for Metal Cutting Operations (KEENSAW)"
    url: "https://www.keensaw.com/20-essential-band-saw-safety-and-maintenance-checks-for-metal-cutting-operations"
    type: web
  s8:
    title: "Cold Saw vs. Chop Saw: Cut Quality, Cost, and Blade Life Compared (Scotchman)"
    url: "https://www.scotchman.com/blog/cold-saw-vs-chop-saw"
    type: web
  s9:
    title: "Cold-Weather Cutting: How to Prevent Blade & Tool Damage (Acme Tools)"
    url: "https://www.acmetools.com/tool-crib/ac770633/cold-weather-cutting-how-to-prevent-blade-tool-damage"
    type: web
  s10:
    title: "Blade Problem Solving (The Bandsaw Shop)"
    url: "https://thebandsawshop.com/blade-problem-solving"
    type: web
  s11:
    title: "Bandsaw blades in cold weather (LumberJocks forum thread)"
    url: "https://www.lumberjocks.com/threads/bandsaw-blades-in-cold-weather.190946"
    type: web
  s12:
    title: "Cutting Fluid for Metal Band Saws (Iron Line Tools)"
    url: "https://ironlinetools.com/blogs/metalworking/cutting-fluid-for-metal-band-saws"
    type: web
  s13:
    title: "Bandsaw Blade for Pipe Cutting | TPI by Wall Thickness (RM Saw Blades)"
    url: "https://rmsawblades.com/bandsaw-blades-for-pipe-and-tube-cutting"
    type: web
---

Horizontal and vertical bandsaws and cold circular saws cut bar, tube and section to length with a toothed blade. In metalworking they have mostly displaced the power hacksaw, and the horizontal bandsaw is an important part of the facilities in most machine shops [@s1, History and "Metal fabrication shop and machine shop models" sections]. Together they serve the [[cap:ws-metal-cutting-forming|Cut, drill and form metal]] capability.

## How it works

A bandsaw runs a continuous toothed blade under tension — 20,000-35,000 psi depending on blade width — with blade speed and feed matched to the workpiece [@s3, Starrett Bulletin 1037]. A cold saw instead uses a toothed circular blade at low speed with flood coolant: it carries the heat away in the chips and leaves a square, burr-free cut that does not change the metal's temper, unlike an abrasive chop saw, which leaves heat-affected edges and burrs and can load its disc on aluminum [@s6, Cold Saw vs Abrasive Chop Saw: Cutting Method Compared; @s8, Cold Saw vs. Chop Saw: Cut Quality, Cost, and Blade Life Compared]. For pipe and tube the blade is sized by wall thickness rather than outside diameter, so that at least three teeth remain in the cut at all times [@s13, Bandsaw Blade for Pipe Cutting | TPI by Wall Thickness].

## Choosing blades and settings

Manufacturer charts give the starting points: mild steel up to 1 in section at about 250 SFPM with 8-10 in/min feed, 1045 and above at about 200 SFPM, stainless 316 at about 90 SFPM with about 1 in/min feed, and hard tool steels at 80-150 SFPM [@s2, Band Saw Blade Speed and Feed Chart; @s5, Metal Band Saw Blade Speed Chart: SFPM by Material]. For tube, 2 in Schedule 40 pipe (0.154 in wall) takes a 10 or 14 TPI blade, 4 in Schedule 40 takes 6 or 10 TPI, and thin-wall aluminum around 1/16 in takes 10-14 TPI variable pitch with the feed reduced to 30-50% for thin wall [@s13, Bandsaw Blade for Pipe Cutting | TPI by Wall Thickness]. Coolant selection follows the metal: water-soluble coolant for steel and stainless, light mineral oil for aluminum and copper, and cast iron cut dry [@s12, Cutting Fluid for Metal Band Saws]. Dry cutting steel at 150 SFPM produces tooth-tip temperatures above 400 F [@s12, Cutting Fluid for Metal Band Saws].

## Hazards and limits

Blade breakage is the chief mechanical hazard. Troubleshooting tables attribute it to wrong tension, excessive feed, wrong coolant and guide misalignment [@s3, Bulletin 1037 troubleshooting table], and a bandsaw specialist's failure matrix adds wrong tooth pitch, tight or misadjusted guides, the blade rubbing the wheel flanges, and teeth contacting the work before start [@s10, Blade Problem Solving]. Tooth stripping comes from feed too high, a dull blade or insufficient coolant, and blueed teeth from a wrong feed/speed combination [@s10, Blade Problem Solving]. Because a band saw cannot be completely guarded, the point of operation — including the unused run of the blade — must be guarded, the workpiece must be mechanically clamped, and hands must never be placed in line with the blade. In cold shops, vendor guidance warns that freezing makes steel and carbide blades brittle and thickens lubricants, and recommends running the tool briefly to warm it, reducing feed pressure, avoiding shock cuts, storing blades indoors overnight and re-verifying tension [@s9, Cold-Weather Cutting: How to Prevent Blade & Tool Damage]; one experienced-practitioner thread counters that ordinary garage temperatures are not cold enough to embrittle blade steel and blames brittle breaks on blade quality, weld quality and setup instead [@s11, Bandsaw blades in cold weather].

## Use and maintenance

Tooth failure is traced to improper break-in, high feed pressure and hard spots or scale, so new blades need a proper break-in [@s3, Bulletin 1037 troubleshooting table]. Dry cutting is possible but needs the feed cut to about 40-50% of the normal rate, which reduces blade life [@s3, Bulletin 1037], and where no flood-coolant system exists wax sticks are the small-shop fallback [@s12, Cutting Fluid for Metal Band Saws]. Regular safety and maintenance checks are a recognized part of metal-cutting band-saw care [@s7, 20 Essential Band Saw Safety and Maintenance Checks for Metal Cutting Operations].
