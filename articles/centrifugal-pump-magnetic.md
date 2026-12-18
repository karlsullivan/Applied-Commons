---
technology: centrifugal-pump-magnetic
revision: A
date: 2026-12-18
facts:
  use: {text: "Liquids that must not leak at a shaft seal, such as hydrocarbons and hazardous chemicals.", cite: "pat, Background of the invention"}
  dependencies: {text: "Bought pump with rare-earth or AlNiCo magnets and ceramic or carbide bearings.", cite: "api, pp. 130-131"}
  maintenance: {text: "No seal to replace; the bearings depend on clean liquid and must never run dry.", cite: "api, p. 131"}
  limits: {text: "Clean, particle-free liquid kept below its boiling point throughout the pump.", cite: "pat, Description; api, p. 127"}
references:
  api:
    source: "https://www.911metallurgist.com/wp-content/uploads/2016/01/API-685-Tutorial.pdf"
    author: "Shawn L. Bennett and Jim E. Bryant"
    title: "API 685 tutorial"
    year: 2003
    type: paper
    access: "Proceedings of the Twentieth International Pump Users Symposium. Free download."
  pat:
    source: us-patent-5248245
    type: patent
  ku:
    source: "https://www.klaus-union.com/en/energy-efficent-design/"
    author: "Klaus Union"
    title: "Energy efficient design"
    type: web
    access: "Manufacturer's web page."
  doe:
    source: doe-hi-pumping-sourcebook-2006
    author: "US Department of Energy, with the Hydraulic Institute"
    year: 2006
    type: book
    access: "Free download."
---
A magnetic-drive pump is a centrifugal pump without a shaft seal. The
impeller, its shaft and its bearings are closed inside the pump by a thin,
can-shaped containment shell. A magnet rotor outside the shell, turned by the
motor, drives a second magnet rotor on the impeller shaft inside it, so no
shaft passes from the liquid to the outside [@pat, Background of the invention; @api, p. 127].
The liquid cannot leak along a shaft, which is why these pumps are used for
hydrocarbons and other liquids that must not escape [@pat, Background of the invention; @ku].
The hydraulics, curves and selection are those of any
[[centrifugal-pump|centrifugal pump]]; this article covers what the magnetic
drive changes.

## Magnetic coupling

![Side section through a magnetic-drive pump: motor shaft and outer magnet rotor outside the containment shell, inner magnet rotor and product-lubricated bearings inside it, impeller in the casing.](figures/centrifugal-pump-magnetic.svg "Side section. The containment shell is a static wall: the only seal is a gasket, with nothing turning through it. Part of the pumped flow cools the bearings and the shell.")

In the usual synchronous drive, an outer magnet ring on the motor side and an
inner magnet ring on the impeller shaft lock together through the shell by
the attraction of their poles. The impeller turns at the motor's speed, and
the coupling transmits a fixed maximum torque [@api, p. 127]. API 685
requires rare-earth magnets for synchronous couplings, neodymium-iron-boron
(NdFeB) or samarium-cobalt (SmCo); asynchronous couplings may use rare-earth
or aluminium-nickel-cobalt (AlNiCo) magnets, and AlNiCo tolerates higher
temperatures [@api, p. 131].

For hot liquids an asynchronous torque-ring drive replaces the inner magnets
with a ring of copper bars, turned by the eddy currents the outer magnets
induce in it. With no magnets in the liquid, such pumps run up to 350 °C
(662 °F) without cooling; the tutorial puts synchronous units at up to
500 °F (260 °C) [@api, p. 127].

The coupling is sized for the torque to start the motor, the rated duty with
an allowance for a future increase in head or speed, and, where specified,
running at the end of the curve [@api, p. 131]. Oversizing it is not a free
margin: a larger coupling makes more heat in the shell [@api, p. 132].

## Containment shell

The shell is the pressure boundary between the liquid and the motor side.
When it is metallic, the rotating magnetic field induces eddy currents in it.
These losses heat the liquid, are independent of the hydraulic power and are
significant; their size depends on the shell's material and thickness
[@pat, Background of the invention; @api, p. 132]. API 685 sets 316L
stainless steel as the minimum shell material, and low-hysteresis alloys such
as Hastelloy are used [@api, p. 131]. Non-metallic shells, such as ceramic,
have no eddy-current loss [@pat, Background of the invention; @ku]; one maker
states a range of up to PN 63 and −200 to +550 °C for its ceramic shells [@ku].

## Bearings lubricated by the pumped liquid

The impeller shaft runs in plain sleeve bearings inside the shell, cooled and
lubricated by the liquid being pumped. Bearing materials are usually silicon
carbide, tungsten carbide or carbon, with grooves to flush out particles and
carry heat away [@api, pp. 130–131]. In the design the tutorial describes,
the liquid must have a viscosity of at least 0.2 mPa·s [@api, p. 131]. The
liquid must be free of particles if the bearings are to last
[@pat, Description].

A small part of the flow is led from the discharge through the bearings and
around the shell, picking up the shell's heat, and then returns to the
impeller [@pat, Description]. If that warmed flow returns to the suction, the
liquid can flash to vapour in the magnet area or at the impeller inlet
[@pat, Background of the invention]. The pump is suitable only while the
pressure everywhere in this circuit stays above the vapour pressure of the
liquid at the temperature it reaches [@api, p. 127].

## Selection

Choose a magnetic drive when:

- the liquid is toxic, flammable or environmentally harmful and must not
  leak [@pat, Background of the invention; @ku];
- the liquid is clean, free of particles and lubricates well enough for the
  bearings [@pat, Description; @api, p. 131];
- the liquid stays well below its boiling point through the circulation
  path [@api, p. 127].

Choose a [[centrifugal-pump-sealed|shaft-sealed pump]] when a small leak at
the shaft does no harm: packing is used where leakage is not costly
[@doe, p. 16], and the water lifted for supply, irrigation or a fish tank is
pumped this way. A liquid carrying sand or grit rules out the magnetic drive.

## Failure modes and safety

> **Safety.** The pump is chosen because its liquid is dangerous. A failed shell releases that liquid; protect against dry running and overheating, which are what break the shell.

- **Dry running.** With no liquid the bearings lose their lubrication and
  cooling. API 685 recommends monitoring the pump's power, usually the motor
  current, to detect it [@api, p. 131].
- **Bearing failure.** If a bearing fails, a rotor can rub the shell. API 685
  requires clearances that keep the magnets off the shell under pressure,
  pipe loads and thermal expansion, and a replaceable non-sparking ring that
  stops the outer magnet touching the shell [@api, p. 131].
- **Shell breach.** API 685 allows a secondary containment around the shell,
  with leakage monitoring in the secondary casing [@api, pp. 130–131].
- **Overheating and flashing.** Eddy-current heat in a metallic shell, low
  flow or a liquid near its boiling point can flash the circulating liquid;
  API 685 lists temperature monitoring of the liquid in the rotor chamber
  [@api, p. 131; @pat, Background of the invention].
- **Magnet temperature.** Each magnet material has a maximum operating
  temperature, given in API 685 [@api, pp. 131–132].

Instruments recommended by API 685: motor power, leakage in the secondary
casing, pressure for flashing liquids or a moisture sensor for others, and
temperature of the liquid around the rotor [@api, p. 131].
