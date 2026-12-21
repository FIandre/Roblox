> Archived reference. Original project paths, data and applications may be required. Apply the current brief and review status.

# Generate a registered texture guide set

Run this from the skill directory in PowerShell. Blender 4.2.3 includes the required Python modules. Use the executable for Blender, since standalone Python does not include `bpy`.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 4.2\blender.exe'
$run = @('--background', '--factory-startup', '--disable-autoexec', '--python-exit-code', '1', '--python', '.\scripts\guides.py', '--')
& $blender @run --input .\crate.blend --object Crate --material Timber --uv UVMap --size 2048 --angle 20 --width 4 --out .\crate-timber-v01
if ($LASTEXITCODE) { throw 'Review UV diagnostics before painting' }
```

The input can be a blend, FBX, GLB, glTF or DAE file. The output must be a new folder. Omit `--object` for a file with a single mesh. Repeat it to combine meshes that use the same named material and share one sheet. Supply `--material` when the selection uses several materials. Use the precise Blender names, including suffixes. The active map is used unless `--uv` selects another.

| Output | How to use it |
|---|---|
| `layout.png` | Face interiors are gray. White marks UV island or selection boundaries. Faint gray lines give internal face detail. |
| `edges.png` | Ivory shows convex folds, red shows concave folds. Muted gray indicates open edges, split vertices or inconsistent winding. Both sides of a UV seam can receive a stroke. |
| `coverage.png` | White means a pixel center is covered once, black is unused, magenta indicates multiple coverage. |
| `sheet.json` | Tracks object, layer, material, sampled occupancy, overlapping pixels, threshold, line width and mesh diagnostics. Absent counters are zero. |

The default 1024 square can be changed with `--size` from 64 to 4096. `--angle` is the minimum absolute signed angle in degrees, default 20. Lower it for subtle bevels. `--width` sets the guide line in pixels, default 3. Stroke widths for paint can differ.

By default a collapsed UV triangle, shared sampled pixel or blank coverage stops generation. `--diagnostic` allows those sheets to be drawn for investigation. It never wraps coordinates outside the tile or creates missing UVs. For repeating textures or UDIMs, isolate the intended tile on a duplicate or use an appropriate tile-aware workflow.

Use a final topology copy for geometry-changing modifiers. Guides read local mesh data before modifiers and assume consistently outward face winding. Imported vertices split along a hard edge can lack the adjacency needed to classify that fold. Review gray edges manually. Coverage tests sample texel centers, so tiny overlaps can escape detection. A subpixel count indicates triangles with no sampled pixel centers. Increase resolution to investigate. Independently check distortion, gutters and real render visibility.

The signed fold convention comes from [Blender’s BMEdge documentation](https://docs.blender.org/api/current/bmesh.types.html#bmesh.types.BMEdge.calc_face_angle_signed). The tool creates geometric diagrams only. It leaves the mesh, materials and existing images unchanged.
