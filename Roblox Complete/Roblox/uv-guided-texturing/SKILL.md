---
name: uv-guided-texturing
description: Prepare a model for painting a texture on its actual UV layout. Generate registered UV and convex or concave edge guides in Blender, flag shared or collapsed UVs, plan optional material maps, and inspect texture alignment on a 3D mesh.
---

# UV-guided texturing

Use this for a painted sheet tied to a specific mesh. Reuse an existing working texture set when the task is to restore it. Check whether each material has its own sheet, intentionally mirrored areas, tiled textures, or UVs for a second shader purpose.

## Plan the sheet

1. Identify the target object, material, UV layer, texture size and intended viewing distance. Determine whether the user wants color only or a set of material maps. For edge treatment, infer from the supplied style if clear. Otherwise offer reference-matched, broad brushed accents, or no painted wear. Ask only about unresolved choices that change the result.
2. On a new model, establish the silhouette and physically plausible bevel widths before unwrapping. For unique painting, place non-overlapping islands in one tile with gutters sized for the intended mip levels. Keep neighboring faces together where brush strokes should cross a bevel. Test distortion with a checker. Freeze the layout for the painting pass.
3. Run [the guide exporter](references/guides.md) on a working copy. Inspect `sheet.json`, `coverage.png`, `layout.png` and `edges.png`. Resolve accidental overlaps, collapsed faces and wrong-side folds. An intentionally shared texel receives the same paint on every face that uses it. Decide whether that is acceptable before changing a shared layout.

## Paint and reapply

For requested image work, use an available image tool with the actual references. Supply the UV layout first, edge guide second, and style image third, when supplied. Work on one sheet at a time. State target resolution and brush width in pixels. The first two inputs control registration. Use the third for palette, material and stroke character. A sample brief follows.

> Paint a square, flat base-color texture. Keep these islands in their exact positions, scale and orientation. Continue colors a few pixels beyond the island edges into padding. Use the ivory and red as shape cues. Omit guide lines, wireframes, labels, guide colors and cast shadows. Break up the wear, varying pressure around exposed corners. Continue a stroke around the end of a bevel where the adjoining island allows it.

Bind the result to the same UV set. Check orientation using an unmistakable asymmetric feature. Match resolution and inspect a wire overlay before treating it as registered. A generative image can shift islands even with a correct guide. Correct affected regions or project them manually if it drifts.

## Surface and inspection

- Treat color as color data and normal, roughness, metallic, height and mask maps as data. Confirm target channel packing and tangent convention. For additional relief, derive or bake normals from a registered height field and inspect under moving light. Choose roughness by material and wear. Height alone cannot establish reflectivity. Use gloss conversion only for a target that expects it.
- Inspect front, rear, side, top and underside with the correct UV set, then check a grazing highlight. Look for stretched marks, double shading, seams, mirrored lettering, empty faces and bleed under minification. Repair only the affected sheet or region. Record the texture revision, UV name, material, remaining defects and views actually checked.

Adapted from [YorusDevs at 1m58s](https://youtu.be/HyRNYkxUO2Q?t=118), [guide order at 3m09s](https://youtu.be/HyRNYkxUO2Q?t=189), [paint corrections at 4m09s](https://youtu.be/HyRNYkxUO2Q?t=249) and [layer choices at 5m24s](https://youtu.be/HyRNYkxUO2Q?t=324). The exporter implements its own geometric checks.
