# P1 · Night Friends: concept notes (REV B · H2C edition · 2026-12-19)

**Stage: 2D concept, before 3D.** No meshes, STL files or renders until this sheet is signed off.
Every safety and performance figure here is a **design target that still needs testing**. None of them is a certified result.

Files in this folder:

- `P1_Night_Friends_A3.pdf`: the sheet as a vector PDF (A3 landscape).
- `P1_Night_Friends_A3.png`: the same sheet at 300 dpi.
- `night_friends_p1.py`: the generator. It needs numpy, matplotlib and shapely. Run it with `python3 night_friends_p1.py [--out DIR] [--dpi 300]`. Fonts come from `./fonts` or from the folder named in `NF_FONT_DIR`.

## Brief, as understood

1. The sheet adds three original 3D-printed nightlights for a child's room to the Afterglow / Organic Air series. They share one sealed 5 V light engine called the SEED.
2. The look follows the liked references: a chunky friend sits up with its feet forward and its eyes closed, and holds its light up high. Fabric shades and soft-toy surfaces are replaced by printed, airy shades and a wipe-clean body.
3. Printer: Bambu Lab H2C. The dual-nozzle envelope is 300 × 320 × 320 mm, and Vortek allows up to 7 materials per job. Each friend is planned as at most 3 jobs and at most 4 colours, printed in colour with no paint.
4. Safety spine: 5 V SELV at no more than 1.5 W, outer surfaces below 40 °C, 2200 K with CRI 90+ and an 1800 K amber mode, everything fused, the 4/12/14 mm opening rules, 15° tilt stability, rear cable exit and wipe-clean surfaces. All of these are targets to verify.
5. The output is this A3 sheet plus these notes. The sheet makes no "safe", "certified" or health claims, and it is not a toy, sleep aid or medical device.

## From the references to a printed design

| Reference idea | Printed version |
|---|---|
| Plush body, knit or fabric texture | A hollow PETG body in fused colour (oat, cream, teal). An optional shallow printed texture is listed below as an open decision. |
| Fabric drum or heart shade | A shade that is itself a thing from the friend's world: a dandelion clock, a leaf umbrella or bubbles from a spout. Each is printed in thin opal or translucent PETG with open bays for airflow. |
| Bulb in the shade | The sealed SEED module: an opal shell 1.0 mm thick, Ø40 × 56, welded to its collar and fixed with a T10 screw. The bulb sits at least 18 mm from the shell. |
| Arms raised to hold the light | The paws are fused to the stalk, collar or spout. The body or stem is the cable channel. |
| Sits straight on the furniture | A low ballasted plinth with a TPU anti-slip ring, the driver and the rear USB-C inlet. |
| Embroidered face | A sleepy face, blush and toe pads printed in colour and flush with the surface. Nothing is stuck on. |

The characters are original. They are not copies of the reference dinosaur, unicorn or bear, and no brand marks are used.

## Concept line-up

| | Hush | Sprout | Puddle |
|---|---|---|---|
| **Species / theme** | Moon hare holding a dandelion clock gone to seed | Dormouse holding a pleated leaf like an umbrella | Baby whale sitting on its curled tail, blowing a bubble spout |
| **Size (overall)** | Ø190 plinth × H 290; shade Ø140; stalk Ø28 | Ø200 plinth × H 270; leaf Ø250; stem Ø30 | 220 × 160 plinth × H 260; spout 124 high |
| **Shade concept** | 12 fused radial petals of 1.2 mm opal PETG with a Ø3 bead on each edge. They surround the opal seed. Bays are ≥ 14 mm (16.4 mm at the inner edge) and the open crown vents warm air. | A peltate leaf of 1.8 mm translucent sage PETG. 10 raised veins (3 mm, R1.5) pleat and stiffen it. 4 air slits of 40 × 14 mm with R7 ends. The SEED sits in an opal bud under the hub. | 5 fused bubbles of 1.4 mm opal PETG. Necks are ≥ 22 mm (smallest 25.1) with R6 crevices. The seed sits in the lowest bubble. |
| **Light character** | A starburst halo: the petal edges catch the light and the bays let it out. | Dappled: a green-gold leaf above and a warm pool of light on the friend below. | A rising column: brightest at the bottom, fading to a pale top. |
| **Control (target)** | Stroke the ear: 100 / 30 / 1 % / amber / off | Touch the tail tip to step | Tap the brow to step |
| **Palette** | Oat body, blush cheeks and pads, cocoa ear tips, opal puff | Cream body, caramel ears and plinth, sage leaf, opal bud | Deep teal body, bone belly and face, sand plinth, opal spout |
| **H2C jobs / materials** | 3 jobs: (1) hare and stalk in oat, blush and cocoa, 0.4 nozzle; (2) plinth in oat with TPU, 0.6; (3) puff in opal, printed upright with no supports, 0.4 | 3 jobs: (1) dormouse and stem in cream and caramel, 0.4; (2) plinth in caramel with TPU, 0.6; (3) leaf in sage with the opal bud, BVOH under the canopy only, 0.4 | 3 jobs: (1) whale in deep teal and bone, 0.4; (2) plinth in sand with TPU, 0.6; (3) spout in opal, BVOH under 2 offset bubbles, 0.4 |
| **Safety notes (targets)** | Ear tips R8, at least 14.5 mm clear of the puff. The paw is fused to the stalk with 13.6 mm clear of the head. The touch pad is sealed inside the ear. The tall shade puts the tilt test first. | The paws are fused to the collar and the pocket above the crown is 15.5 mm wide (≥ 12 rule; to be re-checked in 3D). The leaf rim sits 62 mm clear of the ears. The wide canopy makes this the friend most at risk of tipping: test 15° with the leaf on. | Bubbles that do not touch keep gaps of at least 15.6 mm (≥ 12 rule). Flippers are R8, and the fluke is fused to the body and plinth. The cable runs inside the body. |

All three share these parameters:

- Layers 0.16–0.20 mm.
- 0.4 mm nozzle for bodies and shades, 0.6 mm for plinths and lids.
- No supports on visible faces.
- PLA or PETG for prototypes, with the chamber cool and vented.

## Part fit (from the sheet; dual-nozzle envelope 300 × 320 × 320, plus a 5 mm brim)

| ID | Part | X × Y × Z (mm) | Nozzle | Fit |
|---|---|---|---|---|
| H1 | hare + stalk | 155 × 110 × 185 | 0.4 | ✓ |
| H2 | plinth + lid | 190 × 190 × 24 | 0.6 | ✓ |
| H3 | puff shade | 140 × 140 × 142 | 0.4 | ✓ |
| S1 | dormouse + stem | 137 × 115 × 155 | 0.4 | ✓ |
| S2 | plinth + lid | 200 × 200 × 22 | 0.6 | ✓ |
| S3 | leaf + opal bud | 250 × 250 × 95 | 0.4 | ✓ |
| P1 | whale + tail | 209 × 130 × 120 | 0.4 | ✓ |
| P2 | puddle + lid | 220 × 160 × 18 | 0.6 | ✓ |
| P3 | bubble spout | 80 × 70 × 124 | 0.4 | ✓ |
| C1 | SEED shell ×3 | 40 × 40 × 56 | 0.4 | ✓ |

These bounding boxes are 2D-stage estimates. Confirm them in the slicer once the parts are modelled.

## Assumptions

- The references set the pose and mood only. The characters, faces and shades are new.
- The lamps sit on a shelf or dresser in a child's room, out of reach from the cot, and are used under adult supervision.
- A single SEED module is shared by all three friends. It holds a 2200 K + 1800 K board on an aluminium post, with the driver in the plinth.
- Elevations are at 1:3.3. The details are at 1:2, 1:1.5 and 1:2.5, as marked.
- Clearance figures on the sheet are 2D. True 3D clearances are equal or larger, but they must be re-checked in CAD.
- **Font substitution:** Gelasio, Open Sans and Inconsolata (open licences) stand in for Georgia, Segoe UI and Consolas, which are not available here. On a machine that has Georgia, Segoe UI and Consolas, the script uses them.

## Open decisions for sign-off

1. **Power vs. cool-touch.** A hand estimate gives about 1.1 W of heat over about 6,400 mm² of shell, which is about +13–16 K at full output. That is tight against 40 °C. Options: design to 1.0 W and keep 1.5 W only as the test ceiling, or enlarge the SEED shell.
2. **Where the control goes.** Options: touch zones on the character (ear, tail tip or brow), which is charming but needs capacitive sensing tuned through PETG; or a single rear button on the plinth, which is simpler and easier to certify.
3. **Power supply.** Options: a captive rear cable with strain relief (the current default); or a rear USB-C inlet plus an optional certified 5 V battery pack in a tool-closed bay for cordless use.
4. **Material route.** Options: stay on PETG through the prototypes; or move the housings to PC-FR or ABS-FR now. Moving now narrows the colour range and needs the 65 °C chamber, but avoids re-tuning the design later.
5. **Surface texture.** Options: keep the bodies smooth; or add a shallow printed rib or knit texture (≤ 0.5 mm deep, rounded) that echoes the soft-toy references while staying wipe-clean.
6. **Plinths.** The references have none. The plinths are kept here for ballast, anti-slip and a home for the driver. Decide whether they stay, or whether the ballast moves into the seat of each friend for a cleaner silhouette, which costs some stability.
7. **TPU anti-slip ring.** Options: co-print it in the plinth job with the left hotend, using one more Vortek slot; or print it separately and capture it under the ballast plate, which makes it serviceable but adds an assembly step.

**Next step after sign-off:** 3D modelling of one friend (suggest Hush), then a printed SEED shell for a thermal test before the other two friends are modelled.
