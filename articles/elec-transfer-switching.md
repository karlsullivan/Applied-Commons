---
technology: elec-transfer-switching
revision: A
date: 2026-12-29
facts:
  use: {text: "Transfer switching selects one electrical supply at a time and prevents backfeed between sources.", cite: "iec, Scope; dso, Connection conditions"}
  capacity: {text: "Transfer switching equipment covers manual, remote and automatic changeover categories.", cite: "iec, Scope"}
  dependencies: {text: "Safe changeover depends on the installation, earthing, protective devices and utility rules.", cite: "hd53, Scope; hd54, Scope; dso, Connection conditions"}
  maintenance: {text: "Inspection and testing belong to qualified electrical personnel using lockout and isolation procedures.", cite: "osha-lockout, Scope; hse, Introduction to electrical safety"}
  limits: {text: "A generator connection is not a do-it-yourself wiring instruction.", cite: "generator, Shock and Electrocution; dso, Connection conditions"}
references:
  iec: {title: "EVS-EN IEC 60947-6-1:2026 Low-voltage switchgear and controlgear — Part 6-1: Multiple function equipment — Transfer switching equipment", url: "https://www.evs.ee/en/evs-en-iec-60947-6-1-2026", type: standard}
  hd53: {title: "EVS-HD 60364-5-53:2022 Low-voltage electrical installations — Part 5-53: Selection and erection of electrical equipment — Switching devices", url: "https://www.evs.ee/en/evs-hd-60364-5-53-2022", type: standard}
  hd54: {title: "EVS-HD 60364-5-54:2011+A11+A1:2022 Low-voltage electrical installations — Part 5-54: Earthing arrangements and protective conductors", url: "https://www.evs.ee/en/evs-hd-60364-5-54-2011-a11-a1-2022-consolidated", type: standard}
  hd56: {title: "EVS-HD 60364-5-56:2019 Low-voltage electrical installations — Part 5-56: Safety services", url: "https://www.evs.ee/en/evs-hd-60364-5-56-2019", type: standard}
  dso: {title: "Elektrilevi OÜ Connection conditions", url: "https://public-docs.elektrilevi.ee/2/10/liitumistingimused_eng_283e4d269a.pdf", type: web}
  osha-lockout: {title: "OSHA 1910.147: The control of hazardous energy", url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147", type: web}
  hse: {title: "UK HSE: Introduction to electrical safety", url: "https://www.hse.gov.uk/electricity/introduction.htm", type: web}
  generator: {title: "OSHA Fact Sheet 3286: Using Portable Generators Safely", url: "https://www.osha.gov/sites/default/files/publications/OSHA3286.pdf", type: web}
---

Transfer switches and generator interlocks allow an installation to take power from one supply at a time. Their purpose is to prevent backfeed: electricity flowing from a generator into the utility network or into wiring that others believe is isolated. [@iec, Scope; @generator, Shock and Electrocution]

## Manual, automatic and interlocked changeover

IEC 60947-6-1 covers transfer switching equipment, including manually operated, remotely operated and automatic transfer switching equipment, as well as related bypass and closed-transition functions. This product category is distinct from an ordinary circuit breaker or an informal generator connection. [@iec, Scope]

A manual changeover requires a person to isolate one supply and connect the other. An automatic transfer switch senses loss of the normal supply and performs the changeover. A mechanical interlock is a different way of preventing simultaneous connection; it must be the correct listed arrangement for the panel and installed by a qualified electrician, not an improvised breaker arrangement. [@iec, Scope; @hse, Introduction to electrical safety]

## Why backfeed is prohibited

Backfeed can endanger utility workers and other people who expect a conductor to be dead. OSHA warns that connecting a generator directly to a building without a properly installed transfer switch can energize wiring and endanger utility workers. The safe arrangement uses suitable transfer equipment and a proper generator connection. [@generator, Shock and Electrocution; @dso, Connection conditions §§7.4 and 7.11]

Estonian distribution rules also require the customer to arrange the connection with the distribution operator and to keep the installation isolated from the network during an outage. A backup generator therefore must not feed the public network. Current connection conditions and the requirements for the particular installation should be checked before work begins. [@dso, Connection conditions]

## Installation standards

Within the HD 60364 family, Part 5-53 addresses switchgear and controlgear, Part 5-54 addresses earthing arrangements and protective conductors, and Part 5-56 addresses safety services. The last part's scope does not make it a general generator-wiring design guide; standby supplies need their own applicable requirements. [@hd53, Scope; @hd54, Scope; @hd56, Scope]

Electrical installation work should be designed, installed, inspected and maintained by qualified personnel. Lockout, isolation and verification are part of safe work on either supply. Residual-current devices can provide supplementary protection, but they do not replace correct earthing, isolation or transfer equipment. [@dso, Connection conditions; @osha-lockout, Scope; @hse, Introduction to electrical safety]

> **Safety.** This article is not a wiring diagram or a do-it-yourself installation guide. Neutral arrangement, earthing, protective-device settings and utility approval depend on the installation and local rules. [@hd54, Scope; @dso, Connection conditions]

## Operation and maintenance

Personnel should inspect transfer equipment, verify isolation and test changeover under the approved procedure. Any modification to the generator, panel or utility connection requires the appropriate electrical and distribution-operator review. [[elec-engine-generation|Engine generator]] supplies the generating side of the arrangement. [@osha-lockout, Scope; @dso, Connection conditions]

The equipment choice depends on the loads, supply arrangement and applicable standard. This article does not specify ampere ratings, neutral switching or a particular panel kit. [[cap:elec-protection-isolation-transfer|Protect and isolate circuits; transfer safely where there are several supplies]] [@iec, Scope; @dso, Connection conditions]
