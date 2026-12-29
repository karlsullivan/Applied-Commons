---
technology: ws-forge-heat-treatment
revision: A
date: 2026-12-29
facts:
  use: {text: "Harden carbon tool steel in a forge: heat to just above the point where it stops attracting a magnet, quench in water, brine or oil to suit the steel, then temper by reheating until the oxide colour for the use shows (straw for cutting edges, blue for springs).", cite: "s1, Steelworker ch. 2, Basic Heat Treatment pp. 2-3 to 2-8"}
  capacity: {text: "Under guidance a finished edge tool takes 6 hours at the Homofaber knife workshop or one full day at Hanhiniitty, and a full axe from stock takes 3 days including lodging at Homofaber or Gransfors.", cite: "s17, Knife-making workshop; s23, Hanhiniitty course; s16, Axe forging course; s22, Basic course"}
  dependencies: {text: "A forge, a quench tank and steel of known type; at Estonian retail prices propane firing runs about 1.4-2.9 EUR per hour (0.5-1 kg/h).", cite: "s1, Steelworker ch. 2 quenching media; s20, Gasbox price list"}
  maintenance: {text: "Quench baths need temperature control: water and brine kept well below 60 F with ice added when the work warms them, and a quench oil chosen for the steel's cooling-rate requirement.", cite: "s5, NBS Circular 495 quenching media; s6, Knife Steel Nerds quench-oil tests"}
  limits: {text: "The magnet can stop sticking before the steel is fully austenitised during rapid forge heating, and in chromium steels the Curie point comes first; temper colour indicates a temperature-time history, not a fixed temperature; colour observation is the least accurate temperature judgment.", cite: "s4, Knife Steel Nerds magnet test; s9, Breen 1911; s5, NBS Circular 495"}
references:
  s1:
    title: "Steelworker, Volume 1 (NAVEDTRA 14250), November 1996"
    url: "https://everyspec.com/USN/NAVEDTRA/NAVEDTRA_14250_VOLUME-1_NOV1996_18385/"
    type: manual
  s2:
    title: "Wikipedia: Quenching"
    url: "https://en.wikipedia.org/wiki/Quenching"
    type: web
  s4:
    title: "Can You Trust Your Magnet During Heat Treating? - Knife Steel Nerds (Larrin, 2019)"
    url: "https://knifesteelnerds.com/2019/03/18/magnet-heat-treating/"
    type: web
  s5:
    title: "NBS Circular 495 (Rosenberg & Digges, 1950)"
    url: "https://archive.org/details/circularofbureau495rose"
    type: paper
  s6:
    title: "Which Quenching Oil is Best for Knives? - Knife Steel Nerds"
    url: "https://knifesteelnerds.com/2021/07/19/which-quenching-oil-is-best-for-knives/"
    type: web
  s9:
    title: "The Heat Treatment of Tool Steel (Breen, 1911, public domain)"
    url: "https://archive.org/details/heattreatmentto01breagoog"
    type: book
  s12:
    title: "Hamon (swordsmithing) - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Hamon_(swordsmithing)"
    type: web
  s14:
    title: "Sepatoo algkursus - Eesti Maaelumuuseumid"
    url: "https://maaelumuuseumid.ee/stec_event/sepatoo-algkursus/"
    type: web
  s16:
    title: "Axe forging course - Homofaber"
    url: "https://homofaber.com/en/experiences/axe-forging-blj7m1"
    type: web
  s17:
    title: "Knife-making workshop - Homofaber"
    url: "https://homofaber.com/en/experiences/knife-making-workshop-in-estonia-p9ao7l"
    type: web
  s20:
    title: "Propaan - Gasbox"
    url: "https://gasbox.ee/et-ee/tehnilised-gaasid/propaan/"
    type: web
  s21:
    title: "Teras - Telliteras (U10A stock, prices on request)"
    url: "https://telliteras.ee/metalli-muuk/teras"
    type: web
  s22:
    title: "Basic course - Gransfors Bruk"
    url: "https://gransforsbruk.com/en/courses/basic-course"
    type: web
  s23:
    title: "Hanhiniitty blacksmithing courses, VisitFinland"
    url: "https://visitfinland.com/re/activity/hanhiniitty-blacksmithing-33613"
    type: web
  s24:
    title: "Ahjontakurssi - Kianta-Opisto"
    url: "https://huts.fi/koulutus/ahjontakurssi"
    type: web
---

Forge hardening and tempering judges temperature by eye and by magnet: carbon tool steel is heated in a forge to just above the point where it stops attracting a magnet, quenched in water, brine or oil to suit the steel, then tempered by reheating until the oxide colour for the use shows — straw for cutting edges, blue for springs [@s1, Steelworker ch. 2, Basic Heat Treatment pp. 2-3 to 2-8]. Annealing and normalising use the same fire with slow or still-air cooling [@s1, Steelworker ch. 2, Basic Heat Treatment pp. 2-3 to 2-8]. The method suits plain carbon steels; alloy steels need measured temperatures [@s4, Knife Steel Nerds magnet test], and it is one route within [[cap:ws-heat-treatment|heat-treating metals]].

## Hardening: magnet and quench

The magnet test works because steel becomes non-magnetic when it transforms to austenite at the A1 critical point (about 727-731 C for a 1080 carbon steel), not at the Curie point of iron (about 770 C / 1420 F). With rapid forge heating the transformation lags, so the steel can stop attracting the magnet while still below the proper quenching temperature, and in chromium-bearing steels such as 52100 the Curie point is reached first — quenching on the magnet signal alone can leave the part short of maximum hardness [@s4, Knife Steel Nerds magnet test].

Quench in a medium suited to the steel: carbon steels in water or brine, alloy steels in oil. The Steelworker manual gives water at about 65 F (never above 100 F), brine of 7-10 percent salt at 65-100 F, and oil at 80-150 F [@s1, Steelworker ch. 2, p. 2-7 quenching media]. Brine cools faster than water and throws the scale off the steel; water and brine baths should be kept well below 60 F, with ice if the work warms them, while quench oils peak at slightly elevated temperature (100-140 F) [@s5, NBS Circular 495 quenching media]. Commercial quench oils differ measurably — Parks 50 cooled in 7-9 s and Parks AAA in 9-11 s on the 12 mm nickel-ball test — and canola oil was the slowest oil tested [@s6, Knife Steel Nerds quench-oil tests].

Plain-carbon steels are shallow-hardening: their critical cooling rate is so high that they must be quenched in brine or water, intricately shaped sections tend to warp and crack, and areas held by tongs cool more slowly and may not harden [@s2, Quenching].

## Tempering by colour

Tempering reheats the hardened part until the oxide colour for the use appears; the colours progress from pale yellow through straw to blue, and the manual's table maps colours to uses — straw for cutting edges, blue for springs [@s1, Steelworker ch. 2, p. 2-6 and Table 2-3]. The conventional scale for bright steel:

| Oxide colour | Temperature |
| Light straw | 220-230 C |
| Dark straw | 240 C |
| Yellowish-brown | 255 C |
| Reddish-brown | 265 C |
| Purple | 275 C |
| Violet | 285 C |
| Cornflower blue | 295 C |
| Pale blue | 310-315 C |
| Sea green / grey | 330 C |

The scale is from Breen's measurements on bright steel [@s9, Breen 1911 tempering colours]. A colour is a temperature-time history, not a fixed temperature: a 5 g polished specimen at 275 C turned yellow after about 2 minutes and passed through every colour to light blue in about half an hour, and full straw took about 6 minutes at 200 C but only about 3 minutes at 220 C [@s9, Breen 1911 colour timing]. To see the colours clearly, turn the part from side to side and have good lighting; the flame makes the metal appear colder than it actually is. Hand tempering produces the same result as furnace tempering but with a greater possibility for error [@s1, Steelworker ch. 2, p. 2-8 flame hardening].

## Checking the judgment

Where tolerance allows, instruments beat the eye: NBS Circular 495 ranks temperature estimation with thermocouples most accurate (Chromel-Alumel to about 2200 F), then commercial melting-point crayons, pellets and paints (125-1000 F), and observation of the colour of the hot metal as the least accurate method [@s5, NBS Circular 495 temperature estimation]. Differential hardening is a related craft: Japanese swordsmiths coated the spine with clay before water quenching so the edge formed hard martensite (about 58 HRC) while the spine retained softer pearlite (about 40 HRC); a fully exposed edge quenched without clay or tempering becomes far too brittle [@s12, Hamon (swordsmithing)]. Open-fire heating also decarburises the surface, because scale formation in an oxidising fire keeps oxygen at the surface, so austenitise for the shortest time possible [@s9, Breen 1911 heat treatment of tool steel].

## Safety

> **Safety.** Keep water and brine quench baths well below 60 F, adding ice as the work warms them [@s5, NBS Circular 495 quenching media]. To see temper colours clearly, turn the part from side to side and have good lighting [@s1, Steelworker ch. 2, p. 2-8].

## Learning and running costs

Courses bound the labour time: a finished edge tool under guidance takes one full day at Hanhiniitty or 6 hours at the Homofaber knife workshop, while a full axe from stock takes 3 days including lodging at Homofaber or Gransfors [@s23, Hanhiniitty course; @s17, Knife-making workshop; @s16, Axe forging course; @s22, Basic course]. Estonia's Agriculture Museum runs a 7-hour introductory course at 100 EUR with a 3-hour option at 50 EUR [@s14, Course page]; a Finnish one-day knife-forging course starts at 180 EUR and a 4-day traditional knife-making course at 495 EUR [@s23, VisitFinland listing]; a Swedish 3-day basic axe course costs 14390 SEK early-bird, about 1285 EUR [@s22, Course page]; and a Finnish folk-school basics series totals 24 EUR for about 16.5 hours of contact with tools and materials included [@s24, Course page].

Fuel and steel: Estonian propane is 28.61 EUR for a 25 L / 10 kg cylinder (2.86 EUR/kg), so a small forge drawing 0.5-1 kg/h runs about 1.4-2.9 EUR per hour of firing [@s20, Gasbox price list]. Carbon tool steel such as U10A is sold by Estonian merchants, but prices are on request only [@s21, Steel stock list].
