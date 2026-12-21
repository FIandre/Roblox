"""Map-specific discovery, evidence packets and recorded independent source reviews."""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path, PureWindowsPath
import re
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not (ROOT / "WorldTools.ps1").is_file():
    # An installed skill can be opened from a nested map folder.
    ROOT = next((p for p in [Path.cwd(), *Path.cwd().parents]
                 if (p / "WorldTools.ps1").is_file() and (p / "World Builder/Items.csv").is_file()), ROOT)
sys.path.insert(0, str(HERE))
from board import render_board

EXTRA = ["Reference_frame", "Search_terms"]
OUTPUT = {"Decision", "Reviewer", "Review_key"}
IMAGES = {".png", ".jpg", ".jpeg", ".webp"}
MODELS = {".blend", ".fbx", ".glb", ".gltf", ".obj", ".dae", ".rbxm", ".rbxmx",
          ".rbxl", ".rbxlx", ".mesh", ".json", ".usd", ".usda", ".usdc", ".usdz", ".abc"}
RESERVED = re.compile(r"^(?:con|prn|aux|nul|com\d|lpt\d)(?:\.|$)", re.I)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def write(path, text):
    """Replace only a derived output. Never truncate a linked file."""
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                     delete=False, newline="") as out:
        out.write(text)
    try:
        os.replace(out.name, path)
    finally:
        Path(out.name).unlink(missing_ok=True)


def child(parent, name):
    path = parent / name
    require(path.resolve() == path, f"Linked path outside map storage refused: {path}")
    return path


def as_csv(rows, fields):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        # Keep formulas in scraped labels inert when the report opens in a spreadsheet.
        writer.writerow({k: "'" + v if v.lstrip().startswith(("=", "+", "-", "@")) else v
                         for k, v in row.items()})
    return out.getvalue()


def local_file(root, raw):
    p = PureWindowsPath(raw)
    if not raw or p.anchor or ":" in raw or ".." in p.parts or any(RESERVED.match(x) for x in p.parts):
        return None
    try:
        f = (root / Path(*p.parts)).resolve(strict=True)
        return f if f.is_relative_to(root) and f.is_file() and f.stat().st_size else None
    except (ValueError, OSError, RuntimeError):
        return None


def fingerprint(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:20]


class Map:
    def __init__(self, root, name):
        self.root = root.resolve()
        require(name.strip(" .") == name and name and not RESERVED.match(name)
                and not re.search(r'[<>:"/\\|?*\x00-\x1f]', name), "Use one plain map folder name.")
        self.base = child(self.root, "World Builder")
        self.folder = child(self.base, name)
        self.name = name
        self.out = child(self.folder, "Handoff")
        self.items = child(self.folder, "Items.csv")
        self.brief = child(self.folder, "Brief.md")
        self.history = child(self.out, "Reviews.json")
        self.fields = next(csv.reader(io.StringIO(read(self.base / "Items.csv"))))
        self.fields += [k for k in EXTRA if k not in self.fields]

    def init(self):
        self.folder.mkdir(exist_ok=True)
        self.out.mkdir(exist_ok=True)
        child(self.folder, "Views").mkdir(exist_ok=True)
        defaults = {
            self.items: as_csv([], self.fields),
            self.brief: f"# {self.name}\n\n## Owner brief and intended use\n\n## References and selected items\n",
            child(self.folder, "Map memory.md"): f"# {self.name} decisions\n\n"
                "Keep owner decisions separate from proposals. Date changes and name the affected IDs.\n\n"
                "## Owner decisions and corrections\n\n## Sight lines, anchors and scale\n\n"
                "## Open questions and next check\n"
        }
        for dest, body in defaults.items():
            if not dest.exists():
                with dest.open("x", encoding="utf-8", newline="") as f:
                    f.write(body)
        return str(self.folder)

    def rows(self):
        require(self.items.is_file() and self.brief.is_file() and self.out.is_dir(),
                "Run init for this map first. Existing files are preserved.")
        reader = csv.DictReader(io.StringIO(read(self.items), newline=""))
        cols = reader.fieldnames or []
        missing = set(self.fields) - set(EXTRA) - set(cols)
        require(not missing and len(set(cols)) == len(cols), f"Check CSV headers. Missing {sorted(missing)}")
        seen = set()
        for row in reader:
            require(None not in row and None not in row.values(), f"CSV column count at line {reader.line_num}")
            data = {k: row.get(k, "").strip() for k in self.fields if k not in OUTPUT}
            identity = (data["Item_ID"].casefold(), data["Candidate"].casefold())
            require(identity[0] and data["Item_name"] and identity not in seen,
                    f"Give each row a name and unique (Item_ID, Candidate) at line {reader.line_num}")
            seen.add(identity)
            yield data

    def scout(self):
        """Call the same discovery code as AssetTools find --genshin, without a production profile."""
        sys.path.insert(0, str(ROOT / "asset-manager"))
        import manage
        registry, searches, index = manage.registry(), {}, []
        for row in self.rows():
            terms = [row["Item_name"], *row["Search_terms"].split("|")]
            terms = list(dict.fromkeys(t.strip() for t in terms if t.strip()))
            index.append({"item":row["Item_ID"], "candidate":row["Candidate"], "queries":terms})
            for term in terms:
                if term not in searches:
                    searches[term] = manage.resolve(term, None, registry, discover=True, genshin=True)
        path = child(self.out, "Local matches.json")
        write(path, dump({"map":self.name, "items":index, "results":searches}))
        return str(path)

    def packet(self):
        require(self.brief.is_file(), "Run init for this map first.")
        brief, entries, hashes = read(self.brief), [], {}
        for row in self.rows():
            blockers, files = [], {}
            def track(value, kind, extensions=None):
                src = local_file(self.root, value)
                if not src or (extensions and src.suffix.lower() not in extensions):
                    blockers.append("Check local " + kind)
                    return
                if src not in hashes:
                    with src.open("rb") as stream:
                        hashes[src] = hashlib.file_digest(stream, "sha256").hexdigest()
                files[value] = hashes[src]
            for name in ["Candidate", "Visible_design", "Intended_use", "Match", "Differences",
                         "Selector", "Companion_files", "Landmark_and_facing"]:
                if row[name].lower() in ("", "?", "unknown", "tbd", "pending"):
                    blockers.append("Missing " + name)
            track(row["Reference_frame"], "map view", IMAGES)
            track(row["Preview_inspected"], "candidate preview", IMAGES)
            track(row["Source_path_or_listing"], "model", MODELS)
            if row["Companion_files"].casefold() not in ("none", "packed", ""):
                for name in row["Companion_files"].split("|"):
                    track(name.strip(), "companion " + name.strip())
            for view in row["Other_views"].split("|"):
                if Path(view.strip()).suffix.lower() in IMAGES and "://" not in view:
                    track(view.strip(), "additional view")
            if files.get(row["Reference_frame"]) and files.get(row["Reference_frame"]) == files.get(row["Preview_inspected"]):
                blockers.append("Use distinct source and candidate views")
            item = {"proposal":row, "sha256":files, "blockers":blockers}
            item["review_key"] = fingerprint([self.name, brief, item])
            entries.append(item)
        return {"map":self.name, "brief":brief, "items":entries}

    def reviews(self):
        return json.loads(read(self.history)) if self.history.exists() else []

    def record(self, live):
        """Coordinator records explicit reviewer replies only. No inferred decisions."""
        request = json.loads(read(child(self.out, "Request.json")))
        response = json.loads(read(child(self.out, "Reply.json")))
        require(isinstance(response, dict) and response.get("map") == self.name and
                request["map"] == self.name and response.get("reviewer") == "asset-manager",
                "Expected this map's independent asset-manager reply.")
        answers = response.get("items")
        require(isinstance(answers, list) and answers, "Empty reply.")
        asked = {i["review_key"] for i in request["items"]}
        current = {i["review_key"]:i for i in live["items"]}
        log = self.reviews()
        seen = set()
        for a in answers:
            key, decision, reason = a["review_key"], a["decision"], a["reason"]
            require(key in asked and key in current and key not in seen,
                    f"Stale, unknown or duplicate review key {key}. Reissue packet for this item.")
            item = current[key]
            require(decision in {"HOLD", "REUSE"} and isinstance(reason, str) and reason.strip(),
                    f"Missing reviewer decision or evidence for {key}")
            require(decision == "HOLD" or not item["blockers"], f"{key} held for {item['blockers']}")
            seen.add(key)
            entry = {"map":self.name, "reviewer":"asset-manager", "review_key":key,
                     "decision":decision, "reason":reason.strip(), "evidence":item}
            if next((r for r in reversed(log) if r["review_key"] == key), None) != entry:
                log.append(entry)
        write(self.history, dump(log))

    def results(self, packet):
        reviews = {a["review_key"]:a for a in self.reviews() if a["map"] == self.name}
        for item in packet["items"]:
            row, key = item["proposal"].copy(), item["review_key"]
            review = reviews.get(key)
            row.update(Review_key=key, Reviewer="", Decision="HOLD")
            reason = row["Reason_or_owner_question"] or "Awaiting asset-manager review."
            if review and review["evidence"] == item:
                row["Reviewer"] = review["reviewer"]
                reason = review["reason"]
                if not item["blockers"] and review["decision"] == "REUSE":
                    row["Decision"] = "REUSE"
            row["Reason_or_owner_question"] = " · ".join([reason, *item["blockers"]])
            yield row

    def run(self, action):
        if action == "init":
            return self.init()
        if action == "scout":
            return self.scout()
        packet = self.packet()
        if action == "packet":
            write(child(self.out, "Request.json"), dump(packet))
        if action == "record":
            self.record(packet)
        rows = list(self.results(packet))
        summary = [{"id":r["Item_ID"], "candidate":r["Candidate"], "key":r["Review_key"],
                    "decision":r["Decision"], "reason":r["Reason_or_owner_question"]} for r in rows]
        if action != "status":
            write(child(self.out, "Reviewed.csv"), as_csv(rows, self.fields + ["Review_key"]))
            write(child(self.out, "Board.html"), render_board(self.name, rows, self.root, self.out))
        return dump({"map":self.name, "handoff":str(self.out), "current":summary})


def main():
    cli = argparse.ArgumentParser(description="World Builder • research and independent asset review",
        epilog="Use one folder name under World Builder. See world-builder/references/tools.md. "
               "Use WorldTools.ps1 test for the isolated checks.")
    cli.add_argument("action", choices=["init", "scout", "packet", "record", "status", "board"])
    cli.add_argument("map", help="One map name, quoted if it contains spaces")
    if not sys.argv[1:] or sys.argv[1:] == ["help"]:
        cli.print_help()
        return
    args = cli.parse_args()
    try:
        print(Map(ROOT, args.map).run(args.action))
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
