---
technology: timber-forest-inventory
revision: A
date: 2026-12-29
facts:
  use: {text: "Plot measurements of species, diameter, height and regeneration are kept in survey software and projected with growth models to set a sustainable cut.", cite: "s1, General Information and Choice of Inventory Methods"}
  capacity: {text: "Low-intensity inventory minima rise with tract size: 3 plots for stands of 10 acres or less, 6 for 11-20 acres, 10 for 21-40 acres, 15 for 41-150 acres, then 1 plot per 10 acres; cruise manuals target a sampling error of +/-10% at the 68% confidence limit with 8-10 stems per plot.", cite: "s1, Choice of Inventory Methods; s8, Timber Cruise Manual"}
  dependencies: {text: "Field measurement needs calipers or a diameter tape and a height measure (for example the Haglof Vertex V-360 hypsometer); Finnish retail prices include a 2 m diameter tape at 18.00 EUR and Haglof calipers from 40.20 EUR.", cite: "s19, Measuring instruments price list; s20, Haglof Vertex V-360 height meter"}
  maintenance: {text: "An inventory is a recurring asset: management plans should be reviewed and updated every 10 years, and national programs remeasure permanent plots on 5-10 year cycles.", cite: "s1, Forest management plan review; s2, FIA program background"}
  limits: {text: "Errors propagate into the cut: field and QA crews disagreed on volume by 5.3% on average; growth simulators showed a general RMSE of 20 to 140 percent of trees per acre, with 30-year worst cases of about 101 to 150 percent in even-aged Appalachian hardwoods.", cite: "s6, Yanai et al. 2023; s9, Brooks and Miller GTR-P-78"}
references:
  s1:
    title: "Forestry Inventory Methods, NRCS Technical Note 190-FOR-1 (July 2018)"
    url: "https://directives.nrcs.usda.gov/sites/default/files2/1719592953/Forestry%20190-1%2C%20Forestry%20Inventory%20Methods.pdf"
    type: manual
  s2:
    title: "Forest Inventory and Analysis | US Forest Service Research and Development"
    url: "https://research.fs.usda.gov/programs/fia"
    type: web
  s4:
    title: "UAMont Cost of Forestry Practices in the West Gulf Coast Plain Region (2023 survey)"
    url: "https://www.uamont.edu/academics/CFANR/forestbusiness/CostForestryPractices20240709.pdf"
    type: web
  s5:
    title: "FIA National Core Field Guide v9.3 (September 2023)"
    url: "https://research.fs.usda.gov/sites/default/files/2024-02/wo-v9-3_sep2023_fg_nfi_natl.pdf"
    type: manual
  s6:
    title: "Yanai et al. 2023: Measurement uncertainty in a national forest inventory: results from the northern region of the USA (Can. J. For. Res. 53:163-177)"
    url: "https://www.esf.edu/srm/yanai/documents/Yanai_et_al_CJFR_2023.pdf"
    type: paper
  s7:
    title: "USFS FSH 2409.12-10 Principles of Measuring Trees (2024 amendment)"
    url: "https://www.usda.gov/sites/default/files/guidance-documents/ForestService.Handbook%202409.12%2010%20Principles%20of%20Measuring%20Trees.pdf"
    type: manual
  s8:
    title: "Florida DOF Timber Cruise Manual / TCTA appraisal guidelines (rev 2017)"
    url: "https://floridadep.gov/sites/default/files/Timber%20Cruise%20Manual.pdf"
    type: manual
  s9:
    title: "Brooks & Miller: Evaluation of three growth and yield simulators for even-aged Appalachian hardwoods (GTR-P-78)"
    url: "https://www.nrs.fs.usda.gov/pubs/gtr/gtr-p-78papers/03brooksp78.pdf"
    type: paper
  s10:
    title: "Gulci et al. 2023: Measuring tree diameter using a LiDAR-equipped smartphone (Environ Monit Assess 195:678)"
    url: "https://link.springer.com/article/10.1007/s10661-023-11366-8"
    type: paper
  s11:
    title: "Sveaskog Forvaltning 2021: Evaluation of Arboreal Forest with LiDAR (client report, vendor-hosted)"
    url: "https://arboreal.se/files/Sveaskogs_evaluation_of_Arboreal_Forest.pdf"
    type: paper
  s12:
    title: "USDA Farmers' Bulletin 715: Measuring and Marketing Woodlot Products (Mattoon & Barrows, 1916, public domain)"
    url: "https://archive.org/details/CAT87202498"
    type: manual
  s13:
    title: "Metsa inventeerimise ja pusimetsakava toetus - Erametsakeskus"
    url: "https://www.eramets.ee/toetused/metsa-inventeerimise-toetus"
    type: web
  s15:
    title: "Metsa inventeerimine ja metsamajandamiskava"
    url: "https://metsauhistu.ee/metsa-inventeerimine-ja-metsamajandamiskava"
    type: web
  s16:
    title: "Hinnasto - Metsapalvelu Mustonen"
    url: "https://metsapalvelumustonen.fi/hinnasto"
    type: web
  s17:
    title: "Hinnasto - Metsä Nieminen"
    url: "https://www.metsanieminen.fi/hinnasto"
    type: web
  s18:
    title: "Hinnat - Metsä-Aikio"
    url: "https://www.metsa-aikio.net/etusivu/mets%CC%83palvelut/hinnat-mets%CC%83palvelut"
    type: web
  s19:
    title: "Mittaus - Uittokalusto"
    url: "https://www.uittokalusto.fi/collections/mittaus"
    type: web
  s20:
    title: "Haglof Vertex V-360 korkeusmittari"
    url: "https://www.uittokalusto.fi/products/haglof-vertex-v-360-korkeusmittari"
    type: web
  s26:
    title: "Open Foris Collect official product page — export options + deprecation/migration note"
    url: "https://www.openforis.org/collect"
    type: web
  s55:
    title: "openforis/collect README: standalone mode with no internet connection, controlled QA workflow (data entry/cleansing/analysis), XML/CSV/DB export, multilingual,…"
    url: "https://raw.githubusercontent.com/openforis/collect/master/README.md"
    type: web
---

Forest inventory and growth modelling turns a woodland into a sustainable cut: plots are measured for species, diameter, height and regeneration, the data are kept in survey software, and growth models project the stand forward to set a felling plan within sustainable yield [@s1, General Information and Choice of Inventory Methods]. It belongs to [[cap:timber-supply|assessing woodland and setting a sustainable cut]].

## Plots and sampling

Standard plot methods include point (variable-radius) sampling, fixed plots, strip and crop-tree methods [@s1, Choice of Inventory Methods]. Minimum plot counts for low-intensity inventory are set by tract size: 3 plots for stands of 10 acres or less, 6 for 11-20 acres, 10 for 21-40 acres, 15 for 41-150 acres, and 1 plot per 10 acres above 150 acres, with more plots needed as variability increases [@s1, Choice of Inventory Methods]. Cruise manuals instead size the effort to a precision target: enough plots to achieve a sampling error of +/-10% at the 68% confidence limit in each species and age stratum, capped at one plot per acre, with plot sizes chosen to produce 8-10 stems per plot [@s8, Timber Cruise Manual]. For a small woodlot the older guidance is to estimate every tree separately unless the holding is large [@s12, Measuring and Marketing Woodlot Products].

## Measuring trees

Diameter is the key measurement: the Forest Service handbook requires tree diameters to the nearest 10th of an inch, with calipers as the reference instrument and a diameter tape or the half-diameter (chord-doubled) method as fallbacks; real surveys sometimes relax to 1- or 2-inch classes, trading precision for speed [@s7, Principles of Measuring Trees]. Field conditions degrade the readings: the national field guide has crews record snow depth to the nearest 0.1 foot and flags seedling counts and total lengths as reduced-reliability under snow [@s5, FIA National Core Field Guide]. Low-cost options are improving but stay plot-level: a smartphone LiDAR study measured tree diameter with MAE 1.56 cm and RMSE 2.33 cm over 105 trees [@s10, Environmental Monitoring and Assessment], and a Swedish field evaluation of a LiDAR phone app reported MAE 4.1% against calipers [@s11, Sveaskog evaluation].

## Growth projection and the cut

Growth models project the measured stand forward, but simulators disagree widely at small even-aged scale: in a comparison on 125 permanent remeasured Appalachian plots, average prediction error (RMSE) generally ranged from 20 to 140 percent of actual trees per acre and 2 to 65 percent of basal area, with 30-year trees-per-acre RMSE of 101 to 150 percent in the reported cases [@s9, GTR-P-78 simulation evaluation]. The USDA Forest Vegetation Simulator is one of the models compared [[forest-usda-fvs|USDA Forest Vegetation Simulator]] [@s9, GTR-P-78 simulation evaluation]. Field uncertainty also propagates: a national inventory quality study across 2,790 plots and 51,740 trees found only 37.8% of volume estimates in perfect agreement between field and QA crews, with a 5.3% mean relative disagreement, largest for judgment-based variables such as tree class and decay class [@s6, Canadian Journal of Forest Research].

Permanent plots are remeasured on 5-10 year cycles in national programs, and management plans should be reviewed and updated every 10 years, so re-inventory on the same plots is what makes the growth projection measurable instead of assumed [@s2, FIA program background; @s1, Forest management plan review].

## Data handling

Plot data are kept in survey software such as [[forest-open-foris-collect|Open Foris Collect]], which can run standalone with no internet connection and exports data as XML or CSV [@s55, Collect README]; development of the package is in maintenance mode and new survey development is steered to its successor Arena [@s26, Collect product page].

## Cost

Professional help is priced per hectare or per acre: a 2023 survey of consulting foresters in the US West Gulf Coast Plain gives forest management plan preparation averaging $550 for 40 acres plus $7 per additional acre, ranging from $3 to $25 per acre by state [@s4, Cost of Forestry Practices survey]. Estonian owners can claim a state subsidy of up to 10 EUR/ha for inventory alone, 15 EUR/ha with a permanent forest management plan and 20 EUR/ha with inventory plus management and tending plans, with a 0-50% own cost share [@s13, Estonian forest centre subsidy page]; a management plan averages 20 EUR/ha including tax, is valid for 10 years and is required for private owners with more than 5 ha of forest [@s15, Forest management plan service]. Finnish plan services charge from 18 EUR/ha plus a 150 EUR base fee [@s16, Price list] to 380 EUR for a 0-10 ha property plus 8 EUR/ha above 10 ha [@s17, Price list], or 300-500 EUR total for a 0-25 ha property [@s18, Price list]. Instruments are modest beside the service: diameter tapes from 18.00 EUR, calipers from 40.20 EUR and a clip-on clinometer about 599 EUR [@s19, Measuring instruments price list].

## Limits

No single percent-accuracy figure exists for a do-it-yourself inventory of a small woodlot; the honest statement is component by component — plot minima, stems per plot, measurement precision and growth-projection error each carry their own uncertainty [@s1, Choice of Inventory Methods; @s8, Timber Cruise Manual; @s9, GTR-P-78 simulation evaluation].
