# Check pose timing and contact

## Choose which poses survive

Open [The gate · interactive exposure sheet](../assets/The%20Gate.html) in a desktop browser. This original 24 fps exercise is a timing chart for five local rotations. The [scene plan](action.md#original-blocking-exercise--the-gate) gives the intended action. It is separate from the 30 fps [visual motion comparison](../assets/R6%20Motion%20Study.html).

- Select **runnerNeckYawDeg**, turn off **Keep cue frames** and click **F23**. At a frame step of 2, frame 23 repeats 22. Pin frame 23 or restore the checkbox. The runner's glance is now sampled at the cue. Compare the two curves and the readout.
- Inspect the gate's close at 47 and the change of attention at 55. A mark on the chart flags the time to inspect. The actual gate geometry, world travel, contacts, camera and audio belong to the scene. A cue can be worth protecting even when the displayed channel holds still.
- **Save pose track** produces a new JSON track with hold keys. Play that track at step 1. Stepping the output again can discard the same contact. The end after frame 62 is an intentional nine-frame hold. A long hold warrants review before trimming.

### Run the tool on another clip

Run from the skill folder with Node 22.18 or later. Use a fresh name for each generated HTML sheet. The browser output is self-contained.

```powershell
node scripts/exposure_sheet.mjs assets/gate.json --step 2 --raw
node scripts/exposure_sheet.mjs assets/gate.json --step 2 --keep 26-31,39
node scripts/exposure_sheet.mjs assets/turn.json --step 3 --html turn-review.html
node scripts/exposure_sheet.mjs assets/gate.json --step 2 --track
```

Use the [pose track schema](tools.md) with optional `"cues": {"23":"Runner notices"}`. Frame 0 is always sampled. The step grid starts at 0. Extra frames and cue protection add samples without shifting the grid. Use `--raw` to disable automatic cue protection and `--keep` to select extra frames, including inclusive ranges. For hand-picked exposures start with a step equal to the clip length, then pin the desired poses.

The default JSON report gives selected frames, the actual source pose per display frame, missed cues, and frames after the last authored key. With `--track` it prints a compatible held-pose track instead. `--html` writes a new interactive review page. Use a separate track for body channels if the camera or world travel needs continuous motion. Do not infer foot contact from a single local curve. This tool samples scalar curves, with no knowledge of constraints or the full rig.

## Trace an evaluated point in Blender

Run [trace_motion.py](../scripts/trace_motion.py) in a separate background process. It samples the active scene, follows camera changes and prints a JSON line. It does not save the scene. Start with a short range around a specific problem. This smoke test uses the default cube.

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 4.2/blender.exe'
$report = & $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/trace_motion.py -- --object Cube --point 1 0 0 --range 1 5 --plant 2 5 --tolerance 0.001
if ($LASTEXITCODE -ne 0) { throw 'Trace failed' }
$trace = $report | Where-Object { $_.StartsWith('{') } | ConvertFrom-Json
$trace.plant
$trace.samples | Select-Object frame, camera, world, screen_px, step_world, step_px, drift, clip
```

For a film, insert the quoted path to the working .blend file immediately before `--python-exit-code`. Replace the arguments after `--` with actual names, local coordinates and inclusive Blender frames. For instance, `--object Rig --bone "Left Leg" --point 0 1 0 --range 30 48 --plant 32 42 --tolerance 0.002` samples a point one unit along local bone Y from its head. With no bone, coordinates start at the object origin. Verify the local point on the actual model. The example offset and tolerance are illustrative. Use `--camera "Camera"` for a fixed named comparison view.

| Result | Decision |
|---|---|
| High `plant.max_drift` | Go to `max_drift_frame`. Compare root, hip and support corner with the start of the plant. Tolerance uses Blender world units. For a moving platform compare relative motion instead. Separate the heel and toe intervals if the pivot changes. |
| World point stays put, screen point jumps | Compare `cuts`, camera keys and projection. The per-frame pixel distance is omitted across camera changes or clipped samples. An edit within the same camera needs a manual split. |
| A good local curve but a flat or jagged projected arc | Trace an outer glasses corner or the end of a rigid arm. Check the chosen point and control stack. Try a directional breakdown or a different view before retiming the entire beat. |
| `outside_frames` or `clipped_frames` | Check full-frame composition and near/far planes. The tracer uses top-left pixel coordinates for perspective or orthographic cameras. It cannot detect occluders, deformed vertices, subsequent crops, motion blur or subtitle overlap. |

The scene may rely on external drivers or scripts disabled in a clean session. Compare a known pose before trusting the trace. The [scene check and PNG validator](tools.md) and [decoded review](production.md) cover different failures.
