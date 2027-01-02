# Design basis: AC-BP-EM revision A

## Need and use

- **Capability:** know the climate a crop or a store stands in, and hear of frost and heat in time.
- **Enables:** deciding when to vent, cover, water or heat; judging a tunnel, a store or a bench by numbers.
- **Replaces:** a thermometer you have to walk to.
- **Depends on:** a 230 V socket in a dry place within reach of a USB lead, or a 12 V system with a USB outlet.

## When to build it

| You have | Build |
|---|---|
| A tunnel, bench or store whose harvest depends on limits | This, one box for each place |
| One place you walk past every day | A thermometer with lowest and highest |
| Something that must switch by itself | A bought thermostat. This box has no outputs |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Watching growing and storage places. |
| Required performance | Air within 0.5 C in the shade and 1.5 C in the sun; humidity within 6 %RH; probes within 0.3 C at 0 C. |
| Capacity and working envelope | One air sensor, three probes with 3 m of cable. |
| Operating environment | Damp, dusty, up to 45 C at the box. Sensors to 60 C. |
| Duty cycle | Always on. |
| Accuracy and tolerances | Every sensor checked at one known point: ice water, wet salt. |
| Available materials and components | Common modules, a junction box, saucers, a board. |
| Manufacturing constraints | Hand soldering, no ordered circuit board. |
| Maintenance requirements | Every sensor on its own screw terminal, changed without soldering. |
| Safety requirements | Only 5 V at the place. |
| Cost constraints | 89.79 EUR in whole packs. |
| Acceptance criteria | Tests T1 to T10 (`commissioning/acceptance-tests.md`). |

## How it works

- **Box:** an ESP32 board reads all sensors every 30 seconds and serves a page over its own Wi-Fi.
- **Alarm:** a reading must stay outside its limit for 5 minutes. It ends 0.5 C (2 %RH) inside the limit, so it does not chatter. A sensor that worked and then gives nothing for 5 minutes sounds the alarm too.
- **Shield:** saucers upside down, 10 mm of air between them. The sensor hangs under the third: rain and sun do not reach it, wind does.
- **Probes:** each has its own pin. Any probe fits any terminal without setting an address.
- **Rules apart from the electronics:** `firmware/alarm.h` runs on any computer, with `firmware/test_alarm.cpp`.

## What was checked, what was not

- `monitor.yml` passes the check of ESPHome 2026.12.3.
- The rules pass their 14 tests. The same configuration was built for a PC with scripted readings in place of sensors: cold, a lost air sensor, a lost probe, probes never plugged in and the quiet button did what they should.
- **Not done:** building it for the ESP32, running it on one, looking at the page.

## Assumptions and limits

Assumptions A1 to A5 are in `engineering/calculations/results.md`.

- The highest use of a limit is 0.82 (S7: no pin gives more than it can).
- **No power, no alarm.** The lamp's short flash every 5 seconds is the sign of life. A power bank that charges and feeds at once bridges some hours.
- **The horn is where the box is.** To hear it in the house, hang the box in the house and lead the probes out, or join the box to the home Wi-Fi and let another program watch it.
- **In damp stores humidity reads too high.** After 60 hours above 80 %RH the sensor drifts by about 3 %RH and comes back in drier air (source S1).
- **A home-made shield in full sun and still air can read too high.** Ad hoc shields in one study were 0.8 to 3.0 C off (source S4). Test T8 measures this one.

## Acceptance criteria

1. The model checks C1 to C13 and the calculation checks S1 to S11 pass.
2. Tests T1 to T7 pass before anything depends on it. T8 to T10 follow in use.
3. An independent review is recorded and the maintainer releases the revision.
