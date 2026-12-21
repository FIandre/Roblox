# Prove the operation you need

At intake, locate the script, project, source files and audio. Check the actual route on a selected existing item before batch work. Keep one line per tool in Studio.md with input, operation, result and any remaining limit. Reuse that evidence while the input and environment are unchanged. For an unavailable tool, report the specific effect on this stage. Continue independent work.

| Tool | Useful proof |
| --- | --- |
| Roblox Studio MCP | Select the intended place. Inspect a real model and search for the actual item. For UGC verify the profile, outfit and item IDs in Studio. A Creator Store model search alone cannot verify avatar import or export access. Compare the exact Studio export and its companions. |
| Blender MCP | Read scene and mesh data, check add-on compatibility, then test an authorized import in a separate file. Inspect axes, size, groups, UVs, maps, joints, and front, side and back against Studio. Preserve unsaved scenes. |
| Node.js and Three.js | Load the project's pinned Three.js build with Node. Parse real buffers, bounds and texture paths. Verify the real loader and a static view in the target WebGL renderer before promising render output. |
| Python and PyTorch | Run a tensor operation in the chosen Python interpreter. Test the actual device, model and sample input when required. Node and Python are separate environments. |
| FFmpeg | Decode both audio and video from a known file. Check the needed encoder. Verify complete final streams and listen to the decoded mix at delivery. |

No inputs yet means the corresponding operation is unverified. A packaging test or a status report never clears a new production. Keep the original programs and dependencies. Use the real tools from the [tool index](../Library/roblox-production-archive/references/Tools.md) instead of rewriting a helper from its description. Check each tool's inputs and output path. The toolkit includes scripts, not the installed apps, Three.js runtime, original asset catalogs or model files. Use AssetTools.ps1 and WorldTools.ps1 from the populated live workspace.

## Fresh extraction

[Automatic lookup](../AGENTS.md) works from the ZIP or an extracted folder. Extract the small handoff into a short, new folder to run original tools in place. Use Python 3.11+ from the folder containing START HERE.md. The private master stays zipped.

```text
python -B Tools/studio.py verify
python -B Library/roblox-production-archive/scripts/recall.py "contact" --scope Animator --limit 2
```

For a new production, copy the [template](../Templates/Studio.md) once or use `python -B Tools/studio.py init "../Film name"`. Keep the record beside the brief. The helper refuses to overwrite a record. Resume an existing one by reading it. If scripts cannot run, read the current guide and calculate the grouping and samples manually.

## Scene and lighting plan

Optional for a constant-rate cut. Copy [the example](../Templates/Example.json) to the project. Set the exact rate as a string such as `"138/5"`, the total frame count and the ordered ranges. Each row has a zero-based first frame, exclusive end, stable scene ID, background handle and list of character model handles. Use the same IDs on returns and distinguish real variants. Cover the entire film once. The [planner](../Tools/studio.py) only reports coverage.

```text
python -B Tools/studio.py plan Templates/Example.json
```

The example gives two scene videos and nine lighting times. SC01 returns at frame 1200. The first frame of SC02 owns the 20-second sample. A repeated setup with another ID, a gap or an overlap produces an error. For a variable-rate edit use the actual presentation timestamps and displayed frame at each 20-second mark. Keep historical clocks separate.

For a specific earlier correction or shot, use [decision lookup](Decisions.md). For the packaging tests and their limits, see [verification](Checks.md).
