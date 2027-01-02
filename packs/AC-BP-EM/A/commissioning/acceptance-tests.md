# Acceptance tests: AC-BP-EM revision A

Record each result in `test-record.csv`.

| Test | How | Pass |
|---|---|---|
| T1 Supply | Multimeter between 3V3 and G, first without power, then with it | Over 1 kohm; then 3.2 to 3.4 V |
| T2 Ice | Probes in the middle of crushed ice with a little water, stirred, 5 minutes | 0 C within 0.3 after the offset; the offset 1.0 or less |
| T3 Salt | Air sensor over wet table salt in a closed jar, 20 to 25 C, 12 hours | 75 %RH within 3 after the offset; the offset 5 or less |
| T4 Limit | Set "Air alarm below" 2 C above the reading. Wait. Set it back | Horn after 5 to 6 minutes; ends within a minute |
| T5 Lost probe | Pull one probe out of its terminal | "probe 1 lost" after 5 to 6 minutes; ends when it is back |
| T6 Quiet | Press the button during an alarm | Horn stops for an hour, lamp stays on |
| T7 Power | Pull the adapter out for a minute | Limits unchanged; page back within a minute; lowest and highest start anew |
| T8 Sun | Clear noon, no wind. A second thermometer beside it, shaded by a board and fanned | Within 1.5 C |
| T9 Day | `tools/log.py` for 24 hours, a line every 10 minutes | 5 or fewer lines with gaps |
| T10 Season | T2 and T3 again; open the box | As T2 and T3; dry inside |

**If T8 fails** with 1.5 to 3 C: whiter saucers, more wind, or a shadier place. Note the difference and set the heat alarm that much higher.
