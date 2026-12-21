# Gojo and Sukuna · Director’s cast check

18 December 2026 · [Pre-production](codex://threads/01a28550-b3db-76f2-b122-7b712f796607) · P02 · 04:30 proposal at 24 fps

**Two exact profile imports are available.** The P02 production register still lists the cast on HOLD. The model choices and rig format for the film remain open.

## What to open

Open [Director.pdf](Handout/Director.pdf) for direct profile comparisons, asset IDs, Blender directions and the P02 cast list. In the extracted package, go up one level from this document to find the two folders named by Roblox user ID.

| Profile | Blender file and collection | What the file contains |
|---|---|---|
| [GOJO · @gojo349220](https://www.roblox.com/users/7600721691/profile) | [Avatar.blend](../7600721691/Avatar.blend) · `GOJO 7600721691` | Exact clothed export. The haori, scarf and tassel wrap around the body. Studio omits covered geometry. |
| GOJO · separate body | [Body without Haori](../7600721691/Body%20without%20Haori/Avatar.blend) · `GOJO 7600721691 \| Body without Haori` | A second export from the same Studio model with only the haori removed. All 15 body meshes and the hair and face accessory are present. The two underlying texture files match the clothed version byte for byte. |
| [SUKUNA · @salaadk1ng](https://www.roblox.com/users/10149751091/profile) | [Avatar.blend](../10149751091/Avatar.blend) · `SUKUNA 10149751091` | The linked pink-haired profile with facial markings, red scarf and navy Yuji uniform. The saved model stands in Studio’s neutral pose. |

Each Blender file contains packed textures, object parents and 15 joint pivots. One Blender unit represents one stud. The models face −Y, with the root at floor level. Use **File → Append → Avatar.blend → Collection** and select the named collection to leave the preview camera and lights behind. Use the root object to move the whole model. Both imports start at the origin. Move one to the side when comparing them.

The Blender snapshots are static. They have no armature or motion. The [native Studio selection](GOJO%20and%20SUKUNA.rbxm) contains both original clothed R15 models with their joints and original asset references. Studio may require internet access to load those assets. P02 treats R6 as a working assumption.

## Remaining characters

The proposed edit calls for **eight additional named roles** and **one younger version of Gojo**. The workspace search found no confirmed P02 bindings for these appearances.

| Group | Proposed time | Needed on screen |
|---|---|---|
| A01 | 00:00–00:05 | Ijichi, Utahime and Gakuganji with his instrument |
| A03 | 00:10–00:15 | Uraume on the receiving rooftop |
| B07 | 01:49–01:57 | Mahoraga with blade and adaptation wheel, plus a separate glimpse of Megumi’s soul under the wheel |
| C04–E03 | 02:32–04:00 | Mahoraga returns. Keep the wheel available separately. |
| D01–D03 | 02:52–03:22 | Agito, the merged beast with horns and tail, collapses at 03:17.5. |
| F01 | 04:09–04:20 | Geto and a younger Gojo at the airport |

**The main casting decision is Sukuna.** P02 specifies Megumi as host, with a light wrap and armbands. The linked avatar uses Yuji’s clothes. Keep that profile as captured until a film look is chosen. Megumi’s soul in B07 is a separate appearance.

**Gojo changes clothes at 00:19.67** in A04, frame 472. Use the separate body file for his appearance after the robe and scarf come off. Simply hiding the jacket in the clothed file leaves gaps. The two exports align at the same origin. Further injury and recovery variants remain outside these profile imports.

**Optional appearances** include reaction shots of witnesses and other airport friends such as Nanami, Haibara and Yaga. Witnesses can be heard offscreen. The rabbits are a separate visual requirement. The Max Elephant cue requires a water jet. Kashimo’s arrival falls outside P02.

## Source record

Use the workspace files `Gojo vs Sukuna/P02/Director.md`, `Production/Source decisions.csv`, `Production/Cue sheet.csv` and `Reference/Manga index.csv` within P02. They supersede P01. This review leaves those files and approvals unchanged.

Each original profile folder includes the captured profile image, Roblox account and appearance records, Studio metadata, OBJ, MTL and original PNG maps under `Source`. The verification reports compare mesh positions, UV corners and packed image hashes against the exports. Both clothed collections were appended together, saved and reopened without source libraries in Blender 4.2.3 LTS and 5.3.0. The model files preserve the recorded looks even if the live profiles change.
