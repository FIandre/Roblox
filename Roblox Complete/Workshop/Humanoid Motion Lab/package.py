"""Build both sendable formats, check internal references and test the extracted copy."""
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

work = Path(__file__).resolve().parent
skill = work / "humanoid-motion"
out = work.parent
archive = out / "Humanoid Motion.zip"
guide = out / "Humanoid Motion.txt"
prompt = (work / "Send this.txt").read_text(encoding="utf-8").strip()

def read(name):
    return (skill / name).read_text(encoding="utf-8").strip()

def clean(text):
    text = re.sub(r"\[([^\]]+)\]\(references/.*?\.md\)",r"\1",text)
    text = re.sub(r"\[([^\]]+)\]\((https://[^)]+)\)",r"\1 (\2)",text)
    return text.replace("**","")

entry = read("SKILL.md").split("---",2)[2].strip()
entry = entry.replace("Use Measurement tools when positions are accessible. ","")
entry = clean(entry).replace("Use Measurement tools when positions are accessible. ","")
entry = entry.replace("Run checks on the real take and inspect the picture separately.",
                      "Where possible, measure the real take and inspect the picture separately.")
intro = """HUMANOID MOTION  /  A working guide for the animating AI

Apply these directions to the user's shot. Treat the timings as examples.
Use the first section for every shot and the later sections when relevant.
This edition works without attachments, external tools or access to the videos."""
manual = """# If no checker is available

Compare each active contact with the same spot on its supporting object at the start, middle and end of the plant, then step the intervening frames. Compare each target to usable reach. Inspect knee and elbow bend direction near extension. Trace the mass through any airborne phase. Review before, at and after contact. Check the result at normal speed. If you can only write prompts, use these tests to refine the instructions and say that playback has not been inspected."""
guide.write_text("\n\n".join([intro,entry,clean(read("references/mechanics.md")),
        clean(read("references/lessons.md")),clean(read("references/shots.md")),manual])+"\n",encoding="utf-8")
assert "references/" not in guide.read_text(encoding="utf-8")
start = """HUMANOID MOTION  /  Send this package with your shot brief

For a chat assistant, attach the ZIP and copy the message in Send this.txt. Add the action you want, along with any fixed timing, style, rig or camera requirements. If the assistant cannot unpack files, send Humanoid Motion.txt by itself with the same message.

For a skill-aware agent, use the humanoid-motion folder as the skill. Keep SKILL.md, references, examples and scripts together. For a project using Codex, place the folder under .agents/skills and invoke $humanoid-motion. For another agent, point it to humanoid-motion/SKILL.md.

For a video generator with only a prompt box, ask a planning assistant to turn your shot into a time-ordered prompt using this guide. Paste just that shot prompt into the generator. Use the rendered clip for the next review.

The optional Python checks need evaluated motion data and shot-specific tolerances. See humanoid-motion/references/tools.md. The examples use synthetic tracks. No scene, training data, video or transcripts are included.
"""
files = [p for p in skill.rglob("*") if p.is_file() and p.suffix in (".md",".json",".py")]
for p in files:
    if p.suffix == ".md":
        for ref in re.findall(r"\]\((?!https?://)([^)]+)\)",p.read_text(encoding="utf-8")):
            assert (p.parent/ref).resolve() in files,ref
with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
    z.writestr("START HERE.txt",start)
    z.writestr("Send this.txt",prompt+"\n")
    z.write(guide,guide.name)
    for p in sorted(files):
        z.write(p,p.relative_to(work).as_posix())
with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    z.extractall(tmp)
    root = Path(tmp)/skill.name
    def run(*args,expected=0):
        r = subprocess.run([sys.executable,"-B",*args],cwd=root,capture_output=True,text=True)
        assert r.returncode == expected,(r.returncode,r.stdout,r.stderr)
        return r.stdout
    run("scripts/test_motion.py")
    checker = "scripts/check_motion.py"
    fixture = "examples/platform.json"
    assert json.loads(run(checker,fixture))["status"] == "within limits"
    doc = json.loads((root/fixture).read_text())
    doc["tracks"]["sole"][2][0] = .23
    (root/"slip.json").write_text(json.dumps(doc))
    assert json.loads(run(checker,"slip.json",expected=1))["results"][0]["flagged"] == [12]
    run(checker,"examples/blender-map.json",expected=2)
    print("Verified ZIP, links, tests and CLI exit codes",len(z.namelist()),"entries")
    print(archive.stat().st_size,"archive bytes",len(guide.read_text(encoding="utf-8").split()),"guide words")
