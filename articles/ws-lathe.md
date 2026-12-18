---
technology: ws-lathe
revision: A
date: 2026-12-18
facts:
  use: {text: "Round parts: shafts, bushes, pulleys, threads, bores and tapers.", cite: "tc, p. 7-1"}
references:
  tc:
    title: "TC 9-524 Fundamentals of Machine Tools"
    author: "Headquarters, Department of the Army"
    year: 1996
    url: "https://armypubs.army.mil/epubs/DR_pubs/DR_a/pdf/web/tc9_524.pdf"
    type: manual
    access: "Free download. Approved for public release; distribution unlimited."
---
A lathe shapes a workpiece by turning it against a cutting tool. The work is
held and rotated by the machine while the tool is advanced into it; the
basic machine for cutting cylinders has been developed to cut screw threads,
tapers, drilled holes, knurled surfaces and crankshafts [@tc, p. 7-1]. It
makes round parts: shafts, bushes, pulleys, threaded parts and bores.

## Operating principles

Three settings govern every cut [@tc, pp. 7-26 to 7-27]:

- **Cutting speed**: the speed of the work's surface past the tool, in metres
  or feet per minute. It depends on the hardness of the material, the tool
  material, and the feed and depth of cut. Hard materials need lower speeds
  than soft ones, dry cutting lower speeds than cutting with coolant, and
  carbide tools allow two to three times the speed of high-speed steel.
- **Feed**: how far the tool advances along the work in one revolution, in
  mm or inches per revolution. Slender work needs light feeds.
- **Depth of cut**: how far the tool enters the work. General practice is a
  depth of up to five times the feed.

The spindle speed follows from the cutting speed and the diameter being cut:

<div class="eq"><var>n</var> = 1000 <var>v</var> / (π <var>D</var>)</div>

with <var>n</var> in rpm, <var>v</var> the cutting speed in m/min and
<var>D</var> the diameter in mm. In inch units the handbook gives
<var>n</var> = 12 <var>v</var> / (π <var>D</var>), or about
4 <var>v</var> / <var>D</var>, with <var>v</var> in surface feet per minute
and <var>D</var> in inches. Its example: aluminium of ½ inch diameter at
200 ft/min runs at 4 × 200 / 0.5 = 1600 rpm [@tc, pp. 7-26 to 7-27]. The
lower end of a tabulated speed range is used for roughing and the higher end
for finishing [@tc, p. 7-27].

## Variants

- [[ws-lathe-manual]]: the operator moves the tool with handwheels and the
  power feeds.
- [[ws-lathe-cnc]]: motors move the tool under a computer program.

Lathes are also grouped as engine lathes, turret lathes and special-purpose
lathes; turret and special-purpose lathes are production machines
[@tc, p. 7-1].

## Failure modes and safety

The rotating chuck and work catch loose clothing, hair and rags; a chuck key
left in the chuck is thrown when the spindle starts; chips are hot and sharp.
Remove rings and watches, roll sleeves above the elbow, wear eye protection,
remove chuck keys and wrenches before starting, stop the lathe before any
adjustment, know where the emergency stop is, and clear chips with a brush
or pliers, never by hand [@tc, p. 7-4].
