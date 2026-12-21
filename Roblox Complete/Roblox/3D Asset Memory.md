# 3D asset memory

Updated 15 December 2026 · Blender 4.2.3 LTS · Windows

The user assigned Codex the role of 3D asset manager and asked to retain the six lessons below as usable tools, skills and memory. Follow the current project brief when selecting techniques. No universal engine, scale, triangle cap, texture resolution, edge style or publishing destination was specified.

## Pick up the work

For environment research, pair [World Builder](world-builder/SKILL.md) with the independent [Asset Manager](asset-manager/WORKFLOW.md#world-builder-handoff). Keep [world preferences](World%20Builder/Memory.md) separate from individual maps. Route each numbered item and candidate with actual reference views, source paths, selectors and placement notes through the [review tools](world-builder/references/tools.md).

**Current animation master · 15 December 2026.** The owner selected [Rescue Flow with the Raiden mix](Red%20Tide%20Full/Rescue%20Flow%20Final%20Master/The%20Butterfly%20Effect%20-%20Rescue%20Flow%20Final%20Master.mp4). Use the [master notes](Red%20Tide%20Full/Rescue%20Flow%20Final%20Master/Film%20notes.md), [director’s guide](r6-film-director/references/rescue-flow.md) and [asset handoff checks](asset-manager/WORKFLOW.md#animation-handoff) for future animation. Frame numbers refer to this cut’s 4,249 frames at 27.6 fps. Adapt the techniques to each project’s own cast, space and timing. The latest brief and locked footage take precedence.

Before animation, walk the camera route through the actual set. In the [continuous rescue](Red%20Tide%20Full/Rescue%20Flow/look/Scene1732.jpg) at f1740–2021, the street lamps connect Nixon’s gaze, the girl under the rubble and his run. Check sight lines through the whole turn and leave room for the camera to widen before he moves. Stage attacks on distinct paths, anchor light to contact and let it fade in time to see the response. Keep the lead’s eyes readable as warm and cool light trade emphasis.

**Earlier movement study · Thunder Wings.** Preserve the [Thunder Wings archive](Red%20Tide%20Full/Thunder%20Wings%20Final%20Master/manifest.json) separately. Its 4,090 frames at 27.6 fps have their own timing.

Follow the [fountain move](Red%20Tide%20Full/Thunder%20Wings/Glide/review/Glide.jpg) from one lead to the next. Clear the route, show the landing and ease into the reaction. Check [each impact](Red%20Tide%20Full/Thunder%20Wings/review/Counter.jpg) for one readable path, a brief accent and visible recoil. In the [lower dome row](Red%20Tide%20Full/Thunder%20Wings/Dome%20comparison.jpg), the street falls into indigo while the moving cyan light picks out Nixon’s face and the red throat stays visible. Use that separation wherever the story calls for competing light sources.

**Cinematic focus in animation · 15 December 2026.** Light the person carrying the moment. Give their face, hands and action the clearest light, let it fall softly across the nearby set, and group the other characters in cooler shade. Pass that emphasis to the next lead as the story changes. Review the moving shot at phone size for blocked faces and competing highlights. See [James, Reinhart and the eagle student](Red%20Tide%20Full/Living%20Harbour/review/Lighting.jpg) and the [animation handoff](asset-manager/WORKFLOW.md#animation-handoff). Adapt the light to the scene and the current brief.

**Preserved Red Tide reference · 14 December 2026.** Keep the [original master](Red%20Tide%20Full/Final%20Master/The%20Butterfly%20Effect%20-%20Red%20Tide%20Final%20Master.mp4), [textless companion](Red%20Tide%20Full/Final%20Master/The%20Butterfly%20Effect%20-%20Red%20Tide%20Final%20Master%20Textless.mp4) and [manifest](Red%20Tide%20Full/Final%20Master/manifest.json) together. Its 4,272 frames at 24 fps run 178 seconds. The amber arc at f1858–1863 belongs to that edition. Keep all three archives intact.

**Animation lighting default · 14 December 2026.** The owner wants [Genshin-inspired lighting](roblox-animation-direction/references/genshin-lighting.md) in future animations. Give the animator a relevant [Red Tide Full comparison](asset-manager/Butterfly%20Redo/Lighting%20review.html) with the asset handoff. Check the unlit texture and the lit frame together before diagnosing a style mismatch. Preserve the source textures and rigs. Resolve flat illumination with the key, fill, shadows and local effects. A different project brief takes priority.

**Red Tide** is the fresh 36-second sample for [Convert videos into skills and tools](codex://threads/01a273bd-5ccc-7910-b18f-5aaab911d2b9). Use [its asset handoff](asset-manager/Butterfly%20Redo/README.md) and `--project red-tide`. The 14-person source roster includes the four active actors. The local Morpho is an isolated mesh option. Preserve the production’s chosen butterfly design.

**Local Genshin library** — All 15 recommended sets are now [stored locally](Asset%20Library/Genshin%20Impact/README.md) as 24 named Blender collections with original FBX, DAE and PNG files. [Browse the previews](Asset%20Library/Genshin%20Impact/index.html) or use `.\AssetTools.ps1 find --genshin "name" --json`. [The manifest](Asset%20Library/Genshin%20Impact/manifest.json) pairs every collection with its original model and preview. Keep the exact production source first. The local collection is available for private review. Verify fit before binding a model and keep unverified candidates on HOLD.

**Preferred external source** — Check [Genshin Impact on The Models Resource](https://models.spriters-resource.com/pc_computer/genshinimpact/) for remaining gaps and requested alternatives before looking at other games. See the [sourcing procedure](asset-manager/WORKFLOW.md#external-sourcing).

**Download check, 14 December 2026** — Brave’s Download Asset button worked. Direct requests encountered Cloudflare. The owner approved future verification checks on models.spriters-resource.com for this workflow. Respect any live confirmation requirements. Check Downloads and [the archive records](Asset%20Library/Genshin%20Impact/Intake/) before fetching a duplicate. One Cat copy and the existing Azhdaha archive were reused. The remaining 13 archives were downloaded through Brave.

Compare shared names in the [3D source guide](asset-manager/3D%20source%20guide.md). Run `.\AssetTools.ps1 status` to check recorded file versions. The [reviewer](.codex/agents/asset-manager.toml) inspects the actual appearance. A matching hash alone cannot settle style.

**Start with [the 3D asset manager](asset-manager/WORKFLOW.md).** The user wants the actual existing source and a comparison to the requested style. For cinematic work, follow the [department memory](Departments/Asset%20Manager/Memory.md) approved on 19 December 2026. Hold unresolved candidates and create separate drafts for routine gaps without waiting for confirmation. Keep independent review. The [registry](asset-manager/registry.json) separates the harbour and campus productions. Use `.\AssetTools.ps1 find "Nixon"` to see both versions. File discovery alone does not establish approval.

| Task | Skill and field guide | Local command |
|---|---|---|
| Inspect an import, plan a kit or check a bake | [Game asset workflow](game-asset-workflow/SKILL.md) and [audit options](game-asset-workflow/references/audit.md) | `audit` |
| Start a clean surface over a dense reference | [Manual retopology guide](game-asset-workflow/references/retopo.md) | `retopo` |
| Prepare a unique texture sheet and check folds | [UV-guided texturing](uv-guided-texturing/SKILL.md) and [guide outputs](uv-guided-texturing/references/guides.md) | `guides` |
| Make a local, reusable Blender asset | [Blender asset library](blender-asset-library/SKILL.md) and [catalog commands](blender-asset-library/references/commands.md) | `library` |

Run [AssetTools.ps1](AssetTools.ps1) from the workspace in PowerShell. Run `.\AssetTools.ps1` to list examples or `.\AssetTools.ps1 guides --help` for options. The commands launch a separate background process. They write fresh outputs and leave the live Blender scene and preferences alone. The library command can add a catalog row. Use a temporary library for an inspection-only test. The examples below are independent.

```powershell
.\AssetTools.ps1 audit --input .\Wall.fbx --report .\wall-check.json --grid 2 --axes XZ --pivot bottom-corner
.\AssetTools.ps1 retopo --input .\Reference.glb --output .\Surface-v01.blend --mirror
.\AssetTools.ps1 guides --input .\Prop.blend --object Crate --material Wood --size 2048 --out .\Wood-v01
.\AssetTools.ps1 library .\Creature.fbx --library .\Library --name 'Creature v01' --catalog Characters/Creatures --tags rigged creature
```

## Six lessons and where to use them

The review used timestamped English auto-captions obtained through [TubeToTranscript](https://www.tubetotranscript.com/), matched by the six supplied YouTube IDs. The long workshop was sampled across all five stages. Times point to nearby spoken passages. Screen-only gestures and visual results were not independently reviewed. The scripts, test conditions and suggested checks are local implementations.

| Lesson | What to carry forward |
|---|---|
| [ZugZug Art · Modular 3D Assets Tips](https://youtu.be/UFzhgpyx3uM) | [1m01s](https://youtu.be/UFzhgpyx3uM?t=61) distinguishes snap pieces, special forms and assemblies. [2m12s](https://youtu.be/UFzhgpyx3uM?t=132) covers tiling, material groups and shared emission. [3m41s](https://youtu.be/UFzhgpyx3uM?t=221) connects pivot choices to placement. Test one turn before making a family of variants. |
| [Ryan King Art · Create Your Own Asset Libraries in Blender](https://youtu.be/jpz13q52YWM) | [2m27s](https://youtu.be/jpz13q52YWM?t=147) keep source paths stable. [5m19s](https://youtu.be/jpz13q52YWM?t=319) add tags, previews and nested catalogs. [13m02s](https://youtu.be/jpz13q52YWM?t=782) choose between shared data, editable copies and external links. [21m11s](https://youtu.be/jpz13q52YWM?t=1271) check collection offsets and instance behavior. [22m46s](https://youtu.be/jpz13q52YWM?t=1366) lets an HDRI travel as a World. |
| [BlenderVitals · Asset Browser in a minute](https://youtu.be/rKb2UUCP8e8) | [29s](https://youtu.be/rKb2UUCP8e8?t=29) explains a common failure. An asset visible in Current File still needs a saved blend under the registered folder to appear in other scenes. Check with a blank scene and mark materials from the Blender File view. |
| [YorusDevs · AI game asset workflow](https://youtu.be/HyRNYkxUO2Q) | [1m58s](https://youtu.be/HyRNYkxUO2Q?t=118) prepare the geometry and UV layout. [2m16s](https://youtu.be/HyRNYkxUO2Q?t=136) distinguish convex ivory edges from red recesses. [3m09s](https://youtu.be/HyRNYkxUO2Q?t=189) supply layout, edge guide and style in that order. [4m09s](https://youtu.be/HyRNYkxUO2Q?t=249) inspect all sides. Check registration before adding other maps. |
| [Stylized Station · Patricia Dobbins’s complete workflow](https://youtu.be/oiuHSAwiz1c) | [4m21s](https://youtu.be/oiuHSAwiz1c?t=261) group the work. [12m29s](https://youtu.be/oiuHSAwiz1c?t=749) sculpt the high mesh. [40m46s](https://youtu.be/oiuHSAwiz1c?t=2446) compare silhouettes. [58m49s](https://youtu.be/oiuHSAwiz1c?t=3529) test a normal bake by name. [1h19m40s](https://youtu.be/oiuHSAwiz1c?t=4780) vary roughness. [1h49m18s](https://youtu.be/oiuHSAwiz1c?t=6558) design the presentation. See [the expanded production notes](game-asset-workflow/references/production.md). |
| [IndividualKex · AI and Blender](https://youtu.be/9fIy32D1CWo) | Start with an imported GLB as a shape reference. Use a snapped seed, Shrinkwrap and optional Mirror. [22s](https://youtu.be/9fIy32D1CWo?t=22) illustrates the manual work that remains, including surface construction, material boundaries, FBX export and engine review. |

## Azhdaha intake record

The [Models Resource listing for Azhdaha](https://models.spriters-resource.com/pc_computer/genshinimpact/asset/519628/) submitted by Adverse56 lists the same 32 filenames as the local Azhdaha source directory. This is a possible source. The online archive has not been compared byte for byte. Keep its usage terms separate from the earlier Sketchfab listing.

**Workspace update on 14 December 2026** — [Butterfly Sample](Butterfly%20Sample/dragon/README.md) has local FBX and DAE copies matching both supplied hashes below, plus 30 maps. Its [actor](Butterfly%20Sample/dragon/actor.js) loads `dragon/az.glb` for Vorath. This GLB contains Body and Foot, 125 joints, 55,174 triangles and five embedded images. The original harbour production uses the separate M6 Full Moon rig for Vorath. Confirm the cut first. The observations below describe the original intake.

These are observations from the supplied files. Recheck a new revision before acting on them.

- The user supplied `Azhdaha.fbx`, `Azhdaha.dae` and 30 PNGs from a Windows temporary folder. The paths may expire. The earlier [Sketchfab listing by Erial Game Studio](https://sketchfab.com/3d-models/azhdaha-0109a68e82164cc39c2fcd794dd5af84) displayed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The local files were supplied separately and their provenance has not been matched to the listing.
- FBX SHA-256 is `B85DDE7D0FBE5FEDD938D6C814758511421EAC7689EE0346835E5ACEAD3DE61C`. DAE SHA-256 is `382437F2C979E49CF3BD2AF37BAA07EE41FA699335A90102527CE8E23B184769`.
- Both files import with four skinned meshes, five materials, the 125-bone `Monster_Dahaka` armature and no actions. All 30 supplied PNGs decoded. Five distinct diffuse images are referenced in the packed FBX test. Keep the separate masks, lightmap channels, noise and fluid map available. Their shader meanings require verification.
- The FBX contains 110,348 raw triangles. `Body` and `Body_UV1` share geometry and placement, as do `Foot` and `Foot_UV1`. Their UVs differ. The first pair of base objects, `Body` and `Foot`, totals 55,174 triangles. Confirm the shader and intended export set before merging, hiding or removing either variant.
- `Body_UV1` has 41,878 collapsed UV triangles. `Foot_UV1` has 7,790. The primary body has 421 UV corners beyond the unit square. The head material sampled on `Body` shows shared texels. Preserve the original mapping until the purpose of that sharing is clear.
- A temporary library entry reopened and appended into a blank scene with matching geometry, UVs, material slots, skin weights and rest transforms. Head, neck and upper-arm test rotations deformed the mesh and returned it to rest. An engine import, production material reconstruction and animation clips remain outside this test. No persistent Azhdaha library entry was created.
