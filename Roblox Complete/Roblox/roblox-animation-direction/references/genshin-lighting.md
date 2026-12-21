# Genshin Impact–inspired cel lighting and Soft Lines

**Direct attention with contrast.** In the [Rescue Flow sheet](../../r6-film-director/assets/rescue-flow.jpg), compare the lead near the fountain at f20, the threat at f3152 and the glow on Nixon at f3214. Light the lead and their immediate surface. Let witnesses sit in cooler shade while retaining their expressions. For a power field, darken the interior to saturated indigo and violet while preserving a face key. Separate cool luminous action from warm opposition, keeping light local to its source. Adapt hues to the scene. Compare the same pose before, during and after a burst at delivery size. Keep the eyes, leading edge and direction of recoil visible. See the [motion study](../../r6-film-director/references/rescue-flow.md) and the earlier [Thunder Wings lighting pairs](../assets/thunder-wings-light.jpg).

The owner chose this pairing on 14 December 2026 for all future animations. Adapt the look to the story, medium and delivery size. A later brief can change either part. The four new sections of *Red Tide Full* supply the lighting reference. Revision 2 retained its original lighting. The separate *Director’s Cut · Soft Lines* export supplies the contour reference across the entire film.

## Choose a reference before lighting

| Open the paired frames | Read the comparison |
| --- | --- |
| [Daylight, silhouettes and the moonlit street](../assets/red-tide-daylight.jpg) | Each pair runs left to right. Aim for the right image. Look at the cool side of the face in row two and the hood against the sky in row three. |
| [Firelight, warm memory and blue effect](../assets/red-tide-effects.jpg) | Each pair runs top to bottom. Aim for the lower image. Look at the shaded shirt in the centre, then the lit cheek, dark hair and legible glasses on the right. |
| [Character, scenery and subtitle comparison](../assets/soft-lines.png) | The original Director’s Cut is on the left. Match the right column. Notice the thinner bright rim on the hair, the edges of the sleeve and buildings, and the unchanged subtitle stroke. |

Carry the lighting into the project’s own world. Keep its existing rigs, faces, materials, texture colours and effects. The reference cast, props, setting, aspect ratio and butterfly motif belong to that film.

## Shape the shot

1. **Choose the source.** Set a warm directional key from the sun, window or other visible source. Use weaker, cooler fill from the sky. At night let cool moonlight lead and reserve warmth for lamps, fire and nearby reflections. Keep the direction consistent as the camera moves.
2. **Deepen the shade.** Reduce excess fill and shape the unlit planes with one or two broad blue-violet bands. Soften the transitions enough to avoid shimmer in motion. Keep sunlit highlights and texture detail in the darks. A uniform exposure drop loses both. Ground the feet and add contact shade under hair, collars and sleeves. Keep eyes and whole-face decals clear.
3. **Separate the silhouette.** Add a thin rim only along edges facing a light. Use a quieter background behind the face or gesture. If every edge glows, reduce the rim and check the light direction.
4. **Keep effects local.** Let a luminous object tint the nearest hand, cheek or ground. Limit bloom to the brightest area so the outline, expression and reaction survive. Check the shot with the effect off, then on.

## Finish the outlines

Keep character and scenery contours fine and softly edged. Retain the eyes, glasses, hair tips, fabric patterns and distant architectural detail. Start with the clean graded picture at delivery size. Apply the treatment **once**, then composite the original subtitles, titles and UI at full sharpness. If the source is already softened, check the existing edges before adding any filter. With burned-in type, use a clean plate or exclude the type from the mask. Avoid stacking outline passes, blurring the entire image or lowering exposure.

For 1080 × 1920 SDR, the [FFmpeg filter graph](../assets/soft-lines.ffgraph) is the exact picture filter from `Red Tide Full/Director pass/Soft lines/finish.mjs`. Read it as a trimmed string between the input and output labels of a filter graph. The reference input is 8-bit limited-range BT.709 YUV420P. Convert full-range sources once. The mask follows strong luminance gradients. It feathers a thin edge region, blending 51% of the locally adjusted source with 49% of its softened version there. Chroma passes through. The graph contains no text, scaling, audio or timing operations.

For another resolution or renderer, match the visible width at the intended viewing size. Adjust pixel radii on a short motion test. Where the renderer already produces this finish, keep it. In animation with drawn lines, soften coverage at the edges while preserving the line shape. Use the lighting references independently of the playback rate, cast and aspect ratio.

## Match and hand off

Use a representative frame for each distinct lighting setup. Compare the same camera, pose, materials and time with the old and new lighting. Check a short moving preview at delivery size. Watch for flicker, flat faces, lost costume detail, floating feet and effects crossing faces. Compare the outgoing and incoming frames for light direction, exposure, wardrobe colour and landmarks. When cutting to locked footage, adjust the surrounding shots and preserve the locked frames.

Give the next animator the chosen reference image, key direction, shadow colour, local light sources and a checked frame or timecode. Record how the contours were softened and where text was added. Compare a bright silhouette and a shadowed close-up with the reference, then check a fast move for crawling edges and a caption for crisp type. Include any explicit exception. Keep tests separate from the master.
