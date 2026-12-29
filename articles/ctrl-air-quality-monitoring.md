---
technology: ctrl-air-quality-monitoring
revision: A
date: 2026-12-29
facts:
  use: {text: "Sensors for particulates, carbon dioxide, VOCs, temperature and humidity can be built into devices that measure and display pollutant concentrations and trigger an action such as turning on an exhaust fan or air cleaner when levels exceed a set point.", cite: "s1, Sensor terminology and common uses sections; s2, What types of pollutants ... monitors measure"}
  capacity: {text: "In a regulator field evaluation, three AirGradient Open Air O-1PST units collocated for seven weeks against a Teledyne API T640 FEM gave PM2.5 R-squared of 0.97 at 5-minute averages, mean underestimation of about 18-22%, and 99.7-100% data recovery at about $225 per unit.", cite: "s37, AQ-SPEC Field Evaluation Report F20260301.0"}
  energy: {text: "The solar Open Air Max pairs a 10 W panel with three user-replaceable 18650 batteries (about 10,000 mAh), giving 5-6 days of battery life without sunlight and running on about one hour of direct sunlight per day.", cite: "s20, Open Air Max Manual v3; s21, Open Air Max spec sheet O-M-1PPSTON-CE"}
  maintenance: {text: "The AirGradient ONE maintenance manual specifies replacing the PM sensor every 2 years and the CO2 sensor every 10 years, with the actual required schedule depending on operating environments.", cite: "s33, AirGradient ONE Maintenance Manual (2022)"}
  limits: {text: "In LBNL tests of seven consumer monitors against reference instruments, four responded to most particle sources within a factor of two for the largest PM2.5 sources, three gave no clear signal, and none detected ultrafine-particle sources.", cite: "s6, Evaluating Consumer Indoor Air Quality Monitors section"}
references:
  s1:
    title: "Air Sensor Technology and Indoor Air Quality | US EPA"
    url: "https://www.epa.gov/indoor-air-quality-iaq/air-sensor-technology-and-indoor-air-quality"
    type: web
  s2:
    title: "Low-Cost Air Pollution Monitors and Indoor Air Quality | US EPA"
    url: "https://www.epa.gov/indoor-air-quality-iaq/low-cost-air-pollution-monitors-and-indoor-air-quality"
    type: web
  s3:
    title: "Demand-Controlled Ventilation Using CO2 Sensors - Federal Technology Alert (US DOE FEMP)"
    url: "https://www.govinfo.gov/content/pkg/GOVPUB-E-PURL-LPS99139/pdf/GOVPUB-E-PURL-LPS99139.pdf"
    type: paper
  s4:
    title: "Interpretation IC 62.1-2013-6 of ANSI/ASHRAE Standard 62.1-2013 Ventilation for Acceptable Indoor Air Quality"
    url: "https://www.ashrae.org/File%20Library/Technical%20Resources/Standards%20and%20Guidelines/Standards%20Intepretations/IC_62.1-2013-6.pdf"
    type: standard
  s6:
    title: "Air Quality Sensors - Evaluating Consumer Indoor Air Quality Monitors | Lawrence Berkeley National Laboratory"
    url: "https://indoor.lbl.gov/air-quality-sensors"
    type: web
  s20:
    title: "Open Air Max Manual v3 (5-6 day battery life, 10W panel, recharge in 5-6 h, 1 h/day sunlight)"
    url: "https://www.airgradient.com/documents/manuals/Open_Air_Max_Manual.pdf"
    type: manual
  s21:
    title: "Open Air Max spec sheet O-M-1PPSTON-CE (10W solar panel, ~10,000 mAh 3x18650 user-replaceable battery)"
    url: "https://map-int.airgradient.com/documents/spec-sheets/Spec_Sheet_AirGradient_Open_Air_Max_O-M-1PPSTON-CE.pdf"
    type: manual
  s28:
    title: "15,000 Days of Colocation: What AirGradient Learned About Budget PM2.5 Sensor Accuracy (airquality.am, 2026-04)"
    url: "https://airquality.am/en/blog/2026-04/airgradient-15000-days-sensors"
    type: web
  s33:
    title: "AirGradient ONE Maintenance Manual (2022): PM sensor every 2 yrs, CO2 every 10 yrs, 'may differ due to operating environments'"
    url: "https://www.airgradient.com/documents/Manual%20AirGradient%20ONE%20Maintenance%20Manual%204APR2022.pdf"
    type: manual
  s36:
    title: "AirGradient UNDP Toolkit: Ongoing Project Monitoring (site inspections, remote monitoring, periodic reference calibration for long-term operation)"
    url: "https://www.airgradient.com/professional/cities/undp-toolkit/operating/ongoing-project-monitoring"
    type: web
  s37:
    title: "AQMD (South Coast AQMD, AQ-SPEC) Field Evaluation Report for AirGradient Open Air O-1PST, Report ID F20260301.0, published 2026-03-10 (7-week Rubidoux CA coloc…)"
    url: "https://map-int.airgradient.com/documents/performance-reports/airgradient-outdoor-aq-spec-report.pdf"
    type: paper
---

Indoor air-quality monitors use small sensors to measure particulates, carbon dioxide, VOCs, temperature and humidity, and to show when a space needs ventilation or clean air [@s1, Sensor terminology and common uses sections]. Such sensors have become smaller, less expensive and more widely available, and low-cost monitors are sold for particulate matter, radon, carbon monoxide, carbon dioxide, formaldehyde, VOCs, temperature and humidity [@s2, Introduction; @s2, What types of pollutants ... monitors measure].

## How it works

Many monitors are designed to trigger an action, such as turning on an exhaust fan or an air cleaner, when pollutant concentrations exceed a set level [@s1, Sensor terminology and common uses sections]. Carbon-dioxide sensing is a mature technology: CO2 sensors are offered by all major HVAC equipment and controls companies and are recognized in ASHRAE Standard 62.1, the International Mechanical Code and some state and local building codes [@s3, Executive Summary and About the Technology]. ASHRAE's interpretation of Standard 62.1-2013 confirms provisions for using space CO2 sensors to modulate ventilation air to a zone for demand-controlled ventilation [@s4, Background section]. This technology serves the capability [[cap:ctrl-condition-monitoring|Monitor conditions and raise alarms]]; related monitor records include [[ctrl-halo|HALO air-quality monitor]], [[ctrl-project-aura|Project Aura AQ air-quality station]], [[ctrl-sniffer|Sniffer particulate and environment board]] and [[aq-airgradient|AirGradient ONE and Open Air]].

## Choosing and performance

Performance differs widely between products. In LBNL's evaluation of seven consumer monitors against reference instruments, four responded to most particle sources within a factor of two for the largest PM2.5 sources, three gave no clear signal, and none detected ultrafine-particle sources [@s6, Evaluating Consumer Indoor Air Quality Monitors section]. One manufacturer's science team reported about 15,000 days of PM2.5 colocation across 41 sensors at 14 locations on six continents: raw PMS5003 data overestimated by about 60%, and an EPA correction brought 13 of 14 locations within EPA targets [@s28, 15,000 Days of Colocation: What AirGradient Learned About Budget PM2.5 Sensor Accuracy]. An independent regulator field evaluation of the Open Air O-1PST collocated three units for seven weeks against a Teledyne API T640 FEM and reported PM2.5 R-squared of 0.97 at 5-minute averages, mean underestimation of about 18-22%, and 99.7-100% data recovery [@s37, AQ-SPEC Field Evaluation Report F20260301.0].

## Off-grid power

For sites without mains power, the Open Air Max combines a 10 W solar panel with three user-replaceable 18650 batteries of about 10,000 mAh: a full battery runs the unit for 5-6 days without sunlight, and about one hour of direct sunlight per day is enough to sustain operation, with a second panel recommended for high-latitude, cloudy or shaded sites [@s20, Open Air Max Manual v3; @s21, Open Air Max spec sheet O-M-1PPSTON-CE].

## Hazards and limits

Alerts from low-cost indoor air-quality monitors are not designed to warn of the potential for immediate danger to your health or life [@s2, Does an alert ... indicate the potential for an immediate emergency].

> **Safety.** A low-cost air-quality monitor is not a substitute for a certified carbon-monoxide alarm (UL 2034 / IAS 6-96) or a smoke detector [@s2, Does an alert ... indicate the potential for an immediate emergency].

## Use and maintenance

Sensors drift over time, which is why long-running deployments need periodic calibration against a reference instrument [@s36, AirGradient UNDP Toolkit: Ongoing Project Monitoring]. The AirGradient ONE manual specifies replacing the PM sensor every 2 years and the CO2 sensor every 10 years, noting that the required schedule may differ with operating environments [@s33, AirGradient ONE Maintenance Manual (2022)]. For long-term projects the manufacturer's operations toolkit recommends periodic site inspections, remote dashboard monitoring and periodic reference calibration [@s36, AirGradient UNDP Toolkit: Ongoing Project Monitoring].
