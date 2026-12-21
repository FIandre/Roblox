# Using the animation tools

Run these examples from the skill folder, or use absolute script and input paths when working elsewhere. Node 22.18+ runs the JavaScript command line tools without npm packages. The Blender scripts use Blender's own Python. For a selected exposure sheet, planted-point test or projected arc, use [the motion tools](motion-tools.md).

## Compare poses or inspect a loop

```powershell
node scripts/pose_track.mjs assets/turn.json --step 2 --csv
node scripts/pose_track.mjs assets/idle.json
```

The [turn](../assets/turn.json) lasts 48 frames. Frame 4 is an imagined sound cue. On frame 8 the head has begun to turn while the waist is still counterrotating. At frame 12 the gaze catches the target. The waist peaks at 16 and the arm swings through at 18. The neck compensates as the chest settles. Compare frames 10–12 on ones and twos. On twos, output frames 10 and 11 display the same pose. The clip duration stays at 1.6 seconds. Open the [interactive study](../assets/R6%20Motion%20Study.html) to see the two versions together.

The [listening idle](../assets/idle.json) lasts 60 frames. The extra key at 60 matches frame 0. The sampler emits 0–59, so a repeat does not double the resting frame. Compare `seam.incoming` and `seam.outgoing` for speed or direction changes. Matching values at a seam alone do not guarantee smooth travel.

**Input.** Write an object with `fps`, `frames`, optional `loop`, and `channels`. Each channel holds increasing `[frame, value, outgoingMode]` keys from zero. Modes are `linear` (default), `ease` (smoothstep) or `hold`. Supply unwrapped local angles in degrees for names ending in `Deg`. A rotation from 350° to 370° passes through 360°. Use studs for the sample translations. The sampler handles scalar keys. Blender Bézier handles, constraints, quaternion interpolation and IK need their own evaluation or baking.

**Usage in a shot runner.** Load the track once. Sample against the absolute shot clock so scrubbing and selective rendering give the same pose. Reset the rig once before applying base poses and offsets. For an integer render frame, use the frame number directly to avoid rounding at exposure boundaries.

```js
import { compilePoseTrack } from './scripts/pose_track.mjs'
const clip = compilePoseTrack(track, { step: 2 })
function addTurn(rig, localFrame) {
  const p = clip.sample(localFrame)
  const radians = Math.PI / 180
  rig.waist.position.y += p.waistY
  rig.waist.rotation.y += p.waistYawDeg * radians
  rig.waist.rotation.z += p.waistRollDeg * radians
  rig.neck.rotation.y += p.neckYawDeg * radians
  rig.neck.rotation.x += p.neckPitchDeg * radians
  rig.shoulder.right.rotation.x += p.rightPitchDeg * radians
  rig.shoulder.right.rotation.z += p.rightRollDeg * radians
  rig.shoulder.left.rotation.x += p.leftPitchDeg * radians
}
```

This example uses the turn's channel names. Check the target rig's hierarchy, signs, rest rotations and joint limits before applying it. Keep the feet fixed in world space. If the character already has a gesture timed to this cue, choose which layer owns each channel. Check for duplicate accents.

## Check a Blender scene

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 4.2/blender.exe'
$report = & $blender -b --factory-startup --disable-autoexec 'scene.blend' --python-exit-code 1 -P scripts/check_scene.py
if ($LASTEXITCODE -ne 0) { throw 'Scene check failed' }
$report | Where-Object { $_.StartsWith('{') } | ConvertFrom-Json
```

Replace the executable and scene paths as needed. The [checker](../scripts/check_scene.py) uses the active scene for camera markers, rigs, action users and output settings. It reads image paths throughout the file. Multiple users may be intentional. Verify the affected objects or action slots before changing anything. Animated objects can exist without armatures. A missing image may be unused. An image sequence is checked only at its stored path.

For one-based inclusive Blender frames, duration is `(end - start + 1) / (fps / fps_base)`. A local zero-based pose index is `frame - shotStart` when rates match. For example, frames 47–80 contain 34 samples and local frame 0 is Blender frame 47. A timing in seconds uses `seconds * clip.fps`. Preserve the project clock when adding a stepped character performance.

## Verify a PNG render before MP4 assembly

```powershell
node scripts/check_frames.mjs "frames/shot_####.png" 1 300 30
```

Use the actual filename pattern, first and last expected frame (inclusive), and fps. The number of hashes is the minimum digit count. The [sequence checker](../scripts/check_frames.mjs) groups missing, truncated or checksum-damaged frames into inclusive ranges. It groups valid frames by size, bit depth and PNG color type. Exit 0 means consistent files, 1 means invalid arguments and 2 means inspect the reported frames or format changes. The tool checks chunk structure and checksums. It does not decode pixels, verify audio or guarantee good exposure. Review a decoded export with sound after assembly.

## Optional tools shown in the lessons

| Resource | When it helps |
|---|---|
| [Blender F-Curve modifiers](https://docs.blender.org/manual/en/4.1/editors/graph_editor/fcurves/modifiers.html) | Use Cycles or Stepped Interpolation on selected channels. |
| [Blender Animations Ultimate Edition](https://create.roblox.com/store/asset/16708835782/Blender-Animations-ultimate-edition) | Studio side of the clip transfer shown by Nisky. Check that the Blender exporter and Studio importer match. |
| [Moon Animator 2](https://create.roblox.com/store/asset/4725618216/Moon-Animator-2) and [Eclipse Animator](https://create.roblox.com/store/asset/86116556258301/Eclipse-Animator) | Optional Studio editors. Check the publisher and existing licenses before deciding to use either. |
| [Nisky's R6IK poses](https://nisky.gumroad.com/l/ultimater6ikposepack) | Optional rig-specific asset pack. A compatible rig can also use individually authored pose assets. |
| [Noggi's guide](https://noggi3d.notion.site/3d-anime-guide) | Reference for stylized lines, shading, compositing and Resolve. |

The local tools run independently of those third-party packs and plugins.
