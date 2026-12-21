---
name: restore-roblox-crew
description: Recreate the owner's seven Roblox production sessions or a named department in Codex from saved skills, tools and department context. Use for explicit crew restore or setup requests, including after opening a new chat.
---

# Restore the Roblox crew

The default workspace is `C:/Users/janss/Downloads/Roblox`. Use the owner's specified project when supplied. A portable copy contains Departments/Crew.md. Read that file and AGENTS.md before acting. A request for an archive, an explanation or a dry run needs no live sessions.

1. Use the Codex app project list to match the exact local workspace. Use the same local directory for the team. For a restore, run `python -X utf8 scripts/plan.py "<workspace>"` from this skill folder. Add `--role "Asset Manager"` or another exact role for a single replacement. The script only reads files. Check missing prerequisites. Prefer current department files over a snapshot. Use approved Director memory when present and confirmed answers otherwise.
2. On retry, use the original scope. Rerun the full plan for an interrupted team restore even if only one role remains. If the roster has already changed, inspect the listed sessions and prior restore marker first. Return the verified result when an earlier attempt already completed. Resolve any competing update before creating more sessions.
3. On an explicit request to recreate sessions, use the Codex app create_thread tool with the local project target, exact title and prompt from the plan. Use distinct sidebar threads. Leave earlier chats intact. Check for a partially completed restore first. Search recent project threads and inspect their first messages for the plan's same restore marker and role. Reuse verified matches for that run, including after a timeout. Stop on ambiguous delivery and resolve it before retrying. Start specialists before Director.
4. Read back each created thread. Check workspace, title, restore marker and prompt, and the start of its initialization. If a session fails, report the outstanding role and preserve successful sessions for retry. When all requested roles are verified, re-read AGENTS.md and check the roster still matches the plan. In one edit replace just the corresponding session links in the opening roster with the verified new IDs. For an unpacked portable copy, convert the plain session names to links. Leave unrelated edits and historical references intact. Confirm seven distinct active destinations for a full restore and return the links. A subsequent explicit fresh restore gets a new marker from this roster.
5. If the host lacks the required project or chat tools, give the owner the specific limitation and available handoff prompts. Describe only sessions actually created. A restored team reloads saved preferences. Start a production only on assignment.

Use the owner's standing authorization recorded in AGENTS.md for Director coordination within its stated scope. Session creation itself requires an explicit owner request.
