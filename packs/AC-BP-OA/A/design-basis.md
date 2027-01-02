# Design basis — OSE aquaponic greenhouse (AC-BP-OA revision A)

What this pack builds, what it adapts, and the contract the rest of the pack is held to.
This file states AC-BP-OA revision A.

## 1. Scope and purpose

An open-source greenhouse for small-scale food-soilless cultivation: fish are raised in
in-ground ponds, their water is circulated to plants, and the plants take up the fish waste.
The pack adapts the design that Open Source Ecology (OSE) built and documented at Factor e
Farm, Maysville, Missouri, in 2015 — a greenhouse over ponds, with aquaponic towers, troughs,
passive-solar mass and a small hydronic loop. The reference design's dimensions and component
counts are carried into `design/parameters.json` as published values (the `reference` block),
each with its source, so nothing is copied into this pack from memory.

What this pack covers: the greenhouse structure, the in-ground ponds, the aquaponic
towers and troughs, the passive-solar mass wall, the hydronic heating loop, and the
cold-winter adaptation that holds the interior frost-free. What it leaves to suppliers or
other documents: the fish species and feed procurement, the plant species selection beyond
the stated band, the electrical supply and its permits, the local building code approval
(which a competent person must confirm for the site), and the water source and its
treatment before it enters the system.

The design is selected because it is the one published, built, and documented design for
a small-scale aquaponic greenhouse that Open Source Ecology released under a share-alike
licence, and because it is the design the brief names. The brief's record
(project 167, job 3779) asks for a pack that a suitably skilled builder can use
without further design work; this pack holds the design in-house (one selected
configuration with its duty, dimensions and materials, each with its source) and does not
send the builder elsewhere for them.

## 2. Reference design

The reference design is the OSE Aquaponic Greenhouse, Factor e Farm, Maysville, Missouri,
built Fall 2015 and revised 2016. It is documented on the OSE wiki
(https://wiki.opensourceecology.org/wiki/Aquaponic_Greenhouse) and by the Open Building
Institute (https://www.openbuildinginstitute.org/portfolio/aquaponic-greenhouse-workshop-2/).
It is a timber-framed, gable-roofed greenhouse over in-ground fish ponds, with aquaponic
towers, grow troughs, compost beds, a chicken coop, and a small hydronic heating loop.

What is kept: the overall form (gable-roofed greenhouse over in-ground ponds), the pond
dimensions and count, the tower count and spacing, the trough layout, and the passive-solar
mass strategy. These are the design's working configuration; the reference build produced
food and demonstrated the system.

What is changed: the envelope insulation and heating duty are adapted for a cold-winter
climate. The reference build was in Missouri (temperate continental); this pack targets a
colder site (50-60 deg N band) where winter heating must hold the interior frost-free
year-round. The change is in the heating system sizing and the envelope U-value targets,
not in the greenhouse form or the aquaponic layout.

The reference design's licence is CC BY-SA 4.0 (Open Source Ecology content licence,
dual-licensed with GFDL; see ATTRIBUTION.md). Dimensions are facts and may be used under
any licence; drawings and text are copied only as the licence allows. This pack adds the
cold-winter adaptation and states the duty, limits and material values the calculations
stage will check; it does not check strength, stiffness or stability itself.

## 3. Configuration check

The reference configuration works: each pond is reachable by the grow troughs and towers,
the towers are spaced so each plant has light and root access to the water film, the
heating loop runs through the mass wall and does not block the walkways, and every load
(frame, pond water, snow, wind) has a path to the ground through the foundation. No part
blocks another. The pond excavation is within the greenhouse footprint, so the structure
shades the ponds in summer and the ponds moderate the structure's temperature swings.
The greenhouse itself is a timber-framed, gable-roofed structure with polycarbonate glazing;
the reference build is about 800 sq ft of floor area. The reference design also includes
in-ground fish ponds, aquaponic towers, grow troughs, compost beds, a chicken coop, and
passive-solar plus hydronic heating. This pack adapts that whole system for a cold-winter
site (Missouri, 50-60 deg N latitude band) where the design must be sized, heated, and
maintained by a non-expert operator.

Published dimensions and component counts carried into the `reference` block of
`design/parameters.json`, each with its own source URL:

- Floor area: about 800 sq ft (about 74 sq m). [S1: OSE wiki]
- Greenhouse footprint: about 40 ft x 20 ft (about 12.2 m x 6.1 m). [S2: OBI workshop 2 page]
- Ridge height: about 12 ft (about 3.7 m). [S2]
- Pond footprint: about 24 ft x 8 ft (about 7.3 m x 2.4 m). [S3: OSE wiki Aquaponic_Greenhouse_Pond]
- Number of ponds: 2. [S1]
- Number of aquaponic towers: 44, each 6 ft tall. [S1]
- Grow troughs: 216 ft total (about 66 m). [S1]
- Compost beds: 2. [S1]

These are the published figures from the reference build, not a design this pack has
verified by survey. They are the starting geometry; every derived dimension in this pack is
computed from them.

## 4. Design parameters

The governing parameters, each as `{value, unit, source}`, live in `design/parameters.json`.
The pack's own numbers are carried there and named by value marks in these texts; no number
is typed here that the pack's files already hold. The reference block carries the published
dimensions above; the `controlled` block carries the same figures in metric as the pack's
working dimensions; the `limits` and `duty` blocks carry the water-quality and process limits
the fish and the system must hold (each with its source from FAO TP589, the brief's research
findings, or the reference build).

## 5. Requirements

| Requirement | Basis |
|---|---|
| Intended application | Small-scale food-soilless cultivation (aquaponics) in a greenhouse at a cold-winter site; fish and plants in one recirculating system; food for the site's own use. |
| Required performance | System holds water quality (ammonia, nitrite, nitrate, pH, dissolved oxygen) inside the ranges the fish species tolerates year-round; plants grow without soil; the greenhouse holds a frost-free interior through winter with the stated heating. |
| Capacity and working envelope | About 800 sq ft floor; 2 ponds of about 24 ft x 8 ft each; 44 towers at 6 ft; about 216 ft of trough; sized for the fish stocking the operator chooses within the reference ratios. |
| Operating environment | Cold-continental (Missouri, 50-60 deg N band); winter design temperature set by the operator from local records; interior held frost-free; humidity high (aquaponic). |
| Duty cycle | Continuous recirculation (pumps run continuously); winter heating continuous; feeding and harvesting daily; water-quality checks daily during cycling and weekly thereafter. |
| Accuracy and tolerances | Water temperature controlled to within about 2 deg C of setpoint (fish stress band is narrow); pH held within about 0.5 units of the target; structural framing within normal timber tolerances. |
| Available materials and components | Timber framing, polycarbonate glazing, pond liner, PVC plumbing, submersible pumps, air pumps, aquaponic towers (6 ft), grow troughs, hydronic heating components — all from the reference design's published component list and local retail. |
| Manufacturing constraints | Competent amateur builder; hand and power tools; the reference design is documented to be buildable "larger or smaller" by the builder. |
| Maintenance requirements | Daily: feed, observe fish, check pumps. Weekly: water tests, clean filters. Seasonal: winterize or maintain heating, check liner, re-seal glazing. |
| Safety requirements | Electrical safety in a wet environment: residual-current devices (RCDs) and protected cabling (FAO TP589 ch.8.6.1); no mains equipment unguarded near water; structural stability of loaded components (TP589 ch.4.1.1). |
| Cost constraints | Lowest-cost materials meeting these requirements; the reference design is open-source and its CAD and part list are public; prices set in the costs stage. |
| Acceptance criteria | The section "Acceptance criteria" below, and the tests in commissioning/acceptance-tests.md. |

## 6. Duty

| Item | Value | Duration class |
|---|---|---|
| Water recirculation (pumps) | continuous | continuous |
| Winter heating load | sized by the calculations stage from glazing U-value and design indoor-outdoor delta | continuous, winter |
| Fish stocking | within reference ratios (see limits below) | continuous |
| Water quality checks | daily during cycling; weekly after | medium-term |
| Feeding / harvesting | daily | short-term |

Loads here are process loads (hydraulic, thermal, biological), not structural point loads.
The structural loads on the greenhouse frame (snow, wind) are set by the operator's site and
are carried into the calculations stage with the site's design values.

## 7. Assumptions and limits

- The reference figures are as published by OSE and OBI; this pack has not surveyed the build.
  Any dimension the operator changes is a change to the design and re-runs the checks.
- Fish species sets the temperature band: tilapia (the reference species) dies at about 13 deg C,
  refuses food at about 17 deg C, survives to about 28 deg C, optimal 23-27 deg C
  (Alkhalidi et al. 2020, carried in the brief). A cold-winter site must hold water above the
  lower bound year-round.
- Nitrification (the bacterial colony that converts ammonia to nitrate) takes about 3-5 weeks
  to establish (FAO TP589 ch.5); below 10 deg C its productivity can fall by half or more
  (TP589 ch.2.3.3). The system must be cycled before stocking and the biofilter oversized for
  cold.
- Winter water heating is a heat-and-light problem at household scale (SRAC 5008, OSU ANR-0105,
  carried in the brief): no artificial lighting is included in the reference build, and heat
  must be sized by the calculations stage.
- The reference design is not certified; it is a prototype (evidence maturity E1, "claim exceeds
  support" per the brief). This pack treats it as a starting point, not a proven design.
- Nothing in this pack is a structural certification. The greenhouse frame, pond walls, and
  any loaded components must be checked for the operator's site loads (snow, wind, soil bearing).

## 8. Acceptance criteria

1. Calculations: every check in `engineering/calculations/checks.json` passes at a utilisation
   of 1.0 or less.
2. Consistency: `tools/check.py` passes; drawings, cut list, BOM, and instructions all match
   `design/parameters.json`.
3. Water quality, after cycling: ammonia below 1 mg/litre, nitrite 0 mg/litre, nitrate steadily
   rising, pH within the target band, dissolved oxygen above the fish species' minimum
   (FAO TP589 cycling endpoint).
4. Winter: interior held frost-free at the design indoor temperature with the stated heating;
   water held above the fish species' lower temperature bound.
5. Release: an independent review is recorded in `engineering/review.md` with no open safety
   blockers.
