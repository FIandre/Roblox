# P02 · Gojo vs Sukuna

**Roblox cast sources for Director · 18 December 2026**

[All Blender previews](Cast.jpg) · [Interactive source guide](Guide/index.html) · [Print guide](Director.pdf) · [Studio models](P02%20Cast.rbxm) · [Asset index](Sources/Index.csv)

These are exact snapshots of the listed Roblox sources. The links below identify which version was selected for comparison. The P02 casting decisions remain open. The two earlier user-supplied profile imports are unchanged.

## Ten requested appearances

| Source | Blender | Roblox |
|---|---|---|
| Sukuna in Megumi’s body | [Meguna](Blender/Meguna.blend) · [Preview](Blender/Meguna.png) | [@enzoking1e · 17831030739](https://create.roblox.com/store/asset/17831030739) |
| Mahoraga | [Mahoraga](Blender/Mahoraga.blend) · [Preview](Blender/Mahoraga.png) | [@hhhinguyuhguguhuh · 16649794476](https://create.roblox.com/store/asset/16649794476) |
| Merged Beast Agito | [Agito](Blender/Agito.blend) · [Preview](Blender/Agito.png) | [@MergedBeast · 5805264543](https://www.roblox.com/users/5805264543/profile) |
| Megumi Fushiguro | [Megumi](Blender/Megumi.blend) · [Preview](Blender/Megumi.png) | [@MegumiFushiguroJJS1 · 10578914773](https://www.roblox.com/users/10578914773/profile) |
| Kiyotaka Ijichi | [Ijichi](Blender/Ijichi.blend) · [Preview](Blender/Ijichi.png) | [@Ririho258 · 5557861053](https://www.roblox.com/users/5557861053/profile) |
| Utahime Iori | [Utahime](Blender/Utahime.blend) · [Preview](Blender/Utahime.png) | [@UtahimeIoriOfficial · 7626035478](https://www.roblox.com/users/7626035478/profile) |
| Yoshinobu Gakuganji | [Gakuganji](Blender/Gakuganji.blend) · [Preview](Blender/Gakuganji.png) | [@siderthomash · 124379706739677](https://create.roblox.com/store/asset/124379706739677) |
| Uraume | [Uraume](Blender/Uraume.blend) · [Preview](Blender/Uraume.png) | [@UraumeSukunaLeftHand · 5684481828](https://www.roblox.com/users/5684481828/profile) |
| Suguru Geto | [Geto](Blender/Geto.blend) · [Preview](Blender/Geto.png) | [@Sentral_Roblox · 17251068038](https://create.roblox.com/store/asset/17251068038) |
| Young Gojo | [YoungGojo](Blender/YoungGojo.blend) · [Preview](Blender/YoungGojo.png) | [@satorugojo42236 · 11697968465](https://www.roblox.com/users/11697968465/profile) |

## Supplemental files

| Source | Blender | Roblox |
|---|---|---|
| Damaged Sukuna | [DamagedMeguna](Blender/DamagedMeguna.blend) · [Preview](Blender/DamagedMeguna.png) | [@meguna_89 · 10612633756](https://www.roblox.com/users/10612633756/profile) |
| Biwa | [Biwa](Blender/Biwa.blend) · [Preview](Blender/Biwa.png) | [@just_saimerl90 · 10248473645](https://create.roblox.com/store/asset/10248473645) |
| Rabbit Escape | [Rabbits](Blender/Rabbits.blend) · [Preview](Blender/Rabbits.png) | [@ilushok12 · 101399687967330](https://create.roblox.com/store/asset/101399687967330) |

## Using the files

- **Blender** — Open a file directly or choose File → Append → the file → Collection and select the character name with its numeric ID. The other collection contains preview lights and a camera. The root is named **Source |** followed by the file name. All imports start at the origin, face −Y and use one Blender unit per stud. Use Material Preview to inspect the textures.
- **Rigging** — The Blender collections are static meshes. The character parts use the original Studio joint locations where available. There are no Blender armatures, animation clips or simulated clothing.
- **Roblox Studio** — Insert the local RBXM in an empty place and inspect each model’s SourceTitle and SourceId attributes. The models are spaced out for inspection. This selection retains the original R6 and R15 joints and Mahoraga’s 100 bones. Roblox may need a connection to resolve assets. All scripts were excluded from these copies. Rig performance has not been tested.
- **Exact sources** — Sources/Studio.json records the selected IDs, clothing and accessory data, transforms and source meshes. Sources/Records includes Store metadata and avatar descriptions captured in Studio. Three web outfit requests hit Roblox’s rate limit, so the Ijichi, Megumi and Agito item lists come from their live Studio descriptions. The guide includes alternate leads that are not part of the model selection.

## P02 differences to check

- **Sukuna in Megumi’s body** — The light-wrap R6 source includes the wheel. In Blender, the object **Meguna | Adaptation wheel** can be hidden for earlier appearances. The separately captured damaged profile has a gold wheel and different injuries. The earlier pink-haired Yuji version remains separate.
- **Megumi and Mahoraga** — Megumi is a separate standing model with no wheel. Mahoraga has the blade and a separate wheel mesh. The source guide lists the timing for the soul appearance and the wheel.
- **Agito** — The full avatar has a mane, antlers and waist cloth. The rear view confirms there is no snake-headed tail. The alternate catalog tail and six-part outfit are leads only. No paid items were bought or added.
- **Rooftop** — Ijichi wears a jacket. Utahime’s bow is present, but the ritual wrist bells are unconfirmed. Uraume’s panel is too distant to settle all costume details. The Gakuganji character retains the case on his back. The separate red guitar from the listing was excluded. The stylized biwa is an independent reference. Studio’s wood tint and inlays look different after OBJ export.
- **Rabbit Escape** — Roblox returned the swarm mesh and failed to load texture 130027714899453. Its native reference is retained. The Blender copy is geometry only. The separate OBJ contains Studio’s default surface maps, which are not treated as the original rabbit texture.

## Verification

Both Blender 4.2.3 LTS and 5.3.0 loaded all thirteen collections together. The ten core appearances preserved 127 mesh groups and 109,029 triangles. Mesh positions, UVs and packed PNG bytes were checked against Studio’s exports. Blender removed seven repeated biwa faces, 4,224 repeated swarm faces and 5,307 unreferenced swarm vertices. Both source exports are included. The Studio file was checked for the thirteen IDs and the absence of scripts.

Compare the sources against the P02 Director handoff, source register and cue sheet before casting. The credits and source links document the selected versions. No publication or usage clearance is implied.
