# hutao · Director’s reference

**16 December 2026** · [Roblox profile 3142718223](https://www.roblox.com/users/3142718223/profile) · @huyyyyyyyy1234 · R15

Use this saved outfit when the owner requests this avatar. The player can change what they wear. Loading the same user ID later may return a different look. This package is a standalone reference. The owner decides whether to cast the avatar in a production.

[Visual handout](Handout/Director.pdf) · [Blender front](Preview.png) · [Blender back](Back.png) · [Roblox profile image](Source/Profile.png)

## Bring the avatar into Blender

Open [Avatar.blend](Avatar.blend) in Blender and save a working copy. To add it to an existing scene, choose **File > Append**, open **Avatar.blend > Collection**, select **hutao 3142718223** and click **Append**. This brings in the avatar without the portrait camera and lights.

Select **Avatar | hutao** in the Outliner to move the entire model. Use **Material Preview** or **Rendered** to see the textures. In the supplied file, F12 renders the portrait. The feet rest at Z = 0, the avatar faces -Y and one Blender unit represents one stud. The top of the ghost is 7.062 studs above the floor.

The Blender copy is static. It keeps separate objects for the 15 body parts, with origins at the Studio joints and parents following the R15 hierarchy. There is no Blender armature, facial rig or animation. For the native R15 character, open [the saved Baseplate](Source/Avatar%20Studio.rbxl) locally in Roblox Studio and select **Workspace > hutao 3142718223**. Only the character belongs to the reference. The root part is anchored for inspection. Roblox may need to retrieve referenced assets online.

## What to match

| Detail | Visual check | Blender parent |
| --- | --- | --- |
| Walnut Hair, Hutao Hat, Plum Blossom Eyes | Keep the dark fringe, orange flower pupils, small smile and red flowers on the avatar's left. The face is a separate textured shell over a plain head. | Head |
| Funeral Director Coat Tail | Check the two patterned panels and pale tassels against [Studio back](Source/Studio%20back.jpg). | LowerTorso |
| Red Ghost | The pale ghost sits behind the avatar's right shoulder, on the viewer's left from the front. It has red markings in front and a curled tail. | UpperTorso |
| Body and clothes | Keep the slim torso, shaped arms, block legs, red sock bands and black shoes. Compare with [Studio front](Source/Studio%20front.jpg). | R15 body |

The Blender portrait uses softer, brighter lighting than the profile thumbnail. The ghost uses its original texture as an emission shader. The body material suppresses false shadows between nearly coincident surfaces on the legs. All exported vertex positions and UVs are preserved within floating-point precision.

## Source record

- Roblox Studio loaded the avatar using [Players:CreateHumanoidModelFromUserIdAsync](https://create.roblox.com/docs/reference/engine/classes/Players#CreateHumanoidModelFromUserIdAsync) with user ID `3142718223`. The [appearance snapshot](Source/Appearance.json) records the outfit asset IDs, versions, colors and scales. The [Studio record](Source/Studio.json) and [accessory attachments](Source/Attachments.json) document the actual imported model.
- The [Studio OBJ](Source/OBJ/Avatar.obj) is the original selection export. Keep the matching MTL and six PNGs in the same directory. Use the packed Blender file for normal work. A raw OBJ import can misinterpret Roblox's material settings.
- [Verification](Source/Verification.json) covers 20 meshes, 15,646 vertices, 16,853 triangles, 50,559 UV corners and six byte-matched packed PNGs. Blender's audit reported 700 triangles with zero-area UVs already present in this export, mostly on the head and face shell. Preserve the source mapping. The front and back renders were checked visually. The collection was appended to clean Blender 4.2.3 and 5.3.0 scenes and moved as a single unit.
- The native Studio place is a local copy of the new Baseplate session. The saved file was inspected for its model, 20 MeshParts, five accessories, five rigid constraints and 15 animation constraints. No playtest was performed.
- If something is missing, check the saved source and ask the owner before substituting a part. Keep the original snapshot unchanged. Creator permissions for redistribution or publication have not been established.
