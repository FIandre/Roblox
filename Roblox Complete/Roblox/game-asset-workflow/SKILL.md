---
name: game-asset-workflow
description: Plan and evaluate 3D game props, modular kits and creature meshes in Blender. Use for asset intake, high to low baking, UV and rig checks, or starting manual retopology from a generated model. Includes mesh inspection and a retopology scene builder.
---

# Game asset workflow

Start with what the user needs to do with the asset. Identify its target engine, viewing distance, animation needs, dimensions and any supplied budget. A brief access check can end with an inventory. A production handoff needs a tested import. Avoid inferring an engine or an arbitrary triangle budget from a folder name.

## Choose a route

- **Existing model or rig** — Follow [the audit guide](references/audit.md) for `scripts/audit.py`. Compare raw geometry, transforms and UV data separately. Check armatures, deformation weights, clips, material slots and texture paths. Preserve original geometry while investigating extra UV variants and linked instances. If a texture is missing, check the authored path and material association before matching filenames.
- **Modular environment** — Use the [kit design and repeat test](references/production.md#modular-kits). Establish the grid, attachments, pivot and texture policy before modeling variations. Test the actual joint at an inside corner.
- **New stylized prop** — Use the [production sequence](references/production.md#stylized-props) to decide what belongs in geometry, what can bake, and how to test a material at target distance.
- **Dense image-to-3D result** — Inspect silhouette and hidden sides first. If rebuilding the surface makes sense, use [the retopology starter](references/retopo.md) with `scripts/retopo.py`. It leaves a single seed vertex on a static reference. Construct the faces and test deformation separately.

For unique hand-painted texture sheets, use `$uv-guided-texturing` when available. For reusable Blender data, use `$blender-asset-library`. These are optional stages. Keep texture maps, source files and exported versions distinct.

## Prove the result

Reimport the intended export into a clean scene. Compare orientation, size, pivot, triangle count, smoothing, transparency, map channels, texture paths and material count. Test repeating pieces together. For skinned assets check rest pose and bend a representative joint, then confirm intended clips and root behavior. State which checks ran inside the target engine. Keep local preparation separate from online publishing.

Before handoff, record source and creator when known, supplied usage terms, revisions, working file, export path, checks performed and outstanding issues. Treat a source license, an engine import test and artistic approval as separate facts.
