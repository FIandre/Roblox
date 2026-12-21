---
name: promo-video-editing
description: "Plan, cut, revise and check promotional videos, paid social ads and product teasers, especially with Blender Video Sequencer and FFmpeg. Use when the user wants an ad edit, a footage breakdown for a promo, or a reusable edit timeline."
---

# Promo Video Editing

## Decide what the viewer should do

Identify the audience, the one thing the product does for them, the evidence on screen, the action to take, and the placement. Use the supplied brief, approved copy and actual footage. Flag unsupported claims or missing prices, dates and links. A review cut can use labeled placeholders. Keep invented brands confined to exercises.

## Study footage before setting the cut

- Keep sources intact. Log the filename, duration, resolution, frame rate, whether timing varies, usable sound and the best in and out points for each take. Distinguish a source time from an edit time.
- For reference videos, examine the picture and the soundtrack. Timed captions help locate a demonstration. Verify it against what changes on screen, especially cursor actions, layering and motion. For a complete review, cover adjacent intervals from the opening to the end, including quiet parts and the final card. Track missing intervals and distinguish a sampled visual review from continuous playback.
- Write a short beat sheet. For each beat name the question it answers, the exact visible change, the sound cue and the exit frame. If a cut adds no evidence, emotion, rhythm or orientation, test removing it.

## Assemble an editable ad

Start with a recognizable action or result. Give the viewer a way to identify the product early. Link a close-up of the action to the visible or audible result. Let the end card settle long enough to read the action aloud on a phone. One six-second example at 24 fps uses frames 1–36 for the product, 37–72 for the physical input, 73–96 for its response and 97–144 for the name and action. Adapt the rhythm to the footage.

1. Set the delivery aspect, frame rate and color management before importing. Start a versioned Video Editing file. Use the active editor if the user chose one. Blender's Python API works in a separate background session if the live MCP server is unavailable.
2. Build a picture-only pass. Protect eye direction and the position of the detail that matters across cuts. For a comparison, match the scale and light on both sides. Favor a cut on motion. A wipe needs a motivated edge and overlapping handles. Inspect its first and last frames for reversed inputs.
3. Keep the original synchronized audio linked until a deliberate split. Separate speech, music and effects. Set speech first, lower the music under words, bring it back between phrases and align effects to visible contacts. Check the decoded mix for clipping, clicks and a chopped tail.
4. Keep graphics editable above picture. Restrict each beat to a single reading task. Place text clear of product details and the actual placement's interface. Key the settled pose first, then the entry. Check both the landing and the reading time with sound off.
5. Keep heavy 3D shots as separate scenes. Test the timing with a low-cost preview. Render changed shots to numbered frames for revision, replace the matching range at its original time and verify that the color transform is applied once. Rebuild proxies if the underlying media changes.

## Diagnose the picture in Blender

- Check playback on the hardest five seconds at the delivery frame rate. Test a 25% or 50% proxy on the same range. If it still drops frames, render a small preview with sound before judging cut timing. Keep the master resolution unchanged.
- If a punch-in drifts, follow one feature at the start, midpoint and landing. Check the pivot and match the easing of scale and translation. A matching pair of end poses can still drift in between.
- To compare four equal crops, fit each source to the frame first, halve its dimensions, then move its center a quarter of the canvas width and height from center. Use the signs for its quadrant and composite over the underlying picture. Check the seams. For a phone, test two larger crops first.
- Where retiming preserves the full source range, output duration equals original duration divided by the speed factor. Recheck the exit frame, audio sync and perceived motion at normal playback speed.
- In Blender 5.3, use the sequence editor's `strips` collection. Use visible-range sync to line up the Dope Sheet and Sequencer. Scene time sync is for inspecting the source animation of a scene strip. Check the actual installed version before following menus from older references.

## Check and hand off

At constant rate, convert elapsed seconds to frame boundaries once. At 24 fps, 1.5 seconds lands on frame 37 when the scene begins at 1. The last displayed frame of a strip is one before its right handle. Set the scene render range explicitly. A preview selection can end elsewhere.

Reopen the edit, check relative paths and compare the first frame, both sides of every cut, the title at rest and the final frame. In Blender 5.3, run `blender -b --factory-startup --disable-autoexec "edit.blend" --python-exit-code 1 --python "<skill-directory>/scripts/inspect_edit.py"` for a read-only strip inventory and suggested review frames. Check nested edits, transitions and intentional gaps by eye.

Render a review MP4 with H.264 and AAC unless another format was requested. Explicitly enable the audio codec. Decode the whole output and check frame count, timestamps, size, audio presence, intelligibility, peak and ending. Deliver the editable project with its linked media and the review video. Note assumptions and any unverified source or deliverable. Keep publishing separate from editing.
