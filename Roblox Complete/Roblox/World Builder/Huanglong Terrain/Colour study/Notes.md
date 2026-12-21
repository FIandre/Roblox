# Violet Lake · T02

[Interactive comparison](index.html) · [Blender 5.3 working scene](T02%20-%20Violet%20Lake.blend) · [1920 × 1080 render](Violet%20Lake.png) · [Source review](../Handoff/Board.html)

## 16 December 2026

The owner selected the open water and receding peaks in Animator 2’s Red Eclipse / Void Rift. They explicitly approved obtaining T02 and recolouring a copy. The working scene uses the [original by Bipro Fx](https://www.blendkit.com/asset-gallery-detail/866328b6-8354-4f86-be57-e6cde52dfc4a/) on the owner’s machine. The [preserved source](Source/T02%20-%20Bipro%20Fx.blend) has the original daylight materials. The downloaded file had no world, light or camera. The [daylight comparison](Daylight.png) uses a neutral sky and directional light in a separate Blender process at the same framing as the main dusk render. The earlier [source inspection view](Source/Original.png) is tighter.

## What to look for

Open the working file and press F12 in Blender 5.3. The full effect uses Cycles. The saved solid view is for navigating a large scene. No paid renderer, add-on installation or production file changes were needed. The hero view across the lake is active. The other cameras can be selected from the Outliner and made active with Ctrl + Numpad 0.

[Frame 476 of T01](../Views/Water-1.jpg) guided the rose opening in the sky, dark violet slopes, lighter receding ridges and deep indigo lake. Its eclipse and action effects were outside the colour request. The scene keeps the T02 valley and the low uninterrupted shore. The backdrop in the sample has more overlapping ridges. No new mountains, foreground props or duplicate tiles were introduced.

- **T02 / Violet ridges** uses the original rock and grass shading as a value guide. Its altitude, viewing distance and normals shape the colour bands. The low haze comes from the material and changes with the viewpoint.
- **T02 / Indigo lake** keeps the original water volume and uses surface normals for the small ripples. Its reflection follows the lit slopes and the sky. The lake’s UVs are collapsed on the original six faces. The ripple shader uses position coordinates. The land UVs are unchanged.
- **T01 / Rose dusk** is an editable Blender World shader. The main glow sits over the saddle. The three cameras use this one sky and directional light. The effect is static.

## Placement in the supplied terrain

[Whole tile in daylight](Coverage.png) · [Walkthrough basin at 43:29](https://www.youtube.com/watch?v=J9kfE20wSWI&t=2609s) · [Waterline at 10:38:11](https://www.youtube.com/watch?v=J9kfE20wSWI&t=38291s)

The overhead image uses +Y up. The tile spans 2,999.27 Blender units on each horizontal axis. Peak elevation is 512.99. The top face of the original water volume lies at Z 42.243. The exposed water meets the southeast edge. These measurements describe the model alone. The walkthrough gives composition and sight lines, with no direct mapping to Blender coordinates.

| Saved camera | Position X, Y, Z | Lens | Composition |
|---|---|---|---|
| [01 · Across the lake](Violet%20Lake.png) | 1380, −1390, 74 | 26 mm | Keep the reflection under the saddle and the tall crest to the right. |
| [02 · East bank](East%20bank.png) | 1375, −788, 58 | 27 mm | The near mountain cuts through the pink sky and its reflection. |
| [03 · From above](Basin.png) | 1430, −1470, 245 | 25 mm | The basin opens up and shows the shoreline and channels. |

Keep wide views directed inland. A reverse view from the east or south boundary can expose the ends of the mesh. These are three inspected positions. Continuous flight, collisions, walkability and other engines have not been tested.

## Source and validation

- Blendkit asset base 866328b6-8354-4f86-be57-e6cde52dfc4a, version ef190812-7c2f-4904-8ea3-a8870edc9230, file 0c5cad24-282b-46af-8d7a-d94aaf1b1c6a.
- [Audit](Source/audit.json) · One Mountain Valley Terrain mesh, 66,347 vertices, 132,117 polygons, 132,123 triangles. Slot 0 holds land and slot 1 holds water. The six packed 4096 × 4096 images cover colour, ambient occlusion, metalness, normals, roughness and specular.
- [Validation](Validation.json) · Reopened the saved copy in a new background process with automatic scripts disabled. Compared the positions, normals, transforms, topology, UV data, face assignments and packed image bytes. Rendered all three dusk views after opening this copy.
- The [Blendkit licence](https://www.blendkit.com/docs/licenses/) applies to T02. Keep the working file local. Do not redistribute the asset as a standalone model. The internal review covers this colour study only.
- **T05** · [Mountain Landscape with Water by 3DHaupt](https://www.cgtrader.com/free-3d-models/exterior/landscape/mountain-landscape-with-water) is a separate alternative. Its [aerial preview](../Views/Islands.jpg) shows successive chains around channels and a visible raised rim. A low camera looking across the centre could hide the boundary. No package was acquired, and no substitution was made.

## Reproducing the comparison

The [source digests](Source/Original%20signatures.json) and [edited results](Validation.json) use SHA-256 over Blender data in its native iteration order. Positions and normals use three little-endian float32 values, UVs use two, and loop indices use one little-endian uint32 per loop. For each polygon the face record includes loop start, loop count and material index as three little-endian uint32 values. The texture hashes cover each packed file’s bytes.

| Local file | SHA-256 |
|---|---|
| Source/T02 - Bipro Fx.blend | 442a2d438e2599a9737a02dd90366d4c594911ff7f04ffcba509f7aebaf37808 |
| T02 - Violet Lake.blend | 5bda7994448d0c9db45901a26944d6911b2508750bb21b48f2679373c0f3bfc1 |
