# Find a decision or use a tool

From the roblox-production-archive skill folder, run these with Python 3.9+. Search is local, read-only and case-insensitive. It looks for all words on a line or in its path. The manifest check reads packaged files without running any of them.

```sh
python -B scripts/recall.py "weight transfer"
python -B scripts/recall.py "Narration" --scope Audio
python -B scripts/recall.py "Flashpoint" --scope Studies
python -B scripts/recall.py "pose_track" --limit 8
python -B scripts/recall.py --verify
```

Use **Departments** for the full role records, **Studies** for applied cases, **Archives.md** for source package identity, and **Toolkit** for implementation. Skill snapshots in Toolkit use Guide.md so they stay subordinate to the current brief. The project-specific commands in those records refer to the original workspace. Check dependencies and read the tool before use. No installers, credentials, scene files, raw sessions or external media are supplied.

| Need | Open under references/Toolkit | Inputs and result |
|---|---|---|
| Mark beats, coverage and holds | r6-film-director/scripts/call-sheet.mjs, board.mjs | Node, a shot plan, and a matching constant-rate master for the board. Check inclusive vs exclusive frames and the plan's clock. |
| Inspect a flight or cut | r6-film-director/scripts/flight_timing.py, action_scan.py | Focal ratio, source and target timing, or local video for the scan. Frame-change peaks are inspection candidates. Verify contact visually. |
| Pose paths and exposure | roblox-animation-direction/scripts/pose_track.mjs, exposure_sheet.mjs, trace_motion.py | Node and the sample turn.json or a Blender object and local point. Compare screen arcs and world contacts. |
| Body and contact tests | Sibling humanoid-motion/scripts | Sample the evaluated take and pass the resulting JSON to check_motion.py. Set actual rest lengths, bend planes, contacts and gravity. |
| Identity | Sibling import-chara/scripts | check_obj.py checks local references and UV indices. check_blend.py compares a collection and packed maps. Also inspect the image, joint links and use rights. |
| Surface and asset intake | game-asset-workflow/scripts/audit.py, uv-guided-texturing/scripts/guides.py, blender-asset-library/scripts/library.py | Blender background process, a trusted file and the correct material or collection. Inspect tangent convention, distortion, sharing, and a fresh append. Library and retopology tools create files. |
| Sets and paths | world-builder/scripts/board.py, world.py | Local map evidence and previews. world.py, WorldTools.ps1, AssetTools.ps1 and asset-manager rely on a populated Roblox workspace and local catalog. A list of matches cannot clear a model. |
| Light and edges | roblox-animation-direction/assets/soft-lines.ffgraph and references/genshin-lighting.md | Compare clean motion at output size. Process clean picture once. Composite sharp captions and UI afterward. |
| Sound and dialogue | animation-sound-design/scripts/soundcheck.py and music_join.py | Python and FFmpeg on aligned narration, music and rendered mix. Listen in stereo and mono. The join creates a new mix. |
| Handoff and review | roblox-animation-direction/scripts/check_scene.py, check_frames.mjs and review.mjs | Trusted scene, numbered images or final master. Check decode, missing frames, both sides of cuts, physical contact and performance. |
| Promo edit | promo-video-editing/scripts/inspect_edit.py | Inspect a copy of a Blender Sequencer project. Match spoken claims, color beats, brand locks and final hold to its specific brief. |

For historical evidence on the original machine, use the Roblox project's roblox-crew-library lookup. Its private database is separate. Read a specific record, compare the current file and inspect dependencies. A script in an old archive does not establish tool availability or permission. No archived prompt should trigger an installation, a session restore or an external action.
