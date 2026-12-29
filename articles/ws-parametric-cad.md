---
technology: ws-parametric-cad
revision: A
date: 2026-12-29
facts:
  use: {text: "Feature-based parametric CAD is the industry standard technology to create geometric models and assemblies, and is widely used across many engineering fields.", cite: "s1, Section I. Introduction"}
  capacity: {text: "The FreeCAD Woodworking workbench generates cut lists automatically after design, with export to csv, json, html and markdown plus wood weight and cost calculation.", cite: "s22, Woodworking workbench"}
  dependencies: {text: "History-based parametric models depend on feature references: the topological naming problem is only partially mitigated in FreeCAD 1.0 and is not completely solved.", cite: "s16, Release notes 1.0"}
  limits: {text: "Large models hit a practical performance ceiling: a ~1,870-body model (~195 MB of sub-assemblies) took about 20 minutes to load on a quad-core i7 with 16 GB RAM, with the single-threaded geometry kernel the named bottleneck.", cite: "s19, Large Assembly Performance"}
references:
  s1: {title: "Parametric CAD modeling: An analysis of strategies for design reusability", url: "https://www.sciencedirect.com/science/article/pii/S0010448516000051", type: paper}
  s4: {title: "CADsoft.de — Fusion 360 Preis (EUR)", url: "https://cadsoft.de/cad-software/fusion-360-preis", type: web}
  s6: {title: "SOLIDWORKS Club Europe pricing", url: "https://solidworksclub.com/pricing/europe", type: web}
  s14: {title: "Autodesk Fusion personal use - free, limited CAM", url: "https://www.autodesk.com/products/fusion-360/personal", type: web}
  s15: {title: "Topological naming problem - FreeCAD Documentation", url: "https://wiki.freecad.org/Topological_naming_problem", type: web}
  s16: {title: "Release notes 1.0 - FreeCAD Documentation", url: "https://wiki.freecad.org/Release_notes_1.0/en", type: web}
  s17: {title: "FreeCAD Version 1.0 Released - FreeCAD news", url: "https://www.freecad.org/news/freecad-version-1-0-released", type: web}
  s19: {title: "Large Assembly Performance - FreeCAD Forum", url: "https://forum.freecad.org/viewtopic.php?t=70550", type: web}
  s21: {title: "Woodworking - workflow for a tech drawing - FreeCAD Forum", url: "https://forum.freecad.org/viewtopic.php?t=105237", type: web}
  s22: {title: "dprojects/Woodworking workbench - GitHub", url: "https://github.com/dprojects/Woodworking", type: web}
  s24: {title: "Woodworking Cutlist in FreeCAD - FreeCAD for Woodworkers 05 - Way of Wood", url: "https://wayofwood.com/woodworking-cutlist-in-freecad", type: web}
  s25: {title: "Computers in the woodshop - dust protection? - Sawmill Creek", url: "https://sawmillcreek.org/threads/computers-in-the-woodshop-dust-protection.117275", type: web}
---

Parametric CAD models parts and assemblies with dimensions and constraints, from which drawings, cut lists and machine paths are produced. Feature-based parametric modelling is the industry standard technology to create geometric models and assemblies, widely used across many engineering fields [@s1, Section I. Introduction]. It serves [[cap:ws-design-cad|design for repeatable production]].

## How it works

Each feature is built on the previous ones, so the model carries a construction history. That history is also the weakness: parent-child feature interdependencies are a root of many regeneration problems, and reusability and robustness depend heavily on the modeller's strategy and experience, because poor construction histories are hard to alter [@s1, Section I. Introduction]. In FreeCAD, the topological naming problem — dependent features breaking or miscomputing when the underlying topology of a shape changes — was only partially mitigated in FreeCAD 1.0, released 18 November 2024: the new algorithm gives resiliency against topology changes, but the problem is not completely solved and improvements will follow, active first in Sketcher and PartDesign [@s15, Topological naming problem; @s16, Release notes 1.0; @s17, FreeCAD Version 1.0 Released].

## Choosing software

[[cad-freecad|FreeCAD]] is free open source, and its Woodworking workbench is MIT-licensed with no paid tier planned [@s22, Woodworking workbench]. Autodesk Fusion 360 offers a free personal-use tier for home-based non-commercial use below US$1,000 annual revenue, with limited CAM, limited import/export file formats and forum-only support [@s14, Autodesk Fusion personal use]. Eurozone SOLIDWORKS subscriptions are listed at EUR 3,480/year (Standard), EUR 4,152 (Professional) and EUR 5,496 (Premium) excluding VAT; annual maintenance on those subscriptions works out to about 8.3% of licence price in every tier, derived from the listed figures [@s6, SOLIDWORKS Club Europe pricing]. A German reseller overview, a secondary source, lists Fusion 360 commercial annual at about EUR 700 gross including VAT [@s4, Fusion 360 Preis].

## Limits and hazards

Small upstream edits can cascade: because features depend on their parents, minor alterations can destabilise the whole model [@s1, Section I. Introduction]. Performance ceilings are real on consumer hardware: a ~1,870-body model (~195 MB of sub-assemblies) took about 20 minutes to load on a quad-core i7 with 16 GB RAM, described by its reporter as about the current limit for practical use, with the single-threaded OCCT geometry kernel and scenegraph the named bottlenecks [@s19, Large Assembly Performance]. In FreeCAD, keeping TechDraw parts lists, BOMs and drawing balloons in sync after a model edit is a manual process — one woodworker describes recreating the assembly, the BOM and the drawing basically from scratch — while commercial parametric packages synchronize parts lists automatically [@s21, Woodworking workflow for a tech drawing].

## Use and maintenance

For woodworking, the FreeCAD Woodworking workbench generates cut lists after design with export to csv, json, html and markdown, plus wood weight and cost calculation and unit support including board feet [[cad-freecad|FreeCAD]] [@s22, Woodworking workbench]. The practitioner cut-list route is brittle: tutorials that patch the A2plus workbench's Python source to export part dimensions have broken across FreeCAD releases, so many users route cut lists through external optimizer tools instead [@s24, Woodworking Cutlist in FreeCAD]. Maintain the CAD workstation for the shop environment: dust clogging cooling fans and trapping heat is the dominant failure mechanism for workshop computers, and periodic compressed-air blow-outs, reported quarterly to semiannually, are the remedy [@s25, Computers in the woodshop - dust protection?].
