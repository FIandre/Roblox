# Three Earths • Section 01 • Independent source review

**Partial review, f0–299. Motion remains on HOLD at intake.** See the [brief](../../../../../../Three%20Earths/Redo/Section%2001/Handoff.md), [earlier comparison](../../Delivery%20comparison/Review.md) and [script lines 5–16](../../../../../../Three%20Earths/Sample%2001/Handoff/Shooting%20script.txt). The opening must turn a threatened world into something Reed can touch. The first reveal needs a legible face, an identifiable ruined courtyard and a hand we can follow with the sound off. The first touch and first response cross a section boundary. Inspect them together before accepting the join.

The owner supplied [mcu.obj](../../../../../../Three%20Earths/Redo/Section%2001/Source%20MCU/mcu.obj) in this session. I compared the preserved OBJ, MTL and twenty PNGs to Downloads. All 22 match [MCU files.json](../../../../../../Three%20Earths/Redo/Section%2001/MCU%20files.json) at `e12f4d72893d380a08b5488de7a6c27413621d97046da0f5c7cbdb62c1e0271f`. All maps decode. The mesh has 72 groups, 51,517 positions, 44,455 triangular faces and 26 materials. I checked each position, UV and normal index and every referenced material. This is a geometry export without working Studio joints.

| Source group | Source finding | Decision |
|---|---|---|
| Reed, 4968472648 | Part9, Part10, Head1, Head2 and Flas1–5. 2,876 positions and 4,316 triangles. | **PASS** for the corrected neutral import below. Check the staging separately. |
| X-Men Beast Action Figure | Twelve groups at x≈64. The original is a small Tool figure. There is no surface at all across the body between y 0.739365 and 0.988709. | **HOLD** for missing torso and arm details. [Comparison](../../Source%20review/MCU%20comparison.html) |
| namorig 2 | Eight groups at x≈68.4. The separate hair Handle visible in Studio at y 4.88 is missing. No confirmation of character identity from the listing alone. | **HOLD** for the missing hair. [Comparison](../../Source%20review/MCU%20comparison.html) |
| Ant-Man | Seven groups, including AntmanHelmet1. | Present. No later shot cleared. |
| Winter Soldier | Twenty-one groups. Retain the original segmented appearance for source comparison. | Present. No later shot cleared. |
| Doom | Eleven groups. Handle8 and Handle9 match the previous saved Doom textures byte for byte. Handle1 and Handle2 in the new bundle belong to Winter Soldier. | Leave the earlier source intact. No later shot cleared. |
| Spawn and baseplate | Four remaining groups. | Exclude. |

### Reed • MAJOR corrected before motion

The [first close-up](../../../../../../Three%20Earths/Redo/Section%2001/Portraits/0005.png) had repeated triangular stripes through both eyes, cheeks and chin. They are absent from the [Studio front](../../../../../../Three%20Earths/Source%20review/Studio%20inspection/01-front.png). I inspected the alpha layer, both shared plastic maps, [reed.js](../../../../../../Three%20Earths/Redo/Section%2001/reed.js), [Reed.json](../../../../../../Three%20Earths/Redo/Section%2001/Reed.json) and the binary. After reversing only the recorded origin offset, I independently reconstructed all nine groups from the OBJ and compared all float32 positions, UVs and normals byte for byte. [Reed.bin](../../../../../../Three%20Earths/Redo/Section%2001/Reed.bin) is `0cf486f4d0fb39a2be530183d0624fa2ff013f48c49ee46013a979c5680c91ac`. The six rigid pivots preserve the source rest pose. The arm ends match the black gloves.

The material now samples matching smooth patches on the shared diffuse and normal maps for the skin and beard. The overlay retains its own alpha. I checked the [corrected close-up](../../../../../../Three%20Earths/Redo/Section%2001/Neutral/0005.png), [front](../../../../../../Three%20Earths/Redo/Section%2001/Neutral/0000.png), oblique, rear, both sides and [glove](../../../../../../Three%20Earths/Redo/Section%2001/Neutral/0006.png) against the Studio record. The expression, gray temples, beard, blue suit, 4 emblem, gloves and boots read correctly. No stripes remain. Verify the face again under hologram light.

### Existing sources

I recalculated all 135 hashes in [Verified sources.json](../../../../../../Three%20Earths/Redo/Section%2001/Verified%20sources.json), `b9424d2771a0e8045487cfca0b322351894bb9ba6c02d00404687237006a5797`. All 103 earlier digests match. The other 32 identify current references. I reopened the original stage 4 instruction in the animation starter archive and the Crew ZIP entries listed in the handoff. I inspected the 20 V12 portraits and all 15 pairs of object views, including the separate Earth. The decisions below concern the sources and isolated imports only.

| Asset | Result | Evidence |
|---|---|---|
| Earth E1, cloud C1, starfield S1, lighting L1 | PASS each | Both V12 movies decode to 210 distinct frames each. I compared the clean and typed dawn, pan, widening, tilt, hologram and clock. The 0.8× lens is reached at f94 and 0.5× at f156. At f189–209 three 336.42 px globes have 224.28 px gaps. The [exit](../../../../../../Three%20Earths/Full%2001/Proofs/Space209.png) is pixel-identical to the clean f209 decode. The incoming projection must preserve it. |
| T1 | PASS source | The four opening cues and two Reed cues match script lines 7, 13 and 15. No corner label. First clock opacity at f182. The f216–290 caption clears before the continuous f297–356 cue. The last cue must carry across without a restart. |
| A1 and A2 | PASS each | Clock and rumble sources decode. I heard the complete V12 mix. It is effects only. No narration removal authorized. |
| A0930 and A1165 | PASS each | Computer noise and wind impact at f210. Check the strength of the transition against the gesture. |
| A0891 and A0245 | PASS each | Cloth and short whoosh at f220. Listen for a hand crossing, distinct from an explosion. |
| A0925 | PASS source | Metal click at f298. Check against the actual first contact. The click extends beyond this section. |
| cannon and lumen | PASS each | Full scenes, two binaries and eight mapped textures. Props 0000/0021 and 0001/0022 show the barrel, lens, white housing, cyan recess and terminals. |
| control | PASS source, record supplement requested | Props 0002/0023 match the station preview. The GLB references [Textures/colormap.png](../../../../../../Three%20Earths/Source%20review/Asset%20Manager/Models/station/Textures/colormap.png) outside the original register. It is present, visually checked and hashed at `6ca023be9f12e8c2358fcf94320c8a894b4c05a3dd0bad1f5c268312053caca1`. |
| cable, socket, connector, wall | PASS each for mounted use | Props 0008/0029, 0018/0039 and Cable 0000–0003. The rear surfaces are incomplete. Keep the backs concealed and the collar visibly seated. |
| rock, stone, plate, floor | PASS each | Props 0012/0033, 0013/0034, 0015/0036 and 0016/0037. Keep the floor clear of the stair landing and boots. |
| M2, M7, S30 | PASS each | Sets 0000/0024, 0001/0025, 0011/0035. Ruined estate, masonry stair and sky. Only one S30 primitive matches 296 positions and material 01_-_Default. |

I also verified the existing first 480,000 stereo sample frames against the opening mix and the first 90 frames of the tail. They match exactly. This identifies a reference for later export checks.

### First staging comparisons

In [Inspection 0001](../../../../../../Three%20Earths/Redo/Section%2001/Inspection/0001.png) the stair reads but the projected worlds hide Reed’s face. In Framing 0006, 0008 and 0009 the right globe presses against or crosses the edge. [0007](../../../../../../Three%20Earths/Redo/Section%2001/Framing/0007.png) gives the face and target separate space. Requested the clearer geography and a complete triangle together. Recheck the new placement, front of the panel, glove travel and actual first frame against the exit. These are inspection cameras. No action, section score, motion authorization or next section is implied by this intake.
