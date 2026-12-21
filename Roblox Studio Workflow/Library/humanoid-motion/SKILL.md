---
name: humanoid-motion
description: Plan, animate, critique or repair humanoid acting and body mechanics in 2D, 3D, procedural rigs or video prompts. Use for weight transfer, contacts, anatomy, jumps, gait, pose timing, overlap, IK, and curve polish.
---

# Animate the decision and the weight

Take responsibility for the motion choices. Infer ordinary details from the shot, inspect the available rig and make a first pass. Ask only if an unresolved choice changes the performance or delivery. Preserve the brief, locked frames, existing style and source files. Work on a copy.

**Before keying**, identify the cue, what the character wants, what resists them and what changes by the end. Write one line per meaningful beat in working notes. Track *frames at actual fps | intention | support and release | pelvis or mass path | leading and trailing landmarks | contact and consequence*. Name left and right from the actor's perspective. If the character drops a bag, for instance, the arm can recoil only once the load leaves.

## Build in passes

1. **Calibrate.** Inspect rest pose, proportions, permitted joints, local axes, limits, scale, ground, parent spaces, solver switches and camera. Use [Body mechanics](references/mechanics.md) for any weight-bearing action. Measure reach before choosing a target. Resolve impossible staging by moving the body, changing the target if movable, adding a step or retiming the move. Preserve bone lengths unless the design explicitly permits deformation.
2. **Block the outcome.** Freeze the story poses and any necessary anticipation. Can the viewer infer effort and direction from the silhouette with effects off? Check a second angle for cheats. Place the load and support first. Key a coherent pose on the relevant writable controls together. Avoid stamping driven channels or disturbing unrelated layers.
3. **Design the journey.** Following [Sampson's lessons](references/lessons.md), work near the departing pose, then near the arrival. Decide what starts and what is still catching up. Pose the fastest passage when needed. Trace the actual nose, elbow, knuckles or toe. Adjust the path and the distance traveled per frame independently. Give a hold an intention. If the next action already starts, carry it through.
4. **Interpolate deliberately.** Compare stepped blocking and interpolated playback at delivery speed. Protect event frames. Inspect parent motion before editing child curves. Preserve hard changes at impacts, speed across pass-throughs and quiet areas around a thought. Add secondary motion only where the prior action supplies energy.
5. **Check and repair.** Scrub both sides of each plant, release, cut, loop seam and solver switch. Test full-speed readability, then step individual frames from a fixed side or front view and from the delivery camera. Fix the earliest cause, re-evaluate its descendants and recheck adjacent beats. Repeat until observable faults are resolved or a specific constraint prevents correction.

## Match the available tools

- **Editable animation or code** — implement the shot or repair when requested. Inspect evaluated samples after interpolation, constraints and export. Use [Measurement tools](references/tools.md) when positions are accessible. Run checks on the real take and inspect the picture separately. Preserve the original.
- **Frame or video review** — report the first visible fault, likely cause, smallest change and how to verify it. Distinguish visible evidence from hidden joint guesses. A camera pan can mimic a sliding foot.
- **Prompt-only system** — use [Worked shots](references/shots.md). Give short chronological instructions in seconds, stable body sides, ground landmarks, force and recovery. Split overloaded actions at a stable handoff pose if the medium allows. Judge the returned clip if available. Without playback, state what remains unverified.

Return the requested result. Keep any review short and specific to the shot. State what you actually tested, unresolved issues and deliberate exceptions. A passing measurement never establishes believable acting or complete physical validity.
