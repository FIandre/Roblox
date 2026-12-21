# Blender finishing for The Butterfly Effect

Use the approved Roblox Studio scene and exported R6 rigs as the source. Preserve the scale, joints, proportions, block arms, studs, textures and face palette. Keep a locked comparison copy of the Studio export. Work on a separate Blender copy. Compare the same pose from the same camera before accepting an effect.

## Apply the current brief

Use the [director’s decisions](director.md) for the active approval status and format. Nixon is approved for this film. The [source sheet](studio.md) records the existing Roblox town, castle, docks and M6 base. These exercises describe possible Blender passes. The delivered harbour cut used Studio assets, a Blender serpent rig and Three.js for the final images.

## GoodGood3D’s Blender lessons

The [viewing log](goodgood3d-log.md) records the sampled footage from 56 uploads and the caption coverage of the five long tutorials. The tests below use built-in Blender features. They do not require the creator’s paid project files. These are proposals for the approved Studio export. Treat each as a proposed experiment unless its result was separately verified.

### When Nixon turns into butterflies

1. **Set direction before adding variation.** In [Geometry Nodes, 13:00–22:06](https://www.youtube.com/watch?v=F92IerT4GtA&t=780s), a collection supplies variations along a curve. Align the forward axes and origins of the approved butterfly variants. In Collection Info, separate the children and reset their transforms. In Instance on Points, turn on Pick Instance, then select indices from zero through the number of variants minus one. Use a fixed seed for each butterfly so it keeps its identity throughout the shot.
2. **Control the speed of the burst.** In [the timing section, 27:30–39:28](https://www.youtube.com/watch?v=F92IerT4GtA&t=1650s), time drives travel and scale through different curves. For a repeating effect, offset the frame per instance, take the remainder over a positive loop length, then divide by the same length. At 24 fps a 24-frame loop lasts one second. Use a steep initial rise for distance, ease it off and taper scale before the reset. For a single rescue, clamp progress at the end instead of looping the swarm back to the rubble.
3. **Keep the hero butterfly distinct.** The [swarm demonstration and public description](https://www.youtube.com/shorts/FMcLok_jHVI) show how to aim varied instances along their own paths. Give the close-up butterfly its own controls. Let the smaller ones cross in front and behind, with the sharpest outline where Nixon was looking. Check the pose against a plain background before adding glow.
4. **Keep control changes local.** The [wing rig lesson, 7:05–12:21](https://www.youtube.com/watch?v=AVKG7uFFI3s&t=425s) tests hierarchy and deformation before linking local rotations. For a rigid Roblox butterfly, test the open and shut positions around the existing wing roots. Link their mirrored motion to a single flap control if needed. The tutorial’s simulated dragon membrane would alter a rigid wing. Skip it and keep all wing controls separate from the actors.

### When the sea recedes

- **Waterline.** [Terrain, 16:48–21:24](https://www.youtube.com/watch?v=41GFNy8KgvA&t=1008s) separates the extent of a depression from the material that reads as water. On a copy of the approved shoreline, use one broad mask for the basin and a narrower one for the wet edge. Leave stilts, stairs and contact surfaces in place. Check the dry and wet extremes with the same camera. If a wet patch crawls up a steep bank, inspect the [slope mask, 24:57](https://www.youtube.com/watch?v=41GFNy8KgvA&t=1497s).
- **Damage.** In the [destruction Short](https://www.youtube.com/shorts/OR0gBaASMAA), moving the affected region preserves the building around it. Mark only the existing roof or wall parts within the impact area. Freeze the rest. Keep an unobstructed gap where the audience first sees the girl.
- **Wear and signage.** [Texturing, 0:41–5:23](https://www.youtube.com/watch?v=6uoH5i4Rfos&t=41s) checks UVs and material ownership first. In [the edge-wear section, 14:16](https://www.youtube.com/watch?v=6uoH5i4Rfos&t=856s), separate paint layers preserve the underlying color. Keep optional salt stains off faces, clothes and signs. Save the overlay separately and compare it on and off at phone size.

### When the chosen future lights up

The [projection lesson, 4:16](https://www.youtube.com/watch?v=9nJyk1-8g9s&t=256s) uses a resampled curve and Raycast to find the visible contact line on uneven geometry. Test a glow crossing the steps. Limit the target collection to the approved scenery, exclude the actors and hide missed hits. Keep the source on the butterfly. The [emission pass, 21:26–24:22](https://www.youtube.com/watch?v=9nJyk1-8g9s&t=1286s) separates the narrow bright contact from the broader light. The contact should remain readable with bloom disabled. Restore only enough bloom to separate the thread from the surroundings.

### Performance and the portrait camera

Compare the [held walking pose](https://www.youtube.com/shorts/SWTTQBO6-BU) and [skater poses](https://www.youtube.com/shorts/SxMyKzJiScY) at the same phone size. The useful information is the gap between limbs, head direction and prop position. For Nixon, turn the head first, shift the torso to support the next step, then change the rigid arm angle. Choose a complete face image at the change of thought. Check that the near arm does not cover the face. Match the gait against a fixed side camera first. Add the portrait camera move after foot contact reads cleanly.

## Companion reading and production checks

### Butterflies

[Swarm post](https://www.reddit.com/r/blenderTutorials/comments/1uthedn/swarm_animation_with_geo_nodes/). Vary the phase and travel speed of stable points. Animate noise using scene time. Compare a point’s current location to its location one or two frames earlier to find the direction of travel. Align the insect’s forward axis with that vector. Choose between several NLA flap loops so the insects do not beat in unison.

For the rescue, give the swarm one clear arc from the collapsed shelter to the steps. Reduce offsets as the cloud crosses the opening. At a pause, keep the previous orientation if the vector approaches zero. Key the single butterfly in the close-up separately and time its wingbeat to the approved narration and sound cue.

### Planted strides

[Foot slip post](https://www.reddit.com/r/blenderTutorials/comments/1u943hb/feet_slipping_mocap_correction/). The source and target hip positions and effective limb lengths determine whether motion retargeting keeps the feet planted. Check this before adjusting the rest pose.

For R6, adapt the reference motion to the fixed Roblox rig. During each planted interval, track the contact corner of the rigid foot in world space. Correct root travel and hip rotation. Check the result at normal speed in a locked side view before adding camera movement.

### Light and trails

[Stylized effects](https://www.reddit.com/r/blender/comments/1wkvbzm/stylized_effects_in_geo_nodes_and_shader_editor/). Layer small, distinct materials. A moving Mapping offset can move a Noise or Voronoi pattern across the surface. Test silhouette, core light and edge breakup separately. Keep the face decal, dark glasses and sleeve edges readable.

[Curve flow](https://www.reddit.com/r/blender/comments/1rnab40/simple_curve_flow_with_geo_nodes/). A wrapped parameter on Sample Curve can move points along a path. Vary the point offsets, then taper the visible density near the end so the return to zero cannot be seen. Use one strong path for the chosen future and put weaker branches behind Nixon.

[Smoke trail](https://www.reddit.com/r/blenderTutorials/comments/1qyey5k/realtime_smoke_trail/). Animate the visible curve length, vary its offset along the spline and aim smoke cards at the camera. Use on distant impacts. Check that none of the cards crosses a foreground face or flattens the entire town into fog.

### Harbor buildings

[Shanty building notes](https://blenderartists.org/t/shanty-building/1641164). GoodGood describes a modular environment with low-poly dressing and shared textures. Here the approved Roblox buildings supply the architecture. Reuse their existing textures, signs and props. Keep details readable at portrait size. For damage, move existing Studio parts in groups and preserve the source model as an intact reference.
