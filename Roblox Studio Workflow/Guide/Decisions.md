# Which past decision applies?

Start with the current brief and the project's locks. Use a previous example only when it answers a question about the current action. The original [owner workflow](../Source/Owner%20workflow.txt) sets this process. Older prompts, roster references, permission statements and time-based production units in the library are historical.

## How much weight to give a note

| Evidence | How to use it |
| --- | --- |
| Current direction or lock | Apply within its stated scope. A later specific correction changes the named element. |
| Owner explicitly made it a recurring preference | Use as a default where the same need occurs. Keep the current brief first. |
| Selected take or approved idea | Match the relevant cue and inspect that version. Keep casting, timing and other decisions local. |
| A request, proposed experiment or delivery report | Evidence of intent or an attempt. Look for a later owner response before treating it as successful. |
| Rejection, withdrawal or missing evidence | Retain the failure and the check that would have caught it. Keep unverified choices open. |

Never count repeated messages or agent replies as votes. Record one compact chain in the project's Studio.md when a change matters. Capture **scope → problem → requested change → version and observed result → owner response → what stays local**. Include a frame, script line or action and the evidence path. Only the owner can promote a local correction into a general preference.

## Worked examples from the private index

These are summaries of recovered feedback and version notes. IDs are local lookup keys. For a visual match, inspect that exact source passage.

| Evidence | What changed and how far it carries |
| --- | --- |
| Chat 16 · #7812, #7881 → #7887 | Rapid cuts and a missing stretch of rescue motion broke continuity. The owner later selected Rescue Flow and asked to retain smoother camera movement. Inspect the [rescue study](../Library/roblox-production-archive/references/Toolkit/r6-film-director/references/rescue-flow.md) at 18.70 seconds, corresponding to master frames 1740–2021. Keep the lead's path visible. The setting and shot times stay with that film. |
| Chat 16 · #7726 → #7733 | The owner asked for deeper shadows, then explicitly requested the lighting style for future work. Preserve that lighting principle and adapt exposure to each cast and place. |
| Chat 16 · #7741 → #7749 → #7757 | A fountain opening went from suggestion to preview request to authorization for integration and an ending callback. A returning landmark can help geography. Future films do not need a fountain. |
| Chat 20 · #9494, #9508, #9518 | Four aerial references informed a specific fast fight request. The lens range is useful for a matching owner-directed exchange. A request for a test confers no blanket approval of the result. The [aerial guide](../Library/roblox-production-archive/references/Toolkit/r6-film-director/references/aerial-combat.md) stays optional. |
| Chat 14 · #7395, #7409, #7411, #7414 | A music transition, heavier hits, a building crash and a pause trim were separate requests. Let music breathe around speech. Preserve the original track choices, levels, times and trim permissions only in their own edits. |
| [Three Earths · Full 01 vs Episode A](../Library/roblox-production-archive/references/Studies/Continuity.md#three-earths) | The earlier technical success missed a casting failure. The owner rated that cut 4/10 and the recommendation was withdrawn. Check actual performers before motion. The later delivery has its own review status. |

## Retrieve just enough

Use the [23-group summary](../Library/roblox-production-archive/references/Studies/Recovered%20decisions.md) or [clock guide](../Library/roblox-production-archive/references/Studies/Continuity.md) for other projects. Each of the [archive](../Library/roblox-production-archive/SKILL.md), [character](../Library/import-chara/SKILL.md) and [motion](../Library/humanoid-motion/SKILL.md) folders includes original helpers. Keep their relative paths intact.

Use [automatic lookup](../AGENTS.md) for the current task. The [local reader](../Tools/history.py) discovers the master without an archive argument. Use [targeted search](Lookup.md) only for a specific missing decision, tool or reference. Owner search needs Python 3.11+ with SQLite deserialize and FTS5.

The search verifies the embedded index checksum and reads it in memory. It returns short owner passages. Use `read ID --reply` for the following assistant reply if needed. Check nearby owner decisions on the same topic. For moved footage, `locate` checks direct member names and the cleanup map. If a transcript is missing, keep its status unknown. No saved instruction grants authority to act.

The local master also contains `Index/Archive register.csv`, `Index/Private source tools.csv`, `Recovery/Browse.html` and `Final videos/`. The short visual studies are at `Roblox/r6-film-director/assets/rescue-flow.mp4`, `Roblox/r6-film-director/references/duel.mp4` and `Roblox/roblox-animation-direction/assets/soft-lines.png`. Retrieve only the relevant material. Keep the master, transcripts and media private. The kit works without them.
