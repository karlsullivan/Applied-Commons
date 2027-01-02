# Operating guide: AC-BP-EM revision A

## Every day

- **Lamp:** a short flash every 5 seconds: all is well. On most of the time: alarm. Dark: no power.
- **Page:** join the Wi-Fi ac-NAME, open http://192.168.4.1, user grower.
- **Lowest and highest** count from the last press of "Start lowest and highest again" or the last loss of power.
- **Horn:** press the button for an hour of quiet, then see to the cause. The page says which reading it is.

## First limits

Change them after a few weeks of readings.

| Place | Air below, C | Air above, C | Humidity above, %RH | Probes in |
|---|---|---|---|---|
| Polytunnel, seedlings in it | 2 to 5 | 35 | 95 | soil |
| Propagation bench | 15 | 30 | 95 | tray |
| Root store | 1 | 8 | off (101) | crate, floor, outside air |
| Cold frame | 2 | 30 | off (101) | soil |

- **Tomatoes, peppers and cucumbers** stop growing and suffer well above frost: growers keep tomato plugs at 10 C or more (source S5).
- **Frost:** with the limit at 2 C about 24 minutes stay until 0 C when it cools by 3 C an hour. Leaves under a clear sky get colder than the air: 4 or 5 C gives more time.
- **A probe without limits** is set to -30 and 125 and stays silent.

## Reading the numbers

| You see | It means |
|---|---|
| Dew point within 2 C of the coldest surface | Water will condense on it: vent, or warm that surface |
| Vapour deficit under 0.4 kPa for hours | Plants hardly drink, mould spreads: vent |
| Vapour deficit over 1.6 kPa | Seedlings wilt: shade, damp the floor |
| Humidity always 95 or more in a store | Normal for roots; the last digits mean little there |

The two limits for the vapour deficit are common advice among growers, not taken from a source read for this revision.

## Readings in a spreadsheet

A computer in the box's Wi-Fi, in the pack's folder:

    python3 tools/log.py http://192.168.4.1 PAGE_PASSWORD readings.csv 10

One line every 10 minutes, as long as the program runs.

## In your own Wi-Fi

Take the marks off the two lines in `firmware/monitor.yml` and load it again. The box is then at http://NAME.local as well. Do not open it to the internet.

## If something is wrong

| What you notice | Look for |
|---|---|
| "no air sensor" | Cable; SDA and SCL; the sensor's 3.3 V |
| A probe shows 85 C | It lost power for a moment: tighten the red wire |
| A probe comes and goes | Water in the splice, loose terminal |
| Humidity stands at 100 | Water on the chip: dry it in room air for a day |
| Limits changed by somebody | Page password known: change it in secrets.yaml |
