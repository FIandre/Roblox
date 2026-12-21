# Studio asset workflow

1. Check for the approved Studio model or saved export first. Read the instance hierarchy and confirm which version has the expected face, clothing, hair and proportions. A render can help compare designs but cannot supply the body rig.
2. For a new asset, record the original listing, creator, model or catalog ID, price at the time of lookup and approval status in the [asset sheet](../assets/worksheets/asset-register.csv). Prefer free public Creator Store assets. Confirm permissions before distribution.
3. Inspect the selected model in an isolated Studio edit session. Check scripts before play, root parts, attachments, texture loading, joints and scale. Compare the imported object to the listing. Preserve an unchanged copy. Inspect its actual body, clothing and face in neutral light. Include the profile and back if important details sit there.
4. For R6, verify Head, Torso, Left Arm, Right Arm, Left Leg and Right Leg. Preserve the rigid limbs and the attachment transforms. Verify the HumanoidRootPart and joints when animating in Studio. Whole face decals change at the expression cue. Check that the eye and glasses layers do not intersect.
5. In Blender compare the same pose and lens against Studio. An OBJ transfers static geometry and materials. Keep the original rig separately. Check pivots and the face atlas before animating. Recheck imported frame rate, scale and axis orientation.
6. Anchor the harbour with a gate visible from the main street. Repeat original buildings and adjust colour, scale and placement to support the shot. Check that docks meet land, vessels follow the waterline and the camera clears posts, roofs and jaws.

## Sources actually used in the harbour cut

| Source | Role |
| --- | --- |
| [Small Japanese town · @0xsie](https://create.roblox.com/store/asset/1650955591) | Houses, fences, sidewalks, road and windows |
| [Japanese Town · @lynitaaaaaaaaa100](https://create.roblox.com/store/asset/9082007180) | Paving section |
| [Town map · @Bruno_B44](https://create.roblox.com/store/asset/11435084405) | Background town, waterfront land and remaining trees |
| [Eagles Castle (Classic) · @cgi_man](https://create.roblox.com/store/asset/8071270382) | Gates, walls, crest and turret sections reused along the harbour |
| [Dock · @Sxphies](https://create.roblox.com/store/asset/3023220773) | Wooden planks and posts |
| [Classic Lantern · @iamcoolboyviking](https://create.roblox.com/store/asset/14569360395) | Amber lighting on the piers |
| [Catamaran · @JelloMello_YTT](https://create.roblox.com/store/asset/13796916301) | Harbour boats |
| [Truck (PROP) · @urtotallyright](https://create.roblox.com/store/asset/173004177) | James’s strength demonstration |
| [Sea Dweller · @kaizerguy](https://create.roblox.com/store/asset/388890327) | M6 base used for Vorath, with two linked heads added in Blender |

The film used part geometry from Studio. Some unions and mesh details were omitted during transfer. Spire tips used simplified shapes. Water, lighting and effects were created for the film. These links document source identity. Availability and price may change.

## Locating the approved project on the original workstation

Relative to the existing Roblox workspace, look under `Campus Animation/Roblox Asset Review/`. The kit contains references and utilities. The following are project files on the original workstation.

- `Studio Cast/Nixon - UGC R6.rbxm` holds the saved Nixon model.
- `Film/cast/Studio.obj` and the matching materials and textures hold the cast export.
- `M6 motion/three_heads/Vorath - Full Moon.blend` holds the serpent rig.
- `Film/The Butterfly Effect - Leviathan.mp4` is the harbour cut. `Film/Film notes.md` documents the build and previous version.
- `Film/audio/English.srt` and `Film/audio/dust_mix.wav` hold the timed captions and mix.
- `Film/Roblox locations.html` opens the matching shots and source listings when the complete project is present.
