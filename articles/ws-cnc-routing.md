---
technology: ws-cnc-routing
revision: A
date: 2026-12-27
facts:
  use: {text: "A spindle on a computer-controlled gantry cuts sheet and board along a drawn path: flat-panel parts, joinery, and prototypes for a small wood shop.", cite: "s1"}
  capacity: {text: "The Maslow 4.1 kit cuts full 4x8 ft sheets from USD 525, with stated ±0.5 mm repeatability, 50 mm Z travel, and 2,500 mm/min X-Y speed.", cite: "s2"}
  maintenance: {text: "Wear concentrates in the toothed TPU belts, encoder magnets, and bearings; no calendar service interval is published.", cite: "s32"}
  limits: {text: "Accuracy is calibration-dependent: badly calibrated machines show millimetre-scale distortion on long cuts, and production beyond roughly 50 sheets calls for a gantry router.", cite: "s14"}
references:
  s1: {source: "https://www.britannica.com/technology/automation/Numerical-control", type: web}
  s2: {title: "Maslow4 official specs and how-it-works", url: "https://www.maslowcnc.com/about-maslow4", type: manual}
  s3: {title: "Maslow official shop - Maslow 4.1 Kit pricing", url: "https://shop.maslowcnc.com", type: web}
  s4: {title: "OpenBuildsItalia LEAD CNC 1000x1000 EUR pricing", url: "https://www.openbuildsitalia.com/shop/kit/openbuilds-lead-cnc", type: web}
  s5: {title: "CNC Dad LEAD 1010 review - discontinued", url: "https://www.cnc-dad.com/machines/openbuilds-lead-1010", type: web}
  s7: {title: "Carbide 3D Shapeoko 5.1 Pro official shop", url: "https://shop.carbide3d.com/products/shapeoko5", type: web}
  s10: {title: "Carbide 3D free CNC software guide", url: "https://www.carbide3d.com/learn/free-cnc-software", type: web}
  s11: {title: "Onefinity CNC shop - Gen 2 Elite series", url: "https://www.onefinitycnc.com/shop/category/cnc-machines", type: web}
  s12: {title: "CNC Dad Onefinity Foreman review", url: "https://www.cnc-dad.com/machines/onefinity-foreman", type: web}
  s13: {title: "Autodesk Fusion personal use - free, limited CAM", url: "https://www.autodesk.com/products/fusion-360/personal", type: web}
  s14: {title: "Feedback on calibration and resulting dimensional accuracy (Maslow 4.1, 3.0x4.0 m frame, 2000 mm drill grid, backlash/frame-flex dial-indicator measurements)", url: "https://forums.maslowcnc.com/t/feedback-on-calibration-and-resulting-dimensional-accuracy/23433", type: web}
  s15: {title: "Testing accuracy of Calibration (Faro laser scan, threshold-current sensitivity, 1/32 in over usable surface, ~5 mm Y error)", url: "https://forums.maslowcnc.com/t/testing-accuracy-of-calibration/23850", type: web}
  s16: {title: "Calibration issues / cut accuracy problems (school Maslow 4.1, ~14 ft frame, 1/4 in -> 1/32 in after fix, oblong circles)", url: "https://forums.maslowcnc.com/t/calibration-issues-cut-accuracy-problems/25416", type: web}
  s17: {title: "Building the Maslow 4 Frame (vendor: 40 lb anchor pull, flat rigid surface)", url: "https://www.maslowcnc.com/building-the-maslow-4-frame", type: manual}
  s18: {title: "Maslow 4 Frame Library (5.5x5.5 m anchor envelope, solid non-flexing anchors, vertical-config stress note)", url: "https://documentation.maslowcnc.com/FrameLibrary.html", type: manual}
  s20: {title: "WikiHouse Manufacturing Guide (0.25 mm/side offset = 0.5 mm clearance, 17.1-18.1 mm sheet thickness, Maslow=prototype / gantry=production)", url: "https://www.wikihouse.cc/guides/manufacturing", type: manual}
  s21: {title: "Calibration Testing and Several Firmware Changes (official 4x 600x600 mm test-box methodology; no published mm results)", url: "https://www.maslowcnc.com/weekly-update/2024/8/21/calibration-testing-and-several-firmware-changes", type: web}
  s22: {title: "Wiki House - an open source house (community view that ±0.5 mm is near the Maslow 4 accuracy limit)", url: "https://forums.maslowcnc.com/t/wiki-house-an-open-source-house/19740", type: web}
  s23: {title: "Aluminum cutting? - Maslow Owners Forums", url: "https://forums.maslowcnckits.com/t/aluminum-cutting/118", type: web}
  s24: {title: "Has anyone cut thin aluminum sheet? - Maslow forums", url: "https://forums.maslowcnc.com/t/has-anyone-cut-thin-aluminum-sheet/16996", type: web}
  s25: {title: "MaslowCNC/Maslow_4 README (GitHub)", url: "https://github.com/MaslowCNC/Maslow_4", type: manual}
  s26: {title: "Materials Library - Maslow 4 Documentation", url: "https://documentation.maslowcnc.com/MaterialsLibrary.html", type: manual}
  s27: {title: "FAQ - Maslow (official)", url: "https://www.maslowcnc.com/faq", type: manual}
  s28: {title: "Maslow to CNC plasma cutter conversion - forum", url: "https://forums.maslowcnc.com/t/help-me-with-a-design-to-convert-the-maslow-to-a-cnc-plasma-cutter-for-metal/8123", type: web}
  s29: {title: "MaslowCommunityGarden plasma conversion repo", url: "https://github.com/MaslowCommunityGarden/Help-me-with-a-design-to-convert-the-Maslow-to-a-CNC-Plasma-Cutter-for-metal", type: web}
  s30: {title: "Linuxcnc-Press-Brake (GitHub) - open source press brake design", url: "https://github.com/hardwork-machines/Linuxcnc-Press-Brake", type: web}
  s31: {title: "Metal Tank for Liquid Storage (Instructables) - 10-step welded tank build", url: "https://www.instructables.com/Metal-tank-for-liquid-storage/", type: web}
  s32: {title: "Maslow CNC Wisdom Manual (official 4/4.1) — full parts list, 'regularly check for wear', tension via retraction, magnet/glue assembly", url: "https://raw.githubusercontent.com/MaslowCNC/Maslow_4/Maslow-Main/docs/MaslowCNC_Wisdom_Manual.md", type: manual}
  s33: {title: "Maslow 4 Troubleshooting — LED codes, position error >15 mm, spool friction, retraction-force guidance", url: "https://documentation.maslowcnc.com/Troubleshooting.html", type: manual}
  s34: {title: "The Belt Maslow (Maslow 4) Manual — community wiki: specs, belt 4420 mm/58 g, retraction force 1300->2500, push-to-extend bug, no-heartbeat recovery", url: "https://forums.maslowcnc.com/t/the-belt-maslow-a-k-a-maslow-4-manual/19147", type: web}
  s35: {title: "Boards repo: Five-Motor Control Board BOM (ESP32-S3, DRV8876 x4, TMC2209 x2, LM2596R, TC49546A, JST-XH)", url: "https://raw.githubusercontent.com/MaslowCNC/Boards/main/BOM_Five-Motor-Control-Board.csv", type: manual}
  s36: {title: "Boards repo: Encoder Board BOM (AS5600-AASOT, LMV321IDBVR, RJ45/JST-XH)", url: "https://raw.githubusercontent.com/MaslowCNC/Boards/main/BOM_Encoder-Board.csv", type: manual}
  s37: {title: "Maslow 4.1 — What's in the box (official kit contents)", url: "https://www.maslowcnc.com/whats-in-the-box-4-1", type: web}
  s38: {title: "Maslow 4.0 — What's in the box (official kit contents)", url: "https://www.maslowcnc.com/whats-in-the-box", type: web}
  s39: {title: "Maslow Shop — all products / spares with prices (motors, boards, bearings, hardware)", url: "https://shop.maslowcnc.com/collections/all", type: web}
  s40: {title: "Maslow Shop — Belt and Spool replacement (~$5)", url: "https://shop.maslowcnc.com/products/belt-and-spool", type: web}
  s42: {title: "Jointer vs Planer vs Thicknesser - Differences explained", url: "https://machineatlas.com/guides/jointer-vs-planer-vs-thicknesser-differences-explained/", type: web}
  s44: {title: "Jointer vs Planer: What Each One Does and Which to Use First", url: "https://ironlinetools.com/blogs/woodworking/jointer-vs-planer-what-each-one-does-and-which-to-use-first", type: web}
  s54: {title: "IARC Monographs Vol. 62 (1995): Wood dust — Carcinogenic to humans (Group 1)", url: "https://inchem.org/documents/iarc/vol62/wood.html", type: standard}
  s55: {title: "OSHA 29 CFR 1910.213 Woodworking machinery requirements", url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.213", type: standard}
  s56: {title: "HSE L114 Safe use of woodworking machinery (ACOP, 2014)", url: "https://books.hse.gov.uk/gempdf/L114.pdf", type: standard}
  s57: {title: "CPSC Survey of Injuries Involving Stationary Saws: Table and Bench Saws 2007-2008 (March 2011)", url: "https://www.cpsc.gov/s3fs-public/statsaws.pdf", type: web}
  s58: {title: "Table saw injuries: epidemiology and a proposal for preventive measures (Plast Reconstr Surg 2013, PMC4154236)", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC4154236", type: paper}
  s59: {title: "CPSC SNPR: Safety Standard Addressing Blade-Contact Injuries on Table Saws (88 FR 74909, Nov 2023)", url: "https://www.federalregister.gov/documents/2023/11/01/2023-23898/safety-standard-addressing-blade-contact-injuries-on-table-saws", type: standard}
  s60: {title: "CPSC news release 25-440: withdrawal of table saw blade-contact rulemaking (Aug 20, 2025)", url: "https://www.cpsc.gov/Newsroom/News-Releases/2025/CPSC-Withdraws-Rules-That-Are-Outdated-Fail-to-Advance-Safety-New-Leadership-Focuses-on-Hazards-That-Pose-Real-Risks", type: web}
---

CNC routing puts a spindle on a computer-controlled gantry and cuts sheet and board along a drawn path — the computer-numerical-control implementation of the [[cap:ws-woodworking|woodworking]] capability, work that a router table or track saw once did by hand. [@s1] The control chain is the same whether the machine weighs a few kilograms or several hundred: CAD defines the path, CAM generates G-code, and a motion controller drives the axes ([[ws-cnc-control]]). What changes between machines is stiffness, work envelope, and price — and, for the belt-suspended Maslow, how much of the accuracy the builder supplies. [@s2]

## Choosing a machine

The Maslow 4.1 is the only sub-USD-1,500 machine that cuts a true full sheet: a USD 525 kit, belt-driven gantry with magnetic-encoder servo control, stated ±0.5 mm repeatability, 50 mm Z travel (65 mm stated), and 2,500 mm/min X-Y speed. [@s2; @s3] It hangs from four anchors on any flat rigid surface or a purpose-built frame, and needs a DeWalt DWP611 router, which is not included. [@s2]

Turnkey full-sheet machines cost several times the kit. The Shapeoko 5.1 Pro lists at USD 3,800, with a 2x4 variant designed so a full 4x8 sheet feeds through lengthwise. [@s7] The Onefinity Gen 2 Elite tops out around 49 inches square, so 4x8 sheets must be tiled; it is a solid mid-tier machine but not a full-sheet answer. [@s11; @s12] True production-class rigidity — rack-and-pinion or linear-rail gantries — starts at roughly seven thousand US dollars for a 4x8 machine, about thirteen times the Maslow kit price. [@s7]

A router-comparison FAQ states the envelope rule plainly: buy 4x8 only if you regularly cut full sheets. A 4x4 handles half sheets and most furniture parts in a much smaller footprint, and many 4x4 machines can tile longer jobs. [@s2]

The budget alternatives have collapsed. The OpenBuilds LEAD is discontinued — its store has been offline since 2025 — though its firmware lineage continues through FluidNC. [@s4; @s5]

On the software side the chain is free. FreeCAD 1.0 renamed its Path workbench to CAM, giving a no-license-ceiling CAD and CAM chain with post processors and simulation. [@s10] Fusion 360 personal use is free but limited to individuals generating less than USD 1,000 annually, non-commercial only, with limited CAM functionality. [@s13] The Maslow works with industry-standard G-code from SolidWorks, Onshape, and Fusion 360. [@s13]

## Accuracy: calibration beats stiffness

The vendor itself separates repeatability from accuracy and warns that a badly calibrated machine distorts shapes, because the machine relies on a precise understanding of its anchor points. [@s2; @s14] Community field reports document 3 mm error at 500 mm and 5 mm at 1,100 mm on badly calibrated machines. [@s14; @s21]

Calibration state dominates, not frame stiffness. On a 3.0 x 4.0 m build, a 2000 mm drill grid cut straight to within 1 mm once anchor coordinates were entered manually, while the same machine under auto-calibration cut a 1150x862 mm test part 5 to 7 mm oversized; measured backlash ran 1.0 to 1.3 mm depending on approach direction. [@s14] A separate builder who FARO-scanned the anchors found auto-calibration at threshold current 1000 within 1/32 in (about 0.8 mm) over the usable cutting surface. [@s15] A school build on a roughly 14 ft frame showed a repeatable 1/4 in (6.35 mm) dimensional error until repairs and recalibration brought it to typically within 1/32 in, with residual oblong circles. [@s16]

The rigidity requirement is real but modest. Anchors must not move under about 40 lb (178 N) of pull, the cutting surface must be fairly stiff and flat, and the four anchors must fit within a 5.5 x 5.5 m square. [@s17; @s18] Notably, the firmware's frame-flex figure overstates real deflection: a dial indicator at an anchor measured under 0.1 mm during a measurement that reported 5.212 mm of flex. [@s14]

What the tolerance actually buys is documented by WikiHouse. The guide bakes in a 0.25 mm offset per side for 0.5 mm total joint clearance, chiefly to absorb sheet-thickness variation — 18 mm ply actually arrives between 17.1 and 18.1 mm thick. [@s20] The same guide holds a Maslow sufficient for prototyping but calls for a gantry-based router in production beyond roughly 50 sheets; the community agrees that ±0.5 mm is near the Maslow 4's limit. [@s20; @s22] An official calibration-testing methodology exists, though it publishes no millimetre-scale results. [@s21]

## What it cuts

Officially the machine is for wood, plastic, or other flat material, and the two official documents disagree on maximum cut depth: 60 mm in the README, 70 mm in the FAQ. [@s25; @s26; @s27]

Aluminum is a documented community capability, not a factory spec. Builders report cutting 0.040 in 6061-T6 sheet in two to three passes at 400 mm/min and 12,000 rpm, with 0.5 mm stepdowns and WD-40 lubricant; a 20 mm (0.787 in) example was reportedly cut at 0.5 mm per pass. [@s23; @s24] The constraints are the weak motors' slow feeds, a stock router that spins too fast for aluminum, and mandatory cutting fluid to prevent galling. [@s23]

Sheet steel is not practically supported by a router bit; no source documents it. The community route to steel is a plasma-torch conversion — an early concept with no build-proven machine — which would need an automatic torch-height controller and smoke management, and suits a cartesian gantry better. [@s28; @s29] For adjacent metal work, an open-source press-brake design exists at concept stage, [@s30] and a documented ten-step build welded a storage tank from 3/16 in mild-steel plate, plasma-cut and MIG-welded. [@s31]

## Service, wear, and spares

The primary consumable is the belt: four steel-reinforced toothed TPU belts, 14.5 ft (4,420 mm) and about 58 g each, one per axis. A belt-plus-spool replacement pair costs about USD 5. [@s32; @s40]

No calendar or cut-hours service interval is published anywhere official; the only recurring instruction is to regularly check the machine for evidence of wear or damage. [@s32] Service is triggered by firmware faults instead: position error above 15 mm, a magnet not detected on an arm, spools with too much friction, or a missing heartbeat. [@s33]

There are no mechanical endstops or limit switches. Homing runs off four AS5600 magnetic belt encoders plus belt-current feedback, so the parts that wear on the positioning side are the encoder boards and their magnets. [@s33; @s36] Belt tension is set by a firmware Retraction Force setting — default 1300, raised toward 1500 to 1700, safe up to about 2500 — and must be re-applied whenever the sled or frame is disconnected. [@s34; @s33]

The 24 V drivers (four DRV8876 H-bridges for the belt axes, two TMC2209 steppers for Z) are surface-mounted on the custom Five-Axis control board; the board is the replaceable unit, at about USD 35.50. [@s35; @s36] Shop spares run from a USD 0.20 bearing to a USD 35.90 servo motor, a USD 31.47 Z stepper, and an encoder-board four-pack. [@s39] Off-shelf substitutes exist for bearings, linear rod, encoder magnets, motors, connectors, and hardware; no clean substitute exists for the toothed TPU belt, the 8 mm rollers and idler gears, or the two custom boards — though the rollers and gears can be 3D-printed from the repository's step files. [@s32; @s39] Official kit contents are listed per generation. [@s37; @s38]

## Milling the stock: jointer and planer

Before routing, stock must be milled. A jointer and a thickness planer do non-interchangeable jobs: the jointer removes twist and cup and creates one flat reference face, while the planer's feed rollers only make the second face parallel to that reference. [@s42] Warped stock run through a planer alone is pressed flat during the pass and springs back afterward. [@s44] Any small-shop setup therefore needs both functions, whether as a combination machine or two separate machines. [@s42]

## Dust, guarding, and injury history

> **Safety.** Respirable wood dust is classified carcinogenic to humans — IARC Group 1, with adenocarcinoma of the nasal cavities and paranasal sinuses as the characteristic cancer. [@s54] Woodworking-machine guarding under OSHA 29 CFR 1910.213 is the operative federal baseline, and dust extraction at the spindle is routine shop engineering rather than an optional extra. [@s55; @s56]

Dust collection for router work sits at the top of the woodworking CFM range: 400 CFM minimum at the tool, 550 to 650 CFM recommended, and flex hose is a major loss — a 650 CFM collector moved about 420 CFM through 6 ft of 4-inch flex. [@s2]

The stationary-saw injury data explains why guarding discipline matters. CPSC estimated 79,500 table- and bench-saw injuries reaching US hospital emergency departments in 2007-08 — 78% of the 101,900 stationary-saw total — with an estimated 20,200 portable circular-saw injuries in the same period. [@s57; @s58] CPSC proposed a blade-contact standard in 2017, advanced it in November 2023 estimating 49,176 of roughly 114,000 annual injuries preventable including about 18 amputations, then withdrew the rulemaking on 20 August 2025. No federal blade-contact mandate is currently in force. [@s59; @s60]

## Putting it together

For a shop that cuts occasional full sheets and prototypes, the Maslow 4.1 is the build path: USD 525, self-assembly, open source, with calibration discipline as the price of admission. [@s2; @s3] Turnkey 4x4 machines and production gantries buy rigidity and support at four to seven times the kit cost or more. [@s7] What every option shares is the [[ws-cnc-control]] chain — CAD, CAM, G-code, motion control — and the [[cap:ws-woodworking|capability]] the whole shop exists to serve. [@s1]
