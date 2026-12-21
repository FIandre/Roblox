# Fast aerial combat · @thalazydog

The owner chose four [Patrik Niens studies](https://www.instagram.com/thalazydog/) on 18 December 2026. Use this reference for high-speed aerial attacks, wide pursuit, magical volleys and forceful collision frames. Keep the existing [pacing](pacing.md), [Rescue Flow](rescue-flow.md) geography, R6 design and current brief. The project’s quiet scenes and locked cuts keep their direction.

## Stage the exchange

1. **Begin in motion.** Put a recognizable target above a near shoulder. Leave a visible lane between the two and keep one fixed edge, pavement seam or light in view. Throw a warm projectile across the cool travel line. Let a miss change scale as it passes the lens.
2. **Draw the flight with the body first.** On a bank the head chooses a direction, the body inclines, then the feet swing through. A narrow, tapered world-space trail records the previous positions. Let the trail show the corner after the flier has left it. Brake by shortening the tail, with the character still moving. In R6 keep limbs rigid, change complete face decals and respect held props.
3. **Give acceleration its own sign.** Push a white pressure disc perpendicular to travel, then tear it into wedges. Fly through it and leave it behind in color. Keep near misses, minor deflections and major hits at different intensities.
4. **Separate the initial blow from the collision.** Open a colored star into bright lobes with a warm lower edge. Show the flight across real distance. Introduce the receiving surface before the next high-contrast treatment. A long skid needs new stones at the moving front, slow pieces behind, then dust. Leave the old scar in view as the fighter launches again. On a throw, keep the held mass near the caster, then carry the view with it as the caster peels away.
5. **Aim before the barrage.** Place a short-lived ring on one flank, fire a ray at one moving endpoint, then switch flank or height. Give the defender a few staggered facets at the interception point. Let the rays thin or stop before the strongest beam. Maintain an accent color through the graphic hit. Keep the reaction visible as the light recedes.
6. **Time the sound to both events.** Give the launch air, the close attack a sharp transient and the surface a lower report. Let scattered fragments answer. Preserve room for the next gesture. A high melodic line can carry an interval of aim. Use original or cleared material.

## What the frames support

Frame numbers are zero-based and inclusive. These four public encodes were checked visually in full with their sound. The bounds below include transitions into and out of drawn contrast. An adjacent frame can still contain a residual outline. These are editorial readings of rendered footage.

| Source | Timing and evidence | Rehearsal question |
|---|---|---|
| [Gravity](https://www.instagram.com/reel/Dd_KoU5sCVF/) · 208 frames at 27.583 fps | A hard arrival at f3 throws material up. Purple fields develop around f65–92. A white launch cover at f113–114 puts the rock ahead. The paths split at f131–135. Two impacts start at f136 and f159, about 0.834 seconds apart. | Do we still see the first plume at the second strike? |
| [Charged return](https://www.instagram.com/reel/Dd8l638sRXa/) · 318 at 27.261 | A near blast at f10 leads to a ledge hit at f20. The tail shortens beside a wall before the sky opens. Shields appear in groups. A later blast at f274 and floor impact at f287 leave 0.477 seconds between onsets. | Is there time to see the flight between the two sounds? |
| [Crossfire](https://www.instagram.com/reel/Dd6Az-NoUM1/) · 272 at 27.783 | A low ground hit starts at f21. A white disc clears left at f76–83. Blue rays arrive from changing heights. The strong beam remains blue inside the dark response at f157–160. A colored blast at f221 precedes the fall at f235. | Can a viewer locate shooter, target and impact through the angle change? |
| [Redirects](https://www.instagram.com/reel/Dd3cUnIMrSi/) · 191 at 27.735 | A bright collision at f10 precedes a ground burst at f22. The trench curves out into flight. The two pressure discs at f74–82 and f125–131 stay in color. A wide opening at f158 precedes the f165 strike. | Can the eye follow the white route through the dark wall pass? |

**Timing.** Nine major graphic treatments occupy about 0.22–0.29 seconds each including recovery. Their darkest interiors generally run just 2–4 source frames. One useful starting pattern at 30 fps is one textured frame at contact, three dark frames with an expanding white crown, a pale reversal, then two frames restoring color. Preserve the subject and actual surface silhouette. Anchor radial marks to the projected point of contact, including during camera movement. Vary their extent and direction. Avoid repeating a full-screen white flash on every projectile. Offer a version without graphic flashes for review.

**Camera.** The owner described wider than 1× and sometimes roughly 0.5×. The clips show rapid changes in scale, occlusion and parallax. Original camera metadata is unknown. Move the camera through geometry, compare identical positions with different focal lengths, and judge at delivery size. At a fixed gate, use `newFOV = 2 atan(tan(baseFOV / 2) / relativeFocalLength)` with radians inside the trig functions. In the [original exercise](../assets/counterflight.mp4), a 62° vertical starting field becomes 100.47° at 0.5× on frames 26 and 150. The framing goes wide briefly, follows through the line of action, and settles toward the receiving surface. Hold the target off the distorted margins. These numbers are test choices.

## Use the tools

From the director skill directory, [flight_timing.py](../scripts/flight_timing.py) proposes inclusive frame boundaries and a vertical field of view. Specify the project rate, including fractions, and the real gate. [action_scan.py](../scripts/action_scan.py) uses FFmpeg through imageio-ffmpeg, NumPy and Pillow to score transitions and produce overview sheets, event strips and frame data. Read presentation times for variable-rate clips. A score can mark a camera wipe or a change in exposure. Inspect both sides before labeling a hit.

```
python scripts/flight_timing.py --fps 30 --contact 59 --dark-ms 100 --vfov 62 --zoom .5
python scripts/action_scan.py assets/counterflight.mp4 --out review --at 45 59 137 180 199
```

**Counterflight** contains rapid flashes. It is a separate, original 228-frame R6 timing exercise at 30 fps. Nixon and James use their Red Tide sources. The film masters are unchanged. The first blast starts at f45, the floor hit at f59, the stone meets a shield at f137, the final beam lands at f180 and James reaches the street at f199. For the 83 annotated passages, 989 frame measurements, complete 48-video log, matched lens views and a color-only impact comparison, open `Director review/Aerial combat/Study.html` in the Roblox workspace. Reference clips remain linked to the creator.

