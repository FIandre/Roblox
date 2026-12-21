# Director, asset reviewer and animator

## Run a production pass

**Narration.** Give Audio and the Reviewer the supplied takes in story order. Before any removal or shortening, including in a review cut, obtain the owner’s explicit approval for the specific passage and version. Record the source time range, approved change and approval in the handoff. Keep all other speech and intentional pauses intact. Compare the decoded export with the recordings and approved changes, then check caption sync. A shorter brief or a previous cut grants no permission.

**Pacing.** Use the [Butterfly Storm example](pacing.md) for the rhythm of the edit. Mark what changes during each shot and which motion carries into the next one. Have the asset reviewer check the route at speed. Ask animation to show the approach, contact and reaction in a continuous playback. Keep a quiet beat when the expression or decision is still changing.

**Shared direction.** Use [Rescue Flow](rescue-flow.md) and its [motion study](../assets/rescue-flow.mp4). Give both teams the same route, sight line, landmark and contact frames. Ask asset review for camera clearance, support and light on the focal face. Ask animation for one moving handoff with continuous footwork and a clean impact and recovery, first without effects and then lit. Watch both joins at speed. If the movement skips or stalls, trace the delivered frames back to the poses. Keep the new project's timing and overrides.

**Lighting direction.** For new animation use the [owner's cel lighting guide](../../roblox-animation-direction/references/genshin-lighting.md) unless the brief specifies another look. Send a paired reference with the key direction and shadow colour. Check one matching pose per lighting setup, then look across cuts for a jump in exposure, lost faces or a change in costume colour. Keep the existing assets and adjust new shots around locked footage.

| Person responsible | Give them | Ask for | Director’s test |
|---|---|---|---|
| Director | Current brief, recordings, approved designs and latest cut | A timed board, including what the viewer believes before and after each take | Test replacing repeated visuals while preserving the full narration and its timing. |
| Asset reviewer | Exact production and version, shot and frames, intended use, camera distance, visual identity and proposed changes | REUSE or HOLD per item, actual source path, selector, companions, reference inspected, constraints and owner question | Compare the source and the loader. Match a real view against the approved look. A successful import alone cannot make this decision. |
| Animation | Both items above, aspect, FPS, landmarks, gaze, support changes, primary cue, response, camera and sound | A rough pass with and without effects, the cue frames, matched alternatives and any unresolved dependency | Check silhouette, screen direction, foot support, recovery and the last displayed pose. Account for all six rigid pieces and the approved face. |
| Edit and sound | Current reel, locked recordings, picture cues, mix and caption requirements | Updated reel, separate test encode, rate, frame count, sync checks, credits and unresolved items | Review picture silently on a phone, then listen with speech, effects and captions. Recheck the file the audience receives. |

**Source workflow in the Roblox workspace.** Run `.\AssetTools.ps1 find "name"` per item. Run `.\AssetTools.ps1 check --project red-tide Nixon James Reinhart Girl Vorath --json` only for that sample. Use the actual registry profile and source paths elsewhere. Return mixed results individually. Treat `in-use` as limited to its current scope and `review` as pending. A missing source or unclear style pauses only that item. Pass the exact unresolved choice to the owner before any substitution. Follow the workspace’s external sourcing rules. Keep use rights separate from appearance and provenance.

**Direct the response.** State the shot and frames, what appears on screen, why it affects the story, one change to try, what must stay fixed and the comparison to return. Reopen the actual result. Name the evidence for acceptance or the remaining issue. No decision in these tools overrides the owner.

## Make a call sheet

Run from the Roblox workspace root with Node 26. The same tools can be run by their full paths. The [example plan](../assets/gate-plan.json) adapts the existing Gate timing exercise. It assigns no 3D sources. Populate the asset register from the actual review before a production build.

```powershell
node .\r6-film-director\scripts\call-sheet.mjs .\r6-film-director\assets\gate-plan.json
node .\r6-film-director\scripts\call-sheet.mjs '.\Director review\Red Tide.json' '.\Director review\Second pass'
```

Omit the last argument to validate only. With a fresh output directory under an existing parent, the tool writes the following files.

- `brief.md` includes lighting direction alongside source decisions and performance notes. The offline board carries the same brief.
- `shots.csv` follows the 20-column animation worksheet with one row per take and seconds for start and exclusive end.
- `review.txt` lists sorted seconds for the first and last displayed frames of each take, cues and cited causes. Use each line separately with `roblox-animation-direction/scripts/review.mjs`, up to 24 marks per sheet.

**Plan fields.** Use a single constant rate, zero-based displayed frames and exclusive ends. Give each asset and each take a unique ID within its list. For a rule such as `t < 1.04` at 24 fps, the next camera starts at f25, the first frame at or beyond that threshold. Check where the renderer samples time.

- Root fields are `title`, `cut`, `profile`, `intent`, numeric `fps`, integer `frames`, `assets` and `takes`. Pin the actual encoded master with an optional `sha256`.
- The brief carries the owner’s movement, camera, lighting and outline preferences. Use `movement`, `camera`, `lighting` and `outlines` as independent text fields on the plan to replace individual defaults. Use the same fields on a take for shot-specific instructions. Keep the plan’s timing and shot marks tied to the current film.
- An asset has `id`, `decision` (REUSE or HOLD), `note`, `source`, `reference` and an array of `companions`. HOLD can omit missing paths. Include the loader selector and scope in the note. Keep paths relative to the named workspace.
- A take has `id`, `start`, `end`, `actor`, `target`, `landmark`, `direction`, `from`, `to`, `why`, `assets` (IDs) and `beats`. Each beat contains `frame`, `cue`, `action` and optionally `after`, a cause frame on the same film clock. Several beats can share one take. Take ranges run continuously from zero to the frame count.
- Optional take fields include `title` and `question` on the board and in the brief, plus `reset` for a reorientation, `anticipation`, `contact`, `recovery`, `face`, `colour`, `sound`, `subtitle` and `status`. A literal left/right reversal for the same actor without a reset, identical adjacent cut reasons and affected HOLDs prompt review. The tool checks the plan. Only the actual film can show if a cut works.

## Build an offline comparison board

```powershell
$env:FFMPEG = (Resolve-Path '.\Campus Animation\_Work\voice_clone\bin\ffmpeg.exe').Path
node .\r6-film-director\scripts\board.mjs '.\Director review\Red Tide.json' '.\Butterfly - Red Tide\The Butterfly Effect - Red Tide.mp4' '.\Director review\Another review.html'
```

Supply a local constant-rate master and a fresh HTML path. FFmpeg decodes the video stream and checks the frame count and time spacing. The script checks the hash if present. It embeds selected stills, the brief, and the shot list. A mismatch requires checking the cut and updating the plan for the new revision. It does not judge motion or sound.

In the board, select a shot with the timeline or arrow keys. **Story beat** compares the named cause or first pose to the cue. **At cut** compares the previous last frame to the incoming first frame. **In / out** shows the full extent of the shot. Gold marks an asset with a pending choice. **Export notes** saves a local Markdown file tied to the master hash. Notes stay in the open tab until exported. Sharing the board includes its stills and source paths.

Run `node --test .\r6-film-director\scripts\call-sheet.test.mjs` for the planning tests.
