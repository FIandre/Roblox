# Art and editorial

Use this guide for set searches, camera clearances, lighting revisions, product spots and edit handoffs. The source names below are lookup keys for owner-held records. Timings and figures describe those records. No new render, rights clearance, live engine inspection or playback is claimed here.

## Choose the correct source

| Need | Find in the production archive | Decision |
|---|---|---|
| Map evidence | World Builder handout and Items sheet, then current World Builder memory | Use the old form with the newer existing-assets rule. |
| Bedroom, café or gaming screen | Gaming Is For Everyone, Backgrounds v3 ZIP and World v4 camera guide | v4 supersedes v3. Both are background studies. Character performance and game content need separate review. |
| Lighting comparison | The Glass Hero, Eclipse, Lighting 03 Director handoff and Lighting department memory | Keep the selected Lighting 01 dawn and Lighting 02 summit and ascent direction. Lighting 03 records experiments. |
| Product edit | Promo Editing, Chat and Notes or Complete Handoff, START HERE | The smaller ZIP provides context. The full handoff holds editable timelines and media. CNI, FINIS and the fictional BEATBOX exercise are separate edits. |
| Voice timing | GLASS Editing kit, Timing and Timeline, and GLASS Editor, Notes and Cues | Conform against the long stem and matching timeline. The short listen compresses gaps. Keep this separate from The Glass Hero. |

## Find a set the camera can use

1. Sketch the route before assembly. Mark entrances, exits, foreground obstructions, landing areas and an identifiable landmark that survives changes of angle. Compare both approaches and a high view. Assign each design a stable ID. Record repeated placements separately. Estimate dimensions from neighbors at comparable depth. Mark hidden sides unknown.
2. In the original workspace, WorldTools.ps1 takes a map name. Its init step prepares missing records. Add the brief, dated decisions and Items.csv rows for each design and candidate. Capture the reference time and frame, visible differences, placement, scale basis, exact object or collection, dependencies, preview, credit, usage terms and engine status.
3. Use scout for local matches and AssetTools.ps1 find for targeted terms. Distinguish actual files, candidate variants, unverified paths and external listings. Inspect the source view, dependencies and proposed import. Packet prepares Request.json, Board.html and Reviewed.csv. The coordinator records the independent Asset Manager reply against its review keys and uses status to recheck the evidence. Without these tools use an equivalent table and retain unresolved holds.
4. Follow the owner's 20 December 2026 Roblox correction. Search complete existing assets first, including relevant external libraries for gaps. Show actual alternatives and differences. An old custom café kept for that project grants no permission to invent new sets. Before animation, obtain the independent Reviewer's evidence for each actual import. Keep sourcing, staging, republishing rights and engine verification separate.

**Camera clearance example.** In the gaming set, camera 22 originally left too little space above a power switch. The revision checked a nonrendering hand envelope of 19 × 9 × 3 cm, with 0.285 m clearance under the desk. For another set, measure the actual approaching hand, wrist and path. Check framing throughout the reach and test the contact separately. For camera 17 the corrected sidewalk view kept the storefront and lamps in frame. Document camera travel limits wherever a move could reveal an unfinished street.

**Preserve linked sets.** Duplicate shared data before changing only one shot. Match lens and framing for before-and-after dissolves. Check packed maps after reopening. The gaming v4 guide identifies save.py for rebuilding a working copy, render.py for scale, sample count and scene IDs, and verify.py for camera and packing checks. Treat these as project-local tools. Inspect output paths before use.

## Light the change in the shot

- Preserve the selected camera and action. Start with a warm key, cooler shadow shapes, contact depth and a selective rim. Separate practical lights from moonlight at night. Keep effects local enough that an expression and the next move survive.
- Compare matched frames before, at and after a light cue. The Lighting 03 handoff identifies an existing flash at film frame 715 followed by a readable crouch at 720. Inspect the recovery as carefully as the peak. Test depth occlusion so shafts stop at opaque surfaces. Compare a locked control frame as well as changed shots.
- Recheck labels, captions, audio and actor projections on both exports. Apply Soft Lines once at delivery size on clean graded picture, then add crisp overlays. The Lighting 03 tests covered four windows. Expand the review before extending a look to a whole sequence.
- The World Builder study Grass normals treats speckled grass as a possible normal-direction issue. In a permitted test copy, compare a directional Normal Edit target above the clump under fixed exposure. Inspect wide and low moving views, slope transitions and contact. Reduce the blend if blades flatten. Reimport to verify that normals survive. This was a visual study.

## Cut around evidence

**BEATBOX.** The Campus Animation Blender Promo Editing study uses a six-second demonstration. At 24 fps, frames 1–36 identify the instrument, 37–72 show a strike, 73–96 show the meter responding and 97–144 return to the offer. The button settles at 112. Try the sequence muted. Can a viewer identify the product, explain the input and find the action? Derive a new rhythm from the actual source and placement.

**CNI and FINIS.** The CNI 15-second portrait edit uses the package, real unboxing, sachet and count as evidence. Its end card begins at frame 263 and the approved shopping graphic enters at 287. Earlier website versions remain historical. The FINIS landscape cut holds each of three color changes for two beats. Both use a music excerpt beginning 12 seconds into the source. Recheck the real beat onsets, refresh the effects mix after any retime and verify the last audible tail. The saved music, branding and product claims do not transfer to new ads.

**Three Earths.** Opening 01 V12 film notes distinguish equal visible gaps from world-space distances. Measure both over the move. Its frame 160 shows three clear gaps of 461.20 px each, reaching 224.28 px at 189 and holding through 209. CheckSpacing.py and Camera check.csv document the comparison. Use the same measurement idea when product spacing must hold through a lens change.

## Verify a revision

1. Reopen the versioned edit with its linked media. Confirm missing fonts, frame origin, rate, output range, source offsets, strip order and sound channels. The promo skill's inspect_edit.py reads a Blender edit and suggests review frames. Inspect overlap direction and nested edits manually.
2. For one-based 24 fps edits, elapsed 1.5 seconds begins frame 37. For a zero-based exclusive shot end, the last displayed frame is end minus one. The GLASS shot audit selects this boundary, the midpoint, the start and action keys from a verified clean take. Review adjacent frames and play through each join.
3. Keep every narrated word unless the owner explicitly authorizes removal. GLASS uses a 149-second timeline starting at frame zero, 4,470 frames at 30 fps and 7,152,000 samples of mono narration at 48 kHz. Preserve its dialogue gaps and cue positions. Reconcile the full caption set and exported audio.
4. Decode the deliverable with FFmpeg. Check frame and sample counts against the chosen clock, the first and last frames, critical contacts, final text dwell and sound tail. FINIS verify_15.py compares cut changes and nearby audio onsets. Its 360-frame and 720,000-sample checks belong to that 15-second version. Review output paths, external binary locations and original delivery assumptions before adapting any build script.
