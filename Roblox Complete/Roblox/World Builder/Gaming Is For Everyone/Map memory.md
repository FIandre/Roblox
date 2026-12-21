# Gaming Is For Everyone

## World v4 · 19 December 2026 · current

Current [editable Blender set](../../Gaming%20Is%20For%20Everyone/World%20v4/Gaming%20Is%20For%20Everyone.blend) · [Overview](../../Gaming%20Is%20For%20Everyone/World%20v4/Overview.jpg) · [Camera guide](../../Gaming%20Is%20For%20Everyone/World%20v4/Camera%20guide.md) · [Reopen checks](../../Gaming%20Is%20For%20Everyone/World%20v4/Verified.json). World v3 is **superseded** and kept unchanged.

This version fixes the three v3 notes. View 17 is reframed on the sidewalk toward SHIFT at 38 mm, and Limit Location and Limit Rotation constraints keep the camera on the dressed avenue. A lit power switch now sits on the MiSide tower's top strip as separate primitives, and the FBX is unchanged. View 22 is reframed so the switch sits at the frame centre (946, 442). A no-render hand guide fits in the frame with 0.285 m clearance under the desk. No external assets were added, and the MiSide bedroom and SHIFT café are kept.

The independent asset-manager's actual reply follows, as returned (summary and items):

> M01 (with the view 22 switch), M02 and M03–M05 (with view 17) are all REUSE for static 16:9 backgrounds. v4 resolves all three v3 notes: view 17 stays on the dressed avenue, the switch in view 22 is now clearly readable, and the hand guide fits in frame with 0.285 m clearance under the desk. The remaining fixes are cosmetic: the switch colours differ from the guide, a possible pale edge of the old button shows beside the bezel, and the view 17 constraints have not been rendered at their limits. Publication rights, the VR Internet Cafe listing, character interaction and camera motion are still for the owner to decide.

| Review key | Decision |
|---|---|
| M01 bedroom (incl. view 22 power switch) | REUSE |
| M02 doorway | REUSE |
| M03–M05 SHIFT storefront, café and street (incl. view 17) | REUSE |
| v3 note 1: street camera limited to the dressed avenue | REUSE (resolved for the delivered frame; limits not rendered at their extremes) |
| v3 note 2: tower switch in 22 | REUSE (resolved; colours cosmetic) |
| v3 note 3: hand placement against the top strip | REUSE (resolved as a staging check; hand pose and timing untested) |

The full JSON is in [Review reply.json](../../Gaming%20Is%20For%20Everyone/World%20v4/Review%20reply.json). The guide text now describes the colours as they render. Still open: check the pale edge beside the bezel in Blender before a close insert, and render view 17 at its constraint limits if an editor uses the full range.

**Open for the owner:** publication rights and source credit for the MiSide FBX and its textures; the VR Internet Cafe listing (stays HOLD); character interaction, including the hand pose, contact frame and timing at the switch; camera motion; and whether the switch's "on" cue should read blue.

## World v3 · 19 December 2026 · superseded by v4

Current [editable Blender set](../../Gaming%20Is%20For%20Everyone/World%20v3/Gaming%20Is%20For%20Everyone.blend) · [Overview](../../Gaming%20Is%20For%20Everyone/World%20v3/Overview.jpg) · [Script mapping](../../Gaming%20Is%20For%20Everyone/World%20v3/Camera%20guide.md) · [Reopen checks](../../Gaming%20Is%20For%20Everyone/World%20v3/Verified.json).

M01 binds [the supplied FBX](../../Gaming%20Is%20For%20Everyone/Source/Bedroom%20%28MiSide%29/Bedroom%20%28MiSide%29.fbx) and its sibling textures directory. M02–05 retain the original World Builder sets with revised colors. The owner chose to keep SHIFT. The independent asset-manager's final response follows.

> **REUSE M01–M05** for static backgrounds. All 25 scenes have cameras, and all 66 packed texture names match the supplied files. The bedroom matches the pink-and-blue source, the café remains recognizable, and the earlier entrance and poster issues are resolved. Character interaction, camera motion and publication rights remain unverified.

Limit the street camera to the dressed avenue. The tower switch in 22 is subtle. Check the hand placement against the top strip before animation. The original [Campus comparison board](Handoff/Board.html) retains the five HOLD decisions for those other sources. No approval transfers between sources.

## Sourcing incident · 19 December 2026 · Flagged by owner

The first pass checked the Campus sources, local inventory and limited external results, including a [food café](https://sketchfab.com/3d-models/small-cafe-0c4d6d98c48c46e6b71f2914fd049c8e). World Builder began original modeling before checking a sufficiently broad shortlist of full gaming environments. The owner identified [VR Internet Cafe by Leandro Nicolas](https://sketchfab.com/3d-models/vr-internet-cafe-b496bb03fccc40cbb1cb5d0419ea766d). Its preview shows adjacent stations, tall dividers, pink diamond lighting and blue strips. The [listing metadata](https://api.sketchfab.com/v3/models/b496bb03fccc40cbb1cb5d0419ea766d) reported isDownloadable false. No model package was obtained or evaluated in Blender. That later finding does not excuse the missed lead. The owner then chose to retain the existing SHIFT café. Keep the listing on HOLD. Apply the [department correction](../../Departments/World%20Builder/Memory.md#7-asset-management) on future work.

The owner supplied Misidebedroom.rar and 66 PNGs for M01, superseding both original bedroom drafts. Preserve those drafts separately. Use the actual FBX and its textures for Maya. Match the other environments to its style. The historical comparisons below apply to Campus candidates only.

The owner asked for editable 3D environments with camera views. Scope is background only. The separate bedroom states share one layout, the hallway points toward the brother's desk, and the café glass, poster, reception, gaming stations and sidewalk should connect in one location. These are spatial proposals. All measurements remain open.

The local Campus engine sets have GLB geometry and companion metadata. See Handoff/Local comparisons.json for earlier bindings. Janssens Room's textured wide preview is blank. The earlier dorm layout preview shows multiple beds. Use these comparisons to check whether an original draft is needed. No previous production approval transfers.
