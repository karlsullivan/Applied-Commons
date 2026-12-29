---
technology: ws-digital-readouts
revision: A
date: 2026-12-29
facts:
  use: {text: "A digital readout shows machine slide position numerically, helping the operator work faster and with greater accuracy; it is a display, not a safeguard.", cite: "s2, lead section"}
  capacity: {text: "Mitutoyo AT715 ABSOLUTE linear scales are specified at ±5 µm over 100-500 mm, ±7 µm over 600-1800 mm and ±10 µm over 2000-3000 mm of travel.", cite: "s6, specifications"}
  dependencies: {text: "A DIY logging route exists: TouchDRO adapter kits from USD 99 (module-only USD 59) with free firmware and app, or a bare ESP32 build with electronics under USD 50.", cite: "s23, DIY adapter guide; s24, adapter store"}
  maintenance: {text: "Coolant, chips and dust on the scale or readhead cause skipping and erratic counts; sealed or IP-rated scales, guards and cleaning are the documented countermeasures.", cite: "s13, cleaning and repair article; s14, skipping DRO thread"}
  limits: {text: "Budget magnetic scales can show cyclic error an order of magnitude worse than similarly priced glass scales — a 1 µm magnetic scale measured 40 µm peak-to-valley before error mapping and about 6 µm after.", cite: "s11, error mapping guide"}
references:
  s1: {title: "Digitally Reading A Micrometer's Output - Hackaday", url: "https://hackaday.com/2024/07/17/digitally-reading-a-micrometers-output/", type: web}
  s2: {title: "Digital readout - Wikipedia", url: "https://en.wikipedia.org/wiki/Digital_readout", type: web}
  s3: {title: "The DRO and the Bridge Between Eras - Resell CNC", url: "https://www.resellcnc.com/cnc-resell-news/article/dro-bridge-between-eras-machining-monday", type: web}
  s6: {title: "Mitutoyo Bulletin 2217 Linear Scale DRO Systems", url: "https://www.mitutoyo.com/webfoo/wp-content/uploads/DROsystem_2217-1-1.pdf", type: manual}
  s7: {title: "DRO accuracy - Practical Machinist", url: "https://www.practicalmachinist.com/forum/threads/dro-accuracy.194721/", type: web}
  s8: {title: "MPE/EMPE/SMPE Explained", url: "https://cnc57.com/en/technical_information/MPE-EMPE-SMPE-Explained", type: web}
  s10: {title: "How accurate are magnetic DRO scales measured? - Hobby-Machinist", url: "https://www.hobby-machinist.com/threads/how-accurate-are-magnetic-dro-scales-measured.125126/", type: web}
  s11: {title: "Improving Magnetic DRO Scale Accuracy - TouchDRO", url: "https://www.touchdro.com/resources/guides/improving-magnetic-dro-scale-accuracy", type: web}
  s13: {title: "Cleaning and Repairing of Linear Encoders - HEIDENHAIN", url: "https://www.heidenhain.us/service-support/tips/cleaning-and-repairing-of-linear-encoders/", type: web}
  s14: {title: "Skipping DRO - Practical Machinist", url: "https://www.practicalmachinist.com/forum/threads/skipping-dro.220048/", type: web}
  s15: {title: "Digital Caliper Care: Maintenance, Calibration, and Replacement Criteria", url: "https://machally.com/us/blog/digital-caliper-care-guide/", type: web}
  s16: {title: "Mitutoyo 539-813N linear scale AT715-700 - Klium (EUR 371.20 incl. VAT)", url: "https://www.klium.com/en/mitutoyo-539-813n-linear-scale-at715-700-166593", type: web}
  s17: {title: "Mitutoyo 539-860N linear scale AT715-2000 - Klium (EUR 960.95 incl. VAT)", url: "https://www.klium.com/en/mitutoyo-539-860n-linear-scale-at715-2000-166581", type: web}
  s18: {title: 'Linear Scale AT715 3000mm/120" Coolant Proof IP67 Absolute - inspection.ie (EUR 1662.50)', url: "https://inspection.ie/products/linear-scale-at715-3000mm-120-539-866r-coolant-proof-ip67-absolute-linear-scales", type: web}
  s20: {title: "Kalibreerimise hinnakiri 28.03.2024 - Inspecta Estonia OÜ / Kiwa (EUR calibration tariffs)", url: "https://www.kiwa.com/globalassets/estonia/dokumendid/kalibreerimise-hinnakiri.pdf", type: web}
  s23: {title: "TouchDRO DIY adapter guide (kit prices USD, build-labour times)", url: "https://www.touchdro.com/resources/adapters/diy/", type: web}
  s24: {title: "TouchDRO store adapter collection (TDA-410 $259, TDA-420 $299, TDK-40 from $99)", url: "https://store.touchdro.com/collections/adapters", type: web}
---

Digital readouts (DROs) and measurement logging add a numeric position display or a computer record to workshop measuring, supporting [[cap:ws-metrology|the measurement of dimensions and physical quantities against specifications]]. Linear scales — capacitive, magnetic or optical — and digital dial indicators are read by electronics, from dedicated DRO consoles to a microcontroller logging a gauge's output [@s1, article body]. A DRO aids the operator but is not a safeguard [@s2, lead section].

## How it works

DROs have been industrial products for several decades: Anilam was building digital readouts by the late 1960s, Newall was founded in 1969, Sony brought its Magnescale technology to the factory floor in the early 1970s, and Acu-Rite was on the market by the mid-1970s [@s3, Who Built Them section]. Manufacturer specifications illustrate the capability: Mitutoyo's AT715 ABSOLUTE electromagnetic scale is IP67 rated (dust-tight, immersion-rated) and specified at ±5 µm over 100-500 mm, ±7 µm over 600-1800 mm and ±10 µm over 2000-3000 mm, with a 0 to 45 °C operating range and a 20-80% relative humidity envelope — an unheated workshop outside 0-45 °C is outside the guaranteed specification [@s6, specifications]. On the DIY side, hobbyists have reverse-engineered a digital gauge's serial protocol and decoded it with an Arduino Nano-class microcontroller to stream readings to a computer [@s1, article body]. TouchDRO supplies adapter kits from USD 99 (module-only USD 59, pre-assembled 4-axis adapters USD 259-299) with free firmware and a community app; a bare ESP32 build needs electronics under USD 50, with documented build labour of 1-2 hours for kit assembly or 8+ hours from scratch [@s23, DIY adapter guide; @s24, adapter store]. Related open projects include [[meas-dial-indicator-to-serial|dialIndicatorToSerial logger firmware]] and [[meas-open-linear-scale|open-linear-scale capacitive encoder]].

## Choosing and performance

Accuracy claims should be treated as maximum permissible error — a vendor upper-limit promise, not a measured value — and acceptance practice keeps an uncertainty buffer against it [@s8, MPE explanation]. Independent tests show why this matters: a magnetic scale claimed at ±10 µm measured ±7 µm on a laser interferometer test bench yet showed large cyclic errors when mounted on a cast-iron lathe, where power-feed vibration and residual magnetism in the casting corrupted readings, while a glass scale checked on the same interferometer held ±1.7 µm over its whole length [@s10, interferometer test thread]. For purchase price, a Mitutoyo AT715 glass linear scale was listed at EUR 371.20 incl. VAT for 700 mm and EUR 960.95 for 2000 mm by an EU tool shop in December 2026, and the 3000 mm coolant-proof IP67 version at EUR 1662.50 by an Irish supplier [@s16, product listing; @s17, product listing; @s18, product listing].

## Hazards and limits

Contamination is the classic failure mode: coolant, chips and gunk at the readhead cause skipping and erratic counts, and even contamination-tolerant encoders are seriously affected by deposits of dust, grease, oil, water and dirt, so wet machining needs sealed or IP-rated scales and guards [@s14, skipping DRO thread; @s13, cleaning and repair article]. Glass-scale engraving can wear out [@s14, skipping DRO thread]. Budget magnetic scales suffer cyclic error an order of magnitude worse than similarly priced glass scales: one 1 µm-resolution magnetic scale measured 40 µm peak-to-valley before correction and about 6 µm after error mapping, and repeatability is the floor that cannot be corrected [@s11, error mapping guide]. A field report found a DRO reading a known 6.0000 in gauge block 0.002-0.010 in off, and recommends recalibrating with the DRO's error-compensation feature at normal shop temperature, repeated annually or after a temperature change over 15 °C [@s7, DRO accuracy thread].

## Use and maintenance

Check and clean scales regularly: HEIDENHAIN's service guidance calls for professional cleaning of sealed units, and machinist practice is to clean scales with alcohol and to check connector and display-console contacts and power-supply filtering when a readout skips [@s13, cleaning and repair article; @s14, skipping DRO thread]. For the hand digital calipers used alongside a DRO, verify zero before each use, run a monthly three-point gauge-block check with a ±0.02 mm action threshold, and allow 15-20 minutes of thermal equilibration — steel expands about 11.7 µm per metre per °C, so 5 °C across 150 mm is about 9 µm, roughly a third of a typical accuracy budget [@s15, caliper care guide]. Calibration services are priced by instrument: an Estonian calibration price list dated March 2024 charges EUR 46.00 excl. VAT to calibrate a dial indicator up to 100 mm and EUR 30-46.00 for micrometers [@s20, price list].
