# 3D asset manager

**Existing assets only · 20 December 2026.** Follow the [owner correction](../AGENTS.md#existing-assets-only) and [updated department memory](../Departments/Asset%20Manager/Memory.md). Preserve actual Roblox character designs in full. Search Roblox, Sketchfab and free 3D libraries for the closest existing models. The previous permission to generate missing assets has been withdrawn, including in tests and scene code.

## Before a build

Open the [3D source guide](3D%20source%20guide.md) for a visual comparison of shared names and a project-by-project index. Open the original preview before making a decision. Some stills are in hidden production folders. Use their full file paths from `find` if a preview fails to display in Obsidian.

1. Read the brief and identify the actual project. Hand the asset list, scene, intended use, project and requested visual references to the `asset-manager` reviewer. It should inspect and report, without building anything. If that role is unavailable, carry out the same check directly. Never infer that two productions share designs from a name.
2. Search by name and synonyms. Review the primary source, companions, approval note, and a relevant preview. If a source is unclear, check the inventory, related production manifests and loaded scene bindings. Run `scan` after new files arrive or before declaring a miss. ZIP hits are leads only. Find the active version and check dependencies before using them.
3. Match the requested look against **actual visual evidence**. Inspect a supplied image, named preview, model or verified frame. For characters compare silhouette, head and hair, face and accessories, outfit, scale and rig. For sets compare landmark shapes, relative spacing, surface details, palette and material response. Record which details are visible and which are unknown. A face tile alone cannot establish a costume. Follow the newest explicit direction for that production.
4. Give the builder a short record per item. State **REUSE** with its exact source, object or roster selector if needed, status, relevant style reference, what must stay consistent and any permitted changes. State **HOLD** with the best alternatives and the outstanding check, correction or owner-reserved decision. Fuzzy hits, old packages and working copies do not establish approval. Treat `in-use` as evidence of continuity within that project only. A review item can be inspected in the shot that already uses it. Never promote it to approved on that basis.
5. Bind the actual source. Preserve the rig, UVs, textures and named anchors. Use a separate working version for requested changes. For gaps, show the closest actual sources, their differences and outstanding checks. Document its origin and compare it independently in the intended shot. Keep the reviewer read-only. Preserve established identities and never pass off a substitute as the original.

## World Builder handoff

For a map study, the coordinator dispatches `world-builder` to identify items and source candidates, then `asset-manager` to independently review [the request](../world-builder/references/tools.md#coordinator-and-asset-manager). Read the map brief and `Handoff/Request.json`. Check each key's actual map view, model preview, variant, scale, dependencies and visual constraints. Return the exact map, reviewer, review key, REUSE or HOLD and an evidence-based reason in the linked JSON format. Keep uncertain variants and web listings on HOLD. Report needed corrections to the coordinator without editing files or delegating. The coordinator records the actual reply. Recheck changed evidence before placement. No map review changes central approvals or publishing rights.

## Animation handoff

Use the owner’s [Rescue Flow Final Master](../Red%20Tide%20Full/Rescue%20Flow%20Final%20Master/Film%20notes.md) and [director’s guide](../r6-film-director/references/rescue-flow.md) as the default for future animation. The [selected picture and sound](../Red%20Tide%20Full/Raiden%20Mix/Rescue%20Flow%20-%20Raiden%20Mix%20checks.json) run 4,249 frames at 27.6 fps. The examples below use zero-based output frames. Adapt them to each production’s cast, set and timing. Follow the latest brief and respect locked footage.

| Rescue Flow | What to give the animator and check in motion |
| --- | --- |
| [Continuous rescue](../Red%20Tide%20Full/Rescue%20Flow/look/Scene1732.jpg) · f1740–2021 | Mark the eye line, route, destination and a landmark in the actual set. Here the lamp rows lead from Nixon’s shoulder to the girl and the approaching threat. Check every turn for foreground collisions and blocked eyes. [Ease position, aim, lens and focus together](../Red%20Tide%20Full/Rescue%20Flow/js/flow.js). Widen before the run and brake as Nixon covers her. Review both joins and trace the feet frame by frame if a stride skips or stalls. |
| James and Reinhart · f1526–1629 | Establish push-off, contact and the space for recoil. At f1535–1539 the monochrome burst stays on James’s fist. The widening view shows who gets pushed back. Reserve a separate roof route for Reinhart and check that the next landing is visible before his launch. |
| Inside the dome · f3125–3240 | Check the wide view and the close view. Keep the throat warm against indigo streets, then let the butterfly light Nixon’s hand and face. Check the eyes through the glasses and keep bright edges away from the gesture. |
| Repeated impacts · f3435–3490 | Map each burst to a distinct point on the moving target. Keep the camera wide enough to see the response. Let smoke and light clear between hits so the new direction reads. |

Use the [lighting guide](../roblox-animation-direction/references/genshin-lighting.md) for warm directional light, blue-violet shadow bands, grounded contacts, selective rim and local glow. Apply Soft Lines once to the clean picture before sharp titles, subtitles and UI. Review motion at phone size and at playback speed with effects off and on, including both sides of cuts. Give animation the paths, selectors, companions, reference inspected, camera side, light direction, contact and recovery frames and any individual holds. Label planned shots separately from frames actually viewed.

### Earlier Thunder Wings study

Preserve [Thunder Wings](../Red%20Tide%20Full/Thunder%20Wings%20Final%20Master/Film%20notes.md) separately. Its [director’s guide](../r6-film-director/references/thunder-wings.md), [film sheet](../Red%20Tide%20Full/Thunder%20Wings/review/Film.jpg) and [assembly map](../Red%20Tide%20Full/Thunder%20Wings/assemble.cjs) refer to the [4,090-frame export](../Red%20Tide%20Full/Thunder%20Wings/review/Verified.json) at 27.6 fps.

| Thunder Wings | What to check in the moving shot |
| --- | --- |
| [Fountain to harbour](../Red%20Tide%20Full/Thunder%20Wings/Glide/review/Glide.jpg) · f0–296 | Follow James, pull back to reveal Reinhart’s catch, then rise with the eagle. Check foreground clearance, horizon and a shared landmark through the turn. [Ease camera position, aim and field of view](../Red%20Tide%20Full/Thunder%20Wings/Glide/source/glide.js) through changes of direction. Keep contact poses sharp through motion blur. |
| [Street and rooftops](../Red%20Tide%20Full/Thunder%20Wings/Heroes/Review.jpg) · f1494–1768 | Show where the force starts and who moves in response. Keep the impact accent brief at f1539–1540. Reveal each roof before the next push. Check foot placement and contact shade against the actual roof surfaces at f1604, f1624 and f1644. |
| [Counterattack](../Red%20Tide%20Full/Thunder%20Wings/review/Counter.jpg) · f2652, f2675, f2695 | Inspect the approach, contact and recoil for each crossing. Let a narrow trail describe the path. Anchor the flash at contact and fade it before the next turn. Keep the witness and destination clear of debris. |
| [Dome, lower row](../Red%20Tide%20Full/Thunder%20Wings/Dome%20comparison.jpg) · f2879–3215 | Let the shadow travel across the set with the expanding field. Keep the street legible in indigo, the nearby face and hand lit by cyan and the opposing throat warm. Check eyes, glasses and costume detail in the wide and close views. |
| [Collapse and return](../Red%20Tide%20Full/Thunder%20Wings/Rebirth/Edges.jpg) · f3224–3586 | Separate successive bursts in space and time. Let the mist clear around the returning trail. Follow the lead’s gaze back to the butterfly as daylight returns. Check the exposure through the transition into the epilogue. |

Anchor the [pool of light](../Red%20Tide%20Full/Thunder%20Wings/Glide/source/focus.js) in the scene and pass it to the new lead as the camera moves. Check the face and gesture at departure, mid-stride and arrival. Keep quieter bystanders in cool shade. In [Living Harbour](../Red%20Tide%20Full/Living%20Harbour/review/Lighting.jpg), the [stage light](../Red%20Tide%20Full/Living%20Harbour/Opening/focus.js) follows the lead and the [water pass](../Red%20Tide%20Full/Living%20Harbour/Sunwater/sunwater.js) places the sun’s reflection beside the flyer so the reef reads.

### Preserved reference from 14 December 2026

The [original Red Tide archive](../Red%20Tide%20Full/Final%20Master/manifest.json) runs 178 seconds, 4,272 frames at 24 fps. Its [impact correction](../Red%20Tide%20Full/Director%20pass/Impact%20fix/review/Verified.json) covers f1858–1863. The following frame numbers belong only to that edition.

| Reference at 24 fps, zero-based | Check in the proposed shot |
| --- | --- |
| [f1858–1863 · impact](../Red%20Tide%20Full/Director%20pass/Impact%20fix/review/Comparison.jpg) | Show the contact point. A narrow arc and separated sparks should leave both silhouettes readable. Let the glow decay in time to see recoil. Check the adjacent wide frame too. |
| [f2772–2870 · two landings](../Red%20Tide%20Full/Director%20pass/Climax/review/Pressure.jpg) | Mark the destination, the witness’s sight line and the route between them. Keep a gap between actors. Show the landing surface before the move, follow on the same side through both evasions and brake as the feet plant. Check contact shade and the first recovery pose. |
| [f3244 · one path](../Red%20Tide%20Full/Director%20pass/Climax/review/Choice.jpg) | Make one direction legible. Keep the other light trails quieter and leave room around the actor’s head and the target’s eyes. |
| [f3490–3498 · recovery](../Red%20Tide%20Full/Director%20pass/Climax/review/Recoil.jpg) | Compare the brightest moment with the returning expression. Here the face reads by f3493 and turns by f3498. Tune the new shot to its own reaction time. |
| [f4148 · handoff](../Red%20Tide%20Full/Director%20pass/Epilogue/render/0380.jpg) | Frame the giver, receiver and gesture together. Keep the witness visible. Move background figures or bright edges away from the transfer and follow the receiver’s gaze across the cut. |

## External sourcing

For gaps, search Roblox first, including the Creator Store and actual avatar exports. Search Sketchfab and other free 3D libraries for other models. Use the following Genshin-specific instructions when relevant to that request. Preserve casting decisions.

1. Browse the [local Genshin library](../Asset%20Library/Genshin%20Impact/README.md) or run `.\AssetTools.ps1 find --genshin` for the entire shortlist. Search by name, alias, section or listing ID, for example `.\AssetTools.ps1 find --genshin "stone lantern"`. Plain `find` shows matching local packages alongside production sources. With `--json`, read `library` for paths relative to the Roblox root, `candidates` for documented production assets and `external` for [listing metadata](genshin.json). Blender verification describes the package only. Check its preview, collection names and warnings before use. The hooks and local search send no prompts, files or queries to the site.
2. Check the live game directory, including [page two](https://models.spriters-resource.com/pc_computer/genshinimpact/page-2/). Try synonyms and categories. For a broader search, use public names with `site:models.spriters-resource.com/pc_computer/genshinimpact/` followed by the object. Keep private names, project paths, scripts and unpublished briefs out of web queries. If Genshin has no suitable match, look at [other games on the site](https://models.spriters-resource.com/). If unavailable, report the lookup as unverified.
3. Inspect the model preview and file list. Give the builder the exact asset page, game, platform, section, submitter, available formats, texture and rig evidence, visual differences and any unknowns. Check the [terms](https://models.spriters-resource.com/page/tou/) and [site guidance](https://models.spriters-resource.com/page/help/) for the intended use. The site restricts commercial use of game extracts, including monetized videos and ad-supported games. Keep rights-holder credit distinct from uploader credit. A free listing alone does not establish publishing rights.
4. Keep suggestions on **HOLD**. For a selected candidate, verify the individual archive and its contents, preserve the original separately, and record provenance, terms and visual evidence before binding it. Keep uncertain matches on HOLD and continue the existing-model search. Never overwrite a local design from a web result.

## Before delivery

Check the shot’s actual resolved file and object against the handoff. Compare a cheap frame or turntable in matching framing with the reference. Report the specific differences. Reject a substitute, flag a material or silhouette mismatch and keep the review open for that asset. If a visual check is unavailable, say so. Never claim a visual match or artistic approval from a filename, a passing script or a generated preview. No automated check changes approval status.

## Commands

Run in PowerShell from the workspace root. Quote names containing spaces. The first example intentionally exposes more than one production.

```powershell
.\AssetTools.ps1 find "Nixon"
.\AssetTools.ps1 find "Vorath"
.\AssetTools.ps1 find --genshin
.\AssetTools.ps1 find --genshin "stone lantern"
.\AssetTools.ps1 check --project harbour "Nixon" "M6" "Dock"
.\AssetTools.ps1 check --project harbour "Butterfly Sample Vorath"
.\AssetTools.ps1 check --project red-tide Nixon James Reinhart Girl Vorath
.\AssetTools.ps1 check --project campus "Gwen" "Bel" "RC4 Hallway"
.\AssetTools.ps1 check --shot ".\Campus Animation\_Packages\jr_studio\engine\shots\F03.json"
.\AssetTools.ps1 status
.\AssetTools.ps1 scan
.\AssetTools.ps1 catalog
.\AssetTools.ps1 test
```

- `find` lists candidate names, supporting documents and unverified paths. `check` returns 0 for documented reusable inputs and 2 on a hold. `--json` gives separate decisions. An exact source name and chosen profile resolve identity. Still compare the design. `check --shot` follows the campus engine's static background, cast, GLB props and known built-ins. Copies in another engine folder need matching bytes. Dynamic scene code needs inspection.
- **Vorath** is a role in two cuts. The original harbour cut uses the [three-headed M6](../Campus%20Animation/Roblox%20Asset%20Review/Film/vorath/pose.png). The [Butterfly Sample](../Butterfly%20Sample/dragon/README.md) loads the [single-headed Azhdaha](../Butterfly%20Sample/dragon/front.png). If the brief does not identify the cut or creature, hold the role and ask. The sample's leftover `vorath/` directory does not establish what its scene loads.
- `scan` rebuilds [the local inventory](inventory.json) from filenames. It skips private photos, caches, junctions and other nonproduction folders and lists supported ZIP members without unpacking. `status` checks the [curated register](registry.json), scan issues and file presence. Refresh the inventory after a change. An unindexed asset can exist in a scene, source bundle or Studio. Check the actual location before reporting a miss.
- `status` also compares the SHA-256 digests of usable sources and their registered model, transfer, texture and metadata inputs against [source-hashes.json](source-hashes.json). If a digest changes, inspect that file and the new appearance with the reviewer. Keep a disputed version on hold. After verifying an intentional change against project evidence, record the decision, update only the matching digest using the lowercase output from `Get-FileHash -Algorithm SHA256 -LiteralPath "path"` and rerun `status`. A hash confirms the recorded version only.
- `catalog` refreshes the [visual library](../Asset%20Library/index.html), [category indexes](../Asset%20Library/README.md), machine-readable catalog and Obsidian source guide after verified registry or Genshin manifest changes. Check the preview reports and update only after visual review if a bound file changes. `test` checks the manager, local links, actual hook commands and a sample production shot using simulated changes. Decisions in the tests stay in temporary directories.
- The curated profiles cover **campus**, **harbour** and [**red-tide**](Butterfly%20Redo/README.md). Use `find` across the folder for another project. Establish its brief, actual source and visual references independently. Add its profile with aliases, style and existing reference paths, then add asset entries using the same schema. Each should name the real version, status, evidence and companions. Record asset-specific user decisions in that project's notes. Verify with `status`. Keep unverified items out of the approved set.

## Automatic checks and their limits

Project-level Codex and Claude Code configurations register the reviewer and run local checks on relevant prompts, subagent starts and supported tool calls. Start Codex in the Roblox workspace root. Codex requires review of newly configured hooks. Use `/hooks` in the Codex CLI, inspect the three commands pointing to `asset-manager/guard.py` and trust the project entries for `UserPromptSubmit`, `SubagentStart` and `PreToolUse`. Open a fresh session for the project configuration. For Claude Code, review the project settings and hooks when prompted. Until enabled, use this procedure and the local commands directly.

A hook denial is a reason to check a source, not a reason to rewrite the blocked command another way. Correct an erroneous source, use the existing asset, or separate out unaffected changes. Routine creative permission does not override a specific tool denial. If a proposed operation still requires a code after source checks, give the owner the hook’s exact short code. They can reply `Approve asset CODE | exact reference or style` or `Reject asset CODE` as a separate message. Only the user's decision counts. An approval applies to that proposed operation in that session for up to 12 hours. It never marks the asset approved for production. Do not manufacture a consent event. The local decision cache stores a target, operation digest, status, session digest and time, without prompt or script bodies.

The checks recognize common Blender, Three.js, Studio and shell patterns. Arbitrary scripts, dynamic construction, external apps, hosted tools and unsupported clients can evade detection. Hooks cannot determine aesthetic similarity or force an agent to look at an image. The actual source and frame review remain essential. Keep the owner’s current brief above assumptions from earlier jobs.

See [Codex hooks](https://learn.chatgpt.com/docs/hooks), [Claude Code hooks](https://code.claude.com/docs/en/hooks) and [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) for host controls.
