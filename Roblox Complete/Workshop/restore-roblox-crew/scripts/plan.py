"""Build read-only startup prompts from the active crew roster and department records."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROLES = ("Asset Manager", "World Builder", "Animator", "Lighting", "Audio", "Reviewer", "Director")


def plan(root, selected):
    instructions = (root / "AGENTS.md").read_text(encoding="utf-8-sig")
    roster = instructions.split("## Director delegation", 1)[0]
    targets = {}
    for role in ROLES:
        name = re.escape(role)
        match = re.search(rf"^\| (?:\[{name}\]\(codex://threads/([a-f0-9-]+)\)|{name}) \|", roster, re.M)
        if not match:
            raise ValueError(f"Check the roster entry for {role}")
        targets[role] = match.group(1)
    roles = [selected] if selected else ROLES
    if selected and not all(targets.values()):
        raise ValueError("Set up a full roster first or use the single role prompt in Departments/Crew.md.")
    marker = hashlib.sha256(json.dumps([targets, selected]).encode()).hexdigest()[:16]
    shared = ["AGENTS.md", "Departments/Crew.md", "docs/agents/workflow.md",
              "docs/agents/domain.md", "Reusable Work.md", "Departments/Audio/Memory.md"]
    sessions = []
    for role in roles:
        record = f"Departments/{role}/Memory.md"
        if role == "Director" and not (root / record).is_file():
            record = "Departments/Director/Confirmed.md"
        files = list(dict.fromkeys(shared + [record]))
        for filename in files:
            if not (root / filename).read_text(encoding="utf-8-sig").strip():
                raise ValueError(f"Empty context file: {filename}")
        prompt = (
            f"Roblox crew restore {marker} / {role}\n"
            f"You are my dedicated {role}. Read these workspace files first:\n- "
            + "\n- ".join(files)
            + "\nLoad your department's reusable initialization instructions and relevant skills. "
            "Use confirmed decisions. Keep proposals pending until approved. "
            "Preserve every narration word and intentional pause unless I explicitly approve a change. "
            "The Director has standing permission to contact and delegate directly to the six current "
            "specialists for future productions. Read the latest AGENTS.md roster before coordinating. "
            "This is initialization only. Confirm the context loaded and any gaps, skip settled interview "
            "questions and wait for an assignment. Other sessions share the workspace."
        )
        sessions.append({"title": role, "prompt": prompt})
    return {"workspace": str(root), "priorRoster": targets, "sessions": sessions}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--role", choices=ROLES)
    args = parser.parse_args()
    print(json.dumps(plan(args.workspace.resolve(), args.role), ensure_ascii=False, indent=2))
