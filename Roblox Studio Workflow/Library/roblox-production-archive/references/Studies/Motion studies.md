# Motion studies

Use these archived examples to decide what moves first, what bears the load and what the viewer must see next. The source names below identify saved studies and editions. Timings come from their notes and scripts. No media was replayed for this index. Keep shot-specific choices local and respect the current brief and locked footage.

## Choose a lead that the body can follow

- **Small suspicion.** In the Nixon Animation Kit’s 30 fps turn, the cue lands at frame 4, the head leads a resisting waist at 8, the gaze finds its target at 12, the waist peaks at 16 and the arm follows through at 18. Compensate with the neck as the torso settles. Preserve the story cue when reducing exposures.
- **Large reorientation.** Pagoda Animator Kit, Episode 1, *Diagnosis* records about 131° of local neck yaw at 1:40.8 in an earlier take. Look, speech and gesture layers could add rotation after the first limit. Turn the support, hips and torso toward the target, then solve the remaining gaze. Check the final evaluated joints against the actual bind axes after every layer combines. For pointing, assign one arm controller and inspect onset, apex and release. The Pagoda Pipeline Audit’s degree ranges were proposals for one R6 profile.
- **Shared contact.** In *Nixon – Lantern Lake v3*, the sleeve and butterfly move together on Blender frames 123–168 at 30 fps. Hold the supporting arm through landing and move both tracks when retiming. The feet stay planted until the release, then two steps turn the actor. The single visible whole-face decal and still mouth belong to that R6 design.

## Carry attention across movement

**Butterfly Storm duel.** The 8.5-second, 24 fps study in the Rescue Flow handoff’s *Pacing* notes opens with a protective gesture. A continuous path through the windows leads to compression, spring and contact at source frames 236–237. The answer lands at 250–251 and the ground is visible before the landing at 271. The slide explains the force. Looking up earns the pause. Preserve readable dialogue and all narration unless a specific edit has been approved.

**Rescue Flow.** The selected Red Tide master uses 138/5 fps. At 1:03.043–1:13.261, source frames 1740–2021 inclusive, follow the dissolving allies to the rescuer, his glance to the child, then his move to cover her. Keep a landmark, widen ahead of arrivals and ease position, aim and focus into the catch. An earlier edit skipped 52 poses and stretched half a step over 52 frames. Check source pose progression, foot support and camera travel on both sides of each join. A moving background can conceal a stationary stride.

**Light the consequence.** Compare unlit blocking, peak effect and the first clear response. Separate warm attack light from cool shadow and preserve readable faces. Apply Soft Lines once to the clean picture before titles. In the separate 36-second Red Tide Revision 2 sample, the collapse stays wide through frames 507–574, blue lights reveal survival at 575–601 and the wider escape follows at 602–659. The 178-second *Butterfly Effect* export uses a different timeline.

## Keep a fast route legible

The *Aerial Combat* archive’s four priority studies use zero-based source frames. Follow the evidence in *Direction* and *Aerial combat*.

| Study | Decision to carry forward |
|---|---|
| Gravity | Separate the thrower from the projectile as their paths diverge. Let the first plume survive into the second strike, 23 source frames later. |
| Charged return | The blast at 274 and floor hit at 287 are about 0.477 seconds apart. Reveal the surface between them and give each a distinct sound. |
| Crossfire | Stagger emitter height. Carry the beam’s accent color through the dark response at 157–160 so the target remains legible. |
| Redirects | Bank through the body, trail the feet, leave a torn pressure ring behind the dash. Open wide at 158 before contact at 165. Keep the scar, skid and loose debris moving into the next launch. |

For a brief lens test, compare the same pose and camera position around 0.5× relative focal length. The original lens is unknown. *Counterflight* tried 62° to 100.47° vertical field of view at a fixed gate. Reject any widening that hides the target at the edges. Review a color-only pass alongside graphic accents.

## Reuse the checks

These tool names identify the original kits. When a tool is unavailable, use the same inputs and inspect the result manually.

| Archived tools | Inputs and review |
|---|---|
| Nixon and R6 kits · `pose_track.mjs`, `exposure_sheet.mjs`, `trace_motion.py` | Sample scalar keys with fps, frame count and cue frames. At step 2, pin the gate exercise’s glance at 23 or it repeats 22. Play baked holds at step 1. Compare loop seam velocity. Trace an evaluated sole corner over its plant against the support and through the camera. |
| Aerial Combat · `flight_timing.py`, `action_scan.py` | Use the actual rate, contact frame, dark duration, field of view and relative focal length. Inspect event strips from the video around candidate frames. A wipe can also score highly. Use presentation timestamps for variable rates. |
| Pagoda · `pagoda_audit.py`, `evaluate_fit.py` | Inspect the ordered edit, shot files, engine and audio/caption dependencies. Compare a baseline with the allowed change. Sample fast moves every frame. At the 0:39.80 tree wipe, match the bark knot, gate geography and walking lane through the reveal. |

## Track branches and clocks

*Starfall 40s* and *Moonwing* use one-based 60 fps scenes. Delivery frame 637 starts local frame 1. In *Moonwing*, local frame 1225 maps to delivery frame 1861 at 31 seconds. The separate *In This Town* revision’s 1.6-second transformation was judged too short. Rehearse a readable change in the current shot.

*Something Followed Us Home* separates scene cues, stage and playback. Test both Episode 2 openings, seeking, replay and convergence at the door. In the separate *Pagoda Episodes 2–4* player, check eight media selections, finale junctions, alternate endings and restart on desktop and phone. Use per-branch entry and exit states for cast, props, gaze, support and sound. A file loading successfully proves only that it can load.
