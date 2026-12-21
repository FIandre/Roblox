> Archived reference. Original project paths, data and applications may be required. Apply the current brief and review status.

# R6 performance and handoff

The [Nisky Videos tab](https://www.youtube.com/@NiskyRoblox/videos) listed eleven regular uploads in the December 2026 review. The displayed beginner URL is one of those eleven. This guide draws on selected playback, English captions and chapter markers. It does not cover the separate Shorts or Live tabs. The examples below adapt the demonstrations to original work.

## Priority lesson · Nisky’s R6 Blender workflow

Use the [beginner guide](https://youtu.be/eg6COxaPCyo) for the first pass. Keep the approved Studio model intact. The coloured teaching rig in the lesson is a demonstration aid. Follow the motion decisions on an equivalent set of controls.

1. **Protect the source.** At [00:07–00:46](https://youtu.be/eg6COxaPCyo?t=7) Nisky opens an extracted R6 IK file. Lazy Viewport assists navigation. The animation exporter has a separate transfer role. Use a named working copy before posing, following the [05:51 save advice](https://youtu.be/eg6COxaPCyo?t=351). Check the rig's existing constraints and auto-key state.
2. **Identify what a control owns.** At [00:51–01:42](https://youtu.be/eg6COxaPCyo?t=51) the torso carries the body. In Pose Mode, make one small move and watch which control gains a Dope Sheet key. Undo that probe. Confirm the actual frame rate and inclusive range. For 120 displayed frames, 60 fps gives 2 seconds, 30 gives 4 and 24 gives 5. An end field of 120 with a start of 0 includes 121 frames.
3. **Diagnose the curve.** At [02:21–03:12](https://youtu.be/eg6COxaPCyo?t=141) Nisky separates flat from active channels and tries automatic handles. Compare the pose before and after. A flat channel contributes no variation in that interval. A quaternion component is not an independent hinge angle. Verify the evaluated orientation in the viewport.
4. **Steer the intermediate pose.** At [03:18–04:08](https://youtu.be/eg6COxaPCyo?t=198) the arm moves outward, introducing variation on a previously flat channel. In a reach toward a book, draw the path of the flat arm end. If it crosses the chest, choose a new shoulder angle at the crossing. Scrub the entire arc in profile and in the delivery camera. A change in easing alone leaves a wrong route unresolved.
5. **Tune the stop.** At [04:34–05:22](https://youtu.be/eg6COxaPCyo?t=274) Nisky shows an exaggerated extension and return. Reduce it until the intent reads once. A free arm can settle past its target. When the arm is on the book, fix that endpoint and let the opposite shoulder or torso finish. At [05:24–05:49](https://youtu.be/eg6COxaPCyo?t=324), Cycles repeats the motion and Noise adds variation. Avoid noise on a locked contact.
6. **Check the transfer.** [06:14–06:59](https://youtu.be/eg6COxaPCyo?t=374) shows an exporter and the Studio plugin's clipboard path. [07:09–07:32](https://youtu.be/eg6COxaPCyo?t=429) shows the optional Moon Animator follow-up and an overly long clip. Compare the last intentional action or hold to the playback range. Keep designed stillness. Check duration, root travel, one contact and the last pose on the destination rig. The demonstrated software and upload steps are optional for a locally rendered film.

**Quick diagnosis.** Trace one face corner and one arm end with the motion tools. A bad arc needs a different pose. A good arc with a lurch needs spacing work. A settled pose followed by unused playback needs a range check. A still foot in world space can travel across the screen with the camera.

In the [longer Blender lesson at 06:08](https://youtu.be/KawVMkCLL44?t=368), reset the controls and watch for unintended automatic keys. [Around 12:15](https://youtu.be/KawVMkCLL44?t=735), Nisky exaggerates the curve to show the return. Try the extreme to find the right channel, then reduce it until the landing reads once. Check the rig in motion, especially when multiple quaternion components contribute to one turn.

## Build reusable motion

- **Cycle.** [Advanced Blender guide, 09:24](https://youtu.be/EM9u4gIHoRg?t=564) covers saved pose assets. Start with two compatible poses. Key A → B → A and give the curves cyclic extrapolation. Save the pose on the intended controls. Keep shot-specific placement out of a reusable body pose.
- **Overlap.** [12:42–13:22](https://youtu.be/EM9u4gIHoRg?t=762) shows repeating the motion and offsetting the head and arms by two or three frames. At 24 fps that is about 83–125 ms. At 30 fps use roughly three or four frames as a starting experiment. For a discovery, a leading glance may be more expressive. Wrap offsets across the seam and inspect two consecutive cycles.
- **Stepping.** [18:19–18:50](https://youtu.be/EM9u4gIHoRg?t=1099) shows Stepped Interpolation in Blender's Graph Editor. Try a two-frame step on a duplicate action, including controls that must stay together. At 30 fps this produces 15 poses per second. Leave the camera and audio on the master clock unless a deliberate style test says otherwise. Check whether a one-frame contact vanished. Align it to a sampled frame or switch to ones for that interval.
- **Two actors.** In [20:42–21:11](https://youtu.be/EM9u4gIHoRg?t=1242), Nisky includes the hair and duplicates the character collection. Check hidden helpers and constraint targets after duplication. Confirm the second actor can be moved without dragging the first. Check for [inherited motion](https://youtu.be/KawVMkCLL44?t=956) and [shared materials](https://youtu.be/KawVMkCLL44?t=1224). Make an independent copy of data that must diverge.
- **Placement.** At [22:36](https://youtu.be/EM9u4gIHoRg?t=1356) the guide distinguishes setting the rig in the scene from animating its root. Decide whether displacement belongs to the clip or a parent following a path. Applying both to the same travel creates sliding.

## Choose the editor for the shot

**Moon Animator.** The [02:56 onion skin demonstration](https://youtu.be/267aFypaeWU?t=176) helps compare a jump's height and spacing. [04:37](https://youtu.be/267aFypaeWU?t=277) shows why preparation matters. For an R6 hop, tip and lower the torso before takeoff, then let the arms trail. Check the first frame off the floor and the landing against neighboring poses. [06:33](https://youtu.be/267aFypaeWU?t=393) covers camera keys. Keep a position change distinct from a field-of-view change. A field of view in degrees cannot be copied directly to a focal length in millimeters. Check the actual framing at the delivery aspect ratio, especially across Three.js and [Studio](https://create.roblox.com/docs/reference/engine/classes/Camera#FieldOfView).

**Eclipse Animator.** [09:45–10:36](https://youtu.be/3pL2B30uU4c?t=585) demonstrates leg IK while the torso moves. Try IK for a planted contact and FK for a free swing. [13:29](https://youtu.be/3pL2B30uU4c?t=809) shows that a change of parent has its own key. For a mug placed on a desk, match the final hand-driven world transform on the first desk-driven frame. Step backward and forward through the switch and check both directions for a pop. [14:46](https://youtu.be/3pL2B30uU4c?t=886) introduces the pose library.

**Effects.** The [second Moon Animator demonstration](https://youtu.be/lwigO9FDZkA) shows separate property tracks alongside the body tracks. For an original camera flash, give the light a short independent pulse and verify that the viewer can still read the reaction.

## Budget the work

| Reference | Practical decision |
|---|---|
| [One minute, one hour, one day · 01:27](https://youtu.be/c_TRZ7nP__Y?t=87) and [04:16](https://youtu.be/c_TRZ7nP__Y?t=256) | The one-hour attempt runs out of time for camera setup. The final showcase includes a seated reader against a station wall. Stage the intended camera before polishing action that might be hidden. Test exposure and set visibility with an early render. |
| [Viewer ideas · 00:05](https://youtu.be/whe_EvJ2Too?t=5) | An original prop changes scale on import. Fit a stand-in to the actor before animating its contact or finalizing its textures. |
| [Studio Lite mobile challenge · 02:41](https://youtu.be/0j2-htU8Hu8?t=161) | The small timeline makes editing groups of keys difficult in this attempt. Test moving a short group and replaying the result before committing a long take. |
| [Seven-day upload experiment · 00:10](https://youtu.be/Oa4I1pX2rlc?t=10) and [04:34](https://youtu.be/Oa4I1pX2rlc?t=274) | A continuous sequence grows with each new performer. Time one representative two-second exchange, then budget by interaction complexity. |
| [Learning in one week · 00:42](https://youtu.be/P84AerhBQDk?t=42) and [04:28](https://youtu.be/P84AerhBQDk?t=268) | Start with a simple walk, return to locomotion after other exercises, and compare foot plants and follow-through on the same rig. |

## Transfer and troubleshoot

1. [Save a versioned copy](https://youtu.be/eg6COxaPCyo?t=351) before authoring a new performance. If a rig is magenta, [check the image's expected location](https://youtu.be/EM9u4gIHoRg?t=1506) and extracted folder structure. Relink the correct image before changing the shader.
2. [The demonstrated export](https://youtu.be/eg6COxaPCyo?t=377) uses a Blender animation add-on and a matching Studio importer. Trim the export range in Blender. When using that workflow, select the intended rig, keep the baked animation payload intact through the clipboard transfer, and preview the imported clip locally. A film that renders in Blender or Three.js can skip Studio transfer.
3. Compare frame count, duration, root travel, one keyed contact, final settle and any loop seam. A successful import alone leaves these unchecked. Confirm third-party plugin compatibility and availability in the target environment. The demonstrations do not establish what is installed locally.
