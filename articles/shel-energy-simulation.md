---
technology: shel-energy-simulation
revision: A
date: 2026-12-29
facts:
  use: {text: "Building energy simulation uses software to model a building's heat flows, ventilation and plant over a full year, so designs can be compared before anything is built.", cite: "s1, building performance simulation overview"}
  capacity: {text: "Guided workflows such as OpenStudio-HPXML validate inputs against Schematron and XSD schemas with transparent defaults and run an end-to-end residential simulation in 3-10 seconds.", cite: "s10, OpenStudio-HPXML repository; s11, workflow documentation"}
  dependencies: {text: "Results depend heavily on input assumptions for occupancy, schedules, envelope construction, equipment power and infiltration, and on the weather file; input data quality shifts the predicted output distribution.", cite: "s20, 28-building validation study; s22, weather-file source"}
  limits: {text: "Predicted and measured energy use diverge (the performance gap), and the gap is dominated by input and behavioural quality — operational inputs such as night-time use, seasonality and equipment power density — rather than by the physics of the model.", cite: "s16, discrepancy causes study; s20, 28-building validation study"}
  maintenance: {text: "Defensible results need program validation and calibration: ASHRAE Standard 140/BESTEST provides the validation methodology, and calibration to measured utility bills is the highest-leverage accuracy step, with acceptance criteria such as monthly MBE around 5% and CV(RMSE) below 15% monthly.", cite: "s19, ASHRAE 140 methodology; s18, validation and uncertainty review"}
references:
  s1:
    title: "Building performance simulation - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Building_performance_simulation"
    type: web
  s2:
    title: "EnergyPlus official site: console-based program shipping IDF-Editor, EP-Launch, EP-Compare; DOE does most of its work via the OpenStudio SDK"
    url: "https://energyplus.net/"
    type: web
  s5:
    title: "Unmet Hours #1568: '409 objects could not be translated'; OpenStudio developer: HVAC systems generally not reverse-translated, 'the resulting OSM will NOT prod…"
    url: "https://unmethours.com/question/1568/openstudio-input-file-errors-and-warnings/"
    type: web
  s6:
    title: "Unmet Hours #23524: reference-building IDFs partially import ('Only geometry, constructions, loads, thermal zones, and schedules are supported'); 'OpenStudio c…"
    url: "https://unmethours.com/question/23524/openstudio-is-unable-to-load-energyplus-files/"
    type: web
  s7:
    title: "Unmet Hours #43266: IDF-Editor expects fewer fields than OpenStudio produced; fix = edit Energy+.idd by hand"
    url: "https://staging.unmethours.com/question/43266/error-while-opening-idf-file-from-os-using-energyplus/"
    type: web
  s8:
    title: "Unmet Hours #4734: 'Too many fields' on DOE's own ASHRAE 90.1 prototype (outpatient healthcare) models; manual .idd field extension (~70 added fields) required"
    url: "https://unmethours.com/question/4734/how-do-i-fix-idf-editor-too-many-fields-error/"
    type: web
  s9:
    title: "Ladybug Tools forum #22468: non-specialist hard-stopped by cross-version IDF requiring IDFVersionUpdater they could not find"
    url: "https://discourse.ladybug.tools/t/error-1-the-idf-is-from-energyplus-version-9-5-this-must-be-changed-to-22-2-with-the-idfversionupdater-in-order-to-import-it-with-this-ladybug-tools-installation/22468"
    type: web
  s10:
    title: "OpenStudio-HPXML GitHub: residential EnergyPlus workflow from schema-validated HPXML; Schematron+XSD validation, transparent defaults, 3-10 s runs; used by BEo…"
    url: "https://github.com/NatLabRockies/OpenStudio-HPXML"
    type: web
  s11:
    title: "OpenStudio-HPXML docs: 'standardizes the use of EnergyPlus... to provide a fast and easy to use solution'; skip-validation flag for pre-validated inputs"
    url: "https://openstudio-hpxml.readthedocs.io/en/latest/intro.html"
    type: web
  s12:
    title: "BEopt (NLR): GUI tool evaluating residential designs that 'uses OpenStudio-HPXML to run EnergyPlus'; standards-based assumptions; v3.1.1 beta (2026-05)"
    url: "https://www.nlr.gov/buildings/beopt"
    type: web
  s15:
    title: "Incorporating Uncertainty Analysis into a Building Retrofit Analysis Using OpenStudio and EnergyPlus (RMI/NREL, Zirnhelt et al.)"
    url: "https://rmi.org/app/uploads/2017/04/2014-30_Uncertainty-Analysis-Presentation_IBPSA_Zirnhelt-Final.pdf"
    type: paper
  s16:
    title: "Quantifying the Underlying Causes of a Discrepancy Between Predicted and Measured Energy Use (Frontiers Mech. Eng., 2019)"
    url: "https://www.frontiersin.org/journals/mechanical-engineering/articles/10.3389/fmech.2019.00020/full"
    type: paper
  s18:
    title: "Validation and Uncertainty Characterization for Energy Simulation - DOE BTO Merit Review (Haves/NREL, 2015)"
    url: "https://www.energy.gov/sites/default/files/2016/01/f28/bto_MeritReview_Haves_2015-04-17.pdf"
    type: paper
  s19:
    title: "Model Validation and Testing: The Methodological Foundation of ASHRAE Standard 140 (Judkoff & Neymark, OSTI 942081)"
    url: "https://www.osti.gov/biblio/942081"
    type: paper
  s20:
    title: "Evaluating the impact of data quality on the accuracy of the predicted energy performance... (Ekström et al., Energy & Buildings 2021, 28-building validation)"
    url: "https://www.sciencedirect.com/science/article/pii/S0378778821004898"
    type: paper
  s22:
    title: "Climate.OneBuilding.Org - EPW/DDY/STAT weather-file source"
    url: "https://climate.onebuilding.org"
    type: web
  s23:
    title: "EnergyPlus Weather File (EPW) Data Dictionary (ASHRAE Fundamentals 2009 design conditions in DDY)"
    url: "https://climate.onebuilding.org/papers/EnergyPlus_Weather_File_Format.pdf"
    type: web
  s24:
    title: "EnergyPlus Run Time Analysis (LBNL-1311E), Hong, Buhl, Haves, 2008/2009 - Lawrence Berkeley National Laboratory"
    url: "https://escholarship.org/content/qt36h4m5z0/qt36h4m5z0.pdf"
    type: paper
  s29:
    title: "Reduce EnergyPlus Run Time - Tips and Tricks (EnergyPlus 8.5 official docs; 'by design, a multiple timestep per hour simulation'; 3+ GB RAM recommendation)"
    url: "https://bigladdersoftware.com/epx/docs/8-5/tips-and-tricks-using-energyplus/reduce-energyplus-run-time.html"
    type: web
---

Building energy simulation is software that models a building's heat flows, ventilation and plant over a full year, used to compare designs before building [@s1, building performance simulation overview]. Its history dates to BRIS in 1963 at the Royal Institute of Technology Stockholm, with BLAST, DOE-2, ESP-r, HVACSIM+ and TRNSYS in the early 1970s, and since the 1990s building performance simulation has undergone the transition from a method used mainly for research to a design tool for mainstream industry [@s1, History section and 'Performance-based compliance' section].

## How it works

A simulation engine steps through a weather file — typically an EPW file with design conditions in a DDY file — computing envelope heat flows, ventilation, internal gains and plant operation across the year [@s1, overview; @s22, weather-file source; @s23, EPW data dictionary]. Standard weather files for many locations, with station numbers and typical-year vintage, are published by Climate.OneBuilding.org [@s22, weather-file source]. Engines such as EnergyPlus run as console programs, with most development work done through the OpenStudio SDK [@s2, EnergyPlus site]. A single run is single-threaded — extra cores let you run several models in parallel rather than speed up one run — and run time scales roughly with timestep resolution: the default 15-minute loads timestep is about four times slower than an hourly one [@s24, LBNL run-time analysis; @s29, run-time tips].

## Choosing a workflow

Writing input files by hand means mastering a large free-form text format and an error-discovery loop through the output files before a result can be trusted, and the bundled spreadsheet-style editor fails at version boundaries — even on the US DOE's own reference-building models — pushing users into hand-editing schema files [@s2, EnergyPlus site; @s7, editor field errors; @s8, reference-model field errors]. OpenStudio's reverse translation is deliberately partial: HVAC systems generally are not translated back, so the GUI path authors models from scratch and forward-translates them [@s5, translation forum; @s6, import forum]. Guided paths avoid this: OpenStudio-HPXML validates a single HPXML building description against Schematron and XSD schemas with transparent defaults and runs end-to-end in 3-10 seconds, and it underpins tools such as BEopt [@s10, OpenStudio-HPXML repository; @s11, workflow documentation; @s12, BEopt].

## Performance and accuracy

Predicted and measured energy use diverge — the performance gap — and studies find the gap is dominated by input and behavioural quality: in a calibrated four-building study the large drivers were operational inputs such as night-time use, seasonality and equipment or server power density, while physics-side inputs such as material properties and infiltration were minor [@s16, discrepancy causes study; @s20, 28-building validation study]. A fixed-design study validated against field data from 28 buildings found that input data quality shifts the predicted output distribution [@s20, 28-building validation study].

For a defensible result, validate the program against ASHRAE Standard 140/BESTEST, whose methodology separates prediction differences into algorithmic differences, modelling limitations, coding errors and input errors [@s19, ASHRAE 140 methodology]. Calibrate the model to measured utility bills — the highest-leverage accuracy step — and report retrofit savings as a probability distribution from uncertainty analysis, such as Latin hypercube sampling over thousands of runs, rather than a single point estimate [@s15, retrofit uncertainty analysis; @s18, validation and uncertainty review]. One calibration study used acceptance criteria of monthly MBE around 5% and CV(RMSE) below 15% monthly and 30% hourly [@s18, validation and uncertainty review].

## Limits

Input assumptions for occupancy, schedules, envelope, equipment and infiltration drive the result, so unvalidated assumptions can produce large errors [@s20, 28-building validation study]. Reported failure modes for non-specialists include cross-version hard stops, field-count mismatches in the bundled editor, and silent partial imports of reference-building files — only geometry, constructions, loads, thermal zones and schedules translated — that a non-specialist cannot judge [@s5, translation forum; @s9, cross-version import error].

See also [[cap:shel-building-energy-design|assess building condition and heat and moisture loads]], [[design-energyplus|EnergyPlus whole-building energy simulation]] and [[design-openstudio|OpenStudio building modelling toolkit]].
