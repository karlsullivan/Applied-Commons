# Selection: AC-BP-EM revision A

- **Route:** original design, AC candidate `ac-bp-em`, on the open firmware ESPHome (graph: `ctrl-esphome`).
- **Licence:** ESPHome's C++ part is under GPL-3.0, the rest under MIT. It is not in this pack: the builder loads version 2026.12.3. `monitor.yml` and `alarm.h` were written for this pack and are under GPL-3.0-or-later.

| Design looked at | Why not used |
|---|---|
| Printed radiation shield (graph: `appropedia-printed-radiation-shield`) | Needs a 3D printer. It fits: sensor board of 20 x 30 or less |
| Climaduino, thermostat with humidity (graph: `ctrl-climaduino`) | Made to switch an air conditioner; not opened for this revision |
| Cellar monitors in the graph (`mon-cellarwarden`, `mon-cellar-monitoring-arduino`) | No licence that allows reuse |

| Choice | Instead of | Why |
|---|---|---|
| ESPHome | Own firmware | Drivers, page, updates and passwords exist and are maintained. Only the alarm rules are new |
| Own Wi-Fi | Home Wi-Fi or a cloud | Works in a field; nobody else holds the data |
| SHT4x | DHT22, BME280 | Has a heater against drift in damp air |
| One pin for each probe | All probes on one wire | A changed probe needs no new address |
| Saucers | Printed shield | In every garden shop |
| Horn on the box | Message to a phone | Needs no service. It reaches only as far as it sounds |
| No outputs | Relays for fan and heater | A program fault then costs a warning, not a fire. Switching is a pack of its own |
