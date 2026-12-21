# The Glass Hero · Palace revision

16 December 2026. The owner requested a grand castle, a bored King on his throne, a ritual statue twenty metres ahead, a populated town with winding roads, and a mountaintop for training. The battle returns to the throne room before the destruction and rooftop pursuit. Keep the old garden district out. The owner supplied a separate watcher and soldier brief for the cast team.

## Source inspection and proposed placement

The [comparison board](Handoff/Board.html) pairs the prior story framing with the applicable source. The [source packet](Handoff/Request.json) keeps the hashed notes, models, dependencies and imagery together for independent review. Sight lines and sizes below guide blocking. No scene has been built or approved here.

### GH02 · throne and castle

The local [Eagles Castle Classic](../../../Campus%20Animation/Roblox%20Asset%20Review/Film/fort/source.md) transfer has 7,817 records. Searching names in the 3D inventory returned no throne, but the nested parent field contains three variants. Compare [front elevations](Views/thrones.png) from left to right. MadThrone has 39 green and gold records, WiseThrone 26 light stone records, DarkThrone 30 charcoal and slate records. The latter leaves a strong border against the red mist. The projections show CFrame part envelopes with simplified wedge tips. Use the exact model data and local mesh offsets in the final view.

The selected seat center lies at (-171,80.5,87). Anchor the group to (-171,79.9,87), seat top 1.2 studs above the floor. The entire chair is 5 studs deep, 7.2 high and 4 wide. Its backrest projects 0.6 studs behind center. The gap between the arms is 2 studs. Try 1.6–1.7 scale for the 1.32 actor. To face +Z, rotate the original +X thrust toward +Z. In chair space with scale s, X = −s × (z − 87), Y = s × (y − 79.9), Z = s × (x + 171). Use transformed local axes for the parts as well. Check hands against armrests, feet against the step, and the high crest of the crown against the chair back. A gentle move from the ritual object toward his idle pose can show the hall length before cutting in.

### GH03 · ritual landmark

The [eagle](Views/eagle.png) is a discrete sculpture with spread wings and a narrow foot in the same castle. All 808 records are under the Eagle parent. The envelope is X −160 to −151, Y 169.5 to 193.5, Z 74 to 113. Place the group on its computed bottom, facing the chair. At 0.42 scale it measures about 16.4 studs wide, 10.1 high and 3.8 deep. Measure the centerline in the assembled scene independently of the individual prop scaling. Using 0.28 m per stud as a layout convention gives 71.43 studs between anchors. Look slightly off-axis so the sculpture does not hide the seated King. Bring the summoned figures into view on the near side of the spell circle. The owner did not specify the subject of the statue. This choice preserves the castle motif.

### GH04 · mountain

The existing Glass Hero ridges.js vertex shader scales the authored radii by 4.6 and height by 3.6. First crest radius is roughly 198 studs. The peak should rise above the other silhouettes. Use the terraced outcrop under town.js with the projected valley floor far below. Try a 16 stud flat radius for practice, more if the jump path exceeds it. Check foot support and the boulder position after elevating them. A low upward pass, high circular reveal and a controlled braking move around a shattered rock can show progression. Keep old scripted trail timing separate.

### GH05 · settlement

Reference the existing slate gables and timber framing at duelFinal f455. The four landing roofs are centered at X 32,50,68,86 with Z 18. Heights are respectively 13,17,14,16. Reserve this corridor and a clear street before extending the 18 foreground houses. Build outwards in districts with a second road at the foot of the hill, intermittent cobbles and a clear route back to the palace silhouette. Keep civilian paths beside the central run. Check the town.js visibility test in the aerial pass so foreground roofs do not pop off while the camera cranes across them. The previous floating eye in the measured frame is excluded by owner direction.

## Review procedure

The top-level WorldTools command maps a single name to the root of a map. To leave the earlier GH01 packet intact, [packet.py](packet.py) invokes the same WorldTools Map implementation in the dedicated nested Palace folder. The coordinator may run record after receiving actual independent replies, then status and board. Do not edit the top-level GH01 records. The inspector should distinguish reusable source geometry, original story adaptation and engine-tested assembly.
