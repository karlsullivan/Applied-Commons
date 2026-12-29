---
technology: ws-grinding
revision: A
date: 2026-12-29
facts:
  use: {text: "An abrasive wheel turning at high surface speed removes small amounts of metal for accuracy and finish, or to sharpen tools.", cite: "s1, para. 14b"}
  capacity: {text: "Grinders are classified as external or cylindrical, internal, surface, face, centerless and special; wheels commonly run at 5,000 to 6,000 feet per minute at the rim.", cite: "s1, para. 43b 'Types of grinders'; s1, para. 46b(1) Wheel speeds"}
  dependencies: {text: "Safe operation requires a ring-tested wheel, a guarded spindle with the adjustable tongue within 1/4 inch of the wheel, and a work rest within 1/8 inch of the wheel adjusted only with the wheel stopped.", cite: "s2, 1910.215(d)(1) Inspection; s2, 1910.215(b)(9) Adjustable tongue guards; s2, 1910.215(a)(4) work rests"}
  maintenance: {text: "Wheels must be trued with a diamond dresser; an untrued or glazed wheel causes vibration and breakage risk.", cite: "s1, para. 44f (Dressing the wheels)"}
  limits: {text: "Vitrified and silicate wheels should not be operated faster than the usual 5,000 to 6,000 ft/min, except on cylindrical grinders where 6,500 fpm may be employed; ANSI B7.1 prohibits storing abrasive wheels at freezing temperatures or where condensation forms.", cite: "s1, para. 46b(1) Wheel speeds; s3, Proper Handling and Storage of Grinding Wheels (quotes ANSI B7.1)"}
references:
  s1:
    title: "The Machinist (War Department Technical Manual TM 10-445), 12 November 1941"
    url: "https://www.govinfo.gov/content/pkg/GOVPUB-W-53474847ec8b93e37b1715a293c72c03/html/GOVPUB-W-53474847ec8b93e37b1715a293c72c03.htm"
    type: manual
  s2:
    title: "OSHA 29 CFR 1910.215 - Abrasive wheel machinery guards"
    url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.215"
    type: standard
  s3:
    title: "Norton (Saint-Gobain): Proper Handling and Storage of Grinding Wheels (quotes ANSI B7.1 sections 2.2-2.3)"
    url: "https://www.nortonabrasives.com/en-us/resources/expertise/proper-handling-and-storage-grinding-wheels"
    type: web
  s4:
    title: "KLINGSPOR: How to Store and Handle Abrasives"
    url: "https://www.klingspor.com/reference-store"
    type: web
  s6:
    title: "MachineSales.com bench grinders new/used listings"
    url: "https://www.machinesales.com/machine-tools/grinders-grinding-machines/bench-grinders"
    type: web
  s7:
    title: "Machinery's Reference Series No. 38: Grinding and Lapping (1909), Internet Archive"
    url: "https://archive.org/details/machinerysreferenceseriesno38grindingandlapping"
    type: book
  s8:
    title: "Nidec/US Motors - Long Term Storage Information (grease and oil-lubricated bearings)"
    url: "https://acim.nidec.com/motors/usmotors/-/media/usmotors/documents/catalogs/sp501/longtermstorage.ashx"
    type: manual
  s9:
    title: "TorusCNC Steel Temper Color Chart (grinder-burn diagnosis)"
    url: "https://toruscnc.com/forge-brain/calculators/temper-color-chart"
    type: web
---

Grinding uses an abrasive wheel turning at high surface speed to remove small amounts of metal, for accuracy and finish or to sharpen tools [@s1, para. 14b]. It belongs to [[cap:ws-machining|the precision machining capability]], with an open-source example in [[appropedia-screw-grinding-machine|an open-source grinding machine for compression screws]]. Wheel burst is a governed, quantified hazard of grinding machines [@s2, 1910.215(d)(1) Inspection].

## How it works

Grinders and grinding operations are classified as external or cylindrical, internal, surface, face, centerless and special [@s1, para. 43b 'Types of grinders']. Surface speeds of 5,000 to 6,000 feet per minute are most commonly used; vitrified and silicate wheels should not be operated faster, except on cylindrical machines where a speed of 6,500 fpm may be employed [@s1, para. 46b(1) Wheel speeds]. Friction heat generated in grinding will burn the work if it is not carried away: a 1909 handbook records that with a heavy feed and dry grinding a wheel broke after about half an hour's run while wet grinding survived the same cut continuously [@s7, Machinery's Reference Series No. 38].

## Choosing and performance

Roughing removes stock rapidly with a coarse, wide wheel — alundum best for rapid stock removal, carborundum for a smoother finish — and finishing then uses a finer-grain wheel [@s7, Machinery's Reference Series No. 38, Cost of Grinding]. Grinding cost is dominated by labour and machine time rather than by the wheel alone [@s7, Machinery's Reference Series No. 38, Cost of Grinding]. A used-machine marketplace lists a used Black & Decker 10-inch bench grinder at an asking price of USD 200, with other used bench grinders in the same asking-price band [@s6, MachineSales.com bench grinders listings].

## Hazards and limits

> **Safety.** A grinding wheel can burst. Immediately before mounting, all wheels shall be closely inspected and sounded by the user (ring test); wheels that sound cracked (dead) shall not be used [@s2, 1910.215(d)(1) Inspection]. Work jammed between the wheel and the rest can break the wheel: work rests are maintained within a maximum opening of one-eighth inch, and the adjustment shall not be made with the wheel in motion [@s2, 1910.215(a)(4)(iv) work rests; @s2, 1910.215(a)(4)(v) adjustment]. On bench and floor grinders the guard's adjustable tongue or the end of the peripheral member at the top shall never exceed one-fourth inch [@s2, 1910.215(b)(9) Adjustable tongue guards]. Forcing a wheel onto its spindle can crack it: flanges between which the wheel is mounted should be at least one-third, and preferably one-half, of the wheel diameter, with leather, blotting paper or rubber compressible washers, and the nut only tight enough to hold [@s1, para. 44e 'Mounting abrasive wheels']. The spindle speed of the machine shall be checked before mounting of the wheel to be certain that it does not exceed the maximum operating speed marked on the wheel [@s2, 1910.215(d)(1)].

ANSI B7.1 prohibits storing abrasive wheels subject to exposure to water or other solvents, to any temperature or humidity condition that causes condensation on the wheels, and to freezing temperatures; wheels must be handled so they are never dropped, rolled hoop-fashion, or stored damaged [@s3, Proper Handling and Storage of Grinding Wheels]. Klingspor's storage specification gives optimum conditions of about 35-50% relative humidity (45% ideal) at 60-80 deg F, in a room whose walls are inside partitions rather than outside walls, away from windows and direct heat; bonded abrasive items stay in original packaging, flat on a shelf or in a cabinet, never on peg boards [@s4, How to Store and Handle Abrasives].

## Use and maintenance

Wheels must be trued with a diamond dresser; an untrued wheel causes vibration and breakage risk [@s1, para. 44f (Dressing the wheels)]. A hard wheel is more likely to change the temperature of the work or to become glazed than a soft one [@s7, Machinery's Reference Series No. 38].

Grinder burn — drawing the temper of a tool edge — is readable without instruments: clean carbon steel grows oxide colors that report temperature, from faint/pale straw at about 390-410 deg F through straw 420-440, dark straw/bronze 450-470, brown-purple 480-500, purple 510-530, blue about 540-570, to gray-blue 590-640 deg F [@s9, Steel Temper Color Chart]. Blue at the edge mid-grind is the classic grinder-burn verdict: that zone has been over-tempered soft, and sanding the color off does not restore hardness [@s9, Steel Temper Color Chart].

In a cold or unheated shop the motor is the condensation risk before the wheel is: motor-storage guidance requires keeping motor winding temperature at a minimum of 5 C above ambient — via space heaters, single-phase trickle heating of one winding, or an auxiliary heat source — precisely so the windings do not sweat [@s8, Nidec/US Motors Long Term Storage Information]. Start-up after storage requires inspecting and cleaning the motor back to as-shipped condition [@s8, Nidec/US Motors Long Term Storage Information].
