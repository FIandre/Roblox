# Huanglong • Open water and mountain ranges

[Visual comparisons](index.html) · [Asset Manager review](Handoff/Board.html) · [Model list](Handoff/Reviewed.csv)

## What can be seen

The three areas below are separate observations from the [walkthrough](https://www.youtube.com/watch?v=J9kfE20wSWI). Playback order does not establish their distance or connection. Screen left and right are relative to each view. Each sequence follows one location through a change of viewpoint. The number of visible peaks does not establish how many meshes are present.

| Area and review IDs | Fixed landmarks through the change of viewpoint | What the footage leaves open |
|---|---|---|
| **01 · Jinzhou basin** • T02 | [43:29](https://www.youtube.com/watch?v=J9kfE20wSWI&t=2609s) looks over a roof point toward a blue light and a distant, serrated skyline. [43:44](https://www.youtube.com/watch?v=J9kfE20wSWI&t=2624s) reveals the circular waterfront below. At [43:52](https://www.youtube.com/watch?v=J9kfE20wSWI&t=2632s) and [44:02](https://www.youtube.com/watch?v=J9kfE20wSWI&t=2642s) the two side walls leave the centre open. A waterfall shelf sits left, the pink crown rises near the centre, and a curved road climbs the right bank. | The far side of the ridge, depth of the lake and terrain beyond the falls are out of view. The glider is too close to the camera to measure the opposite shore. |
| **02 · Coastal headland** • T03 | [2:07:37](https://www.youtube.com/watch?v=J9kfE20wSWI&t=7657s) faces down a grassy point. Its dark tip overlaps a much paler peak above the blue horizon. At [2:07:52](https://www.youtube.com/watch?v=J9kfE20wSWI&t=7672s) the player has moved closer to the point. The nearer rock grows in frame while the pale summit stays high and distant. Open sea extends right. | The distant base fades away in haze. Whether that mountain has a reachable shoreline is unknown. |
| **03 · Waterline and sandbar** • T01, T04 | At [10:38:11](https://www.youtube.com/watch?v=J9kfE20wSWI&t=38291s) the reflection occupies most of the lower frame. A dark outcrop rises at right and a pale ridge sits above the centre. [10:38:21](https://www.youtube.com/watch?v=J9kfE20wSWI&t=38301s) opens toward a low sandbar. At [10:38:26](https://www.youtube.com/watch?v=J9kfE20wSWI&t=38306s) the view turns back across shallow channels toward taller formations. | Water colour changes with reflection and apparent depth. The bottom profile, precise depth and the connection to the distant ridge remain unknown. |

## Proposed composition for a wide move

Use the [selected Animator 2 frame](Views/Water-1.jpg) to judge the space between shapes. The brightest opening sits a little left of centre, above a low gap between ridges. Dark, broken silhouettes partly cover a softer middle range. Taller and paler peaks close the skyline. The waterline sits roughly one third of the way down the centre of this frame. These are screen proportions only. The eclipse, effects, figures and city structures are outside this terrain request.

1. **Start high.** Look across the basin through its broad central opening, as in area 01. Frame both banks and at least one receding ridge. Keep the near bank below the far shoreline. Preserve a lower saddle in the distance as the directional landmark.
2. **Move out across water.** Ease to one side of a low foreground point. Area 02 shows how a nearby slope can move across a distant peak without blocking the whole horizon. Keep the open side clear of tall silhouettes. Avoid placing a long wall across the middle of the image.
3. **Finish low.** Area 03 shows the amount of visible water to aim for. Leave space for a reflection below the saddle, with the closest rock to one side. Check for exposed tile ends, camera contact with the water or ground, and whether the near and far slopes shift by visibly different amounts. The camera path is a proposal. The video does not show one continuous flight between these areas.

## Alternative sources and placement constraints

| ID | Potential role | Test before committing |
|---|---|---|
| **T01** | Visual reference only. [stage.js](../../New%20Animation%20Sample/source3/stage.js) shades three ridge layers and reflects the sky on a flat surface. [ridges.js](../../New%20Animation%20Sample/source3/ridges.js) supplies temporary relief for the effect. | Judge the view by the overlap, hazy gaps and clear foreground. The shader distances cannot determine physical placement or collision. Keep the old production untouched. |
| **T02** | First terrain to investigate. Look from the lake toward the shallow central valley with the higher crest on camera right. Treat the advertised 3 × 3 km as a package claim only. | Check for a separate water surface, depth along the view, the back of the ridges and coverage under a sideways camera move. The preview has low green peaks and lacks the tall outer wall in T01. |
| **T03** | Alternative for a single distant headland. Point the bay toward the camera and keep the tile corners outside the view. | Its finite cut edges are visible from above. A wide orbit may reveal them. The creator recommends background use. |
| **T04** | Alternative for a sharper skyline. Look along the water, with the tall peak left and the receding chain right as in the seller’s preview. | The real-world surface detail, narrow inlet and exposed pale shore change the mood. Verify the heightmap, material links and mesh density before planning a low pass. |

These are competing choices for the same landscape study. No layout, model, scale or style change has been approved. World units, collision, coast continuity, actual camera clearance and target engine remain open. Measure those only in an inspected package. No scene was assembled.


## T02 · Actual camera positions · 16 December 2026

After the owner approved T02, a separate colour study established three Blender views. The [camera and placement table](Colour%20study/Notes.md) and [top view](Colour%20study/Coverage.png) supersede the provisional T02 placement advice above for this tile. [T05](Views/Islands.jpg) remains an alternative for layered silhouettes. Keep its visible rim outside the view if it is ever selected.
