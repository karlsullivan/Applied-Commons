---
technology: ws-gear-cutting-slotting
revision: A
date: 2026-12-29
facts:
  use: {text: "Gear teeth are generated on a hobbing or shaping machine, and keyways and internal forms are cut on a slotting machine.", cite: "s1, Uses and Types sections"}
  capacity: {text: "Hobbing is a relatively fast and inexpensive generating process used for a broad range of parts and quantities.", cite: "s2, History and Process sections"}
  dependencies: {text: "A universal knee-and-column milling machine can hob gears when the work is geared to the hob through the dividing head; commercial attachments for this were available by 1909.", cite: "s4, Gear-Cutting Machinery (Flanders, 1909)"}
  limits: {text: "Cycloidal-type gears need a different hob for each module, ratio and tooth count.", cite: "s2, Uses section"}
references:
  s1:
    title: "Shaper - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Shaper"
    type: web
  s2:
    title: "Hobbing - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Hobbing"
    type: web
  s3:
    title: "American Machinist Gear Book (1910), full text via archive.org djvu.txt"
    url: "https://archive.org/details/americanmachini04logugoog"
    type: book
  s4:
    title: "Gear-Cutting Machinery (Flanders, 1909), full text via archive.org djvu.txt"
    url: "https://archive.org/details/gearcuttingmachi00flan"
    type: book
  s5:
    title: "Gears and Gear Cutting (1944), full text via archive.org djvu.txt"
    url: "https://archive.org/details/gears-and-gear-cutting"
    type: book
  s6:
    title: "Cutting Gear Teeth (Cincinnati Milling Machine Co., 1952), full text via archive.org djvu.txt"
    url: "https://archive.org/details/1952-cutting-gear-teeth"
    type: manual
  s7:
    title: "Tips for chatter-free Woodruff keyway cutting (Practical Machinist forum)"
    url: "https://www.practicalmachinist.com/forum/threads/tips-for-chatter-free-woodruff-keyway-cutting.343422/"
    type: web
  s8:
    title: "Keyway Machining: A Complete Guide (RichConn)"
    url: "https://richconn.com/keyway-machining"
    type: web
  s9:
    title: "Woodruff Key Fitting (Moss Motors PDF)"
    url: "https://mossmotors.com/media/instructions/WOODRUFFKEYS_INFO_WEB.pdf"
    type: web
  s12:
    title: "Fuchs Lubricants application guide for cutting oils (PDF)"
    url: "https://www.fuchs.com/fileadmin/se/Downloads/English/Application_guides/Applicationguide_Cutting-oil_EN.pdf"
    type: manual
---

Gear cutting and keyway slotting produce the toothed wheels and slotted hubs that transmissions and machines depend on. Gear teeth are generated on a hobbing or shaping machine, while keyways and internal forms are cut on a slotting machine [@s1, Uses and Types sections]. The work belongs to [[cap:ws-machining|the precision machining capability]].

## How it works

Hobbing generates gear teeth continuously: a rotating hob meshes with the blank while the blank is indexed, so the whole width and circumference are covered in one continuous cut [@s2, Process section]. A universal knee-and-column milling machine can hob gears when suitable connections are made between the work and the cutter spindles, with the dividing head gearing the blank to the hob [@s4, Gear-Cutting Machinery]. In a small-workshop arrangement the workpiece is mounted between centres on a universal milling machine with an indexing drive from the hob, the dividing-head dog removed so the hob drives the wheel, and teeth cut in multiple passes reaching full depth on the last revolution [@s6, Cutting Gear Teeth].

Shapers and slotters cut keyways, splines and internal gear teeth with a reciprocating single-point tool, the same principle used for keyways in pulley hubs [@s1, Uses and Types sections; @s4, Gear-Cutting Machinery].

## Choosing and performance

Hobbing machines were patented by Christian Schiele in 1856 and advanced by Herman Pfauter in 1897; hobbing is relatively fast and inexpensive and is used for a broad range of parts and quantities [@s2, History and Process sections]. A 1944 gear-cutting text describes hobbing as the most accurate spur-gear generating process because the cut is continuous, with no change in speed anywhere on the machine and thus no possibility of introducing error by variation of stress [@s5, Gears and Gear Cutting (1944)].

For keyways, vendor comparisons divide the methods by width and geometry: keyway milling with Woodruff cutters, slot end mills or angle heads covers roughly 2-25 mm widths, broaching is the method for internal hub keyways, and EDM suits blind holes and sharp 90-degree corners, with typical achievable tolerance quoted as +/-0.01 mm [@s8, Keyway Machining guide].

## Hazards and limits

Workpieces must be rigidly held in a vise or clamped to the table before cutting; a poorly secured workpiece can be drawn into the reciprocating cutter or ejected [@s1, Process section]. Cycloidal-type gears require a different hob for each module, ratio and tooth count, making hobbing ineffective for small-volume cycloidal production [@s2, Uses section]. Shapers and slotters have been largely superseded by CNC milling, grinding and broaching for production work; they remain economic mainly for one-off or repair quantities [@s1, History section].

## Use and maintenance

For gears that are to be hardened, keyway corners must be filleted, with the top of the key beveled off to suit, otherwise a crack is very liable to start from the sharp corner of the keyway; this rule is recommended for all keyways [@s3, American Machinist Gear Book]. For machine tools and automobiles the Woodruff key is generally used, with standard keyseat tables available [@s3, American Machinist Gear Book]. A practitioner field report, not an independently measured result, describes chatter remedies for 808 Woodruff cutters in medium-carbon steel: feeding harder rather than lighter, keeping stick-out short in a rigid holder, entering at a slight angular path instead of a straight plunge, and leaving ten to twenty thousandths of an inch for a finishing pass [@s7, Tips for chatter-free Woodruff keyway cutting (Practical Machinist forum)]. A Woodruff key must sit flat and snug in its seat or the curved-bottom profile lets it slide out; a tight key is remedied by filing thickness, a loose fit by peening or adhesive [@s9, Moss Motors technical note].

Cutting-oil storage matters in cold shops: lubricant application guides direct storage between +5 C and +30 C to keep emulsions stable and oils from separating or freezing [@s12, Fuchs cutting-oil application guide].
