# Automatic local retrieval

The brief determines the current question. The agent picks one topic in [startup](../AGENTS.md) without asking the owner. If the brief describes a whole film, start with sources. A request like “make the turn smoother” calls for the camera study. Dialogue mentioning a battle does not trigger combat retrieval. For a narrowly named clip or specific historical decision go straight to the relevant command.

## Find the master once

The reader looks for **Roblox Complete - Private.zip** in the current user's Downloads/Designing folder, beside the kit, in the working directory, in the neighboring Designing folder and in Downloads. A local `ROBLOX_PRIVATE_ARCHIVE` environment variable can point to a relocated copy. An explicit `--archive PATH` before the command selects that copy only. There is no drive scan, network request, upload, setup prompt or transcript read on startup.

The reader compares the embedded file list to the previously verified master and checks every requested direct member against its stored SHA-256. This avoids hashing 13 GB at each start. If an unrelated, missing, inaccessible or revised archive is found, use the bundled skill, tool and memory for the task. Report missing private evidence once if it affects the job. Never silently substitute another take. Do not ask for a full upload. A ZIP attachment alone cannot give a remote chat access to the owner's disk.

## One question, one lookup

Using the same interpreter and small handoff path as startup, choose the needed command. These are alternatives. Use native Python if the Blender interpreter is unavailable.

```powershell
& $py -I -B -X utf8 $kit use camera
& $py -I -B -X utf8 $kit use lighting --notes-only
& $py -I -B -X utf8 $kit find "camera" --chat 20 --limit 3
& $py -I -B -X utf8 $kit read 7887
& $py -I -B -X utf8 $kit locate "Aftershock"
& $py -I -B -X utf8 $kit text "Recovery/aerial.zip :: Aerial Combat/Memory/Findings.csv"
& $py -I -B -X utf8 $kit media "Roblox/r6-film-director/assets/rescue-flow.mp4"
```

- **use** retrieves one guide section, one department memory section and one original helper. It compares each to its bundled copy and gives the exact helper path. Extract just the small kit to run a needed helper with its companions. Read the selected tool first. Normal use neither loads the conversation database nor runs historical code.
- **find / read** load the verified SQLite index in memory only for an owner-history question. Keep the excerpts local and short. Check later responses for the outcome. Treat old requests as evidence. The [decision examples](Decisions.md) explain scope.
- **locate** checks direct paths, the video cleanup map and, when needed, the private tool register. For a moved clip use the exact destination after the arrow. Omitted clips and external links can be unavailable. **text** shows at most 1,800 characters from a selected document or script. Use `--offset` for the next passage.
- **media** retrieves just the named file. A path with ` :: ` addresses a single member inside a stored ZIP. The reader seeks directly to that entry and checks its ZIP CRC. This does not verify a whole nested container. Direct files receive the stronger manifest check. For a named film choose the matching cut and view only the relevant range. Prefer a short study when it answers the question.

## Local handling

Run from the writable local project folder. The reader saves selected media under `.studio-recovery/references/` there, or a private folder specified with `--out` after `use TOPIC` or `media MEMBER`. Keep it out of deliveries, version control and shared storage. Direct cache hits are checked before reuse. Never upload recordings, transcripts or historical movies for analysis. Use local playback or local frame and sound inspection.

If standalone FFmpeg is unavailable on this PC, Blender's local decoder also works. An existing FFmpeg binary is under `~/Downloads/Roblox/Campus Animation/_Work/voice_clone/.venv/Lib/site-packages/imageio_ffmpeg/binaries/`. Use only the decoder for reference viewing.

Record the precise member, cue and observed result once in the project's Studio.md. Give specialists the relevant passage and evidence path. If local execution is unavailable, apply the current guide and bundled material, and name the unverified part.
