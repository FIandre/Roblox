"""Use disposable map folders. The real asset catalogue is queried read-only."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from world import ROOT, Map, as_csv, dump, local_file, read


class MapTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "workspace"
        base = self.root / "World Builder"
        base.mkdir(parents=True)
        (base / "Items.csv").write_bytes((ROOT / "World Builder/Items.csv").read_bytes())
        self.m = Map(self.root, "Test square")
        self.m.init()
        self.row = dict(Item_ID="I01", Item_name="stone lantern", Candidate="A",
                        Reference_frame="map.jpg", Preview_inspected="option.png",
                        Source_path_or_listing="model.glb", Companion_files="diff.png",
                        Selector="Lantern", Visible_design="Square top", Match="Shape",
                        Differences="Lighter stone", Intended_use="Distant view",
                        Landmark_and_facing="To the left of the gate")
        for name in ["map.jpg", "option.png", "model.glb", "diff.png", "other.glb"]:
            (self.root / name).write_bytes(b"TEST DATA ONLY " + name.encode())

    def propose(self, *rows):
        self.m.items.write_text(as_csv(rows, self.m.fields), encoding="utf-8-sig", newline="")

    def reply(self, *decisions, **overrides):
        request = json.loads(read(self.m.out / "Request.json"))
        items = [dict(review_key=item["review_key"], decision=d, reason="Test " + d)
                 for item, d in zip(request["items"], decisions, strict=True)]
        response = dict(map=self.m.name, reviewer="asset-manager", items=items)
        response.update(overrides)
        (self.m.out / "Reply.json").write_text(dump(response), encoding="utf-8")
        return json.loads(self.m.run("record"))["current"]

    def test_init_preserves_existing_work(self):
        m = Map(self.root, "Existing")
        (m.folder / "Views").mkdir(parents=True)
        files = [m.folder / "Views/123.jpg", m.folder / "Map memory.md", m.brief, m.items]
        for path in files:
            path.write_bytes(b"keep")
        m.init()
        m.init()
        self.assertTrue(m.out.is_dir())
        for path in files:
            self.assertEqual(path.read_bytes(), b"keep")

    def test_no_csv_self_approval_and_no_duplicate_variants(self):
        row = dict(self.row, Decision="REUSE", Reviewer="asset-manager")
        self.propose(row, dict(row, Candidate="B"))
        entries = json.loads(self.m.run("packet"))["current"]
        self.assertEqual([e["decision"] for e in entries], ["HOLD", "HOLD"])
        self.assertNotEqual(entries[0]["key"], entries[1]["key"])
        self.propose(row, dict(row, Candidate=" a ", Item_ID="i01"))
        with self.assertRaises(ValueError):
            self.m.run("packet")

    def test_unverified_inputs_block_reuse_even_with_a_reply(self):
        for change in [dict(Companion_files="diff.png|missing.png"),
                       dict(Source_path_or_listing="https://example.org/model.glb"),
                       dict(Preview_inspected="map.jpg"), dict(Reference_frame="")]:
            with self.subTest(change=change):
                self.propose(dict(self.row, **change))
                self.m.run("packet")
                with self.assertRaises(ValueError):
                    self.reply("REUSE")
                self.assertFalse(self.m.history.exists())

    def test_round_trip_and_local_invalidation(self):
        self.propose(self.row, dict(self.row, Candidate="B", Source_path_or_listing="other.glb"),
                     dict(self.row, Candidate="C", Source_path_or_listing=""))
        self.m.run("packet")
        reviewed = self.reply("REUSE", "REUSE", "HOLD")
        self.assertEqual([e["decision"] for e in reviewed], ["REUSE", "REUSE", "HOLD"])
        self.reply("REUSE", "REUSE", "HOLD")
        self.assertEqual(len(self.m.reviews()), 3)
        (self.root / "model.glb").write_bytes(b"TEST CHANGE")
        fresh = json.loads(Map(self.root, self.m.name).run("board"))["current"]
        self.assertEqual([e["decision"] for e in fresh], ["HOLD", "REUSE", "HOLD"])
        with (self.m.out / "Reviewed.csv").open(encoding="utf-8-sig", newline="") as f:
            self.assertEqual([r["Reviewer"] for r in csv.DictReader(f)], ["", "asset-manager", "asset-manager"])
        with self.assertRaises(ValueError):
            self.reply("REUSE", "REUSE", "HOLD")
        (self.root / "diff.png").write_bytes(b"OTHER TEST DATA")
        self.assertTrue(all(e["decision"] == "HOLD" for e in json.loads(self.m.run("status"))["current"]))

    def test_wrong_map_reviewer_and_old_reference(self):
        self.propose(self.row)
        self.m.run("packet")
        for error in [dict(map="Elsewhere"), dict(reviewer="world-builder")]:
            with self.assertRaises(ValueError):
                self.reply("REUSE", **error)
        (self.root / "map.jpg").write_bytes(b"CHANGED TEST REFERENCE")
        with self.assertRaises(ValueError):
            self.reply("REUSE")
        self.assertFalse(self.m.history.exists())

    def test_containment(self):
        for bad in ["..", "../other", "maps/subdir", r"C:\map", "LPT1", "."]:
            with self.assertRaises(ValueError):
                Map(self.root, bad)
        (self.root.parent / "outside.glb").write_bytes(b"OUTSIDE")
        for value in ["../outside.glb", str(self.root / "model.glb"), r"\\server\share\a.glb"]:
            self.assertIsNone(local_file(self.root, value))

    @unittest.skipUnless((ROOT / "Asset Library/Genshin Impact/manifest.json").is_file(),
                         "Workspace's Genshin library unavailable")
    def test_live_local_scout_is_discovery_only(self):
        self.propose(dict(self.row, Search_terms="stone lantern|lantern"))
        report = json.loads(read(Path(self.m.run("scout"))))
        self.assertEqual(report["items"][0]["queries"], ["stone lantern", "lantern"])
        result = report["results"]["stone lantern"]
        self.assertEqual(result["decision"], "HOLD")
        self.assertTrue(any(a.get("preview") and (ROOT / a["preview"]).is_file() for a in result["library"]))
        self.assertFalse(self.m.history.exists())
