# The Butterfly Effect · Fresh production sources

[Linked production thread](codex://threads/01a273bd-5ccc-7910-b18f-5aaab911d2b9) · 14 December 2026

Use this folder as a source library for a new build. Keep the old films separate. The staged inputs contain the supplied model data, Studio exports and matching reference images. No prior scene, director code, animation timeline, audio mix, camera setup or finished frames are included.

## Current film and original archive

The owner selected [Rescue Flow with the Raiden mix](../../Red%20Tide%20Full/Rescue%20Flow%20Final%20Master/Film%20notes.md) on 15 December 2026. Use the [shared study](../../r6-film-director/references/rescue-flow.md) and [animation handoff](../WORKFLOW.md#animation-handoff) for future camera movement, fighting effects and lighting. Keep [Thunder Wings](../../Red%20Tide%20Full/Thunder%20Wings%20Final%20Master/Film%20notes.md), the 24 fps original and all review cuts separate.

## Full film · Revision 2 continuity

Open [Full film](Full%20film.md) for the 178-second cut’s character indices, ten additional texture maps, waterfront sources, scene effects, inspected references and holds. Use the full cast transfer for shots beyond the 36-second sample.

For the original 2:58 film with all six recordings, use [Revision 2 film notes](../../Butterfly%20-%20Red%20Tide/Revision%202/Film%20notes.md) and the [inspected frame sheet](../../Butterfly%20-%20Red%20Tide/Revision%202/review/Revision%202.jpg) for the battle and rescue. The earlier study board is historical. Keep the warriors’ disappearance, the view behind Nixon at sample time 32–33 seconds, and the close view followed by the aerial reveal on “It looked afraid.” These timings are relative to the sample.

The root for these paths is [Butterfly - Red Tide/Revision 2/source/](../../Butterfly%20-%20Red%20Tide/Revision%202/source/). All 36 files matched their Red Tide counterparts byte for byte at review. Keep both copies intact. The [stage loader](../../Butterfly%20-%20Red%20Tide/Revision%202/js/stage.js) records the active selections.

| Decision | Exact source and scope |
| --- | --- |
| REUSE · cast | `cast/studio.json` and `cast/studio.bin` with all ten `cast/Handle*_diff.png` maps. Indices 0 Nixon, 1 James, 2 Reinhart and 4 Girl. Use 14–19 for the six whole-face variants. Retain R6 proportions, Nixon’s teal jacket and the girl’s yellow coat. |
| REUSE · Vorath | `models/az.glb` for the established single-headed Azhdaha. Keep `models/moon.jpg`, `models/jade.glb` and `models/homa.glb` with the cut. Preserve the existing assignments. |
| REUSE · street | `places/1650955591.json` for town, upper floor and debris, `places/9082007180.json` for paving, `places/8071270382.json` for the fort and `places/14569360395.json` for lanterns. |
| REUSE · existing effect only | `butterfly/Blue_Butterfly.jpg` with `butterfly/Studio source.json`. Preserve the blue Studio wing effect in the rescue and close view. This is a capture, with no general mesh approval. |
| HOLD · substitutions | Little Morpho, M6, any new design and the unresolved appearance changes below require separate review. Check additions against the local library first. Pause only an unresolved choice for the owner. |

## Red Tide · original 36-second sample

The active build is [Butterfly - Red Tide](../../Butterfly%20-%20Red%20Tide/). Use `.\AssetTools.ps1 check --project red-tide Nixon James Reinhart Girl Vorath` from the Roblox root. [Stage code](../../Butterfly%20-%20Red%20Tide/js/stage.js) loads exactly the four actors at indices 0, 1, 2 and 4 plus six whole-face variants at 14–19. All ten selected maps match the sources. Use the full cast folder here for new roles. The approved actor and his saved R6 rig remain distinct from the raw geometry transfer.

| Beat | Source decision | Review |
| --- | --- | --- |
| Power absorption | Keep the supplied Azhdaha, James in plaid and Reinhart in yellow. The Red Tide stage assigns the second supplied accessory to James. | [Opening test](reference/red-tide-0000.jpg) |
| Street collapse | Retain the Studio homes, paving, lantern and castle from the four selected JSONs. The dock is available separately. Use existing town pieces for debris. | The current stage selects concrete from the town data. The paving source also contains 124 block records under the Model parent. |
| Rescue | Use the small Girl at index 4. Preserve the yellow raincoat, black pigtails and readable face under the beam. | [Nixon](reference/reviewA-0299.jpg) · [Girl](reference/reviewA-0344.jpg) |
| Transformation | The two butterfly sources below differ visibly. Stay with the chosen design. Hold a proposed switch until the owner resolves it. | [Earlier wing reference](../../roblox-animation-direction/assets/Wings.jpg) |

### Butterfly options

| Source | Verified material | Limits |
| --- | --- | --- |
| [Blue Butterfly](https://create.roblox.com/store/asset/126365103493284) by Starlightlambda64 | Free in Creator Store at review. The production’s [Studio record](../../Butterfly%20-%20Red%20Tide/source/butterfly/Studio%20source.json) lists mesh 133575106390443, texture 96163925404204 and zero scripts. The [Studio view](../../Butterfly%20-%20Red%20Tide/source/butterfly/Blue_Butterfly.jpg) shows pale blue wings with a dark border. | The image matches the recorded digest. It is a camera capture. It cannot supply the UV map or mesh. |
| [Little Morpho preview](review/morpho/Morpho.png) · [GLB](review/morpho/Morpho.glb) · [Blender](review/morpho/Morpho.blend) | Extracted from [the local Blender library](../../Campus%20Animation/Exports/The%20Butterfly%20Effect/The%20Butterfly%20Effect.blend). Four Little wing meshes and the original thorax with antennae. Both files reopened. 10 materials, 13,668 triangles, no actions. | Distinct gold eye spots and angular scalloped edges. Best reviewed for close framing. Keep a separate decision for a large swarm. |

The current candidate list is not permission to replace an existing design. The Studio butterfly and local Morpho remain separate in the register. No other external selection is necessary for the sampled street and rescue.

## Start here

- [Manifest](manifest.json) lists each staged file and its SHA-256, source, cast index and scenery ID. Staged paths are relative to this note. Original source paths in `files` use the Roblox workspace root or `archive!/member`. Attachment paths in `sources` resolve from this note. The six original voice files remain in Downloads, in the supplied order. Use the 03-14 take ending in `(1)` and 03-15 rather than the duplicate names.
- [Live Studio inspection](intake.json) records the 14 model paths in `Workspace.Butterfly_Cast_Review` in Place1 and Nixon’s live texture templates. [R6 catalogue records](studio/R6%20verification.json) describe avatar items. A catalogue ID and a texture ID serve different purposes.
- [Nixon](reference/Nixon.png) · [Lead cast](reference/leads.png) · [Supporting cast](reference/town.png) · [Expressions](reference/faces.png). In Nixon’s sheet use the three UGC views. Preserve glasses, teal jacket, blue school ID and six rigid body parts. [Nixon model](studio/Nixon%20-%20UGC%20R6.rbxm) and [young Nixon](studio/Young%20Nixon%20-%20UGC%20R6.rbxm) are the two original Studio files.
- [Cast transfer](cast/studio.json) indexes `cast/studio.bin`, with byte offsets and float counts. Each `geo.tex` is relative to `cast/`. Indices 0–13 are actors. Indices 14–19 are Nixon’s full face variants. Use the Studio versions for live joints. The binary data represents geometry. Nixon has approval. The other roles retain their prior-use status.

## Supplied Genshin models

| Role | Fresh source | Decision |
| --- | --- | --- |
| Vorath | [Azhdaha](models/azhdaha/Azhdaha.fbx) | REUSE. Keep the supplied single-headed design. Leave M6 and the live Sea Dweller out of this version. |
| Nixon accessory | [Jade](models/jade/PrimordialJadeWingedSpear.fbx) | REUSE the supplied file for Nixon. |
| Second actor accessory | [Homa](models/homa/StaffOfHoma.fbx) | REUSE the supplied file. The current stage selects James. |

The three original ZIPs passed CRC tests. All 60 members are preserved, including each alternate DAE and the accompanying textures. The 32 Azhdaha members also match the existing local intake byte for byte. Use a single source format per model. Preserve the overlapping alternate UV meshes in the master. Review any export separately.

Blender 4.2.3 imported all three staged FBXs in separate background sessions. The reports for [Azhdaha](review/azhdaha.json), [Jade](review/jade.json) and [Homa](review/homa.json) show that linked image files were present. Azhdaha retains 125 bones. A clean import alone cannot establish usage rights or an exact shader match.

The user’s ZIPs are the source of record. Windows download metadata names models.spriters-resource.com as the host for all three archives. It records only the domain. The [Azhdaha listing](https://models.spriters-resource.com/pc_computer/genshinimpact/asset/519628/) has matching filenames. The [site terms](https://models.spriters-resource.com/page/tou/) prohibit commercial use of these assets, including monetized videos. Keep this review separate from any publication decision.

## Harbour scenery

The eight individual Studio exports in `world/` contain only data. The [manifest](manifest.json) links each ID to the original Creator Store page and lists its creator and part count. Compose a new layout. The transfers omit some union and mesh details, so compare the rendered silhouette before sign-off.

| Folder | Source IDs and intended use |
| --- | --- |
| `world/town/` | `1650955591` houses and lanes · `9082007180` paving · `11435084405` distant town and land · `173004177` truck |
| `world/fort/` | `8071270382` castle, gate, walls and turrets |
| `world/pier/` | `3023220773` pier · `14569360395` lantern · `13796916301` catamaran |

Each file is `<ID>.json`. Rows contain a transform, colour, material, shape, transparency, name, parent and grandparent. The transform begins with three position values, a row-major 3×3 rotation and three dimensions. Preserve optional source mesh fields. Keep shelter and town to screen left and sea to screen right for the supplied shooting script.

## Decisions that remain open

Keep the named sources intact. The script’s charcoal outfit, torn shoulder, silver pendant, six eyes and exposed core have no confirmed equivalents in these supplied designs. Hold those changes individually. Do not add anatomy or replace the approved rig. Compare alternate assets to the new brief before using them. The production team owns the separate audio effects search and final shot selection.
