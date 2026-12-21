> Archived reference. Original project paths, data and applications may be required. Apply the current brief and review status.

# Practical production tools

These are local utilities and examples developed for the production. The tools shown by creators are linked separately in the software notes. No add-on, paid course, original YouTube upload or application installer is bundled.

## First test

Use a terminal in the `roblox-animation-direction` folder with Node.js 22.18 or newer. The examples below read local files.

```powershell
node scripts/pose_track.mjs assets/turn.json --step 2 --csv
node scripts/pose_track.mjs assets/idle.json
node scripts/review.mjs "assets/R6 Motion Study.mp4" study.jpg "0.2,0.34,0.37,0.4,1.2,3,4,6"
```

The last command needs FFmpeg on PATH or its executable path in the FFMPEG environment variable. It decodes the movie, prints stream details and flags dark or held sections for review. It writes a new JPEG contact sheet. Use increasing seconds from zero, up to 24 marks, on a constant-frame-rate review file. It rounds to the nearest frame. Choose a new output name for each run. The silent exercise should report no audio. A flagged hold may be deliberate. Check the frame and audio yourself.

For a 24 fps film, 00:31 is index 744 when the first frame is zero. A Blender timeline starting at 1 places that same sample on frame 745. Always use the actual project rate. For 178 seconds at 24 fps, indices run 0–4271. See the original tools guide for the Blender preflight, numbered PNG validation and optional Studio editors.

## R6 movement test

1. **Run.** Mark the point of contact on the end of a rigid leg. Track it against a paving seam in a locked profile camera. While the foot bears weight, adjust body travel and the hip arc until that contact point stays on the seam. Let the opposite shoulder lead the return. Recheck in the moving camera.
2. **Jump.** Show the gaze selecting a destination. Lower the root, load the supporting side and extend through takeoff. Keep the airborne path continuous, with horizontal momentum across the apex. Offset the head and arm recovery. Check for floating at the highest point.
3. **Land.** Mark the frame of contact. Let the body travel down briefly after it, then recover with the face still tracking the target. The rigid leg swings at the hip. Preserve the contact while the torso settles. Add dust and sound at contact. Avoid a second accidental bounce.
4. **Test the edit.** Watch the complete exchange with the sound off. Can the viewer find the destination, contact and next threat? If a jaw or particle cloud blocks the key pose, move the camera or change timing before cutting away.

## Three.js production modules

The six files under `scripts/three/` are reusable modules from the harbour production. They take Three.js as an argument. Use your own scene, camera, assets and renderer. The project used Three.js r170. These are code examples for integration, with no bundled Three.js runtime or full scene.

| Module | How to use it |
| --- | --- |
| wings.js | Call makeWings(T, scene) once. Its returned function receives seconds and rows of [x, y, z, size, yaw, pitch, roll, phase, optionalFold]. Angles use radians. Up to 400 butterflies share four draws. |
| dust.js | Call makeDust(T, scene) once. Start each frame with clearDust(heightInPixels). Call dust(actorRoot, colour, secondsSinceDefeat) after updating the pose. Use a non-empty hierarchy of non-indexed triangle meshes. Freeze the pose at contact. The function hides that root from age zero. Reset visibility when scrubbing backwards or reassembling. |
| effects.js | Call makeEffects(T, scene) once. Wrap glow, ring, trail and burst calls between start(seconds) and finish(). Coordinates are world-space arrays. |
| lens.js | Call makeLens(T, renderer, width, height) once. Invoke the returned function with scene, camera, time, focal distance and options. It renders a depth pass, highlight glow and colour grade. Dispose the function’s resources when done. |
| surge.js | Call makeSurge(T, scene) for spray and foam. The returned function accepts time, x, y, z, scale, rise, rage, jaw, flinch and collapse. The named ocean and monster lookups match the project. Replace them to follow a different rig. |
| tools.js | Provides easing, interpolation, bursts, camera aim and wing paths. The tools(t, F) function expects the film context. Supply the functions you use, including mix, smooth, cam, wing, trail and glow. |

### A small effect pass

```js
import {makeWings} from './scripts/three/wings.js'
import {makeEffects} from './scripts/three/effects.js'

export function butterflyCue(T, scene) {
  const wings = makeWings(T, scene)
  const fx = makeEffects(T, scene)
  return (seconds, x, y, z) => {
    const lift = 0.09 * Math.sin(seconds * 4)
    fx.start(seconds)
    wings(seconds, [[x, y + lift, z, 0.8, 0.15, 0, 0.07, 0]])
    fx.glow([x, y + lift, z], 0x39dfff, 1.6, 0.55)
    fx.finish()
  }
}
```

Call the returned function before drawing each frame. Position the cue above the flat end of the R6 arm. Test its silhouette against the cheek and subtitle area before adding a swarm.

## Finishing check

Compare the old and new shot at the same timestamp. Inspect the cut at real speed, once without sound and once with sound. Check speech against captions, the exact music in-point, impact timing, shadow direction and power colours. Keep the source master and distinguish a test from a completed film. Record the revision and remaining limitations in the handoff.
