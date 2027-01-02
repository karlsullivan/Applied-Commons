# Assembly

AC-BP-EM revision A. Draft: do not build before release. Dimensions are in mm.

## Skills needed

Soldering pins 2.54 apart, using a multimeter, typing commands on a computer.

## Before you start

Time: Not measured. The salt test needs a night
Assistance: One person
Preparation: Read all names printed on your ESP32 and sensor boards and compare them with drawing EM-002

## Steps

1. **Saw the boards, rods and tubes, open the saucers.** Saw arm, back and gusset, drill them. Saw rods and tubes, file the ends. Drill all five saucers together, then cut the opening in four. Paint the wood white twice.
   Tools: Handsaw, hacksaw, file, drill, bits 5 and 8.5, hole saw 40, brush
   Details: arm 240, back 200, gusset 75 | 2 rods of 200 | 10 tubes of 28, all alike within 0.5 | rod holes 35 each side of the middle
   Drawing: Every cut, the saucers
   Check: The saucers slide on both rods.
   If outside limits: Holes that miss: file them, the tubes cover it.
2. **Solder the circuit board.** Solder sockets and terminals, then the parts, then the wires by the drawing. Plug the ESP32 in last. Put 5 V on the USB terminal.
   Tools: Soldering iron, side cutters, multimeter
   Details: numbers are GPIO numbers as printed on the ESP32 | R1 to R5 from the line to 3V3 | C1: long leg to 5 V | lamp: long leg to R7 | horn, lamp and button on wires of 150
   Drawing: The wiring; also drawing EM-002
   Check: T1.
   If outside limits: Under 1 kohm: a solder bridge, look between neighbouring pins. No 3.3 V: 5 V and G swapped.
3. **Load the firmware.** Take the ESP32 out of its sockets. Install ESPHome, write your passwords, plug in the USB lead, run the last command. Later changes go through Wi-Fi. Write the passwords on paper and keep it away from the box.
   Tools: Computer with internet, USB lead
   Details: every password 8 letters or more | name: tunnel, store, bench | the first build takes long and downloads several gigabytes | never USB lead and 5 V terminal together
   Drawing: Commands, and the page
   Check: The phone finds the Wi-Fi ac-NAME; http://192.168.4.1 opens and asks for user grower and the page password.
   If outside limits: Board not found: another USB lead, many only charge. No Wi-Fi: esphome logs monitor.yml.
4. **Fit the box.** Drill underside and lid. Screw the circuit board on four spacers of 5. Glue the horn behind its holes. Glands in, USB lead through the first: cut the small plug off, strip red and black, tape the others.
   Tools: Drill, bits 2, 3, 5, 12, screwdriver
   Details: red to 5 V, black to GND: measure before connecting, lead colours are not a standard | a knot in the lead inside the box
   Drawing: Box, underside, lid
   Check: The lamp flashes every 5 seconds. Button held for 3 seconds: the horn plays three notes.
   If outside limits: No sound: horn is not passive or sits on the wrong pin.
5. **Join the air sensor to its cable.** Solder four cores and C2 to the board, shrink the tube over the joint. Tape the chip, varnish the rest, take the tape off when dry. Connect cable and probes to their terminals.
   Tools: Soldering iron, heat gun, tape, screwdriver
   Details: cable 1.2 m | read the pin names on your board | probes: red V, yellow data, black G
   Drawing: Sensor, probe, varnish
   Check: Air, Humidity and each probe show on the page.
   If outside limits: Alarm says no air sensor: SDA and SCL swapped. A probe gets hot: pull it out, V and G are swapped.
6. **Check the sensors in ice water and over salt.** Hang the probes in ice water and read them. Hang the air sensor over wet salt overnight and read it. Write 0 minus the reading, or 75 minus the reading, as offset in monitor.yml and load it again.
   Tools: Glass, crushed ice, jar, salt, putty
   Details: offsets start at 0.0 in monitor.yml, one for each sensor | probes under water only as far as the sleeve | air sensor dry at all times
   Drawing: Ice water; jar
   Check: T2 and T3, then T4 to T7.
   If outside limits: A probe more than 1.0 off: a fake or broken one, send it back. Humidity more than 5 off: sensor was wet or varnished.
7. **Build the shield.** Screw the back to the arm, the gusset into the corner. Nut and washer on each rod, push them through the arm. Then tube, saucer 1, tube, 2, tube, 3. Tie the sensor between the tubes, cable downwards through the openings. Tube, 4, tube, 5, washer, nut.
   Tools: Two spanners 13, TX20, bit 3
   Details: 2 `S4.5x55` through the back into the arm, 1 through back and 1 through arm into the gusset, holes of 3 first | rims down | sensor chip down, 5 below saucer 3, 10 above its rim
   Drawing: The parts drawn apart
   Check: The sensor touches no saucer and cannot be seen from the side.
   If outside limits: Saucers higher than 22: tubes 10 longer than the rim, rods longer.
8. **Hang shield and box in place.** Screw the back to a post or wall, sensor at the height of the crop. Box in the shade, glands down. Lead the USB lead to a dry socket. Set the limits on the page.
   Tools: TX20, bit 3
   Details: 4 `S4.5x55` | shield out of the draught of a door, 1 m from a heater | adapter outside the damp room or under a cover, 1 m above the floor | probe 50 deep in soil, in the shade
   Drawing: Shield, box, probes
   Check: T8 and T9.
   If outside limits: Page out of reach: move the box nearer to the door, not the sensor.
