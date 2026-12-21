# Body mechanics for animators

Use the character's actual construction, movement reference and shot scale. Identify any stylization the brief permits and what must stay physically anchored.

## Put the weight somewhere

Mark contacts on a floor plan and a side view. Track the approximate center of mass of the whole body plus any carried load. The pelvis is a useful first sketch. A deep fold, raised legs or heavy prop can shift mass away from it.

- **Quiet balance.** On level ground with gravity alone, drop a vertical line from combined mass. It should meet the area spanned by the loaded contacts. A toe pivot shrinks that area. A chair, wall, rope or handrail changes the support forces. Draw which way it can push or pull. A palm on a smooth wall cannot support the same load as a grip.
- **Motion.** A runner can leave that area. Show the momentum and the next catch, push or fall. Before a slow step, load the stance leg until the swing foot can unload. To stop a run, place a braking contact ahead of the traveling mass, carry the pelvis through flexion, then recover or take another step. Do not freeze the pelvis on first touch.
- **Plant.** Define a patch, start, end and reference object. Heel strike, flat sole, ball pivot and toe release have different anchors. During a flat plant check heel, toe and an outside edge for rotation or lift. During a turn release the heel before pivoting over the ball. On moving ground track the same material point directly beneath the contact. A distant marker on a rotating platform can move relative to the foot in world axes even with perfect traction. Give a deliberate skid a direction, resistance and end.
- **Stride.** Check the passing foot clears both ground and stance leg. Match forward travel to stance displacement. For an in-place loop reconstruct intended world travel before judging slip. Walks generally transfer through double support. Runs may have flight. Loop through the seam twice, comparing velocity and support as well as pose.
- **Impact.** Locate the first frame of contact in both bodies. The receiver may brace early, but an impact-driven response starts at contact. Route the force through the struck mass into its support. Allow follow-through, compression, a catch step or rebound. Keep contact, deepest compression and recovery distinct when time allows.

## Respect the chain

| Inspect | Local repair |
|---|---|
| Shoulder to wrist or hip to ankle | Measure joint centers. For segment lengths a and b, target distance d must satisfy ABS(a − b) ≤ d ≤ a + b. A target inside this shell can still violate joint or collision limits. Offset a palm target to the required wrist position first. |
| Knee and elbow | Derive the allowed bend direction from rest pose, reference and pole target. Keep the pole clear of the line between endpoints. Near full extension, preserve bend-plane continuity across frames. A backwards knee can have the same unsigned angle as a good one. |
| Pelvis, spine and neck | Spread a large turn through available joints. Have the feet and hips reorient when a planted twist would bind. Use a compensating neck rotation to keep focus as the chest arrives. |
| Shoulder and hand | Let the collarbone and shoulder blade travel for a high reach. Distribute palm rotation through forearm and shoulder. Check the upper arm clears the ribs and the wrist remains credible under load. |
| Feet and hands on objects | Match position and orientation before switching IK, FK or parent space. A rigid grasp keeps relative transform until release. Inspect fingers and prop thickness. When both hands bind, solve the prop and torso together, then each elbow. |
| Simplified rig | On a block rig with no elbows or knees, use whole-limb angle, torso lean, stance width and another step. Shorten the stride or lower the target. Do not invent hinges, pull limbs out of sockets or silently enable stretch. |
| Skin and collision | Check front, side and camera views at maximum fold and between keys. Look for corkscrew forearms, collapsing shoulders, thigh through torso, fingertips through an object and feet below ground. Fix the parent or contact before corrective shapes. |

Use authored local limits where known. Compare against the rig's rest axes and signed flexion, twist and abduction in that convention. Never copy global Euler bounds between skeletons. If the rig omits limits, verify the specific pose against matched performance reference. Avoid claiming verified anatomy from a single projection.

## Give speed changes a cause

For an unpowered flight with negligible drag, the combined center of mass follows [projectile motion](https://openstax.org/books/physics/pages/5-3-projectile-motion). In seconds and consistent units, p(t) = p₀ + v₀t + ½gt². Given endpoints separated by time T, solve v₀ = (p₁ − p₀)/T − ½gT. Use actual scene gravity. On equal-height Earth-like takeoff and touch, rise = 9.81 T² / 8 metres. Doubling hang time at equal height needs four times the rise. A tuck changes the outline and rotation rate. It cannot redirect the free center of mass.

Get speed from the push before release. Horizontal travel continues through the apex. Open for the landing before ground contact. Fold through ankle, knee and hip as available. A rigid leg needs a different pose or catch step. When the character strikes a surface, releases an object, uses thrust or receives a hit, end that free-flight segment. Establish a new path with the changed velocity. For stylized dashes show the force cue, preserve a landmark and pay off the incoming speed at the next contact.

## Fix in causal order

1. Confirm fps, scale, camera motion, parent space, retargeting and root travel. A doubled root offset can imitate skating.
2. Place contacts and path of mass. Resolve collisions, impossible reach and load changes.
3. Solve limb planes and joint limits, then spacing, arcs, drag and gaze. An elbow pop can originate in an overly distant pelvis key.
4. Recheck in playback after baking or resampling. If a problem appears only after export, compare transforms at the same seconds on both sides of the conversion before changing the acting.
