# Measure the evaluated take

Requires Python 3.9+ with the standard library. Run commands from the humanoid-motion folder. Substitute your Python executable for python. The Blender sampler is optional. No service, upload or package installation is needed.

## Try the example

```sh
python -B scripts/test_motion.py
python -B scripts/check_motion.py examples/platform.json
```

The four-frame example is in metres. The deck carries the foot 30 cm while the sole stays fixed to one point on the deck. Expect **within limits**. In a copy, change the third sole X coordinate from 0.20 to 0.23. Expect **review** for the plant at frame 12, with a deviation of 0.03 against a 0.002 tolerance. Repair the relative contact on frame 12, resample and recheck. A flat world X curve here would cause a slide.

**What if the deck turns?** A rail 1 m from a fixed heel sweeps around it as the train rounds a bend. A 90° change of heading changes that world offset by about 1.41 m even though the shoe has stayed put. Use a deck point directly under the heel or transform the heel into carriage coordinates before testing. For heel lift, end the heel check and follow the ball of the foot through the pivot. One heel marker cannot establish whether the whole shoe is planted.

## From a rig

**Blender.** Copy [the mapping](../examples/blender-map.json) and replace names, frame range, offsets, limits and checks for the shot. Use an accessible object in the active view layer. An object alone uses object-local coordinates. A bone uses pose-bone local coordinates from the head, along local +Y toward the tail. Use actual bone length for a tail offset. Calibrate the sole at the mesh contact, not at the ankle. Offsets are local. Results include evaluated world transforms. Verify scene scale and fps. Use a trusted copy and a fresh output name.

```sh
blender --background --disable-autoexec shot.blend --python-exit-code 1 --python scripts/sample_blender.py -- my-map.json take.json
python -B scripts/check_motion.py take.json
```

If disabled drivers affect the rig, use an evaluated bake from the trusted authoring session. The sampler changes evaluation time, restores it and never saves the scene. It creates a new JSON file and refuses to overwrite one. The fixture names are examples, not a universal rig.

**Other tools.** Export one evaluated world XYZ vector per integer playback frame per landmark, including constraint results, root motion and intermediate frames. Use uniform time and consistent linear units. The file follows [platform.json](../examples/platform.json). Supply fps, integer start, tracks keyed by landmark name and a nonempty checks array. Missing samples must be repaired at export. If only pixels are available, track relative to a coplanar landmark in a locked shot. Do not infer 3D reach or gravity from screen distance.

## Choose checks from the shot

Each rule takes type, points in order, and nonnegative tol. Optional frames is an inclusive pair of actual frame numbers, otherwise the full take. Optional label identifies the beat. Distances use scene units, speed uses units per second, angles use degrees. A deviation strictly above tol is flagged. Set tolerances using scale, measurement noise, delivery visibility and artistic intent. The examples are diagnostics, never global body limits.

| type | points in order | Extra fields and result |
|---|---|---|
| plant | contact | Maximum drift from first offset in the interval. Optional anchor names a matching tracked surface point. Use coincident markers on a rotating surface because a nonzero world offset rotates too. Check initial contact separately. |
| gap | contact, matching target | Distance between two points that should coincide, useful for a moving grip. Use multiple marker pairs to test orientation. |
| height | surface marker | axis is x, y or z pointing up. floor is a fixed coordinate. Flags penetration only. Use gap for a moving target. |
| length | joint A, joint B | rest is calibrated rigid length. Measures absolute error. |
| reach | chain origin, desired end | lengths is a pair of rest lengths. Tests the inner and outer reach shell. Use the goal before solver clamping. |
| bend | proximal, hinge, distal | range is an allowed pair of unsigned flexion angles. Straight is zero. Cannot detect a reversed bend. |
| signed_bend | same three, axis base, axis tip | range applies to signed projected flexion about the base-to-tip axis, right-hand convention. Supply an independently calibrated axis following the parent. Verify the sign on a known bend. Projection near the axis is unreliable. This does not evaluate twist. |
| speed | marker | range is allowed speed per second. Evaluates each step ending at the reported frame. Use for a specific speed budget or a pop. |
| flight | combined mass | gravity is an XYZ acceleration vector in scene units per second squared. Compares samples to the free path through both endpoints. Use release through first touch, at least three samples. It cannot verify the endpoints or detect an impossible launch by itself. |

Example rules to adapt inside checks, using names you actually mapped

```json
[
  {"type":"gap","points":["palm","handle"],"frames":[17,35],"tol":0.003},
  {"type":"length","points":["hip","knee"],"rest":0.43,"tol":0.001},
  {"type":"signed_bend","points":["hip","knee","ankle","axisBase","axisTip"],"range":[0,95],"tol":1,"label":"example hinge calibration"},
  {"type":"flight","points":["mass"],"frames":[8,20],"gravity":[0,0,-9.81],"tol":0.015}
]
```

Compute mass from a justified model, for example the sum of each segment's mass times its world center divided by total mass. The sampler can read an existing mass marker. It does not calculate segment masses. Label a pelvis proxy as approximate and inspect shape changes before treating a flag as faulty flight.

## Interpret results

Exit 0 means every requested check stayed within its configured tolerance. Exit 1 means inspect flagged frames. Exit 2 means the input could not be evaluated. Min and max report measured values. Max_deviation gives distance outside the target or interval before tolerance. Worst_frame identifies the first largest deviation or null for zero deviation. Inspect the first flagged frame and its neighbors, correct the underlying shot and export fresh samples. Never widen a threshold solely to pass.

A script cannot see intention, silhouette, mesh collision, subframe overshoot or omitted markers. Check those in the picture. Use additional subframe samples at a corresponding higher fps when needed, remapping all frame numbers. Preserve deliberate exceptions in the report.
