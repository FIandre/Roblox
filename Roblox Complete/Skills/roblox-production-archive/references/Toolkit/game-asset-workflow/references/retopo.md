> Archived reference. Original project paths, data and applications may be required. Apply the current brief and review status.

# Manual retopology in Blender 4.2

Use this when a dense reference has the right shape and needs new topology. [IndividualKex's demonstration](https://www.youtube.com/watch?v=9fIy32D1CWo) starts with an image-to-3D dog and constructs a new surface in Blender. The helper prepares the scene through the single-vertex stage. An artist still needs to build the faces, place loops, unwrap and test the result.

## Prepare the reference

Choose a static mesh in a local `.blend`, `.glb` or `.gltf`. Keep any external glTF buffers alongside the file. Use a clean neutral pose for a character. The script samples the active scene at the loaded frame. It copies only evaluated surface geometry, leaving materials, UVs, armatures, weights, shape keys and animations in the original file.

Run from the skill folder in PowerShell. Replace the input and output paths. Choose an unused output name for every run.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 4.2\blender.exe'
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python .\scripts\retopo.py -- --input .\dog.glb --output .\dog-retopo-v01.blend --mirror
```

- For several meshes, add `--object "Dog Body"` using the exact Blender object name. An ambiguous run lists the available names and stops.
- Omit `--mirror` for asymmetric subjects. The optional Mirror modifier uses local X through the center of the mesh bounds, with seam clipping and merging. Verify the plane against the anatomy. A turned head or an off-center tail can shift the bounds. Correct the reference in a working copy or disable Mirror if it does not fit.

## Build and check the mesh

1. Open the new file with **Load UI** enabled to restore the saved Layout viewport. The visible, selection-locked `Reference` provides the snap target. `Retopo` starts in Edit Mode with one selected vertex. If using a custom layout, turn on **Overlays → Retopology**.
2. Use **G** to move the seed to the start of a useful loop. Face Project snapping follows the visible surface. **E** extends the vertex into an edge. Select the edge and use **E** again to grow a strip of quads. Shrinkwrap projects the editable side onto the nearest surface before optional mirroring.
3. Rotate the view frequently. Check under limbs and around thin folds for vertices attached to the wrong side. Plan loops around eyes, mouths and joints. Keep more edges where the silhouette bends and fewer on flat patches. Weld the seam and inspect it from both sides.
4. Save an editable version. On a separate export copy, apply the modifiers in order, inspect for accidental holes, overlaps, loose geometry and flipped normals, then unwrap and assign materials or bake textures. A moving character also needs skinning and bend tests.
5. Export only the completed `Retopo` mesh and any intended rig. Verify the result in the target engine. A saved starter alone contains no new faces and provides no finished asset or rig transfer.
