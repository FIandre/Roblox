# Flashpoint 10

**Sukuna’s face in the current cut · 18 December 2026**

[1080 × 1920 master](Gojo%20vs%20Sukuna%20-%20Flashpoint%2010.mp4) · [720 × 1280 phone copy](Flashpoint%2010%20-%20Phone.mp4) · [13-second highlights](Flashpoint%2010%20-%20Face%20highlights.mp4) · [Before and after](Face%20comparison.jpg) · [English captions](Flashpoint%2010%20-%20English.srt)

The owner requested the recommended **Original HD** face for [Director’s current animation](codex://threads/01a273bf-c747-7710-8899-0fecb0376b58). This local revision carries the same artwork at its native resolution. [Flashpoint 09](../Flashpoint%2009/Film%20notes.md) is preserved. The three alternative designs remain separate.

## Where to look

| Time in the full movie | Time in the highlights | What to check |
|---|---|---|
| 0:27.75–0:30.25 | 0:00–0:02.5 | The rooftop close-up shows the blue irises, crest, smile and jaw markings. The [comparison](Face%20comparison.jpg) uses f685 from both decoded masters. |
| 0:58–1:00.5 | 0:02.5–0:05 | The red pupils and guarded mouth stay in place as the arms rise. |
| 1:17.5–1:25.5 | 0:05–0:13 | The original guard at f2037 gives way to the smile at f2038. The camera moves past the cheek through mist. |

[Actual master frames](Build/Decoded%20faces.jpg) · [Full cut contact sheet](Review.jpg)

## Continuity for Director

Carry [scene.js](Source/scene.js), [expression.js](Source/expression.js) and [15543957823.png](Source/15543957823.png) together with this revision’s [source folder](Source/). The asset reviewer verified the native 1024 × 1024 map against the [Meguna face review](../../Avatar%20Imports/Sukuna%20face%20review/Review/Director.md). The P02 model comes from [enzoking1e’s Meguna](https://create.roblox.com/store/asset/17831030739).

Only `actors.Meguna.head.getObjectByName('Face')` receives the texture. The old sheet gave the visible face about 113 × 108 pixels. The face material maps the original sheet rectangle at (774, 136), size 116 × 112, onto the native artwork. Both the color and emission maps use the same transform. The eye and mouth overlays retain the existing drawing coordinates, pose timing and lighting. Keep `atlas62d2b9cc7c18.png` in place for all other parts.

The cut runs 93.000 seconds. Frames 0–1535 play at 24 fps and 1536–2405 at 30 fps. The final 12 black frames, opening title cue, mix and English captions follow 09. The 13-second reel fades audio only at the edges of its three excerpts.

The render covers f610–809, f1392–1535 and f1951–2393 inclusive. The other 1,619 clean frames match 09 byte for byte. Camera, pose and effect records match across all 2,406 frames. The older logs lacked source times for f610–613 and f705–809. Those 109 time values were verified against the unchanged edit clock. Eight native-resolution test frames were inspected separately before export.

## Local checks

[Source and camera comparison](Build/Face%20checks.json) · [Master](Verification.json) · [Phone](Build/Phone.json) · [Audio and proof frames](Build/Match.json) · [Dialogue](Build/Lines.json) · [Captions](Build/Revision%20checks.json) · [Shot timing](Build/Shot%20checks.json)

To repeat the render in this folder, run `node Source/render.cjs 1080 610-809,1392-1535,1951-2393 print`. The export scripts are `Source/release.py` and `Source/preview.py`. Use `Source/highlights.py` and `Source/compare.py` to regenerate the review material. The untouched sound session and all stems are in [09’s audio folder](../Flashpoint%2009/Audio/).
