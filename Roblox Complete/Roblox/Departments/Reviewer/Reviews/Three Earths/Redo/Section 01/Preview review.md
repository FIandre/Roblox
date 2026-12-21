# Section 01 • First action review

I inspected the two actual clean 540 × 960 previews, all 89 frames from f211 through f299, with individual crops, key data and independently tested intersections. These excerpts do not establish the V12 join, text or audio in an integrated cut.

### Preview A • HOLD

[First motion](../../../../../../Three%20Earths/Redo/Section%2001/PreviewA.mp4) SHA-256 `607f706f4e7196e415c985761d673fc6acef3d1461ebbb6288166931e24acd91`.

| Finding | Evidence and action | Verification |
|---|---|---|
| MAJOR • Animator and Lighting, f215–242 | The glove is inside the lower Earth but its end disappears behind the lit globe. The upper globe brushes the hair silhouette around f221–230. Keep a recognizable hand moving through light while preserving the expression. | View the approach muted at phone size. The glove must visibly enter and emerge, with both eyes readable. |
| MAJOR • Animator, f243–299 | The glove hovers at the rim and the touch merges with the first gesture. Give Reed room to withdraw, look and decide. | The viewer should be able to identify two distinct actions without hearing the cue. |
| MAJOR • Animator, f220–250 and f278–299 | The right arm passes through the table. I reconstructed the original keyed transforms and tested the five rigid body meshes against Lumen. Flas1 first intersects near (−3.153, 2.5509, −14.2213). The preview log stopped after f278. | Check every frame for solid clearance. Log the two arms and torso separately, including the end. |

### Static C • PASS for corrected motion only

[studioC.js](../../../../../../Three%20Earths/Redo/Section%2001/studioC.js) SHA-256 `162f5c56d58803516a311b7e0bfb294566b17c76738d44c76e0cbe7ec3b6609b`. Checked [routing](../../../../../../Three%20Earths/Redo/Section%2001/serveC.py), [C register](../../../../../../Three%20Earths/Redo/Section%2001/Clearance%20C.json) 4/4 and [B](Clearance%20B.md) 30/30. E1 projection and L1 lighting PASS. All individual unchanged B source passes remain in effect. No new performer or set.

[0021](../../../../../../Three%20Earths/Redo/Section%2001/Clearance%20C/0021.png) separates the face, complete triangle, steps and sleeve. 0022 preserves the solid clearances. 0023 translates both the camera and projection by the same offset at registration. 0025 is an alternate. The actual mesh uses front opacity .84 and original wires .135. The gesture still needs verification. Use the exact clean V12 exit on f210.

### Preview C • HOLD for the second action

[Second motion](../../../../../../Three%20Earths/Redo/Section%2001/PreviewC.mp4) SHA-256 `602f9f1161e1f2010d8df42bea4c0fc1a1421329156d28c203228daa615f09e5`. I checked all [89 measurements](../../../../../../Three%20Earths/Redo/Section%2001/PreviewC.csv), the [keys](../../../../../../Three%20Earths/Redo/Section%2001/sectionC.js) and rebuilt the transforms for both arms and torso. Zero Lumen surface intersections. The minimum torso margin is 0.032. Values of 100 on the arms signify no surface below the rail plane.

- **PASS** for the brace correction, stair reveal and clearer separation of the face and upper globe.
- **MAJOR** for Animator at f292–299. The image starts to overlap at f292 and the geometry crosses at f293. The penetration reaches 0.227 units by the f298 click. Preserve separation until the intended contact, then place the change in force and light on that contact. Check in the actual mix.
- **MINOR** for Animator and Direction at f244–290. The flat glove faces the lens for long enough to look separate from the sleeve. Lower the rest position and let the audience follow the gaze before the reach. Check the first crossing as well. Some of the movement is hidden by the f211–222 dissolve.

### Preview D • HOLD at the return

I inspected [D](../../../../../../Three%20Earths/Redo/Section%2001/PreviewD.mp4), all 89 frames, [measurements](../../../../../../Three%20Earths/Redo/Section%2001/PreviewD.csv) and the new rotation keys. I repeated the table check using the new quaternion transform. Both arms and the torso clear the table. The hand enters across the target around f220, continues to the right and lowers. Reed visibly shifts his attention back before lifting the hand again. Preserve that sequence.

**MAJOR • Animator and Lighting.** At f294 the gap is 0.048 units. The glove crosses at f295 and reaches 0.487 units inside a globe of radius 0.56 by the click at f298. At phone size it looks like a second pass through the planet. Delay contact until f298 and show the glow where the glove meets the lower edge, keeping a visible portion of the black end outside the outline.

### Preview F • PASS to assemble this section

I checked [Preview F](../../../../../../Three%20Earths/Redo/Section%2001/PreviewF.mp4) at SHA-256 `b4dfa7e33e8f2ff355265b25928b2f8227a6c39d527a93922ba347d4cb8471d0`, [its keys](../../../../../../Three%20Earths/Redo/Section%2001/sectionF.js) and [all measurements](../../../../../../Three%20Earths/Redo/Section%2001/PreviewF.csv). The source binds the same C projection and B solids. I decoded all 89 distinct 1080 × 1920 frames at 30 fps, inspected the full frame sequence and pulled detailed views of the crossing and touch. E was superseded and was not independently accepted.

The first sweep crosses the lower globe f217–229 and continues through it. The lowered arm and body shift let the eye return to Reed before the deliberate tap. The glove is clear in the actual f297 crop and the corner meets the lower-left edge with cyan light on f298. An independent transform calculation puts the signed distances at +0.0694, −0.0712 and −0.1120 on f297–299. All 89 calculated box-to-sphere distances agree with the log within 0.00005 units.

I checked both arms and torso against the actual console triangles throughout. No intersections. The minimum measured torso depth clearance is 0.032. Both mathematical heel pivots stay fixed as the body rocks back. The bevel leaves up to 0.0186 units between the lowest foot vertex and nominal y = 0. The feet are outside the picture. If a later angle shows feet, check the actual floor contact there.

Section 02 remains on HOLD. No preview here constitutes creative approval of the integrated passage.
