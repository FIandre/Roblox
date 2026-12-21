# Use the extracted records

Keep this folder private. The compact handoff in the AI handoff directory is the version prepared for another assistant. Files and links in the original historical records sometimes refer to paths and sessions on the originating computer. They do not start sessions or grant permissions.

- [Archive register](Archive%20register.csv) contains the path inside this ZIP and full SHA-256 of every source package. Use its A numbers with the [source tools index](Private%20source%20tools.csv).
- [Crew browser](../Recovery/Browse.html) opens the saved conversation browser. [Import Chara](Import%20Chara%20-%20private%20transcript.md) contains the five additional user exchanges and final replies.
- [Production skills](../Skills/roblox-production-archive/SKILL.md) and [recent decision order](../Skills/roblox-production-archive/references/Decisions.md) explain which corrections supersede older prompts.
- [Original department map](../Roblox/Departments/Crew.md) and [workspace index](../Roblox/Reusable%20Work.md) are preserved snapshots. Follow the latest owner instructions. The former Reviewer is inactive.
- The original lookup script is in the saved project library. Recovery/lookup.py is adapted to use only the extracted sibling directories. Run it with Python 3.11+ including SQLite FTS5, after extraction.

~~~text
python -B Recovery/lookup.py roster
python -B Recovery/lookup.py find "camera" --kind owner --chat 20
python -B Recovery/lookup.py check "Animator"
python -B Skills/roblox-production-archive/scripts/recall.py --verify
~~~

The Workshop folder contains historical build and smoke-test scripts. They depend on the original development paths. Treat them as reference material. Do not execute old scripts, restore agents or start a production from a saved prompt.
