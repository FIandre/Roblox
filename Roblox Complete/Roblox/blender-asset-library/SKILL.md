---
name: blender-asset-library
description: Build or maintain reusable Blender Asset Browser libraries. Package local models and rigs as collections, mark objects, materials or HDRI worlds, organize catalogs and tags, and diagnose missing textures or unexpected shared edits.
---

# Blender asset library

Choose the smallest asset that behaves correctly when dropped into a new file. A stand-alone prop can be an object. A rig, controller with children, or multi-part assembly belongs in a collection with all dependencies. A reusable shader belongs on a material. Store a lighting rig built around an Environment Texture as a World.

## Package a local asset

- Use [the CLI examples](references/commands.md) for `scripts/library.py`. It writes a new local library entry, packs referenced image files, and reopens it for verification. The source stays intact. A rigged FBX normally needs the default collection mode. A scene with unrelated cameras, lighting or tests needs an explicit collection selection in a working blend.
- Pick a stable library root. Record attribution and an informative description when known. Choose a brief name, a catalog path and searchable tags that add synonyms or function. A prop named “Pine Log” might need “tree” and “timber”. Use a preview that reads at thumbnail size and shows the true asset. Check placement before changing transforms on a rig.
- Keep `blender_assets.cats.txt` with the library. Catalog membership uses a stable ID. Moving a file into another disk folder does not update its catalog. Edit shared metadata and previews in the source library file, then save the data and catalog changes.

## Make it available across projects

In Blender, mark the intended data-block as an asset in the Outliner. Use **Blender File** display mode for materials or worlds. Check **Current File** in the Asset Browser. Save the blend under the library root and register that folder in **Edit → Preferences → File Paths → Asset Libraries** if it is not registered. Select the actual library in a fresh file. The packaging script leaves preferences unchanged.

| Need | Import choice | Check |
|---|---|---|
| Edit one local variation | Append | Editing one copy leaves the other alone |
| Repeat a common mesh or material | Append (Reuse Data) | Edits to shared local data can affect other placements |
| Follow a maintained source | Link | Source data updates on reload and has restricted local editing |

For a collection, check the instance toggle separately from the import choice. An instance gives a single placement handle. Turn off **Instance** on drop for individual editable parts with Append. If placement jumps, compare the source placement and collection instance offset with the intended contact point. Correct the collection or a working copy before touching a character’s rest transforms.

## Check the handoff

Find the entry by catalog and tag, drop it into a blank scene and check placement, scale and materials. Test a rig with a reversible pose. Compare the packed dependencies with the maps actually required. Report the library root, file, catalog and verification performed. Distinguish a successful reopen from testing an interactive drag or saving user preferences.

The workflow draws on [Ryan King Art at 5m19s](https://youtu.be/jpz13q52YWM?t=319) for metadata, [13m02s](https://youtu.be/jpz13q52YWM?t=782) for import choices, [18m58s](https://youtu.be/jpz13q52YWM?t=1138) for collections, [22m46s](https://youtu.be/jpz13q52YWM?t=1366) for worlds and [BlenderVitals at 29s](https://youtu.be/rKb2UUCP8e8?t=29) for library visibility. Refer to the [Blender Asset Browser manual](https://docs.blender.org/manual/en/latest/editors/asset_browser.html) for version-specific UI.
