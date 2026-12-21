> Archived reference. Original project paths, data and applications may be required. Apply the current brief and review status.

# Audit a model in Blender 4.2

Run audit.py from the skill folder in a separate, disposable Blender process. It reads one FBX, DAE, GLB, glTF or BLEND file and writes a new JSON report. Keep external textures and buffers with the model. Replace the sample paths and choose an unused report filename under an existing folder.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 4.2\blender.exe'
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python .\scripts\audit.py -- --input .\model.fbx --report .\model-audit.json
if ($LASTEXITCODE -ne 0) { throw 'Audit failed' }
$audit = Get-Content -LiteralPath .\model-audit.json -Raw | ConvertFrom-Json
$audit.objects | Format-Table object, mesh, triangles, uv_missing, armature
$audit.duplicate_candidates
```

For a modular kit, add options after the report path. Use a project’s actual grid and origin convention. For example, `--grid 0.5 --axes XY --pivot bottom-corner --object Wall_low --object Arch_low` tests two named objects against a half-unit floor grid. Omit these checks for freeform assets unless the project calls for them.

## Read the report

- **Scope.** The default includes hidden mesh objects in the active scene. For a BLEND library, `--collection "Wall Kit"` includes the named collection and its children, even when detached from the scene. The background process links detached collections in memory to resolve transforms and exits without saving. Repeat `--object` to narrow either scope by exact, case-sensitive Blender object names. All counts and comparisons use this subset except `file_actions`, which lists every loaded action. Each object contributes triangles even when several objects share one mesh datablock. Visibility, export selection, generated instances, modifier results, skin deformation and shape key offsets can change the delivered result.
- **Duplicates.** The script hashes ordered local vertex positions and triangulated indices. A match indicates a candidate with identical surface data by that measure. Check world matrices, UVs, materials, weights and intended variants before deciding what belongs in an export. Vertex reordering may hide a match. The script preserves every object.
- **UVs.** Inspect missing layers, non-finite corners and triangles whose doubled UV area is at most `1e-12`. Coordinates outside the unit square by more than `1e-6` can be intentional for tiles or UDIMs. Verify overlap, texel density, seams and padding visually. A collapsed secondary layer may encode a mask.
- **Materials and rigs.** Follow material names to image nodes, including nested groups and disconnected nodes. The script checks paths for single external files and flags packed images separately. Check any `unchecked` source manually. Confirm visible texture assignment and color handling in the shader. Bone and group counts alone cannot validate weights or animation. Pose joints and review deformation when relevant.
- **Grid and pivots.** Bounds use world-axis extremes of the raw mesh at the loaded frame, including loose vertices. Grid offsets measure dimensions and origin separately against the nearest multiple in Blender units, with tolerance `grid × 1e-5`. Axes default to XYZ. The pivot check always uses all three axes with tolerance `1e-5` units. It compares the origin to the bottom center or nearest bottom corner in Z-up space. Rotations, trim projecting past the snap face or a hinge pivot can explain a mismatch. Try two adjacent modules and a turn at intended scale to check actual fit.
- **Bake pairs.** Names like `Wall_high` and `Wall_low` share a case-sensitive stem. The suffix may follow a space, period, hyphen or underscore and can end in a Blender number like `.001`. Inspect missing or ambiguous pairs under `high_low_pairs`. Verify spatial alignment, the baker’s naming rules and projection on a sample bake.

A successful run means the report was written. Review the exported file in the target engine before claiming it is ready. Reports include local paths, so remove private details before sharing outside the project.
