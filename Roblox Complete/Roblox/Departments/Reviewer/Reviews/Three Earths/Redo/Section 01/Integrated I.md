# Three Earths • Section 01 • Integrated I

**Creative PASS for the first ten seconds. Reviewer score 9.0/10.** The Director selected this pair and I independently recommend retaining it. The owner has final approval. This review covers frames 0–299 inclusive at 30 fps. It grants no clearance for a later scene or performer.

[Captioned cut](../../../../../../Three%20Earths/Redo/Section%2001/Review%20I/Section%2001.mp4) · [Clean picture with effects](../../../../../../Three%20Earths/Redo/Section%2001/Review%20I/Clean.mp4) · [18 matched moments against the earlier episode](Compare.html) · [Original finding](Integrated%20F.md)

## Why the scene works

At f209–217 the low globe stays where the eye expects it. The room appears behind it and a glove passes through it. We learn that the threat we just saw is also the object Reed is studying. The steps stay visible as the camera reveals the face. At f240–291 he draws his arm clear and turns toward the lower globe. The space between glove and light makes the second reach a choice. Even without the words, the target is clear before his touch.

Keep the separation at f297 and the cyan response and click at f298. This preserves the chosen composition through the reveal as in Butterfly, gives the hand a destination and a response as in Demon King, and keeps one decisive accent across the move as in the Gojo revisions. See the [owner’s selection history](../../../../Taste%20Calibration.md).

| Department | Score | Basis |
|---|---:|---|
| Animation and movement, 25% | 9.0 | The glove crosses the projection, clears it and returns. Chest movement and the change of gaze carry the pause. |
| Camera, 20% | 9.1 | The formation stays legible through the change of scale. The frame briefly grazes Reed’s hair at the left. |
| Lighting and effects, 15% | 8.8 | The glow identifies the exact target. Console highlights draw some attention under the caption, which remains legible. |
| Assets and environment, 15% | 8.7 | The supplied face, hair, beard and suit read clearly. The steps anchor the room. The far wall has less visual detail than the console. |
| Audio, 15% | 9.0 | One airy sweep, space to watch the decision, then an unmistakable click. The distinction holds in mono. |
| Technical, 10% | 9.6 | Both movies preserve picture, timing and the effects track. The small compression change at f210 is invisible at viewing size. |

## S01-AUD-01 • MAJOR • Audio • Verified closed in I

At f217–246 (7.23–8.20 s) the first effect in F implied a weapon discharging. That wrongly gave the passing hand greater emphasis than the choice at f298. Compare the four versions from 6.8 seconds at the same volume.

| Cut | What I heard | Result |
|---|---|---|
| [F](../../../../../../Three%20Earths/Redo/Section%2001/Review%20F/Section%2001.mp4#t=6.8) | Heavy burst and a long rattling tail. | HOLD |
| [G](../../../../../../Three%20Earths/Redo/Section%2001/Review%20G/Section%2001.mp4#t=6.8) | Lower wind improved the tail. A rapid flutter still competed with the sweep around f220–236. | HOLD |
| [H](../../../../../../Three%20Earths/Redo/Section%2001/Review%20H/Section%2001.mp4#t=6.8) | Replacing the 36 extra grains with one dry sweep removed the flutter. A hard sleeve accent remained at f221. | Flutter resolved. Superseded by I. |
| [I](../../../../../../Three%20Earths/Redo/Section%2001/Review%20I/Section%2001.mp4#t=6.8) | Audio reduced the sleeve and its returns by 9 dB. The brush sounds light and the later tap is distinct. | PASS |

I initially gave the wind too much weight. G showed why reducing it alone failed. [H’s recipe](../../../../../../Three%20Earths/Redo/Section%2001/Audio%20H/recipe.py) and [I’s evidence](../../../../../../Three%20Earths/Redo/Section%2001/Audio%20I/Evidence.json) distinguish the repeated whoosh from the cloth. I measured the decoded left/right average at f221 falling from −19.79 dBFS RMS in H to −22.84 in I. The click frame in I is −20.15 with the peak at f298.35. The timing and listening comparison decide this finding.

The two H files match the submission digests. I compared the H and I 24-bit stereo sources sample by sample. The first and last changed sample frames are 352001 and 410041. Against F, the changed range is 336003–467183, within f210–291. The original PCM through f209 and from f292 is unchanged. This statement applies to the uncompressed effects source. AAC encoding introduces small differences.

## Verification and limits

- I checked both final file hashes and decoded all 300 frames of each I export. Each has 300 distinct pictures at 1080 × 1920 with consecutive 1/30-second timestamps. Every decoded picture and timestamp matches its corresponding [fully inspected F version](Integrated%20F.md). I checked the matching H and G picture streams as well. No new visual edit was introduced.
- I rechecked the reveal, withdrawal and touch in both I exports, plus the opening and captions in the lettered version. Both preserve the previously verified V12 opening f0–209. I used decoded frame sequences and selected larger views. The Director’s [buffered playback record](../../../../../../Three%20Earths/Redo/Section%2001/Review%20I/QC/Playback%20buffered.json) reports 300 frames and zero drops on each. These playback counts are the Director’s test.
- I listened to the full ten seconds in stereo and mono and compared the ending across F, G, H and I. Both I files have identical AAC streams and identical decoded stereo over the ten seconds. The mono correlation with [the 48 kHz effects master](../../../../../../Three%20Earths/Redo/Section%2001/Review%20I/Effects.wav) is 0.99977. Effects only. No narration removal was authorized.
- The four opening cues, “We have one chance to stop this.” at f216–290 and the beginning of “Three plasma cannons…” at f297–299 are preserved. No corner disclaimer appears.
- **Boundary still to verify.** Once separately cleared, inspect f291–356 across the join. Keep the click tail, the first answering pulse at f303 and the same uninterrupted cue through f356. The next frame and the rest of that line are outside this file. Director and Reviewer must review the joined result. No final episode verdict follows from this review.

| Verified file | SHA-256 |
|---|---|
| Review I / Section 01.mp4 | `263379733537a61e57786e12f608c0d85cf573927f8c7081ff3f5c60b213a236` |
| Review I / Clean.mp4 | `81cd2acc822af0657f4941145d0a2526e977587a6636fa1fbe2a362657f7fa2c` |
| Review I / Effects.wav | `e2465104f452d0f7930da8e7cf368169e9bdb0d78b17fef11071aa4b5f4bd04d` |

I sent the Director the independent result. No production file was changed during this review.
