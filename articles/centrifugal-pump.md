---
technology: centrifugal-pump
revision: A
date: 2026-12-18
facts:
  use: {text: "Motorised supply from surface water and shallow wells; transfer, irrigation and circulation.", cite: "neh, General"}
  capacity: {text: "Moderate to large flows. The pump must sit within about 6 m (20 ft) of the water surface, or in the water.", cite: "neh, Centrifugal pumps, General"}
  energy: {text: "Electric motor or engine; most are driven by AC motors.", cite: "doe, p. 5"}
  dependencies: {text: "Bought pump; electricity or fuel; seals and bearings as spares.", cite: "doe, p. 16"}
  maintenance: {text: "Low: bearings, packing or seal, wear rings.", cite: "doe, pp. 4, 16"}
references:
  doe:
    source: doe-hi-pumping-sourcebook-2006
    author: "US Department of Energy, with the Hydraulic Institute"
    year: 2006
    type: book
    access: "Free download."
  neh:
    title: "National Engineering Handbook, Section 15 (Irrigation), Chapter 8: Irrigation Pumping Plants"
    author: "USDA Soil Conservation Service"
    url: "https://irrigationtoolbox.com/NEH/Part623_Irrigation/neh15-08.pdf"
    type: manual
    access: "Free download. US government work, public domain."
---
A centrifugal pump raises the pressure of a liquid with a spinning impeller.
The impeller gives the liquid speed, and the casing around it slows the
liquid down again so that the speed becomes pressure [@doe, pp. 3, 37]. It
is by far the most common type of pump, because it is simple and safe to
operate, needs little maintenance and lasts a long time [@doe, pp. 4, 14].
Unlike a piston or other positive-displacement pump, it does not move a fixed
volume per turn: at a given speed, the higher the head it works against, the
less it delivers [@doe, p. 4].

## Operating principles

![Section through a volute-casing centrifugal pump: water enters at the eye, the impeller vanes throw it outward, and the volute widens towards the discharge.](figures/centrifugal-pump-volute.svg "Section through the volute. Water enters at the eye, leaves the impeller tips at speed and slows in the widening volute, where its speed becomes pressure.")

A motor or engine turns an impeller fitted with vanes inside a casing full of
water. Water enters at the centre of the impeller, the eye, and the vanes
carry it outward to the rim; the fast-moving water then enters the volute or
diffuser, a passage that widens towards the discharge. As it slows there, its
kinetic energy becomes pressure [@doe, p. 37; @neh, Centrifugal pumps, Operation].

Pump output is given as **head**: the height of a column of the pumped liquid
that the pressure rise would support, in metres or feet [@doe, p. 37]. The
power delivered to the water is the product of flow, head and the liquid's
weight per unit volume:

<div class="eq"><var>P</var><sub>h</sub> = <var>ρ</var> <var>g</var> <var>Q</var> <var>H</var></div>

where <var>P</var><sub>h</sub> is the hydraulic power (W), <var>ρ</var> the
density (1000 kg/m³ for water), <var>g</var> 9.81 m/s², <var>Q</var> the flow
(m³/s) and <var>H</var> the head (m). The sourcebook gives the same equation
in US units, fluid power (hp) = <var>H</var> <var>Q</var> × specific gravity /
3960, with <var>H</var> in feet and <var>Q</var> in US gallons per minute [@doe, p. 9].
The shaft power is higher, because the pump wastes some of it: efficiency is
the hydraulic power divided by the shaft power, and pump efficiencies range
from about 35% to more than 90% [@doe, p. 9].

A centrifugal pump cannot pump air. Its casing and suction pipe must be full
of water before it starts: it must be *primed* [@neh, Centrifugal pumps, Operation].
A pump set above the water draws water up by lowering the pressure at its
inlet, and that suction lift is limited: the practical limit is about 6 m
(20 ft), and lifts above that are too high for efficient operation
[@neh, Centrifugal pumps, General; @neh, Trouble checklist].

## Construction and components

![Side section through an end-suction pump with a shaft seal: casing, impeller, wear ring, shaft seal, bearings and coupling to the motor.](figures/centrifugal-pump-section.svg "Side section through an end-suction pump. The shaft passes through the casing at the seal; the bearings carry the impeller's thrust and radial loads.")

- **Impeller.** The rotating wheel of vanes. Its diameter and vane shape set
  the head and flow; one casing can often take several impeller sizes, and an
  impeller can be trimmed to fit a duty [@doe, pp. 38, 49].
- **Casing.** A volute or diffuser that collects the water from the impeller
  and turns its speed into pressure [@doe, p. 37].
- **Wear rings.** Close-clearance rings between the impeller and the casing.
  As abrasion widens the gap, more water leaks back from the high-pressure
  side to the low-pressure side and the efficiency falls [@doe, p. 16].
- **Shaft seal.** Where the shaft enters the casing, packing or a mechanical
  seal stops the leak. Packing is cheaper and is used where some leakage does
  not matter; it is adjusted to leave a small flow for cooling and
  lubrication. Mechanical seals, used on most pumps sold today, seal better
  but cost more [@doe, p. 16]. A magnetic drive removes the seal altogether
  (see Variants).
- **Bearings.** Thrust and radial bearings carry the shaft; load,
  lubrication, temperature and vibration set how fast they wear [@doe, p. 16].
- **Drive.** Most pumps are driven by electric motors, and AC motors are the
  most common [@doe, p. 5]; see [[mech-electric-motors]].

The horizontal pump, with a vertical impeller on a horizontal shaft, costs
less, is easier to install and easier to reach for maintenance, but needs
more floor space. A vertical pump can be lowered into a pit or sump to keep
the suction lift within limits; one set with its impeller under water needs
no priming, but its shaft bearings are harder to look after
[@neh, Centrifugal pumps, General].

## Variants

By how the drive reaches the impeller:

- [[centrifugal-pump-sealed]]: the shaft passes through the casing at
  packing or a mechanical seal. The usual pump for water.
- [[centrifugal-pump-magnetic]]: a magnetic coupling turns the impeller
  through a closed shell, with no shaft seal, for liquids that must not leak.

By the shape of the impeller, from radial to axial flow, measured by the
specific speed <var>N</var><sub>s</sub> = <var>n</var> √<var>Q</var> /
<var>H</var><sup>3/4</sup> (<var>n</var> in rpm, <var>Q</var> in US gpm,
<var>H</var> in feet per stage). Standard impellers range from 500 to 10,000,
and those between 2,000 and 3,000 are usually the most efficient [@doe, p. 39].
Propeller (axial-flow) pumps deliver large flows at low head, as in
drainage, and deep-well turbine pumps are multistage pumps set in a well
below the reach of suction [@neh, General].

## Applications

Suited to:

- moving water from rivers, lakes, reservoirs and shallow wells where the
  pump can stand within suction reach of the water [@neh, Centrifugal pumps, General];
- irrigation and transfer against total heads above about 4 m (12 ft), where
  centrifugal pumps run efficiently over a wide range of conditions
  [@neh, General];
- circulation in recirculating systems, such as the water loop of
  [[system:aquaponics]].

Not suited to:

- deep wells with the pump at the surface: below the suction limit the pump
  goes into the well, as a submersible or deep-well turbine pump
  [@neh, General];
- small flows at high head, where reciprocating pumps are more efficient
  [@neh, General];
- liquids that must not leak at a shaft seal: use a
  [[centrifugal-pump-magnetic|magnetic-drive pump]].

## Selection and sizing

![Pump and system curves: head falls as flow rises; the system needs its static head plus friction that rises with flow; the operating point is where they cross, best near the best efficiency point.](figures/centrifugal-pump-curves.svg "Performance curves (shapes only, not a particular pump). The pump runs where its head curve meets the system curve.")

A pump runs where its own head–flow curve meets the system curve: the head
the pipework needs at each flow, which is the static lift plus friction that
grows with flow [@doe, pp. 15, 39]. Selection is therefore a matter of
finding a pump whose curve crosses the system curve at the required flow,
close to the pump's best efficiency point (BEP).

1. Set the flow the system must deliver.
2. Work out the system curve from the pipe length and size, the fittings
   and valves, and the static head [@doe, p. 39].
3. Work out the net positive suction head available at the pump inlet,
   NPSH<sub>A</sub>, from the suction source [@doe, p. 39].
4. From manufacturers' family curves, choose pumps that cover the duty, then
   read each pump's curve for the impeller size, efficiency and power
   [@doe, pp. 37–39].
5. Prefer a pump whose BEP lies near the normal operating point: at the BEP
   the efficiency is highest and the radial bearing loads lowest
   [@doe, p. 14].
6. Check that NPSH<sub>A</sub> exceeds the pump's required NPSH by at least
   25% over the whole flow range [@doe, p. 38].
7. Size the motor for the shaft power at the operating point.

Worked example (calculated here): 2 L/s against 20 m of total head needs
<var>P</var><sub>h</sub> = 1000 × 9.81 × 0.002 × 20 = 392 W of hydraulic
power. At an assumed pump efficiency of 50%, the shaft power is 785 W, so a
motor of about 1 kW would be chosen. The efficiency must come from the chosen
pump's curve.

**Speed and impeller size.** Flow varies directly with speed, head with the
square of speed and power with its cube; for small changes of impeller
diameter at constant speed the same relations hold for diameter
[@neh, Centrifugal pumps, Characteristics; @doe, p. 50]. A 20% increase in speed gives 20% more
flow and 44% more head [@neh, Trouble checklist]. Oversized pumps are common
and costly: they run inefficiently, noisily and with vibration [@doe, p. 14];
trimming the impeller brings an oversized pump back to its duty
[@doe, p. 49].

## Performance

- Head falls as flow rises. A flat curve means a small change of head moves
  the flow a lot, which can make control unstable; low-specific-speed pumps
  whose curve droops at low flow can "hunt" between two operating points
  [@doe, p. 15].
- Power rises with flow on a radial pump, so the load is smallest with the
  discharge closed. Starting against a closed valve and opening it once the
  pump is up to speed reduces the strain on the motor and its controller
  [@doe, p. 17].
- Away from the BEP, wear in bearings and mechanical seals increases
  [@doe, p. 37].

## Operation and maintenance

- **Priming.** Fill the casing and suction pipe before starting: by a foot
  valve and a water supply, a hand primer, an exhaust or manifold primer, or
  a vacuum pump. A self-priming pump is filled by hand once; it then separates
  the air from the water in a chamber above the impeller until it is primed,
  and a check valve keeps it full. Self-priming pumps are mostly small
  [@neh, Priming].
- **Suction line.** Most centrifugal pump troubles, other than mechanical
  failures, start in the suction line: air leaks at joints, foot valves and
  fittings. Keep the suction short, tight, rising steadily to the pump and
  screened against debris [@neh, Trouble checklist; @neh, Installation].
- **Bearings.** Vibration checks, temperature checks and oil analysis show
  when to replace them [@doe, p. 16].
- **Packing and seals.** Packing needs regular adjustment; a mechanical seal
  is replaced when it leaks. Seal faces fail from contamination,
  overheating through poor lubrication and bad installation [@doe, p. 16].
  See [[pump-seal-replacement]].
- **Wear rings.** Set to the manufacturer's clearance at installation and
  reset at overhaul or when performance falls [@doe, p. 16].

Fault finding [@neh, Trouble checklist]:

| Symptom | Common causes |
|---|---|
| Fails to prime | Air leak in the suction line, a threaded joint, a gasket or a worn shaft seal; debris in the check valve; plugged suction or collapsed suction hose |
| Too little flow or head | Speed too low; clogged strainer or foot valve; air leak; suction lift too high or suction line too long; worn wear rings; clogged impeller |
| Takes too much power | Speed above rating; head below rating, so too much water is pumped; bent shaft, binding parts, over-tight packing or misalignment |
| Leaks at the stuffing box | Packing worn, badly fitted or the wrong kind; scored shaft |
| Noisy | Cavitation from too high a suction lift; worn bearings, bent shaft or misalignment |

## Failure modes and safety

- **Cavitation.** When the pressure at the inlet falls below the liquid's
  vapour pressure, vapour bubbles form and then collapse violently, eroding
  the impeller and casing and wearing bearings and seals faster. It sounds
  like marbles in the pipe. It usually happens at high flow, far right on the
  curve; the remedy is enough NPSH margin [@doe, pp. 14, 38].
- **Internal recirculation.** At low flow, water leaving the impeller forms
  damaging vortices. Respect the manufacturer's minimum flow [@doe, p. 15].
- **Closed discharge.** Controlling flow by a bypass avoids choking the pump
  off entirely (deadheading) [@doe, p. 51].
- **Loss of prime.** Air drawn in at the suction stops delivery
  [@neh, Trouble checklist].

The pump itself is not safety-critical for drinking water, but it must not
contaminate the water it lifts; see [[cap:water-lifting]].
