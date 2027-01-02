# Calculations: AC-BP-EM revision A

Written by `calc.py` from `design/parameters.json` (sha256 `d2e251cfb78e`), with accalc version 4. The geometry checks are in `design/model-report.md`. Loads are multiplied by 1.5.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the air sensor's signal rises in time | 461 ns | 1e+03 ns | 0.46 | yes |
| S2 | the sensor can pull the signal down | 1.03 mA | 3 mA | 0.34 | yes |
| S3 | a probe's signal rises in time | 1.97 us | 5 us | 0.39 | yes |
| S4 | the sensor keeps its voltage while its heater runs | 19.4 mV | 100 mV | 0.19 | yes |
| S5 | the board's regulator carries everything at once | 647 mA | 800 mA | 0.81 | yes |
| S6 | a 1 A adapter is enough | 808 mA | 1e+03 mA | 0.81 | yes |
| S7 | no pin gives more than it can | 33 mA | 40 mA | 0.82 | yes |
| S8 | the box stays cool enough for the board | 47.8 C | 85 C | 0.56 | yes |
| S9 | the frost alarm comes before the frost | 0.783 K | 2 K | 0.39 | yes |
| S10 | humidity is as good as it needs to be | 4.8 %RH | 6 %RH | 0.80 | yes |
| S11 | the arm holds in a storm | 23.4 N | 264 N | 0.09 | yes |

Governing: S7 at 0.82.

## Basis of each check

- **S1:** 3197 ohm with 170 pF; 1000 ns is allowed up to 100 kHz, the bus runs at 20 kHz.
- **S2:** both pull-ups together.
- **S3:** 3.0 m of cable; the box looks about 10 us after it lets go.
- **S4:** 0.19 ohm there and back.
- **S5:** sending, sensor heater, horn, lamp and three probes.
- **S6:** with a quarter to spare.
- **S7:** horn 33 mA behind 100 ohm, lamp 4 mA behind 330 ohm.
- **S8:** 0.65 W make it 3 K warmer than air of 45 C. In the sun it gets hotter: shade it.
- **S9:** sensor error 0.5 K, 0.3 K lost while it waits; 24 minutes stay until 0 C.
- **S10:** typical error of a new SHT40 and its drift after 60 hours above 80 %RH.
- **S11:** wind 11 N on the saucers; two screws into the end of the arm, gusset not counted.

## Use

- About 8 kWh of electricity a year.

## Assumptions

- A1: cable has 100 pF a metre, sensor and pins together 50 pF. A bought SHT4x board carries its own pull-ups of 10 kohm.
- A2: ESP32 board: 500 mA for moments while it sends, 130 mA on average; regulator for 800 mA; a pin gives 40 mA at most; air round it up to 85 C.
- A3: a closed box gives off 6 W/m2K from its whole surface.
- A4: on a clear night the tunnel cools by 3 K an hour.
- A5: arm, saucers and sensor weigh 1 kg; a screw in end grain holds a third of what it holds across the grain (11 N/mm2).
