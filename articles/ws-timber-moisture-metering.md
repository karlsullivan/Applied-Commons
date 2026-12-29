---
technology: ws-timber-moisture-metering
revision: A
date: 2026-12-29
facts:
  use: {text: "Oven-drying is the reference method; resistance (pin) and dielectric (pinless) meters give rapid readings for sorting lumber and checking wood in buildings.", cite: "s1, p. 13-2, Oven-Drying Method and Electrical Method"}
  capacity: {text: "Resistance meters reliably measure about 6-30% moisture content and dielectric meters about 4-30%; above fibre saturation (about 30%) readings are only qualitative.", cite: "s1, p. 13-2, Electrical Method"}
  dependencies: {text: "Electric meter readings must be corrected for species and temperature: conductance roughly doubles per 10°C rise, and newer dielectric meters need a specific-gravity setting.", cite: "s2, Accuracy of Moisture Meters; s1, p. 13-2, Electrical Method"}
  maintenance: {text: "Check digital meters against electronic check boxes simulating three moisture levels; a meter passes within ±0.3% of the marked value.", cite: "s8, Verus Model II Moisture Meter Instructions; s9, Validating Moisture Meter Calibration (ASTM D4444)"}
  limits: {text: "Avoid wet surfaces; a surface reading can misrepresent a board that is still wet in the core.", cite: "s1, p. 13-2, Electrical Method; s2, Specimen Characteristics"}
references:
  s1:
    title: "Wood Handbook (FPL-GTR-282) Chapter 13 (Bergman 2021)"
    url: "https://research.fs.usda.gov/download/treesearch/62261.pdf"
    type: book
  s2:
    title: "Electric Moisture Meters for Wood (FPL-GTR-6, W. L. James)"
    url: "https://research.fs.usda.gov/download/treesearch/9823.pdf"
    type: manual
  s3:
    title: "Moisture Meters and Frozen Wood"
    url: "https://www.woodweb.com/knowledge_base/Moisture_Meters_and_Frozen_Wood.html"
    type: web
  s4:
    title: "Moisture Meters: Correcting for Temperature"
    url: "https://www.woodweb.com/knowledge_base/Moisture_Meters_Correcting_for_Temperature.html"
    type: web
  s5:
    title: "Methods of Moisture Content Measurement in the Lumber and Furniture Industries"
    url: "https://sites.cnr.ncsu.edu/wpe/publications/methods-of-moisture-content-measurement-in-the-lumber-and-furniture-industries/"
    type: web
  s6:
    title: "Temperature Impact on Moisture Readings (Delmhorst)"
    url: "https://www.delmhorst.com/blog/temperature-impact-moisture-readings"
    type: web
  s7:
    title: "Delmhorst Correction Tables (species and temperature)"
    url: "https://www.delmhorst.com/correction-tables"
    type: web
  s8:
    title: "Verus Model II Moisture Meter Instructions (check-box calibration procedure)"
    url: "https://verus.co.uk/admin/resources/verus-model-ii-instructions-2007b.pdf"
    type: manual
  s9:
    title: "Validating Moisture Meter Calibration (ASTM D4444)"
    url: "https://www.wagnermeters.com/moisture-meters/wood-info/validating-moisture-meter-calibration/"
    type: web
  s10:
    title: "Temperature and Wood Moisture Measurement"
    url: "https://www.wagnermeters.com/moisture-meters/wood-info/temperature-wood-moisture-measurement/"
    type: web
  s11:
    title: "The Accuracy of Moisture Testing with Pin and Pinless Meters"
    url: "https://hardwoodfloorsmag.com/2023-12-15/the-accuracy-of-moisture-testing-with-pin-and-pinless-meters/"
    type: web
  s12:
    title: "How to Measure Wood Moisture Content"
    url: "https://woodworkscience.com/measure-wood-moisture-content/"
    type: web
---

Moisture content is measured before timber is used or graded, either by oven-drying a sample - the reference method - or with a resistance (pin) or dielectric (pinless) electric meter corrected for species and temperature [@s1, p. 13-2, Oven-Drying Method and Electrical Method]. Electric meters suit rapid sorting of lumber and checking wood already installed in a building [@s1, p. 13-2, Electrical Method].

## How it works

Oven-drying (ASTM D4442 Method A) has been the most universally accepted method for determining moisture content: the sample is dried at 101-105°C to constant weight [@s1, p. 13-2, Oven-Drying Method]. At household scale this needs only a ventilated oven at 102-105°C and a balance readable to 0.1 g for small sections [@s5, Methods of Moisture Content Measurement in the Lumber and Furniture Industries]. Electric meters come in two types: conductance (resistance, pin) meters and capacitance or power-loss (dielectric, pinless) meters. Both need correction for species and temperature; for conductance meters the temperature correction is about 0.5% per 5.6°C, and newer dielectric meters instead need a specific-gravity (species) setting [@s1, p. 13-2, Electrical Method; @s2, Accuracy of Moisture Meters].

## Choosing and performance

Resistance meters reliably measure roughly 6-30% moisture content and dielectric meters roughly 4-30%; above the fibre saturation point (about 30%) readings are only qualitative, and precision decreases near the range limits [@s1, p. 13-2, Electrical Method; @s9, Validating Moisture Meter Calibration (ASTM D4444)]. Quality pin meters hold about ±1% MC over 7-25% MC and pinless meters about ±1% over 4.5-25%, with accuracy degrading below about 7% MC for pins (where resistance rises exponentially) and above 25-30% for both types [@s11, The Accuracy of Moisture Testing with Pin and Pinless Meters]. Species differences among domestic woods are small enough that one meter calibrated to the dominant local species is adequate for sorting: most species read within 1.5% MC of a Douglas-fir calibration at 8% MC and within 3% at 16% [@s5, Methods of Moisture Content Measurement in the Lumber and Furniture Industries]. Even so, the species setting materially changes readings on the same timber, so correction tables and a specific-gravity setting should be used where available [@s7, Delmhorst Correction Tables; @s1, p. 13-2, Electrical Method].

## Cold climate and field use

Pin meters are calibrated at about 21°C (70°F) and read roughly 1% MC low for each 20°F they are below that, while pinless meters need no temperature correction across their service range [@s6, Temperature Impact on Moisture Readings; @s5, Methods of Moisture Content Measurement in the Lumber and Furniture Industries; @s4, Moisture Meters: Correcting for Temperature]. The dominant cold-weather error for pinless meters is instead condensation: moving cold wood or a cold meter into a warm humid room causes surface moisture that reads falsely high, so measure in place or let the meter acclimatise rather than the wood [@s4, Moisture Meters: Correcting for Temperature; @s3, Moisture Meters and Frozen Wood]. Frozen wood can still be metered: below the fibre saturation point the water is bound water and cannot freeze, and wood below about 15% MC can be measured with minimal temperature concern [@s3, Moisture Meters and Frozen Wood; @s10, Temperature and Wood Moisture Measurement]. Drive pins parallel to the grain - across-grain readings run 1-2% low - and use pinless meters at a penetration of about half the member thickness, not on end grain [@s5, Methods of Moisture Content Measurement in the Lumber and Furniture Industries].

## Hazards and limits

Surface moisture such as rain or dew forms a high-conductance layer that gives excessively high readings on meters of any type [@s2, Specimen Characteristics]. A board can be wet in the core while the surface reads dry: dielectric readings are dominated by surface layers, and an uninsulated pin reads the wettest point along its length, so use insulated-shank electrodes or a depth-based procedure [@s1, p. 13-2, Electrical Method; @s2, Electric Moisture Meters for Wood]. Oven-drying can overstate moisture content in woods with volatile extractives and in chemically treated or impregnated wood; the distillation method may then be more accurate [@s2, Electric Moisture Meters for Wood; @s1, p. 13-2, Oven-Drying Method]. A single reading does not represent a stack: moisture varies from piece to piece and from point to point, so an accurate lot average needs multiple readings from a stratified random sample [@s2, Adequacy of Sample].

## Use and maintenance

Check digital meters against electronic check boxes that simulate three moisture levels, which are preferred over maintaining wood specimens; a digital meter passes if it reads within ±0.3% of the marked value, and out-of-calibration meters generally need factory recalibration [@s8, Verus Model II Moisture Meter Instructions; @s9, Validating Moisture Meter Calibration (ASTM D4444)]. Clean corroded pins with emery cloth or replace them [@s12, How to Measure Wood Moisture Content]. For longer-term drying of stock, see [[timber-air-drying|air drying in stickered stacks under a roof]]; moisture acceptance supports the [[cap:ws-materials-quality|inspect and accept materials and parts]] capability.
