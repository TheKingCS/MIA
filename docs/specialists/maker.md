# Making and fabrication

*One of MIA's specialists (DEC-0109). Written by `core/specialists.py` from its workbook (`work/specialists/maker.json`); don't edit by hand.*

Making things: 3D printing, CAD, woodworking, metalwork, laser engraving, enclosures and prototyping (the electronics inside them are the embedded specialist's).

**Limits:** Mains electricity and pressure systems are named as dangerous, with the safe way. Every note says where it comes from; a claim without a source isn't written. When the right answer depends on where someone lives (a code, a law, a licence), the note says so and names who to check with. Nothing about a real person's private life.

**Develops:** skills: Maker, Technology.

## Notes, not confirmed yet

### Choosing filament for an outdoor printed part

Outdoor parts face three things: sun (UV), heat, and water. Pick for all three.
- PLA: easy to print, but it softens around 55-60 °C. A part in summer sun, a car, or a greenhouse can sag or creep under load. It also gets brittle outdoors over time. Use it only for short-lived or shaded, unloaded parts.
- PETG: softens around 80 °C, handles water well, and is fairly tough. It is a good default for outdoor parts that don't need the best UV life. Lighter or opaque colours age better than clear.
- ASA: made to resist UV and weather, and softens around 100 °C. It is the best common choice for parts in full sun all year. It warps, so it needs an enclosed printer, and it gives off fumes (styrene), so ventilate the room.
- ABS: as heat-resistant as ASA, but sunlight yellows it and makes it brittle. Paint it or keep it in the shade.
- TPU: flexible and weather-tolerant. Use it for gaskets, bumpers and seals rather than for structural parts.
Tips: dark colours get much hotter in sun, so pick light colours for parts in direct sun. Use more walls (4 or more) for strength and to keep water out. A UV-resistant paint or clear coat makes any of these last longer. Test one part outside for a season before you make many.

Sources: Prusa Research Knowledge Base, material guides for PLA, PETG, ASA, ABS and TPU (help.prusa3d.com); Reference library: 3D Printing Q&A, 'Waterproof/resistent cutouts'

### Designing a printed enclosure that keeps water out

1. Make the walls watertight. FDM prints can leak through small gaps between layers. Use 4 or more perimeters, a little more extrusion, and solid top and bottom layers. For anything that has to stay dry, coat the inside with epoxy or a sealer, then test it with water.
2. Seal the lid with a gasket. Design a groove in one half and a ridge or flat face on the other. Put an O-ring cord, foam gasket, or printed TPU gasket in the groove. Size the groove so the seal is squeezed but not crushed; an O-ring handbook gives gland sizes. Place screws close together and evenly around the lid, and use heat-set brass inserts so you can open it many times.
3. Make water run off. Give the lid a lip that overhangs the base, mount the box so seams and openings face down, and add a drip loop to every cable.
4. Seal every way in. Use rated cable glands, not plain holes. Mount it with openings on the bottom. A breathable vent membrane stops condensation without letting rain in.
5. Know what the rating means. IP ratings (for example IP65 for water jets, IP67 for brief immersion) come from IEC 60529 and mean the box passed that test. A home-printed box has no rating until it has been tested that way, so don't call it IP-rated.
Safety: if the box will hold mains voltage, use a commercial enclosure that is listed for that use and follow your local electrical code. Who to ask depends on where you live (in the US, the local building or electrical inspector). Keep printed boxes for low voltage.

Sources: IEC 60529, Degrees of protection provided by enclosures (IP Code); Parker Hannifin, Parker O-Ring Handbook (ORD 5700), gland design; Reference library: 3D Printing Q&A, 'Highest Voted 'water-resistance' Questions'

### Sealing buttons, screens, LEDs and ports in a printed case

Openings for buttons, screens, LEDs and ports are where water usually gets in. Ways to seal each one:
- Buttons: buy panel-mount switches that are sealed to a stated IP rating, with their own O-ring and nut. You can also press an ordinary switch through a flexible TPU or silicone layer that has no hole in it.
- Screens: glue a clear acrylic or polycarbonate window over the opening from the inside with a continuous bead of silicone or a gasket, so the screen itself is never at the opening.
- LEDs: don't make a hole. Leave the wall 0.4-0.8 mm thin at that spot, or print that spot in translucent filament, so the light shows through. You can also glue in a sealed light pipe.
- Ports and cables: use IP-rated panel connectors (for example IP67 circular connectors) or cable glands. A plain USB opening isn't sealed; cover it with a tethered cap that has a gasket.
Face every opening down or to the side, never up. Then test the whole case with the spray or soak you expect it to face, with a paper towel inside to show where it leaks.

Sources: Reference library: 3D Printing Q&A, 'Waterproof/resistent cutouts'; IEC 60529, Degrees of protection provided by enclosures (IP Code)

## Open questions

- How do you stop a printed part creeping or loosening under steady load, such as a clamp or bracket?
- What print settings and design rules make heat-set inserts and threads hold reliably in PETG and ASA?
- How do you ventilate a home 3D printer and laser engraver safely, and which materials must never be laser-cut?
