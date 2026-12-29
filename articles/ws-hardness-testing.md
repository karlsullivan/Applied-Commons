---
technology: ws-hardness-testing
revision: A
date: 2026-12-29
facts:
  use: {text: "Hardness testing accepts bought material and checks heat treatment; a result is stated with the scale and test used.", cite: "s5, Significance and Use 4.2-4.3"}
  capacity: {text: "Rebound Leeb testing needs minimum sample mass and thickness per impact device (D devices: 5 kg or 3 mm; C devices: 1.5 kg or 1 mm).", cite: "s6, ASTM A956-06 section 6.2"}
  dependencies: {text: "Testers must be verified against standardised reference blocks; NIST-traceable Rockwell calibration blocks list at $116.67 each.", cite: "s3, ASTM E18-22 Scope 1.3; s16, Rockwell Hardness Calibration Test Block"}
  maintenance: {text: "Check the instrument on a certified reference block at the start of each session and prepare samples without cold-working or heating the surface.", cite: "s6, ASTM A956-06; s2, CIMETRIX: Leeb Testing Factors, factor 2"}
  limits: {text: "Leeb test pieces must be at 4-38°C (40-100°F); outside that window readings need a temperature correction the standard does not tabulate.", cite: "s6, ASTM A956-06 section 6.7"}
references:
  s1:
    title: "Heat Treat Today: Decarburized Layer in Steel: Evaluation Methods Explained"
    url: "https://www.heattreattoday.com/decarburized-layer-in-steel-understanding-evaluation-and-control/"
    type: web
  s2:
    title: "CIMETRIX: Leeb Testing Factors - accuracy and limitations"
    url: "https://leebhardnesstesters.com/pages/leeb-testing-factors"
    type: web
  s3:
    title: "ASTM E18-22 Standard Test Methods for Rockwell Hardness of Metallic Materials"
    url: "https://www.astm.org/e0018-22.html"
    type: standard
  s4:
    title: "UltraRent: Portable Hardness Testing - UCI and Leeb Methods Explained"
    url: "https://ultrarent.com/blog/portable-hardness-testing-uci-leeb/"
    type: web
  s5:
    title: "ASTM E10-14 Standard Test Method for Brinell Hardness of Metallic Materials"
    url: "https://www.astm.org/e0010-14.html"
    type: standard
  s6:
    title: "ASTM A956-06, Standard Test Method for Leeb Hardness Testing of Steel Products (full-text PDF)"
    url: "https://dlvn.vn/uploads/files/astm-a956-06pdf.pdf"
    type: standard
  s7:
    title: "Proceq Equotip 540 Leeb D Model Hardness Tester — distributor spec page ($5,910, operating −10…+50 °C, Leeb C min 0.02 kg/1 mm)"
    url: "https://www.bergeng.com/product/35620002.html"
    type: web
  s8:
    title: "INSIZE portable Leeb hardness tester HDT-LP200B with Bluetooth and printer — $1,211.61 (CRB Supply)"
    url: "https://www.crbsupply.com/products/insize-portable-leeb-hardness-tester-w-bluetooth-and-printer"
    type: web
  s11:
    title: "200HR-150 Rockwell Bench Top Hardness Tester — $1,729.50 (Walmart marketplace); same page lists four-e's 6-pc hardness file set $40.99"
    url: "https://www.walmart.com/ip/200HR-150-MODEL-Rockwell-Bench-Top-Type-Hardness-Tester-Load-Testing-Table/8122300764"
    type: web
  s12:
    title: "SPI Dial Rockwell Bench Top Hardness Tester #15-142-3 — $2,660.00 (Willrich Precision)"
    url: "https://willrich.com/product/spi-dial-rockwell-bench-top-hardness-tester/"
    type: web
  s13:
    title: "INSIZE ISHR-P151 portable Rockwell hardness tester — $3,337.01 (CRB Supply)"
    url: "https://www.crbsupply.com/products/insize-portable-rockwell-hardness-tester"
    type: web
  s14:
    title: "INSIZE ISH-RD200 manual digital Rockwell hardness tester — $5,390.88 (CRB Supply)"
    url: "https://www.crbsupply.com/products/insize-manual-digital-rockwell-hardness-tester"
    type: web
  s16:
    title: "Rockwell Hardness Calibration Test Block, C scale - $116.67 each, NIST-traceable (McMaster-Carr; A-scale 12105T54 and B-scale 12105T55 same price)"
    url: "https://www.mcmaster.com/12105T53"
    type: web
  s17:
    title: "Screening Eagle: Influence of elevated temperatures on Leeb hardness testing (linear HLD vs temperature; non-linear converted scales)"
    url: "https://www.screeningeagle.com/en/inspection/influence-of-elevated-temperatures-leeb-hardness-testing"
    type: web
  s18:
    title: "Kovuusmittari Ultra (Poldi) - Brinell hardness tester, EUR 390.00 incl. / 310.76 excl. VAT"
    url: "https://webshop.industriacenter.fi/product/3095/kovuusmittari-ultra-poldi"
    type: web
  s19:
    title: "Rockwell hardness testers: prices and ACCUD catalogue (EUR incl./excl. VAT)"
    url: "https://machine-import.com/en/produkt-rockwell-hardness-tester"
    type: web
  s20:
    title: "Hardness testing - SAUTER testers, PWMI Group (Baltic supplier, Estonian storefront, EUR excl. VAT)"
    url: "https://pwmi.lv/est/hardness-testing"
    type: web
  s21:
    title: "Kovuusmittarien kalibrointi - Kvalitest (FINAS-accredited ISO/IEC 17025 lab K063, on-site Rockwell/Brinell/Vickers calibration, quote-based)"
    url: "https://kvalitest.fi/kalibrointipalvelut/kovuusmittarien-kenttakalibrointi/"
    type: web
---

Hardness is measured by indentation (Rockwell, Brinell, Vickers) on a bench tester, or by rebound with a portable Leeb tester on large parts. The tests are used to accept bought material and to check heat treatment, and a result is stated with the scale and test used [@s5, Significance and Use 4.2-4.3].

## How it works

Rockwell and Brinell tests are considered satisfactory for acceptance testing of commercial shipments and have been used extensively in industry for this purpose [@s3, Significance and Use 4.2; @s5, Significance and Use 4.2-4.3]. Rebound (Leeb) testers suit large or heavy parts that cannot be fixtured on a bench machine. Rebound readings need sufficient mass and rigidity: ASTM A956 sets minimum sample mass and thickness per impact device (for D-type devices 5 kg or 3 mm; for C devices 1.5 kg or 1 mm), and thin or light pieces must be rigidly coupled to a heavy support or they read too low [@s6, ASTM A956-06 section 6.2; @s2, CIMETRIX: Leeb Testing Factors, Factors 1-6].

## Choosing equipment

Entry-level portable Leeb testers list at $1,211.61, while a new professional unit such as the Proceq Equotip 540 lists at $5,910 [@s8, INSIZE portable Leeb hardness tester HDT-LP200B; @s7, Proceq Equotip 540 Leeb D Model spec page]. Benchtop Rockwell testers for small shops cluster around $1,700-2,700 [@s11, 200HR-150 Rockwell Bench Top Hardness Tester; @s12, SPI Dial Rockwell Bench Top Hardness Tester]. The SPI Dial Rockwell bench-top tester ships with three reference blocks [@s12, SPI Dial Rockwell Bench Top Hardness Tester]. Portable Rockwell instruments list at $3,337.01 for the INSIZE ISHR-P151 and $5,390.88 for the INSIZE ISH-RD200 [@s13, INSIZE ISHR-P151 portable Rockwell hardness tester; @s14, INSIZE ISH-RD200 manual digital Rockwell hardness tester]. In the European market a manual Poldi Brinell tester is the lowest-cost indentation option at about EUR 390 including VAT and needs no power [@s18, Kovuusmittari Ultra (Poldi)]. The ACCUD HR150 benchtop Rockwell series lists at EUR 1,640.41-2,784.58 including VAT [@s19, Rockwell hardness testers: prices and ACCUD catalogue], and a mobile Leeb tester is around EUR 1,321-1,420 excluding VAT [@s20, Hardness testing - SAUTER testers]. NIST-traceable Rockwell calibration blocks list at $116.67 each [@s16, Rockwell Hardness Calibration Test Block]. Accredited hardness-tester calibration exists in the Nordics but is quote-based with no public figures [@s21, Kovuusmittarien kalibrointi - Kvalitest].

## Hazards and limits

A reading on a decarburised skin misstates hardness: forged AISI 4340 components read 20-30 HB below specification because prolonged furnace exposure decarburised the surface, and a cross-section hardness profile showed 30 HRC at the surface against 35-36 HRC at 5 mm depth [@s1, Introduction case study and hardness profile results]. Curved, thin or rough surfaces misstate rebound readings: guidance calls for a curvature radius above 30 mm with a support ring, surface roughness Ra no greater than 1.6 µm and adequate thickness [@s2, CIMETRIX: Leeb Testing Factors, Factors 1-6]. Converting between scales with tables outside their material range misstates hardness, because conversions are approximate and material-group-specific [@s4, The part most often glossed over: conversion].

Leeb test pieces must be at 4-38°C (40-100°F); outside that window a temperature correction is required that the standard does not tabulate [@s6, ASTM A956-06 section 6.7], and Leeb HLD values vary linearly with temperature while converted scales such as HV vary non-linearly [@s17, Influence of elevated temperatures on Leeb hardness testing]. Magnetised samples and elevated surface temperature can interfere with rebound measurement [@s2, CIMETRIX: Leeb Testing Factors, factors 7-8]. A single reading at one location may not represent the whole part, so acceptance decisions need a defensible sampling plan [@s3, ASTM E18-22 section 4.3; @s5, ASTM E10-14 section 4.3]. Estimating tensile strength from hardness is an empirical, material-specific correlation and never a substitute for a tensile test [@s4, UltraRent: Portable Hardness Testing; @s3, ASTM E18-22 Appendix X1]. Hardness testing leaves a small indentation and is not fully non-destructive [@s4, UltraRent: Portable Hardness Testing], and coarse-grained or heterogeneous materials such as grey cast iron give scattered rebound readings that need multiple readings and averaging [@s4, UltraRent: Portable Hardness Testing].

## Use and maintenance

Verify the tester against standardised reference blocks: ASTM E18 requires machine verification and standardised test blocks, and portable Leeb instruments should be checked on a certified reference block at the start of each session [@s3, ASTM E18-22 Scope 1.3 (Annex A1 and Annex A4); @s6, ASTM A956-06]. Sample preparation itself can alter the surface being measured: striking or hammering cold-works the surface, so preparation must avoid altering the reading [@s2, CIMETRIX: Leeb Testing Factors, factor 2]. Report the test scale and the object temperature with each result [@s5, Significance and Use 4.2-4.3; @s17, Influence of elevated temperatures on Leeb hardness testing]. These acceptance results support the [[cap:ws-materials-quality|inspect and accept materials and parts]] capability.
