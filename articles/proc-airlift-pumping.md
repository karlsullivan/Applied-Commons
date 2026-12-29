---
technology: proc-airlift-pumping
revision: A
date: 2026-12-29
facts:
  use: {text: "Air injected at the foot of a vertical pipe lifts water a short height, circulating a tank or system; water movement is the primary function and gas transfer the supplement.", cite: "s2, Abstract"}
  capacity: {text: "In the qualifying trial, a 5.08 cm (2 in) diameter airlift with 91.44 cm (36 in) submergence and a 15.24 cm (6 in) lift was tested over 28-142 L/min (1-5 scfm) of air injection.", cite: "s2, Abstract"}
  energy: {text: "The standard aeration efficiency of the tested airlift fell from over 2 to less than 0.5 kg O2 per kWh as air injection rose from 1 to 7 scfm, although the standard oxygen transfer rate increased with air injection.", cite: "s3, Abstract"}
  dependencies: {text: "Flow depends on the ratio of submergence to lift: air must generally be injected at least as deep below the water surface as the water is to be lifted.", cite: "s4, Use section"}
  limits: {text: "Open-water aeration transfers oxygen more energy-efficiently than airlift aeration: in the Loyless and Malone trial the airlifts transferred oxygen at only one-fifth to one-half the rate of comparably operated open-water aeration.", cite: "s2, Conclusions"}
references:
  s1: {title: "An experimental analysis of two phase flow for air lift pump design (Awari, Ardhapurkar & Wakde, WIT Press, 2004)", url: "https://www.witpress.com/Secure/elibrary/papers/AFM04/AFM04027FU.pdf", type: "paper"}
  s2: {title: "Evaluation of air-lift pump capabilities for water delivery, aeration, and degasification for application to recirculating aquaculture systems (Loyless & Malone, Aquacultural Engineering 18(2):117-13…", url: "https://www.sciencedirect.com/science/article/pii/S0144860998000259", type: "paper"}
  s3: {title: "A Feasibility Study of Using Air-lift Pumps for Aeration, Degasification, and Water Movement in a Recirculating Aquaculture System (Loyless, LSU, 1995)", url: "https://repository.lsu.edu/gradschool_disstheses/8311/", type: "paper"}
  s4: {title: "Airlift pump (Wikipedia)", url: "https://en.wikipedia.org/wiki/Airlift_pump", type: "web"}
  s5: {title: "A New Method of Selecting the Airlift Pump Optimum Efficiency at Low Submergence Ratios with the Use of Image Analysis (Energies 12(4):735, 2019)", url: "https://www.mdpi.com/1996-1073/12/4/735", type: "paper"}
---

An airlift pump has no moving parts in the riser: compressed air introduced near the lower end of a partially submerged pipe forms an air-water mixture whose density is much less than that of the surrounding liquid, which displaces it up the rising main [@s1, section 1 Introduction]. It moves water a short height while adding oxygen and stripping carbon dioxide — water movement the primary function, gas transfer the supplement — serving [[cap:proc-aeration|aeration and gas transfer]] in tanks and recirculating systems [@s2, Abstract].

## How it works

The injected air lightens the column, and the surrounding denser liquid pushes the mixture up the rising main — there are no moving parts in the riser [@s1, section 1 Introduction]. Flow depends on the ratio of submergence to lift: air must generally be injected at least as deep below the water surface as the water is to be lifted, and flow falls as the lift height grows relative to the submergence [@s4, Use section]. Airlift pumps operating at low submergence ratios are particularly vulnerable to unstable two-phase flow, and the gas distributor type must be fixed at the design stage [@s5, sections 1 and 5].

## Choosing and performance

In the Loyless and Malone trial, a 5.08 cm (2 in) diameter airlift with 91.44 cm (36 in) submergence and a 15.24 cm (6 in) lift was tested over 28-142 L/min (1-5 scfm) of air injection; water flow was a function of submergence depth, lift height and air injection rate [@s2, Abstract]. An airlift's water-delivery capacity at low head is significantly above its gas-exchange capacity, so choose an airlift to move water with aeration and degasification counted as a supplement, and open-water aeration where oxygen transfer is the goal [@s2, Abstract]. Open-water aeration transfers oxygen more energy-efficiently: the trial's airlifts transferred oxygen at only one-fifth to one-half the rate of comparably operated open-water aeration systems [@s2, Conclusions]. The standard aeration efficiency of the tested airlift fell from over 2 to less than 0.5 kg O2 per kWh as air injection rose from 1 to 7 scfm, although the standard oxygen transfer rate increased with air injection [@s3, Abstract].

## Hazards and limits

If the lift height is too great for the submergence, flow collapses [@s4, Use section]. Relying on the airlift for oxygen when it cannot meet demand is a failure mode to avoid, because its gas-exchange capacity is well below its water-delivery capacity [@s2, Abstract]. Since the lift is produced entirely by injected air, a blower failure stops both the water movement and the gas transfer [@s1, section 1 Introduction].

## Use and maintenance

Size the submergence to at least the lift height and keep the lift short relative to the submergence [@s4, Use section]. Fix the gas distributor at the design stage, because low-submergence operation is prone to unstable two-phase flow [@s5, sections 1 and 5]. Where oxygen transfer is the goal rather than water movement, choose open-water aeration instead of an airlift [@s2, Conclusions].
