# Directing and rendering a vertical R6 shot

For the owner's films start with the [default cel-lighting guide and paired stills](genshin-lighting.md). Use the techniques below to solve specific staging, camera and lighting problems within the chosen look.

The review sampled each video and used the published chapters, captions and linked written sources. Chapter links mark topic starts. The exercises below apply those ideas to 1080 × 1920 at 30 fps. These are practice timings. The Butterfly Effect uses 24 fps. Preserve seconds when converting the exercises.

## What to look for in the footage

These stills come from the earlier workspace study. See [the new coverage record](sources.md) for the follow-up. The checks below the table translate the techniques to R6.

| Sample | Visible detail |
|---|---|
| [Sampson 07:46](https://youtu.be/v71G6TCw_0M?t=466) | The two hands have distinct silhouettes, with rig controls and the animation curve beside the pose. |
| [CG Boost 12:22](https://youtu.be/W07u4S8xJXs?t=742) and [21:39](https://youtu.be/W07u4S8xJXs?t=1299) | A red figure takes the near left and two blue figures occupy the far right. A bright window later separates the distant figures. |
| [Kaizen 10:11](https://youtu.be/0OVEJVbklV0?t=611) | Handwritten notes around the model connect setting and weather to shadow and color decisions. |
| [Hidari Mimi 06:32](https://youtu.be/E422ZDnk7oo?t=392) and [09:48](https://youtu.be/E422ZDnk7oo?t=588) | Compare the flat color shapes with the later sky and shaded face. |
| [Pau 06:24](https://youtu.be/Yt9dpgFBPbI?t=384) | In a film reference, three faces overlap in a tight composition. Look at the warm edge on the hair and the differing shadow levels. |
| [Branch Education 08:23](https://youtu.be/C8YtdC8mxTU?t=503) | Two intersecting triangles trade which surface is nearer across a pixel grid. |
| [On Mars 3D 09:06](https://youtu.be/a_IE40R4xsw?t=546) | A gray car on a dark ground makes the wheel contact and form shadows easy to inspect. |
| [Robin Squares 17:10](https://youtu.be/vtdczoXVyvQ?t=1030) | The dust shot is shown above the compositing nodes. Look at what disappears behind the cloud. |
| [Noggi 06:09:17](https://youtu.be/xZWxEoa-Dwk?t=22157) | A strongly leaning pose uses contrasting limb extensions with guide lines over the viewport. For R6, translate this contrast into torso tilt and shoulder angles. |
| [Batista 02:11](https://youtu.be/Qls5oAS6TWM?t=131) and [03:30](https://youtu.be/Qls5oAS6TWM?t=210) | The car scene in the 3D viewport gives way to an image sequence in the video editor. |

## Block the performance

### 9 · Chester Sampson — The Ultimate Animation Workflow for Beginners

[Story poses 01:03](https://youtu.be/v71G6TCw_0M?t=63) · [First breakdown 02:33](https://youtu.be/v71G6TCw_0M?t=153) · [Second breakdown 05:45](https://youtu.be/v71G6TCw_0M?t=345) · [Spacing 07:56](https://youtu.be/v71G6TCw_0M?t=476) · [Moving hold 10:25](https://youtu.be/v71G6TCw_0M?t=625) · [Captions](https://videodb.org/the-ultimate-animation-workflow-for-beginners/v71G6TCw_0M)

**A turn feels mechanical.** Key both story poses. Put a departure close to A with the head leading, and an arrival close to B with a different part trailing. Build the [fastest midpoint](https://youtu.be/v71G6TCw_0M?t=414) between those breakdowns. [Trace a point on the mesh](https://youtu.be/v71G6TCw_0M?t=278) such as the outer glasses corner. A pivot can stand still while the edge turns. Shape its path and widen spacing into the fast middle, then reduce it. Keep the near-arrival key and move the exact end farther out to let the last motion linger. Hold the gaze steady as the chest catches up.

### 6 · CG Boost and Martin Klekner — 10 Tips to Make Your 3D Render More Cinematic

[Viewpoint 02:52](https://youtu.be/W07u4S8xJXs?t=172) · [Composition 09:40](https://youtu.be/W07u4S8xJXs?t=580) · [Flip test 15:00](https://youtu.be/W07u4S8xJXs?t=900)

**The reveal falls outside the vertical frame.** Place the listener low in the foreground and the doorway higher in depth. Scrub the entire head turn. If the listener obscures the doorway, change camera height or lateral position first. Mirror a still to spot awkward overlaps, then restore screen direction for the cut.

## Find the lighting problem

For a [camera comparison at 05:52](https://youtu.be/W07u4S8xJXs?t=352), save low and high Workbench views in different render slots. Choose the angle that keeps both the cue and its consequence readable. For a dark interior, test a [rectangle matching the window](https://youtu.be/W07u4S8xJXs?t=1170) and keep the character light off the wall. Try [narrow backlight](https://youtu.be/W07u4S8xJXs?t=1341) before lifting every shadow.

### 2 · Kaizen — The Key to Realism in Blender (or 3D)

[Subject 01:47](https://youtu.be/0OVEJVbklV0?t=107) · [Lighting 09:04](https://youtu.be/0OVEJVbklV0?t=544) · [Camera 12:02](https://youtu.be/0OVEJVbklV0?t=722)

**The character feels weightless.** Inspect the planted foot against the floor in profile. Correct sliding first, then check the contact shadow and finally the camera angle. Keep the block proportions and plastic finish consistent while testing one variable at a time.

At [10:31–11:38](https://youtu.be/0OVEJVbklV0?t=631), consider light coming from outside the shot. Block in weak environment colour, a motivated area light and a bounce card or flag for a plausible off-camera surface. Match a [lens reference](https://youtu.be/0OVEJVbklV0?t=727) before introducing distortion or defocus.

### 4 · Hidari Mimi Art — Sketch to render in Procreate

[Layer setup 01:43](https://youtu.be/E422ZDnk7oo?t=103) · [Base color 05:43](https://youtu.be/E422ZDnk7oo?t=343) · [Lighting 06:42](https://youtu.be/E422ZDnk7oo?t=402)

**The background competes with the face.** Paint over one key pose on separate layers for flat colors, shadow and light. Shrink to phone size. If the wall reads first, lower its contrast before adding highlights. Use the approved still as a lighting target.

At [05:50–08:06](https://youtu.be/E422ZDnk7oo?t=350), compare high side light and backlight using two values per part. [09:44–11:04](https://youtu.be/E422ZDnk7oo?t=584) suggests a second test after adding the sky. Separate the sky colour in shadow from reflected light on downward planes. Keep this paint study separate from the character textures.

### 7 · Pau the Hueman — Lighting an animated shot in Blender

[Revisit references 11:10](https://youtu.be/Yt9dpgFBPbI?t=670) · [Character lights 12:06](https://youtu.be/Yt9dpgFBPbI?t=726) · [Creator’s production notes](https://blenderartists.org/t/im-a-star-animation-lighting-made-with-cycles-animation/1392290)

**The face disappears halfway through the turn.** Compare the first pose, profile and landing under one exposure. Toggle each light separately. Adjust the fill if the expression disappears in shadow, or narrow the rim if it washes across the face decal. Check the neighboring shot for a brightness jump.

Compare [separate light treatments at 14:22](https://youtu.be/Yt9dpgFBPbI?t=862) with [the moving contrast at 18:18](https://youtu.be/Yt9dpgFBPbI?t=1098). Keep cast shadows when softening the character light. Watch where a dark head on a light background becomes a bright edge on a dark wall. Scrub the crossover for a lost hairline or glasses. Soften a distracting window pattern locally before raising the fill.

## Diagnose the render

### 3 · Branch Education — How Do Video Game Graphics Work?

[Projection 01:11](https://youtu.be/C8YtdC8mxTU?t=71) · [Depth 06:51](https://youtu.be/C8YtdC8mxTU?t=411) · [Shading 16:11](https://youtu.be/C8YtdC8mxTU?t=971) · [Transcript](https://pickscribe.com/pt/v/C8YtdC8mxTU)

**A face flickers in the preview.** Freeze the bad frame. Check for overlapping face surfaces at almost the same depth. If only the highlight changes, inspect normals across the block edges. If the entire head vanishes near the lens, inspect camera clipping.

Follow the [coordinate transforms at 02:46](https://youtu.be/C8YtdC8mxTU?t=166). Compare one local point in world space and then in camera pixels with [the tracer](motion-tools.md). If the contact holds but an edge crawls, compare the same frames at higher sampling. [08:12–09:26](https://youtu.be/C8YtdC8mxTU?t=492) distinguishes surface visibility and partial pixel coverage.

### 1 · On Mars 3D — Blender 4.0 portfolio rendering

[Camera 00:22](https://youtu.be/a_IE40R4xsw?t=22) · [Ambient occlusion 05:12](https://youtu.be/a_IE40R4xsw?t=312) · [Wireframe 06:40](https://youtu.be/a_IE40R4xsw?t=400)

**A block arm seems to pass through a prop.** Compare the shaded frame with a wireframe from the same camera. Check contact in a side view. Use ambient occlusion to locate tight gaps. Fix the pose before darkening the contact area. For a flat material, [02:40–04:26](https://youtu.be/a_IE40R4xsw?t=160) suggests a chrome, grey and coated black reference set. Move the key off the lens axis. Compare reflection strength independently of the diffuse fill.

### 5 · Robin Squares — Render Like a Professional in Blender

[Pass comparison 06:09](https://youtu.be/vtdczoXVyvQ?t=369) · [Holdouts 16:35](https://youtu.be/vtdczoXVyvQ?t=995) · [Color management 18:57](https://youtu.be/vtdczoXVyvQ?t=1137) · [Transcript](https://lilys.ai/ko/notes/651658)

**Fog covers an actor who should stand in front of it.** Use a holdout mask on the fog layer where the actor blocks it. Compare the recombined layers against a full render before grading. Composite in scene-linear color and apply the intended display transform once. Rerender only affected layers when their dependencies allow it.

For the [dust example at 16:23](https://youtu.be/vtdczoXVyvQ?t=983), include the actor and ground as holdouts in the dust view layer. Verify near dust survives, rear dust vanishes behind the actor and nothing leaks up through the floor. Preserve indirect contributors when they affect shadows. [21:37](https://youtu.be/vtdczoXVyvQ?t=1297) separates the necessary EXR passes by layer. [29:25](https://youtu.be/vtdczoXVyvQ?t=1765) is a useful check for an extra viewer LUT once colour management is active.

## Finish and deliver

### 10 · Noggi — Creating 3D Anime in Blender and DaVinci Resolve

[Animation method 06:21:44](https://youtu.be/xZWxEoa-Dwk?t=22904) · [Line art 09:28:11](https://youtu.be/xZWxEoa-Dwk?t=34091) · [Compositing 13:53:58](https://youtu.be/xZWxEoa-Dwk?t=50038) · [Course notes](https://noggi3d.notion.site/3d-anime-guide)

**A stylized effect distracts from acting.** Try one accent on a short loop. Compare it with the plain plastic render while the head turns. Remove outlines that flicker over facial features or flatten the separation between hair and face.

- [06:37:58–06:38:51](https://youtu.be/xZWxEoa-Dwk?t=23878) demonstrates jitter when the camera advances every frame but the subject moves on twos. For R6, compare a fixed camera and the travelling shot. Keep grounded root motion and contacts in world space. Try full-rate travel with held local poses, then full-rate contact frames. Avoid parenting a planted actor to the camera.
- [06:52:51–06:54:01](https://youtu.be/xZWxEoa-Dwk?t=24771) and [07:19:25–07:19:55](https://youtu.be/xZWxEoa-Dwk?t=26365) suggest correcting interpolated collisions and selecting the most readable poses by hand. Use a uniform step for comparison, then [choose individual exposures](motion-tools.md). For distant characters, favor silhouette and simplify distracting internal lines.
- [09:08:02](https://youtu.be/xZWxEoa-Dwk?t=32882) separates line work from fills. [10:37:56](https://youtu.be/xZWxEoa-Dwk?t=38276) shows why thin geometry can flicker. [13:03:07](https://youtu.be/xZWxEoa-Dwk?t=46987) treats an effect as an animated parameter. Test one reveal mask over time, keep glow off outlines, and preserve [depth, alpha and isolation passes](https://youtu.be/xZWxEoa-Dwk?t=49512) for local fixes.

### 8 · Kylsonn Batista — Blender 5.1 MP4 export

[Video from start, no published chapters](https://youtu.be/Qls5oAS6TWM?t=0) · [Creator’s export guide](https://artisticasset.com/2026/06/how-to-export-your-blender-animation-as-mp4-render-to-video/)

**A long render stops midway.** Render costly shots to numbered PNG frames, or EXR when grading needs the extra range. [Inspect early frames at 02:16](https://youtu.be/Qls5oAS6TWM?t=136) for missing textures. Check for gaps and replace missing frames. In a [fresh sequencer at 02:41](https://youtu.be/Qls5oAS6TWM?t=161), set the actual resolution, range and rate again. Assemble in numeric order, then encode an H.264 MP4 review copy. Ten seconds at 30 fps needs 300 frames, or 240 at 24 fps. Check the opening, closing and sound sync on a phone.
