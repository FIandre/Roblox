# Asset Library

[Browse the visual catalog](index.html) · [44 new previews](index.html#New%20previews) · [Machine-readable records](catalog.json) · [Source guide](../asset-manager/3D%20source%20guide.md)

Open the HTML file locally. Search names, aliases, catalog IDs, files and recorded credits. Narrow by project, category, status and source format. Open a card to inspect its full-size reference, source, dependencies and available reports. Select the displayed path to copy it relative to the Roblox workspace.

## Browse by category

| Department | Indexes |
| --- | --- |
| Cast | [Characters](Characters/Index.md) · [Costumes](Costumes/Index.md) · [Hair](Hair/Index.md) · [Faces](Faces/Index.md) · [Rigs](Rigs/Index.md) |
| Action | [Weapons](Weapons/Index.md) · [Props](Props/Index.md) · [Creatures](Creatures/Index.md) · [Vehicles](Vehicles/Index.md) |
| World | [Architecture](Architecture/Index.md) · [Environments](Environments/Index.md) |
| Surface and effects | [Materials](Materials/Index.md) · [Textures](Textures/Index.md) · [Effects](Effects/Index.md) |

Each index points to the original files. A record may appear in more than one category. Effects is reserved for standalone effects when registered. Existing references include shared cast sheets, film frames and material swatches. Check the selector and actual scene before reuse.

## Sources and permissions

The [production registry](../asset-manager/registry.json) owns the project bindings. An in-use record documents that production only. Unknown, review, placeholder and superseded records remain available for identification. A preview never changes approval. The [Genshin collections](Genshin%20Impact/README.md) retain their own [manifest](Genshin%20Impact/manifest.json), intake files and credits. These are private review assets. Confirm intended usage and terms separately.

## Preview batch 01 · 19 December 2026

[Board 1 · 01–22](Previews/v01/Board-1-22.png) · [Board 2 · 23–44](Previews/v01/Board-23-44.png) · [Exact source list](../asset-manager/preview-batch-01.json)

The independent Asset Manager reviewer checked both boards against source evidence. All 44 passed for identification. **Six production holds remain**. Amel, ZIBS door landing and Blocky Character base have unknown status. Mika placeholder, Old Pagoda Interior and Earlier vodka prop are superseded. The other 38 remain available in their documented contexts. The review did not test rigs or Studio behavior.

The first batch fills 43 Campus gaps and one Red Tide gap. Blender 4.2.3 rendered 43 source models in isolated sessions. The v5 stage uses an ordered strip of three original camera proofs from the [stage verifier](../Campus%20Animation/_Work/nixon_finals/blender/verify_stage_v5.py). Each numbered PNG has a matching JSON report. The preview lighting and camera describe the library view only. No source scene, texture or mesh was saved over.

- 07, 17 and 25–29 use interior cameras with inspection lights. 08 shows the isolated window lights. 31 shows the central street within the larger terrain.
- 18, 19 and 21 omit the stray default Cube in the preview. Inspect the original GLB before staging.
- 30 uses NF_02v5_drone frames 34, 78 and 146. 32 shows the intact burger and three successive bite meshes in reading order.
- 33 and 35 use the accompanying part0.png with V reversed for display. 43 shows the FBX geometry with attachment and cage helpers hidden and the head opaque. Keep the template on HOLD for rig verification.

## Maintenance

Follow [Asset Manager memory](../Departments/Asset%20Manager/Memory.md) and [source review](../asset-manager/WORKFLOW.md). Verify the exact variant visually. Update the authoritative registry or collection manifest, then run `.\AssetTools.ps1 catalog`, `.\AssetTools.ps1 status` and `.\AssetTools.ps1 test` from the workspace root. The catalog command rebuilds the HTML, category indexes, catalog.json and source guide. Preserve unique project, kind and name combinations and check links after renames. Use new version folders for future preview batches.

[Blender renderer](../asset-manager/render_catalog.py) · [Review board script](../asset-manager/preview_board.ps1) · [Catalog builder](../asset-manager/library_index.py)
