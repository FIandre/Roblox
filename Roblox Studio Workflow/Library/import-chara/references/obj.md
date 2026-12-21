# Check an exported OBJ before import

Keep the Studio OBJ, MTL files and original texture maps together. Run from the import-chara folder with Python 3.9 or later. No extra packages are required.

```sh
python -B scripts/check_obj.py "Source/OBJ/Avatar.obj"
python -B scripts/check_obj.py "Source/OBJ/Avatar.obj" --json audit.json
python -B scripts/test_obj.py
```

The first command reads local files and prints a summary. The second also creates a new report and refuses to replace an existing file. Use `--json -` for JSON on standard output. Reports contain relative names, group counts, UV coverage, material slots and SHA-256 hashes of the OBJ, libraries and referenced maps. Check names for private identifiers before sharing.

- **0** means the listed structure checks passed. Compare the hashes with a trusted source record. Then verify the visual match, accessory parents, joint locations and rig type separately.
- **1** means review the named issue and line. Fix a missing map by locating its original. A missing UV on a deliberately solid surface may be expected. Recheck after resolving or documenting the difference.
- **2** means the command, local input or requested report could not be processed.

Each group counts polygon faces and corners. The checker verifies positive and relative negative indices for vertices, UVs and supplied normals. It expects a material and 2D UVs on every face. The OBJ directory is the bundle root. Material libraries resolve from there. Maps resolve from their MTL folder. External paths, links, junctions and remote references are rejected. Use UTF-8 files and one library per line for paths with spaces.

This is a structural check for Studio-style exports. It does not decode images, identify substituted textures, detect collapsed UV islands, interpret every MTL extension or prove a model is complete. Compare front, rear and close views with the selected source. Keep unresolved differences on HOLD.
