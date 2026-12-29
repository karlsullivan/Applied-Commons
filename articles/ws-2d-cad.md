---
technology: ws-2d-cad
revision: A
date: 2026-12-29
facts:
  use: {text: "Engineering drawings specify geometry, dimensions and tolerances so that a component can be manufactured and reproduced.", cite: "s3, Intro / Standardization and disambiguation sections"}
  capacity: {text: "DXF is the de facto standard for 2D drawing interchange, introduced with AutoCAD 1.0 in December 1982.", cite: "s2, History section"}
  dependencies: {text: "DXF exchange depends on careful export at 1:1 scale, because the format carries no embedded unit system and a wrong unit assumption scales every cut dimension.", cite: "s8, How to Prepare DXF Files for CNC Laser and Plasma Cutting"}
  limits: {text: "Large DXF files can make LibreCAD slow and unresponsive; users mitigate by splitting files or upgrading hardware.", cite: "s11, large DXF file performance reports"}
references:
  s2: {title: "AutoCAD DXF - Wikipedia", url: "https://en.wikipedia.org/wiki/AutoCAD_DXF", type: web}
  s3: {title: "Engineering drawing - Wikipedia", url: "https://en.wikipedia.org/wiki/Engineering_drawing", type: web}
  s4: {title: "ISO 128-1:2020 Technical product documentation - General principles of representation", url: "https://www.iso.org/standard/65296.html", type: standard}
  s5: {title: "LibreCAD - Free Open Source 2D CAD", url: "https://librecad.org/", type: web}
  s6: {title: "QCAD store - RibbonSoft GmbH", url: "https://qcad.org/prestashop/en/", type: web}
  s7: {title: "How Much Does AutoCAD Cost in 2026? - progeCAD", url: "https://progecad.us/autocad-cost", type: web}
  s8: {title: "How to Prepare DXF Files for CNC Laser and Plasma Cutting - WeldBendCut", url: "https://weldbendcut.com/how-to-prepare-dxf-files-for-cnc-laser-and-plasma-cutting/", type: web}
  s11: {title: "Running slow with large dxf files - Reddit r/LibreCAD", url: "https://www.reddit.com/r/LibreCAD/comments/l3i1vx/running_slow_with_large_dxf_files/", type: web}
---

2D CAD drafting produces dimensioned drawings and DXF files for cutting, drilling and fabrication. Engineering drawings specify geometry, dimensions and tolerances so a component can be manufactured and reproduced, which is what makes parts repeatable and shareable for [[cap:ws-design-cad|design for repeatable production]] [@s3, Intro / Standardization and disambiguation sections]. The common exchange format is DXF, introduced with AutoCAD 1.0 in December 1982 and still the de facto standard for 2D drawing interchange [@s2, History section].

## How it works

Drawings follow published international representation standards: ISO 128-1 gives general principles of representation for technical product documentation and is a published standard, Edition 2, confirmed in 2020 [@s4, Abstract + General information]. Dimensioning and tolerancing for 2D technical drawings is likewise governed by a published convention, ISO 129-1:2018, which keeps interpretation consistent between drafter and machinist [@s2, History section]. The drawing exchanges as a DXF file [@s2, History section].

## Choosing software

The free option is [[cad-librecad|LibreCAD]], free open-source software under GPLv2 that runs on Windows, macOS and Linux in 30+ languages with no licence fees [@s5, LibreCAD]. The low-cost commercial path is QCAD: QCAD Professional is a one-time US$48 licence, with the QCAD/CAM toolpath add-on at US$128, putting a paid drafting-plus-CAM path under US$180 one-time [@s6, QCAD store]. A competitor's comparison page reports AutoCAD at about US$2,095 per year and the 2D-only AutoCAD LT at US$540 per year, versus perpetual alternatives such as progeCAD at US$540 once; these are vendor-list snapshots, not verified Autodesk quotations [@s7, AutoCAD cost comparison].

## Limits and hazards

DXF carries no embedded unit system, and a wrong unit assumption scales every cut dimension [@s8, DXF preparation guidance]. Frequent fabrication errors include drawing-sheet borders or dimensions left in the cut layer, wrong-unit model-space exports, double kerf compensation, and splines or ellipses converted into thousands of short segments [@s8, DXF preparation guidance]. Cut contours must be closed, with duplicate and stray entities removed, and an independent import test should verify overall dimensions, entity count, closed contours, layers and bounding box [@s8, contour integrity checks]. Large files are a practical limit for free software: LibreCAD users report it becoming slow and unresponsive with large DXF files, usually mitigated by splitting the file [@s11, large-file performance reports].

## Use and maintenance

Before trusting a DXF for cutting or drilling, export at 1:1 scale and run the import test: check overall dimensions, closed contours, layers, text conversion and duplicate paths [@s8, DXF preparation guidance]. Keep drawing revisions consistent with the model or dataset that governs the part.
