> Archived reference. Original project paths, data and applications may be required. Apply the current brief and review status.

# Production decisions

## Modular kits

[ZugZug Art](https://youtu.be/UFzhgpyx3uM?t=61) distinguishes grid-sized parts, bespoke additions and assemblies. Choose the unit of reuse before detailing it.

| Piece | Design decision | Practical proof |
|---|---|---|
| Repeatable wall, floor or post | Record the snap interval, contact planes, thickness and allowed rotations | Make a straight run and an L turn at numeric grid increments |
| Special roof or extension | Preserve its silhouette and give it explicit attachment points | Place it on two compatible bases and check the join from below |
| Room, stair, balcony or tunnel assembly | Build from a small family of parts and keep its parent origin predictable | Duplicate the assembly and swap out a shared subpart |
| Repeated trim, stone or wood | Share a tile or material family across the kit | Change a surface once, check density, direction and seam continuity |
| Windows and other lit details | Group compatible emissive regions where resolution and shader allow | Toggle emission independently of the base paint and check gutters |

**Example fit test.** For a planned 2 m wide, 2 m high wall with 0.2 m thickness, place copies at 0, 2 and 4 m along X, then place the corner and a rotated panel. If a 2 m grid applies to width and height, pass `--grid 2 --axes XZ` in a scene with one Blender unit per metre. Measure the thickness separately. Intended trim overhangs may extend beyond the snap envelope. Inspect the structural contact points before treating a bounding-box warning as a defect.

A bottom center pivot is useful for freestanding parts. A bottom corner works when construction starts at a grid intersection. Doors need a hinge pivot. Use the kit’s existing convention and check 90° rotation, floor level and mirroring. Examine cracks, coplanar flicker, tiling scale and obvious repeated damage at gameplay distance. A seamless tile may intentionally exceed the unit UV square. Give a unique lightmap its own non-overlapping UVs where required. See [texture families](https://youtu.be/UFzhgpyx3uM?t=132) and [pivot and reuse choices](https://youtu.be/UFzhgpyx3uM?t=221).

## Stylized props

This sequence adapts Patricia Dobbins’s [Stylized Station workshop](https://youtu.be/oiuHSAwiz1c) across modeling packages. Her bookcase is an example. Match the checks to the prop.

1. **Decide how it should read.** Pick a style before collecting references. Separate shape, construction, material response, wear and lighting references. Block with intersecting simple forms and judge from the concept angle and the opposite side. Group parts by material or function. A proportion correction at [the blockout review](https://youtu.be/oiuHSAwiz1c?t=481) saves UV and paint work.
2. **Author detail in layers.** Preserve the beveled base as a candidate low mesh. Sculpt broad wear before narrow cuts. Vary brush width, intensity and direction, and keep adjustable passes for chips and grain. Inspect chips from the expected distance. Round worn wood differently from chipped metal. Preserve the editable sculpt and make a separate decimated bake source if needed. See [wear](https://youtu.be/oiuHSAwiz1c?t=1589) and [layer control](https://youtu.be/oiuHSAwiz1c?t=1950).
3. **Compare silhouettes.** Overlay high and low at the same transforms. A buckle that breaks the outline may need geometry. A shallow embossed seam can usually bake. Remove faces only when permanently hidden in all intended views, assembly variants and poses. [The workshop revisits the base mesh](https://youtu.be/oiuHSAwiz1c?t=2446) instead of rebuilding every piece.
4. **Allocate texels.** Set one representative shell as a density reference, run a checker, straighten deliberately rectangular pieces, then compare the focal area and rear. A rarely seen reverse can receive less space. Preserve any face visible on rotation. Record reused or mirrored regions. Isolate stacked copies during unique painting or baking and restore sharing only when both sides should look identical. See [density](https://youtu.be/oiuHSAwiz1c?t=2775) and [overlap review](https://youtu.be/oiuHSAwiz1c?t=3063).
5. **Prove one bake pair.** Match names such as `Shelf_high` and `Shelf_low` with the baker’s configured suffixes and capitalization. Start with a normal-only test and inspect the outline, bevels, tight contacts and cloth folds in grazing light. Fix skew, cage distance, bleed, split normals or incorrect names first. Bake the remaining maps once the test passes. See [the normal test](https://youtu.be/oiuHSAwiz1c?t=3529).
6. **Build the surface response.** Establish the main material and broad value gradient. Use restrained cavity shading, contact dirt and broken edge accents. Paint back into procedural masks to vary rhythm. Keep roughness variation independently adjustable. Reuse a base stack with targeted changes for aged wood, polished edges and fabric. Compare under neutral and intended lights before adding light direction into the paint. See [wood and mask layers](https://youtu.be/oiuHSAwiz1c?t=3901) and [roughness](https://youtu.be/oiuHSAwiz1c?t=4780).
7. **Present and inspect separately.** Match the target shader’s map packing and normal convention. Compare the concept angle, field of view and value hierarchy before post-processing. Then test a plain three-quarter view, reverse, close-up and moving highlight. A thumbnail must read at small size. Keep a neutral inspection view alongside a styled beauty shot. See [material assignment](https://youtu.be/oiuHSAwiz1c?t=6757), [environment choice](https://youtu.be/oiuHSAwiz1c?t=6917) and [framing](https://youtu.be/oiuHSAwiz1c?t=7609).

## What to record

Keep the project’s existing folder scheme. Where one is missing, separate original inputs, editable source, bake meshes, maps, engine exports and review renders. Record the revision, target, scale, pivot convention, UV purpose per layer, any intentional overlap, high/low name pairs, map semantics and known limitations. Save a new export for comparison when a repair changes geometry or binds.
