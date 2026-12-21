# Softer grass shading in Blender

Studied on 18 December 2026 from [@gerarddiaz.art’s Reel](https://www.instagram.com/reel/DhAhIehIoSG/). Times are approximate, based on the player image and on-screen captions. This is a visual study. No production mesh or engine import was tested.

**When to try it.** If a sunlit field looks speckled because neighbouring blades alternate between bright and dark, inspect the shading normals before changing the grass colour, density or scene lighting.

## What the artist shows

| Time | Evidence |
| --- | --- |
| 0–4 s | Two views of the same village show a soft yellow meadow above a darker orange field with much stronger contrast between blades. |
| 5–17 s | A light diagram and a sphere show how the direction used for shading affects the appearance of a surface. |
| 18–23 s | Magenta lines on two grass clumps show the difference. One set fans out sideways and the other points mostly up. |
| 24–29 s | The artist adds **Normal Edit** to the grass, switches from **Radial** to **Directional**, picks a plane as the **Target** and raises it above the clump. The overlay then points upward on both clumps. |
| 30–38 s | The golden field now reads as a continuous area of light. Individual foreground blades remain visible, along with darker patches beneath flowers and rocks. |

## How to use the technique

The [Blender manual](https://docs.blender.org/manual/en/latest/modeling/modifiers/normals/normal_edit.html) explains why the plane’s position matters. Directional normals converge toward the target’s **origin**. Raising a centred target makes their directions more alike across a small clump. The blade shapes stay in place. **Parallel Normals** is a separate option for exact alignment and appears unchecked during target selection. The Reel gives no fixed target height or mix value.

On an approved working copy, compare the original and edited clumps under the same light, material and exposure. Check a low moving camera for blade definition and a wide view for dark streaks across the field. If the clump looks flat, reduce **Mix Factor**. Check slopes and contact shadows around feet, rocks and flowers. Keep the helper plane out of the rendered view and verify the custom normals after export and reimport in the intended renderer.

The example covers grass. The artist mentions a separate tree lesson, so this study leaves canopy shading open.
