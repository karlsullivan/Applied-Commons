---
technology: elec-earthing-bonding
revision: A
date: 2026-12-29
facts:
  use: {text: "Exposed metal parts are connected to earth through a protective conductor and electrode, and extraneous metal such as pipes and structures is bonded, so that a fault raises no dangerous touch voltage and operates the protection.", cite: "s1, Introductory paragraph"}
  dependencies: {text: "The earthing system (TT, TN or IT) sets which protective devices are needed: in a TT system the earth-fault loop impedance is too high for overcurrent devices, so an RCD is essential.", cite: "s2, Opening paragraph and Example"}
  limits: {text: "In TN systems, touch voltages exceeding 50% of the phase-to-neutral voltage can occur at the fault position during the short disconnection time, so protection relies on limiting touch voltage by time rather than eliminating it.", cite: "s1, Introductory paragraph"}
references:
  s1: {title: "Electrical Installation Guide: TN system - Principle", url: "https://www.electrical-installation.org/enwiki/TN_system_-_Principle", type: web}
  s2: {title: "Electrical Installation Guide: TT system - Principle", url: "https://www.electrical-installation.org/enwiki/TT_system_-_Principle", type: web}
  s3: {title: "OSHA Fact Sheet: Grounding Requirements for Portable Generators", url: "https://www.osha.gov/sites/default/files/publications/GROUNDING_PORT_GENERATOR.pdf", type: web}
  s4: {title: "Loose Neutral: Symptoms, Dangers, and How to Fix It (BS 7671-referenced practitioner guide)", url: "https://www.elec-mate.com/guides/loose-neutral-symptoms", type: web}
  s5: {title: "Electrical Installation Guide: Earthing connections", url: "https://www.electrical-installation.org/enwiki/Earthing_connections", type: web}
  s8: {title: "EVS-EN IEC 60947-6-1:2026 Low-voltage switchgear and controlgear — Part 6-1: Multiple function equipment — Transfer switching equipment", url: "https://www.evs.ee/en/evs-en-iec-60947-6-1-2026", type: standard}
---

Earthing and equipotential bonding connect the exposed metal parts of an installation to earth through a protective conductor and electrode, and bond extraneous metal such as pipes and structures, so that a fault raises no dangerous touch voltage and operates the protection [@s1, Introductory paragraph]. The earthing system — TT, TN or IT — sets which protective devices are needed [@s2, Opening paragraph and Example]. The technology serves the [[cap:elec-protection-isolation-transfer|safe protection, isolation and transfer between supplies]] capability.

## How it works

Earthing and bonding are codified engineering practice, specified in the IEC 60364 series of wiring rules and referenced in the US through NEC Article 250 [@s5, Definitions; @s5, Connections; @s3, Bonding Versus Grounding]. In a TN system, fault current flows through the protective conductor, but touch voltages exceeding 50% of the phase-to-neutral voltage can occur at the fault position during the short disconnection time — so protection relies on disconnecting quickly, limiting touch voltage by time rather than eliminating it [@s1, Introductory paragraph]. In a TT system the earth-fault loop impedance is too high for overcurrent devices to clear a fault, so an RCD is essential for shock protection [@s2, Opening paragraph and Example].

## Supply arrangements and generators

A portable generator must never be attached directly to a building's wiring: improper connection backfeeds utility-side lines and is a major cause of electrocution of line workers and neighbours. Where a generator feeds a structure through a properly installed open-transition transfer switch, it must be connected to a grounding electrode system [@s3, Safe Work Practices; @s3, Transfer-switch paragraph; @s3, Bonding Versus Grounding]. Where more than one supply can feed an installation, changeover is handled by transfer switching equipment rather than by earthing — a distinct product category with manual, remote and automatic types under IEC 60947-6-1 [@s8, EVS-EN IEC 60947-6-1:2026].

## Hazards and limits

> **Safety.** This is safety-critical work. A broken or corroded earth electrode or protective conductor defeats the whole scheme; a lost neutral in a TN-C-S supply can raise earthed parts to a dangerous voltage; a generator not earthed when it feeds a building is lethal; and any switch or removable link inserted in a protective earthing conductor breaks the fault path and leaves exposed metal unprotected during a fault.

A lost neutral in a TN-C-S (PME) supply is a documented dangerous case: an open supply-side neutral lets the main earthing terminal rise to up to 230 V with respect to true earth, making all bonded metalwork live — an inspection code of C1, Danger Present [@s4, Loose Neutral: Symptoms, Dangers, and How to Fix It, sections 05-06]. In TT systems, if the earth-electrode resistance is too high for the RCD sensitivity, or the RCD fails or is absent, exposed conductive parts stay live under an earth fault [@s2, Opening paragraph and Example].
