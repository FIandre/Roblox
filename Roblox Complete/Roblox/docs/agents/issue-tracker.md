# Local Markdown tracker

Use `.scratch/<project>-<effort>/` for script, game and pipeline work. Keep the same folder for the life of an effort. Keep shot reviews, asset approvals and cut decisions in their production notes. Link them from tickets when relevant.

- Publish specs to `spec.md`. Publish each implementation ticket to its own `issues/NN-short-name.md`, beginning at 01. Take the next unused number. Use a descriptive title, a `Status:` line from [triage labels](triage-labels.md), dependencies, completion criteria and verification steps.
- Locate a ticket by path or by effort and number. Append discussion under `## Comments`. On completion, record the result, checks and file links. Link reusable results from the [library](../../Reusable%20Work.md).
- For multi-session planning, keep the destination, notes, decisions and open questions in `map.md`. Give each decision its own numbered file under `issues/` with the question and a `Type:` of research, prototype, grilling or task. List dependencies in `Blocked by: NN, NN`.
- Work through open decisions in number order. Recheck dependencies and claim the first unclaimed decision whose blockers are all resolved. Save `Status: claimed` before work. Append the answer under `## Answer`, set `Status: resolved` and link the answer from `## Decisions so far` in the map. These statuses apply to decision tickets only.
