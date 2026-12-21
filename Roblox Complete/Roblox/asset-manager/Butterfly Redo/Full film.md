# The Butterfly Effect · Full film asset review

## Rescue Flow · current final master

On 15 December 2026 the owner selected [Rescue Flow with the Raiden mix](../../Red%20Tide%20Full/Rescue%20Flow%20Final%20Master/Film%20notes.md). The [master manifest](../../Red%20Tide%20Full/Rescue%20Flow%20Final%20Master/manifest.json) covers 4,249 frames at 27.6 fps, 1080 × 1920. For the continuous rescue at f1740–2021, follow the [source bindings](../../Red%20Tide%20Full/Rescue%20Flow/look/Origins.json), [camera path](../../Red%20Tide%20Full/Rescue%20Flow/js/flow.js) and [exported frames](../../Red%20Tide%20Full/Rescue%20Flow/look/Scene1732.jpg). Use the [animation handoff](../WORKFLOW.md#animation-handoff) for future shots.

## Thunder Wings · earlier master

Keep [Thunder Wings](../../Red%20Tide%20Full/Thunder%20Wings%20Final%20Master/Film%20notes.md) separate. The [archive manifest](../../Red%20Tide%20Full/Thunder%20Wings%20Final%20Master/manifest.json) covers 4,090 frames at 27.6 fps, 1080 × 1920. Use the [assembly map](../../Red%20Tide%20Full/Thunder%20Wings/assemble.cjs) for plate IDs and the [animation handoff](../WORKFLOW.md#animation-handoff) for checks against the [finished film sheet](../../Red%20Tide%20Full/Thunder%20Wings/review/Film.jpg).

**REUSE in this cut.** Keep the Studio R6 cast and maps, single-headed Azhdaha, Studio blue butterfly and existing town and harbour companions. The following ranges use zero-based output frames, inclusive.

| Sequence | Sources and visual checks |
| --- | --- |
| [Glide](../../Red%20Tide%20Full/Thunder%20Wings/Glide/Handoff.md) · f0–296 | The [loader](../../Red%20Tide%20Full/Thunder%20Wings/Glide/shoot.cjs) uses the Fountain Preview Opening [shared files and cast](../../Red%20Tide%20Full/Fountain%20Preview/review/Sources.json) and seven [reef models](../../Red%20Tide%20Full/Living%20Harbour/Seabed/Sources.json). [Check the catch and flight](../../Red%20Tide%20Full/Thunder%20Wings/Glide/review/Glide.jpg) into Living Harbour Sunwater at f270. |
| [James and Reinhart](../../Red%20Tide%20Full/Thunder%20Wings/Heroes/Review.jpg) · f1494–1768 | [Heroes sources](../../Red%20Tide%20Full/Thunder%20Wings/Heroes/sources.json) pair Revision 2 assets with the existing elephant image and three Living Harbour fire and smoke atlases. Add 69 to the [source plate IDs](../../Red%20Tide%20Full/Thunder%20Wings/Heroes/Handoff.md) for output frames in this shot. |
| [Counterattack](../../Red%20Tide%20Full/Thunder%20Wings/review/Counter.jpg) · f2583–2786 | [Scarlet](../../Red%20Tide%20Full/Thunder%20Wings/Scarlet/render.mjs) loads [Living Harbour Memory](../../Red%20Tide%20Full/Living%20Harbour/Memory/source/). Local frames 294, 317 and 337 correspond to f2652, f2675 and f2695. |
| [Dome, lower row](../../Red%20Tide%20Full/Thunder%20Wings/Dome%20comparison.jpg) · f2879–3585 | Follow [Unfurl](../../Red%20Tide%20Full/Thunder%20Wings/Unfurl/Handoff.md), the [Domain loader](../../Red%20Tide%20Full/Thunder%20Wings/Domain/shoot.mjs) with its [set lighting](../../Red%20Tide%20Full/Thunder%20Wings/Domain/js/silhouette.js) and [Rebirth sources](../../Red%20Tide%20Full/Thunder%20Wings/Rebirth/sources.json). Keep the cyan spill and warm throat distinct. [Living Harbour Statue](../../Red%20Tide%20Full/Living%20Harbour/Statue/render/) resumes at f3586. |

Checked SHA-256 on 15 December for the eight shared files, 22 cast files, seven reef models selected by Glide, 27 Heroes entries and 48 Rebirth entries. All matched their respective manifests. Counts include repeated sources. Keep credits and usage terms with each source. **HOLD** only a missing or unclear item for the owner before replacement. Continue verified work.

## Original Red Tide · 14 December 2026

The remaining notes describe the [preserved 24 fps edition](../../Red%20Tide%20Full/Final%20Master/manifest.json) and its [lighting and preview review](Preview%20review.md). All shot ranges, reuse decisions and holds below belong to that production.

**2:58 · 1080 × 1920 · 24 fps · 4,272 frames**  
For the [animation team](codex://threads/01a273bd-5ccc-7910-b18f-5aaab911d2b9) and the [director](codex://threads/01a27428-d15a-7f42-8bce-187a80caa5b0). The ranges below follow the director’s full-film allocation. Frame ends are exclusive. The separate widescreen Quiet Cut sample has its own timing.

**No additional download identified.** Use Revision 2 for the established look, then the full Studio transfer here for ten additional character maps and four additional scenery or prop sources. Use the earlier portrait film only for the specific assets and techniques identified below. Keep the original productions intact.

REUSE means an existing match for the named role in this film. Only Nixon has a separate owner approval in the cast record. The sample’s `red-tide` profile covers the sample roles. It cannot approve a new design or the full cast. HOLD applies only to a proposed change or an unresolved match.

## Shot handoff

| Full-film range | Existing assets to carry forward | Check in the first framed pass |
| --- | --- | --- |
| **Opening** · 0–38.50 s · [0,924) | **REUSE** the waterfront, delivery truck, three practice balls, white-winged Eagle student, street crowd, hooded memorial and single-headed Azhdaha flashback. | Compare [earlier film rows 1–2](../../Butterfly%20Full/review/Film.jpg) for geography, truck, white wings and memorial silhouette. Keep the dock, fort and street readable as landmarks. |
| **Return** · 38.50–72.50 s · [924,1740) | **REUSE** Nixon, the crowd, Mother and Young Nixon. Keep the same blue Studio effect on the hand and in the memory. Use the existing sky, water retreat, moon, surge and single-headed Azhdaha for the return. | Match [Revision 2](../../Butterfly%20-%20Red%20Tide/Revision%202/review/Revision%202.jpg) for the butterfly, cast and creature. Match Nixon’s position across the 38.50 s cut. The [Return sequence](../../Red%20Tide%20Full/Return/js/film.js) begins before the battle. |
| **Battle and rescue** · 72.50–108.50 s · [1740,2604) | **REUSE** all 864 displayed frames of [Revision 2](../../Butterfly%20-%20Red%20Tide/Revision%202/Film%20notes.md). [Existing handoff](README.md) covers the bound assets. | Preserve the warrior disappearance, the sample’s 32–33 s view at full frames [2508,2532), the close view [2546,2577) and high reveal [2577,2604). Review [both sides of the cuts](../../Butterfly%20-%20Red%20Tide/Revision%202/review/Cut%20checks.jpg). Do not import the historical study board or the widescreen sample here. |
| **After rescue and climax** · 108.50–157 s · [2604,3768) | **REUSE** Hooded hero, Mother, Young Nixon, Nixon and Girl. Keep the girl’s yellow coat and Nixon’s glasses, teal jacket and ID. Reuse the shard, future paths and light-return effects with the Studio blue butterfly, the existing dragon geometry and its original head. | Carry the aerial geography into the hero reveal. Compare [earlier film row 4](../../Butterfly%20Full/review/Film.jpg) for paired silhouettes and blue fracture placement only. Confirm that the wingbeat, change of direction and reaction remain readable without changing the cast. |
| **Epilogue** · 157–178 s · [3768,4272) | **REUSE** James, Nixon, Girl, the existing townspeople, bronze Nixon statue, paved podium and established waterfront in daylight. | Repeat Mother’s hand gesture with Girl. Keep the final statue recognizably Nixon. The earlier hooded memorial is a different figure. Use the Studio blue design for the wing motif. |

## Cast · REUSE

Load the complete [cast metadata](cast/studio.json), [geometry](cast/studio.bin) and [all 20 maps](cast/). Use `meta[i].geo[].key`, `offset`, `length` and `tex` with the original scale and accessory flags. The table uses **zero-based** indices. The earlier [rig loader](../../Butterfly%20Full/rig.js) calls `actor(i+1)`. The proof-sheet labels are also one-based. Studio paths start with `Workspace.Butterfly_Cast_Review.` followed by the exact role name in the [manifest](manifest.json).

The [Revision 2 loader](../../Butterfly%20-%20Red%20Tide/Revision%202/js/stage.js) only requests 0, 1, 2, 4 and faces 14–19. Those 12 files match the full set. Use the additional maps below in the full-film working copy. Preserve all six rigid body parts and whole-face swaps.

| Index | Role and companion | Use and visual cue |
| --- | --- | --- |
| 3 | [Eagle student](cast/Handle27_diff.png) | Flight, academy and any repeated flyers. Keep white wings attached to the torso. |
| 5, 6 | [Mother](cast/Handle23_diff.png) · [Young Nixon](cast/Handle19_diff.png) | Red hair and turquoise top, then the child in the dark jacket. Keep [Young Nixon’s R6 file](studio/Young%20Nixon%20-%20UGC%20R6.rbxm) for Studio. |
| 7, 8 | [Hooded hero](cast/Handle35_diff.png) · [Historian](cast/Handle29_diff.png) | Concealed identity and early brass memorial, with the suited keeper. |
| 9, 10 | [Instructor](cast/Handle37_diff.png) · [Driver](cast/Handle36_diff.png) | Academy and truck beats. |
| 11, 12, 13 | [Vendor](cast/Handle34_diff.png) · [Harbor worker](cast/Handle32_diff.png) · [Child](cast/Handle31_diff.png) | Town and harbour. The green-shirted Child is distinct from the rescued Girl at index 4. |
| 0, 1, 2, 4 | [Nixon](cast/Handle20_diff.png) · [James](cast/Handle26_diff.png) · [Reinhart](cast/Handle30_diff.png) · [Girl](cast/Handle25_diff.png) | Keep the established leads and [Nixon R6 source](studio/Nixon%20-%20UGC%20R6.rbxm). |
| 14–19 | [Nixon face sheet](reference/faces.png) | Follow the metadata in order for Handle16, 13, 10, 7, 4 and 1 with the `_diff.png` suffix. |

Inspected [featured cast](reference/leads.png) and [supporting cast](reference/town.png). All 22 staged cast files match the prior 178-second film byte for byte. The shared file hashes and selectors are in [manifest.json](manifest.json).

## Locations and props · REUSE

The eight original Studio data files below match the [earlier film](../../Butterfly%20Full/Film%20notes.md) byte for byte. Use the data-only transfers with the corresponding selectors. Preserve scale and placement relationships. Adapt asset bindings in the new project only.

| Purpose | Local source and selector |
| --- | --- |
| Quay | [Dock 3023220773](world/pier/3023220773.json) with [Classic Lantern 14569360395](world/pier/14569360395.json). The dock was staged but unused in the Revision 2 street. [makePier](../../Butterfly%20Full/pier.js) selects 60 unique dock pieces from 62 rows. |
| Boat | [Catamaran 13796916301](world/pier/13796916301.json), 10 parts, [makeBoat](../../Butterfly%20Full/pier.js). Preserve the original small craft and its waterline. |
| Distant land | [Town map 11435084405](world/town/11435084405.json) with [makeTown](../../Butterfly%20Full/town.js). Select `OakB2` at row index 7 for the sparse trees. |
| Truck and practice | [Truck 173004177](world/town/173004177.json), 24 parts. [Opening](../../Butterfly%20Full/open.js) contains `deliveryTruck` and `propScene` with `practice[0..2]`. These are existing scene elements. |
| Shared landmarks | [Homes 1650955591](world/town/1650955591.json), [paving 9082007180](world/town/9082007180.json), [fort 8071270382](world/fort/8071270382.json) and the lantern above. Match [Revision 2 location](../../Butterfly%20-%20Red%20Tide/Revision%202/js/stage.js) and [ruins](../../Butterfly%20-%20Red%20Tide/Revision%202/js/ruins.js). |
| Two statues | [Opening](../../Butterfly%20Full/open.js) uses brass on `actors[7]`. [showStatue](../../Butterfly%20Full/rig.js) uses a bronze copy of `actors[0]` without unrelated costume attachments. [shrine](../../Butterfly%20Full/after.js) uses the town’s `paving` block on the podium. Keep the source characters unchanged. |

## Light, water and effects · REUSE

- **Sky and sea.** [makeSea](../../Butterfly%20Full/sea.js), [makeSurge](../../Butterfly%20Full/surge.js) and [scene lighting](../../Butterfly%20Full/scene.js) supply the day, retreat and return references. Point the moon input at the [Revision 2 moon](../../Butterfly%20-%20Red%20Tide/Revision%202/source/models/moon.jpg). Use [film lights](../../Butterfly%20-%20Red%20Tide/Revision%202/js/film.js) and [light pass](../../Butterfly%20-%20Red%20Tide/Revision%202/js/lightpass.js) for the transition into and out of the red sky. Avoid loading another scene’s creature or timeline.
- **Blue effect.** Pair [butterflies](../../Butterfly%20-%20Red%20Tide/Revision%202/js/swarm.js) and [blueFinal](../../Butterfly%20-%20Red%20Tide/Revision%202/js/ending.js) with [the Studio capture](../../Butterfly%20-%20Red%20Tide/Revision%202/source/butterfly/Blue_Butterfly.jpg) and [source record](../../Butterfly%20-%20Red%20Tide/Revision%202/source/butterfly/Studio%20source.json). Retain the existing keying and tint. This image is a capture, not a UV texture. The older film’s dotted wings are a visual difference. Do not carry them over.
- **Reversal.** [detail](../../Butterfly%20Full/battle.js) provides the existing glass shard. [change](../../Butterfly%20Full/change.js), [effects](../../Butterfly%20Full/effects.js), [tools](../../Butterfly%20Full/tools.js), [dust](../../Butterfly%20Full/dust.js) and [fracture](../../Butterfly%20Full/fracture.js) provide the previously used paths, light, particles and surface effect. Check material and coordinate compatibility with [Revision 2 Azhdaha](../../Butterfly%20-%20Red%20Tide/Revision%202/source/models/az.glb) in a working copy. Preserve the original geometry. [Action reference](../../r6-film-director/references/fight-direction.md) informs staging and timing only.
- **Voice and continuity.** The six input files in [manifest.json](manifest.json), slots 1–6, matched the earlier [recording hashes](../../Butterfly%20Full/audio/Sources.tsv). Use 03-14 (1), 03-15, 03-22, 03-23, 03-24 and 03-25. Continue the fourth recording after the Revision 2 section. Preserve [the sample’s audio credits](../../Butterfly%20-%20Red%20Tide/Revision%202/audio/Credits.md). The older picture and mix have separate timing.

## Working copies checked · 14 December 2026

All 126 checked copies matched Revision 2 or the Studio transfers above by SHA-256. Counts include repeated files in each segment. This check covers model files, cast data, maps, textures and source metadata. It excludes scripts, audio and rendered frames.

| Segment | Revision 2 | Additional Studio files | What the team can verify |
| --- | ---: | ---: | --- |
| [Opening](../../Red%20Tide%20Full/Opening/) | 21 | 13 | The [first sheet](../../Red%20Tide%20Full/Opening/early.jpg), [later shots](../../Red%20Tide%20Full/Opening/later.jpg) and [truck lift](../../Red%20Tide%20Full/Opening/lift.jpg) show the white wings, practice balls, truck, waterfront, hooded memorial and single-headed dragon. [Opening staging](../../Red%20Tide%20Full/Opening/open.js) uses actor 7 for the brass figure. |
| [Return](../../Red%20Tide%20Full/Return/) | 23 | 10 | [Crowd and memory](../../Red%20Tide%20Full/Return/js/direction.js) select the existing cast. [Optics](../../Red%20Tide%20Full/Return/js/optics.js) loads the Studio blue image. Check the hand and the transition in the cut. |
| [Climax](../../Red%20Tide%20Full/Climax/) | 23 | 3 | The extra maps are Hooded hero, Mother and Young Nixon. [Swarm](../../Red%20Tide%20Full/Climax/js/swarm.js) uses the Studio capture. The [look sheet](../../Red%20Tide%20Full/Climax/review/look.jpg) shows the Revision 2 reference. Check the new climax separately once rendered. |
| [Epilogue](../../Red%20Tide%20Full/Epilogue/) | 23 | 10 | [Monument](../../Red%20Tide%20Full/Epilogue/js/home.js) clones Nixon. The [epilogue sheet](../../Red%20Tide%20Full/review/homeB.jpg) shows his glasses and ID in bronze, the yellow coat, the blue butterfly on the hand and the closing swarm. |

## HOLD · proposed changes only

Keep Little Morpho, the older wing artwork, M6, new anatomy, new clothing or unverified story props out of this continuity pass. The older film covered the opening with harbour flight and the choice with a public square. A train, a separate academy building, literal animal models or a separate petal have no demonstrated dependency for this edit. If a new shot requires one, check the local [catalog](../../Asset%20Library/Genshin%20Impact/index.html) and run `.\AssetTools.ps1 find "name"` before considering outside sources. Ask the owner before a replacement or unclear visual match. Continue resolved shots.

This review covers source availability, established use and visual references. Check the final rendered framing, effects, sound and licenses separately. No new casting, downloads or publication rights are implied.
