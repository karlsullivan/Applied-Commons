---
technology: food-hydroponics
revision: A
date: 2026-12-29
facts:
  use: {text: "Growing plants in nutrient solution without soil: towers, nutrient film technique (NFT), deep water culture (DWC) and aeroponics.", cite: "s1, Section 2 Soilless Agricultural Systems"}
  energy: {text: "Soilless and vertical setups can consume 250-350 kWh per m2 per year, and commercial hydroponic systems can exceed USD 300,000 initial investment.", cite: "s1, Section 1 Introduction; s1, Section 2"}
  dependencies: {text: "Mineral nutrient salts and electricity for pumps and lights are external dependencies, and the salinity and acidity of the water source must be assessed.", cite: "s4, Key factors for successful hydroponics systems"}
  maintenance: {text: "Systems require strict control of EC (1.5-2.5 mS/cm), pH (5.5-6.5) and dissolved oxygen (>5 mg/L), plus periodic nutrient-solution renewal to prevent contaminant buildup.", cite: "s1, Section 2 Soilless Agricultural Systems; s1, Section 1 Introduction"}
  limits: {text: "Human error in nutrient management or equipment malfunction can cause complete crop loss within a short period, because plants in hydroponics have no soil buffer and depend on continuous solution flow and aeration.", cite: "s4, Key factors for successful hydroponics systems"}
references:
  s1: {title: "Elakrouch et al. 2025: Soilless Agriculture at a Crossroads - Sustainability 18(1):64", url: "https://www.mdpi.com/2071-1050/18/1/64", type: "paper"}
  s2: {title: "Ilic et al. 2022: Lettuce Contamination and Survival of Salmonella Typhimurium and Listeria monocytogenes in Hydroponic Nutrient Film Technique Systems - Foods 11(21):3508", url: "https://pubmed.ncbi.nlm.nih.gov/36360121/", type: "paper"}
  s3: {title: "CDC: 2021 Salmonella Outbreak Linked to BrightFarms Packaged Salad Greens - Investigation Details", url: "https://archive.cdc.gov/www_cdc_gov/salmonella/typhimurium-07-21/details.html", type: "web"}
  s4: {title: "FAO: Growing without soil - Hydroponics fundamentals, pros and cons", url: "https://www.fao.org/plant-production-protection/news-and-events/news/news-detail/growing-without-soil--hydroponics-fundamentals--pros-and-cons/en", type: "web"}
  s5: {title: "Indoor farming company AppHarvest files for bankruptcy (Agriculture Dive, Aug 2023)", url: "https://www.agriculturedive.com/news/appharvest-bankruptcy-indoor-farming-martha-stewart-jd-vance/689039", type: "web"}
  s8: {title: "Handler et al. 2021 - Controlled environment agriculture and containerized food production in northern North America (JAFSCD 10(4))", url: "https://doi.org/10.5304/jafscd.2021.104.001", type: "paper"}
  s10: {title: "Gumisiriza et al. 2022 - A simplified non-greenhouse hydroponic system for small-scale soilless urban vegetable farming (MethodsX 9:101882)", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC9596717/", type: "paper"}
---

Hydroponics grows plants in nutrient solution without soil; towers, NFT, DWC and aeroponics are the main variants [@s1, Section 2 Soilless Agricultural Systems]. It is a route to [[cap:food-soilless-cultivation|growing crops without soil]], and coupled with protected cultivation it enables year-round production even in the most challenging climates [@s4, Introduction].

## How it works

The plants' mineral nutrients are supplied through the nutrient solution rather than soil [@s1, Section 2 Soilless Agricultural Systems]. Because there is no soil buffer, the systems depend on continuous solution flow and aeration: human error in nutrient management or equipment malfunction can lead to complete crop loss within a short period [@s4, Key factors for successful hydroponics systems]. Operation requires strict control of EC (1.5-2.5 mS/cm), pH (5.5-6.5) and dissolved oxygen (>5 mg/L), plus periodic nutrient-solution renewal to prevent contaminant buildup [@s1, Section 2 Soilless Agricultural Systems; @s1, Section 1 Introduction].

## Choosing and performance

Energy and capital cost are the main constraints: soilless and vertical setups can consume 250-350 kWh per m2 per year, and commercial hydroponic systems can exceed USD 300,000 initial investment, with operating costs varying strongly with energy prices [@s1, Section 1 Introduction; @s1, Section 2]. Production density differs sharply by setup — about 5,000,000 heads of lettuce per acre per year in a container farm, versus 1,600,000 in a greenhouse and 50,000 in the field [@s8]. At small scale, a published non-circulating Kratky design for 60 lettuce heads on a three-layer vertical PVC rack cost USD 170.70 per cycle; the same lettuce count in soil potting bags cost less but needed more space and more water [@s10]. In 2023, high operational costs, lower-than-expected yields, supply-chain disruption and plant disease drove Chapter 11 filings by leading vertical-farming operators [@s5, Dive Brief and Dive Insight]. Water quality matters too: hydroponic plants are more sensitive to salts in irrigation water than soil-grown crops, so the salinity and acidity of the source must be assessed, and substrates and soluble fertilizers may need to be imported [@s4, Key factors for successful hydroponics systems].

## Hazards and limits

Human pathogens persist in recirculating systems: Salmonella Typhimurium and Listeria monocytogenes survived commercial NFT systems through the full lettuce production cycle, accumulated in rockwool medium and roots, and transferred to edible leaves at quantifiable levels [@s2, Abstract]. The risk is realized: a 2021 multistate outbreak of Salmonella Typhimurium (31 illnesses, 4 states, 4 hospitalizations) was traced by FDA traceback to packaged salad greens from a greenhouse hydroponic operation in Rochelle, Illinois, and Salmonella was recovered from an indoor grow pond [@s3, Epidemiologic and Traceback Data; @s3, Laboratory Data; @s3, Public Health Actions]. Waste streams can affect groundwater if not managed [@s1, Section 1 Introduction].

## Use and maintenance

Hold EC, pH and dissolved oxygen within their ranges and renew the nutrient solution periodically [@s1, Section 2 Soilless Agricultural Systems]. Plan for the external dependencies — mineral nutrient salts and electricity for pumps and lights [@s4, Key factors for successful hydroponics systems]. Related controllers and modular indoor gardens include [[hydro-openroots|OpenRoots autonomous hydroponics]] and [[hydro-tidegrow|Tidegrow modular indoor garden]].
