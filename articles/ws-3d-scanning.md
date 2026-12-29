---
technology: ws-3d-scanning
revision: A
date: 2026-12-29
facts:
  capacity: {text: "Consumer structured-light scanners achieve about 0.1-0.3 mm single-frame precision by their makers' specifications.", cite: "s10, Revopoint Pop specs and review"}
  dependencies: {text: "Artec scanners have a documented operating range of +15-35 degrees C, non-condensing.", cite: "s2, Operating conditions for Artec 3D scanners"}
  limits: {text: "Optical scanners fail on glossy, transparent and dark-absorbing surfaces; matting spray is the standard fix but adds 10-20 µm of dimensional error if applied heavily.", cite: "s13, Scanning Reflective & Dark Surfaces"}
  maintenance: {text: "Allow a 10-15 minute warm-up before precision scanning and recalibrate after transport or a significant temperature change; factory recalibration is recommended every 1-2 years.", cite: "s4, General Recommendations for Maintenance and Calibration Service"}
references:
  s1: {title: "Photogrammetry | Britannica", url: "https://www.britannica.com/science/photogrammetry", type: web}
  s2: {title: "Operating conditions for Artec 3D scanners", url: "https://support.artec3d.com/hc/en-us/articles/207741015-Operating-conditions-for-Artec-3D-scanners", type: web}
  s4: {title: "General Recommendations for Maintenance and Calibration Service for Artec 3D Scanners", url: "https://support.artec3d.com/hc/en-us/articles/4404918845714-General-Recommendations-for-Maintenance-and-Calibration-Service-for-Artec-3D-Scanners", type: web}
  s5: {title: "Safety Information for the FARO Laser Scanner", url: "https://knowledge.faro.com/Hardware/Focus/Focus/Safety_Information_for_the_FARO_Laser_Scanner", type: web}
  s8: {title: "Comparative Evaluation of Mobile Device Camera vs Full-Frame Mirrorless (MDPI Sensors 2024)", url: "https://www.mdpi.com/1424-8220/24/15/4925", type: paper}
  s9: {title: "Comparative Evaluation of Mobile Device Camera (PMC open access)", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC11314698", type: paper}
  s10: {title: "Revopoint Pop specs and review (All3DP)", url: "https://all3dp.com/1/revopoint-pop-review-3d-scanner-specs", type: web}
  s12: {title: "Revopoint Range review (3DWithUs)", url: "https://3dwithus.com/revopoint-range-3d-scanner-review-large-object-scanning", type: web}
  s13: {title: "Scanning Reflective & Dark Surfaces (Digitize Designs)", url: "https://digitizedesigns.com/scanning-reflective-transparent-and-dark-surfaces-a-guide-to-challenging-materials", type: web}
---

3D scanning and photogrammetry capture a part's shape as a mesh that can be measured or modelled from, feeding [[cap:ws-design-cad|design for repeatable production]]. A structured-light scanner projects patterns to capture geometry frame by frame; the photographic route instead matches overlapping photographs, for which free photogrammetry software such as COLMAP serves. Photogrammetry is an established method: terrestrial photogrammetry was widely used in the decades before World War I, aerial photogrammetry was introduced during the war, and photography is today the principal method of making maps [@s1, Introduction].

## How it works

Consumer structured-light scanners such as the Revopoint Pop and Range reach 0.1-0.3 mm single-frame precision by manufacturer specifications, with entry prices around US$499-879 [@s10, Revopoint Pop specs and review; @s12, Revopoint Range review]. Independent testing finds real-world accuracy degrades on large objects through tracking loss [@s12, Revopoint Range review]. The camera-only route is coarser: controlled close-range tests put smartphone photogrammetry at 10-17 mm checkpoint coordinate errors against full-frame mirrorless cameras, and still cameras outperform smartphones because of lens quality and sensor size [@s8, Comparative Evaluation of Mobile Device Camera vs Full-Frame Mirrorless; @s9, PMC open-access version].

## Choosing equipment

Match the tool to the part and the budget. Entry structured-light scanners cost about US$499-879 [@s10, Revopoint Pop specs and review; @s12, Revopoint Range review], and matting spray is about US$40 a bottle [@s13, Scanning Reflective & Dark Surfaces]. Optical scanners fail on specular, transparent and dark-absorbing surfaces, and the standard fix is matting spray, which adds 10-20 µm of dimensional error if laid on heavily [@s13, Scanning Reflective & Dark Surfaces]. Workshop practice is to use matting spray on challenging surfaces and take multiple scan angles for complete coverage [@s13, Scanning Reflective & Dark Surfaces]. Laser-based scanners are regulated laser products: laser classes exist because even relatively small amounts of laser light can cause permanent eye injuries [@s5, Safety Information for the FARO Laser Scanner].

## Limits and hazards

Optical scanners struggle with dark, shiny, reflective or transparent objects [@s13, Scanning Reflective & Dark Surfaces]. Cold stores and unheated workshops sit outside the documented envelope: Artec scanners specify +15-35 °C non-condensing operation [@s2, Operating conditions for Artec 3D scanners]. A scanner moved between cold storage and a warm shop needs acclimatization and warm-up before measurement, because cold-to-warm transitions are a documented accuracy risk [@s4, General Recommendations for Maintenance and Calibration Service].

## Use and maintenance

Let the scanner warm up for 10-15 minutes before precision work, and recalibrate after transport or a significant temperature change [@s4, General Recommendations for Maintenance and Calibration Service]. Factory recalibration every 1-2 years is recommended, with user calibration kits available for some models and more frequent verification against reference artifacts [@s4, General Recommendations for Maintenance and Calibration Service]. Verify critical dimensions with conventional measurement before relying on the mesh for fabrication.
