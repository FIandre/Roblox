"""WorldTools.py Map operations confined to the Palace revision of The Glass Hero."""
import sys
from pathlib import Path

palace = Path(__file__).resolve().parent
root = palace.parents[2]
sys.path.insert(0, str(root / "world-builder/scripts"))
import world

study = world.Map(root, "The Glass Hero")
study.folder = world.child(study.folder, "Palace")
assert study.folder == palace
study.name = "The Glass Hero · Palace"
study.out = world.child(study.folder, "Handoff")
study.items = world.child(study.folder, "Items.csv")
study.brief = world.child(study.folder, "Brief.md")
study.history = world.child(study.out, "Reviews.json")
if __name__ == "__main__":
    assert sys.argv[1] in ("init", "scout", "packet", "status", "record", "board")
    print(study.run(sys.argv[1]))
