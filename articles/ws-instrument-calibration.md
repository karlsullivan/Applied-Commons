---
technology: ws-instrument-calibration
revision: A
date: 2026-12-29
facts:
  use: {text: "ISO/IEC 17025 sets competence, impartiality and consistent-operation requirements for testing and calibration laboratories worldwide.", cite: "s3, ISO catalogue page, 'What is ISO/IEC 17025?' section"}
  capacity: {text: "Under ANSI/NCSL Z540-1 the collective uncertainty of the measurement standards shall not exceed 25% of the acceptable tolerance (a 4:1 test uncertainty ratio), unless documented measurement assurance or documented approval is used.", cite: "s1, ANSI/NCSL Z540-1 requirements discussion"}
  dependencies: {text: "Dimensional measurement references 20 °C (68 °F); steel expands about 11.5x10-6/°C, so deviation from 20 °C produces systematic dimensional error in a 100 mm gauge block.", cite: "s2, Thermal-expansion discussion"}
  maintenance: {text: "Food thermometers can be field-checked with the ice-point method at 0 °C and must read within ±1 °C under the FDA Food Code.", cite: "s6, K-State thermometer calibration guide; s7, Wisconsin DATCP infographic; s8, ice point and Food Code discussion"}
  limits: {text: "Resistance (pin) moisture measurement becomes unreliable below roughly 7% moisture content.", cite: "s10, Verifying moisture meters' accuracy"}
references:
  s1: {title: "ANSI Z540-1 | NSCL Z540 Calibration | ANAB Blog", url: "https://blog.ansi.org/anab/ansi-z540-1/", type: web}
  s2: {title: "The Gauge Block Handbook, NIST Monograph 180 (Doiron & Beers)", url: "https://www.nist.gov/calibrations/upload/mono180.pdf", type: book}
  s3: {title: "ISO/IEC 17025:2017 - General requirements for the competence of testing and calibration laboratories", url: "https://www.iso.org/standard/66912.html", type: standard}
  s4: {title: "Verus Model II Moisture Meter Instructions (check-box calibration procedure)", url: "https://verus.co.uk/admin/resources/verus-model-ii-instructions-2007b.pdf", type: manual}
  s6: {title: "K-State Thermometer Calibration Guide (Flores & Boyle)", url: "https://www.asi.k-state.edu/doc/meat-science/thermometer-calibration-guide-2.pdf", type: manual}
  s7: {title: "Calibrating a Thermometer (Wisconsin DATCP infographic)", url: "https://datcp.wi.gov/Documents2/ThermCalibrationInfographic.pdf", type: web}
  s8: {title: "How to Calibrate a Thermometer (ice point and FDA Food Code +/-1 C discussion)", url: "https://www.plumsense.com/how-to-calibrate-a-thermometer/", type: web}
  s9: {title: "USDA AMS Directive 9180.61: Official Moisture Calibrations for UGMA Meters", url: "https://www.ams.usda.gov/sites/default/files/media/FGIS9180_61.pdf", type: standard}
  s10: {title: "Verifying moisture meters' accuracy (Gene Wengert, Univ. of Wisconsin)", url: "https://www.woodweb.com/knowledge_base/Verifying_moisture_meters_accuracy.html", type: web}
  s11: {title: "Electrical Moisture Meters for Wood (USDA FPL, James 1958; public domain)", url: "https://archive.org/details/nfsl_2_406425", type: paper}
  s12: {title: "How Temperature Can Impact Moisture Readings (Delmhorst)", url: "https://delmhorst.com/blog/temperature-impact-moisture-readings", type: web}
  s13: {title: "Delmhorst SCB-1 Calibration Check block (pass criteria 18.0 +/-1.0 wood scale, 51 +/-2.0 reference)", url: "https://moldcareer.com/store/1/38/3487/Delmhorst-SCB-1-Calibration-Check", type: web}
  s14: {title: "4 Methods of Scale Calibration (Rice Lake Weighing Systems, incl. NIST HB44 12.5% rule)", url: "https://www.ricelake.com/resources/articles/4-methods-of-scale-calibration", type: web}
  s15: {title: "How to Test Kitchen Scale Accuracy at Home (coin reference weights and tolerances)", url: "https://thecountertopcook.com/how-to-test-kitchen-scale-accuracy/", type: web}
---

Instrument calibration compares a thermometer, pressure gauge, balance, flow meter or electrical meter against a reference of known accuracy at set intervals; the error is recorded and the instrument adjusted, marked or withdrawn. Laboratories formalise this practice under ISO/IEC 17025, which sets competence, impartiality and consistent-operation requirements for testing and calibration laboratories [@s3, ISO catalogue page, 'What is ISO/IEC 17025?' section]. At household and small-workshop scale the same idea works with cheap physical references, and it underpins the [[cap:ws-metrology|measurement of dimensions and physical quantities against specifications]] capability.

## How it works

A calibration establishes the error of an instrument against a reference standard, and the uncertainty of that reference matters: under ANSI/NCSL Z540-1 the collective uncertainty of the measurement standards shall not exceed 25% of the acceptable tolerance — a 4:1 test uncertainty ratio — unless documented measurement assurance or documented approval is used [@s1, ANSI/NCSL Z540-1 requirements discussion]. Dimensional references are held at 20 °C (68 °F): gauge-block steel has an expansion coefficient of about 11.5x10-6/°C, so deviation from 20 °C produces systematic dimensional error in a 100 mm gauge block [@s2, Thermal-expansion discussion].

## Field checks

Several common instruments can be checked without a laboratory. Food thermometers use the ice-point method: a slurry of crushed ice and water holds a stable 0 °C reference; digital units are adjusted with a calibration screw or reset button, and dial thermometers by holding the hex nut with a wrench while rotating the dial. Extension guidance and a regulator infographic both prescribe this check, and the FDA Food Code requires food thermometers to read within ±1 °C [@s6, K-State calibration guide; @s7, DATCP infographic; @s8, ice point and Food Code discussion]. Wood moisture meters have documented field checks with published pass criteria: the Verus Model II check-box calibrator simulates three moisture levels, with the meter under test required to read within ±0.3% on digital displays, and the Delmhorst SCB-1 block must read 18.0 ±1.0 on the wood scale and 51 ±2.0 on the reference scale [@s4, Verus Model II instructions; @s13, SCB-1 pass criteria]. For grain moisture meters, USDA AMS Directive 9180.61 sets the official calibration procedure [@s9, Directive 9180.61].

## Choosing references

Kitchen and workshop scales can be verified against known masses at almost no cost: US coins serve as free reference weights (nickel 5.000 g, penny 2.500 g, quarter 5.670 g), with a low-end single-coin check, a stacked check near 50 g for linearity, and a repeatability check within one display increment [@s15, coin reference weights and tolerances]. NIST Handbook 44 guidance, as summarised by Rice Lake Weighing Systems, is to use calibration weights of at least 12.5% of scale capacity [@s14, NIST HB44 12.5% rule].

## Hazards and limits

Temperature is a systematic error source, not a small detail: dimensional measurement references 20 °C, and deviation introduces error proportional to the expansion coefficient of the standard [@s2, Thermal-expansion discussion]. Pin-type moisture meters are resistance-based and calibrated at about 21 °C (70 °F); cold wood is a poorer conductor, so cold workpieces read slightly low, and a correction of about +1% moisture content per 10 °C below the calibration range is documented [@s12, temperature impact guidance; @s11, USDA FPL moisture meter bulletin]. Resistance-based measurement also becomes unreliable below roughly 7% moisture content; an independent cross-check is the oven-dry wafer test — weigh a sample, oven-dry it, and reweigh [@s10, Verifying moisture meters' accuracy].

> **Safety.** Calibration is distinct from verification and from adjustment: a calibration record does not by itself confirm that specification requirements are met. An instrument exposed to shock, vibration or physical damage needs recalibration irrespective of the elapsed interval, and a traceable calibration is not fit for purpose unless its uncertainty is small enough for the intended measurement.

## Use and maintenance

Routine checks are short and are recorded against the pass criteria above: an ice-point check on a thermometer [@s6, K-State calibration guide], a coin check on a scale [@s15, coin reference weights], or a check-block reading on a moisture meter [@s13, SCB-1 pass criteria]. An instrument that fails is adjusted if it is designed for adjustment, marked, or withdrawn from service. Reference standards themselves must be kept in calibration so that the measurement chain stays valid.
