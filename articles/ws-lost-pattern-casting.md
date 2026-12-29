---
technology: ws-lost-pattern-casting
revision: A
date: 2026-12-29
facts:
  use: {text: "Investment casting invests a wax pattern in a ceramic mould that is burnt out and replaced by metal; lost-foam casting buries a foam pattern in sand so the vaporising foam is replaced by metal without a separate bake-out.", cite: "s1, Process section (Burnout preheating step); s2, Wikipedia process page"}
  capacity: {text: "Published process limits: lost foam needs a minimum wall of 2.5 mm, holds typical linear tolerance of +/-0.005 in/in and a surface finish of 2.5-25 micrometre RMS, and needs no risers; investment casting can produce holes of 1.6 mm or larger.", cite: "s1, Wikipedia process page (design limits); s2, Wikipedia process page (design limits)"}
  energy: {text: "Investment-casting burnout heats the mould to 870-1095 C (1600-2000 F) to remove moisture and residual wax and to sinter it; preheating keeps the metal liquid longer for better mould fill and dimensional accuracy.", cite: "s1, Process section, Burnout preheating step"}
  dependencies: {text: "At household scale the pattern can be removed without a foundry kiln: microwave melt-out over a wax-collection container, or a ceramic-fibre burnout oven at about 1350 F held 2-4 hours; aluminium melts at about 660 C in under 10 minutes in a small propane crucible furnace.", cite: "s3, Lost Wax Casting Guide (The Crucible); s7, SBSG lost-wax-without-kiln guide; s6, Step By Step: Simple Aluminum Casting (Hot Rod)"}
  maintenance: {text: "Mould upkeep centres on venting: gas channels or vents in the sand pack and loose dry sand about 6 inches deep around the pattern let foam gases escape, while blocked venting fills the casting with bubbles and voids.", cite: "s11, Lost foam - Home Model Engine Machinist Forum; s12, Wheels for Clayton Steam Wagon (lost foam practice) - HMEM Forum"}
  limits: {text: "Lost-foam casting is generally more economical than investment casting because it skips the wax step and the mould bake; pattern material matters, with extruded EPS board workable by hand, white bead board poor, and polyurethane spray foam leaving residue and malformed castings.", cite: "s1, Wikipedia process page (design limits); s2, Wikipedia process page (design limits); s10, OT Foam for lost foam casting (Practical Machinist)"}
references:
  s1:
    title: "Investment casting - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Investment_casting"
    type: web
  s2:
    title: "Lost-foam casting - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Lost_foam_casting"
    type: web
  s3:
    title: "Lost Wax Casting Guide - The Crucible"
    url: "https://www.thecrucible.org/guides/metalworking/lost-wax-casting"
    type: web
  s5:
    title: "Inexpensive Home Metal Casting - Instructables"
    url: "https://www.instructables.com/Inexpensive-Home-Metal-Casting"
    type: web
  s6:
    title: "Step By Step: Simple Aluminum Casting - Hot Rod"
    url: "https://www.hotrod.com/how-to/simple-aluminum-casting"
    type: web
  s7:
    title: "Can You Do Lost-Wax Casting Without a Kiln? - SBSG"
    url: "https://sbsculptors.org/articles/lost-wax-casting-without-kiln"
    type: web
  s8:
    title: "Reddit r/Metalfoundry - sand casting aluminum / lost foam casting process"
    url: "https://www.reddit.com/r/Metalfoundry/comments/17tl5d4/sand_casting_aluminum_lost_foam_casting_process"
    type: web
  s10:
    title: "OT Foam for lost foam casting - Practical Machinist"
    url: "https://www.practicalmachinist.com/forum/threads/ot-foam-for-lost-foam-casting.81914"
    type: web
  s11:
    title: "Lost foam - Home Model Engine Machinist Forum"
    url: "https://www.homemodelenginemachinist.com/threads/lost-foam.31912"
    type: web
  s12:
    title: "Wheels for Clayton Steam Wagon (lost foam practice) - HMEM Forum"
    url: "https://www.homemodelenginemachinist.com/threads/wheels-for-clayton-steam-wagon.21627"
    type: web
---

Investment and lost-foam casting replace a wax or foam pattern with molten metal to make shapes that are hard to machine or fabricate [@s1, Process section; @s2, Wikipedia process page]. Investment casting has been used in various forms for about 5,000 years and became a modern industrial process in the late 19th century, later accelerated by Second World War demand for turbine blades [@s1, lead sections and History]. The work belongs to [[cap:ws-casting|casting metal parts]].

## Removing the pattern

In investment casting the burnout step heats the mould to between 870 and 1095 C (1600-2000 F) to remove moisture and residual wax and to sinter the mould; preheating the mould keeps the metal liquid longer for better mould fill and dimensional accuracy [@s1, Process section, Burnout preheating step]. Lost-foam casting skips the wax step and the mould bake entirely: the foam pattern vaporises on contact with the metal, and no risers are needed because the first metal vaporising the foam chills faster, giving natural directional solidification [@s2, Wikipedia process page; @s1, Wikipedia process page]. At household scale the pattern can be removed without a foundry kiln, either by microwave melt-out — propping the mould on clay supports over a wax-collection container and heating in short bursts until all wax drips out [@s3, Lost Wax Casting Guide] — or in a ceramic-fibre burnout oven at about 1350 F with a 2-4 hour hold [@s7, SBSG lost-wax-without-kiln guide].

## Design limits and materials

Published process limits: lost foam needs a minimum wall of 2.5 mm, holds a typical linear tolerance of +/-0.005 in/in and a surface finish of 2.5-25 micrometre RMS, while investment casting can produce holes of 1.6 mm or larger [@s1, Wikipedia process page (design limits); @s2, Wikipedia process page (design limits)]. Pattern material matters at maker scale: extruded EPS (blue/pink board) is the workable hobby material — easy to cut, sand and heat-bond — while white bead board is poor for hand patterns and polyurethane spray foam leaves residue and malformed castings even with vent passages; a drywall-compound dip coating is the common workaround at the raw-foam/sand interface [@s10, OT Foam for lost foam casting]. For metal, aluminium melts at about 1220 F (660 C) and in under 10 minutes in a small propane crucible furnace [@s7, SBSG lost-wax-without-kiln guide], and home builds pour at about 1500 F [@s6, Step By Step: Simple Aluminum Casting].

## Cost and scale

A commercial propane crucible furnace runs 300-500 dollars new, or roughly 40-60 dollars in parts (pot, burner, Kaowool insulation) home-built [@s7, SBSG lost-wax-without-kiln guide]. A documented inexpensive home setup includes a crucible, propane burner, plaster/silica investment, wax, and microwave or kiln dewaxing [@s5, Inexpensive Home Metal Casting]. At this scale labour dominates the cycle time: patternmaking and sand packing take longer than the melting [@s7, SBSG lost-wax-without-kiln guide; @s5, Inexpensive Home Metal Casting].

## Venting and defect control

In lost-foam work the dominant defect cause at maker scale is blocked or insufficient venting: gases from the vaporised foam cannot escape and the casting fills with bubbles and voids. Documented countermeasures are gas channels or vents in the sand pack, loose dry sand packing with a minimum of about 6 inches of sand depth around the pattern so permeability lets the gases escape, and a raised pour height [@s11, Lost foam - Home Model Engine Machinist Forum; @s12, Wheels for Clayton Steam Wagon (lost foam practice) - HMEM Forum; @s8, Reddit r/Metalfoundry lost-foam process].

## Safety

> **Safety.** Home casting pours molten metal at about 1500 F with full PPE: face shield, heat-resistant leathers and tongs [@s6, Step By Step: Simple Aluminum Casting]. Keep moisture out of moulds, tools and storage, because moisture contacting molten metal flashes to steam and can violently eject molten material; moulding, shell removal and casting cleaning also generate respirable crystalline silica, so use local exhaust ventilation, wet methods and respiratory protection.
