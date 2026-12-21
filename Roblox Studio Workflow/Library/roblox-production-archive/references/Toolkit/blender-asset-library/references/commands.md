> Archived reference. Original project paths, data and applications may be required. Apply the current brief and review status.

# Publish an asset from PowerShell

Run a separate background Blender process. These examples assume the current directory is the skill folder. Substitute the source and library paths for the current project. Blender 4.2.3 LTS was tested, including its COLLADA importer.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 4.2\blender.exe'
$tool = (Resolve-Path -LiteralPath '.\scripts\library.py').Path
$run = @('--background', '--factory-startup', '--disable-autoexec', '--python-exit-code', '1', '--python', $tool, '--')
$library = 'D:\Art\Asset Library'
& $blender @run 'D:\Art\Sources\Creature.fbx' --library $library --name 'Stone Dragon v01' --catalog 'Characters/Creatures' --tags creature rigged --description 'Full rig and textured mesh'
if ($LASTEXITCODE) { throw 'Asset publication failed' }
```

The positional input may be an FBX, DAE, glTF, GLB or Blender file. By default the tool wraps all objects and child collections of the imported scene or active Blender scene. Choose a collection for a rig, a parent with children or a multi-part prop. Check that the intended armature and all dependent mesh objects belong to that collection. The tool leaves transforms, hierarchy, origins and UVs as imported.

For a named entry in an existing Blender file, use its exact data-block name. A single object is appropriate for an independent prop. Select the enclosing collection for a hierarchy. These examples use the setup above.

```powershell
$source = 'D:\Art\Sources\Workshop.blend'
& $blender @run $source --library $library --name 'Workbench v02' --catalog 'Props/Workshop' --select 'Workbench' --preview 'D:\Art\Previews\Workbench.png'
& $blender @run $source --library $library --kind material --select 'Copper' --name 'Hammered Copper' --catalog 'Materials/Metals' --tags copper warm
& $blender @run $source --library $library --kind object --select 'Stool' --name 'Oak Stool' --catalog 'Props/Furniture'
& $blender @run $source --library $library --kind world --select 'Studio' --name 'Studio Light' --catalog 'Lighting/Worlds'
```

- `--name` determines the entry name and file stem. Use a new name for a revision. The tool refuses to replace an existing file or rename another source data-block out of the way.
- `--catalog` uses forward slashes. An exact path reuses its UUID. A new path adds one row to `blender_assets.cats.txt` in the library root. Save pending catalog edits in Blender before publishing.
- `--tags` accepts space-separated tags. Quote a multiword tag. `--author` and `--description` store known attribution and useful search details. Existing metadata is retained when omitted.
- `--preview` accepts a PNG or JPEG. Supply a legible thumbnail of the actual asset. Without one, existing previews are retained and new assets can have an empty preview.

## Verify the result

Success requires exit code zero and an `ASSET_VERIFIED` JSON line. It includes the destination, UUID, tags, preview dimensions and packed image count. Object and collection entries also report mesh, armature bone, skin binding and parent link counts. Compare them with the original. These counts confirm structure after reopening. Review appearance and deformation separately.

The script isolates the selected data and dependencies, packs referenced file textures, reopens the staged result and verifies it before publishing. An intermediate empty-scene warning can appear when Blender reads the isolated data. Packed image counts refer to Blender image data-blocks. Multiple data-blocks can reference one file. Spare maps beside the source remain untouched. Check for maps the source importer may have skipped entirely.

Missing images, unpacked external image sources and external Blender libraries stop publication. Restore exact paths or make a local working copy, then retry. For a glTF file, keep companion buffers and textures in their referenced locations. The tool does not search for replacements, bake simulations, package arbitrary caches or change Blender preferences.

Open the library root in Blender’s Asset Browser after registering it in File Paths if needed. Refresh the library, locate the catalog, search by tag, and append the asset into an empty test scene. Confirm its scale, origin, material appearance, and rig behavior. Retain the catalog file with the library when moving it.
