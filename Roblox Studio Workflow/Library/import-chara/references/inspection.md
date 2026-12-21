# Inspect the Blender handoff

Use trusted local copies. Run from the import-chara folder. Replace the input names and the collection name. Provide new output paths. No scene is saved. The inspection was exercised in Blender 4.2.3 and 5.3.0.

```sh
python -B scripts/check_obj.py "Source/OBJ/Avatar.obj" --json obj-report.json
blender --background --factory-startup --disable-autoexec "Avatar.blend" --python-exit-code 1 --python scripts/check_blend.py -- --collection "Actor" --obj-report obj-report.json --out blend-report.json
```

Only compare a collection to an OBJ containing precisely the same items. Drop --obj-report for inventory alone. Omit --collection to include the scene. Inspect the **structural_status** and **issues** in the JSON. A successful process only means a report was generated. Missing parts, extra parents, nonpacked maps and additional UVs need explanation. Avoid sharing internal names without checking.

- The report counts base meshes, faces, triangles and active UV corners. It compares these source totals where defined, checks the number of groups and looks for every original map hash in the packed image nodes. It also records parent names, visible material slots, UV sets and armatures in scope.
- Counts and byte matches cannot establish vertex positions, UV registration, shader wiring, deformation, correct weighted bones, linked collection contents or a visual match. A file can have an unrelated armature. A rigid hierarchy or scripted controller can move without one. Inspect the target controller separately. This is a check for static mesh collections with ordinary packed maps. Tiled sets, external libraries, instances, procedural materials and disabled drivers require manual review.
- Compare each source group to the target object in a common coordinate system. Test transformed world vertices and corner UVs in corresponding face order. When indices changed, establish a one-to-one match with per-face topology and material identity before comparing. A nearest-point distance alone can miss duplicates. Check whether a shader or normal caused a seam before editing vertices.
- Append the named collection into a clean scene, excluding portrait cameras and lights. In a versioned copy confirm that every intended part follows its root, with no double transforms or detached accessories. Save a separate copy and reopen away from the original paths. Review front, side, rear and face detail under matched lighting. If a rig is required, document skeleton, controller and motion review separately.

## Native rig evidence

Record the actual character container, its own Humanoid and type, root, direct body parts, all connected endpoints and detached branches. Confirm left and right belong to this actor. Exclude lookalike parts in accessory previews or nested unrelated display models. Verify that an R6 body has the head, torso, both arms and both legs bound through its intended root and joints. An R6 label on a clothing display cannot prove a movable character. Retain the native file even when Blender is the delivery target.
