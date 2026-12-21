"""Synthetic bundle tests. No Blender or Studio required."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from check_obj import audit, main

OBJ = """mtllib materials/skin colors.mtl
o Actor
g Body front
v 0 0 0
v 1 0 0
v 0 1 0
vt 0 0
vt 1 0
vt 0 1
vn 0 0 1
usemtl Pale gray
f 1/1/1 2/2/1 3/3/1
g Body rear
f -1/-1/-1 -2/-2/-1 -3/-3/-1
"""
MTL = """newmtl Pale gray
map_Kd -s 1 1 1 ../skin color.png
map_d -clamp on "../skin color.png"
"""


class Check(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "bundle"
        (self.root / "materials").mkdir(parents=True)
        self.path = self.root / "my avatar.obj"
        self.mtl = self.root / "materials" / "skin colors.mtl"
        self.img = self.root / "skin color.png"
        self.path.write_text(OBJ, encoding="utf-8")
        self.mtl.write_text(MTL, encoding="utf-8")
        self.img.write_bytes(b"Content test only")

    def test_groups_uv_and_spaces(self):
        r = audit(self.path)
        self.assertEqual(r["status"], "checked")
        self.assertEqual(list(r["groups"]), ["Body front", "Body rear"])
        self.assertEqual((r["faces"], r["corners"], r["uv_corners"]), (2, 6, 6))
        self.assertEqual(r["maps"], {"skin color.png": hashlib.sha256(self.img.read_bytes()).hexdigest()})
        self.assertNotIn(str(self.base), str(r))

    def test_missing_map_library_and_material(self):
        self.img.unlink()
        self.assertEqual(audit(self.path)["issues"]["missing_or_unreadable_maps"]["count"], 2)
        self.mtl.unlink()
        issues = audit(self.path)["issues"]
        self.assertIn("missing_or_unreadable_libraries", issues)
        self.assertIn("unknown_material", issues)

    def test_bad_indices(self):
        bad = OBJ.replace("1/1/1 2/2/1 3/3/1", "0/4/1 2//1 3/3/-2")
        self.path.write_text(bad + "f -4/1/1 2/2 3/3/\n", encoding="utf-8")
        issues = audit(self.path)["issues"]
        self.assertEqual(issues["bad_vertex_index"]["count"], 2)
        for name in ("bad_uv_index", "bad_normal_index", "missing_uv", "bad_corner_syntax"):
            self.assertIn(name, issues)

    def test_no_faces_or_malformed_data(self):
        self.path.write_text("v NaN 2 3\n", encoding="utf-8")
        self.assertEqual(set(audit(self.path)["issues"]), {"bad_vertices", "no_faces", "no_library"})

    def test_outside_and_remote(self):
        secret = self.base / "outside.png"
        secret.write_bytes(b"Do not include")
        for ref in ("../../outside.png", "..\\..\\outside.png", "C:\\private\\outside.png",
                    "/tmp/outside.png", "//remote/share/image", "https://example.invalid/a.png"):
            self.mtl.write_text(f"newmtl Pale gray\nmap_Kd {ref}\n", encoding="utf-8")
            r = audit(self.path)
            self.assertIn("blocked_maps", r["issues"])
            self.assertEqual(r["maps"], {})
            self.assertNotIn(ref, str(r))
        self.path.write_text("mtllib ../outside.mtl\n", encoding="utf-8")
        self.assertIn("blocked_libraries", audit(self.path)["issues"])

    def test_output(self):
        dest = self.base / "audit.json"
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main([str(self.path), "--json", str(dest)]), 0)
            first = dest.read_bytes()
            self.assertEqual(json.loads(first)["status"], "checked")
            self.img.unlink()
            self.assertEqual(main([str(self.path), "--json", str(dest)]), 2)
            self.assertEqual(dest.read_bytes(), first)
            self.assertEqual(main([str(self.path), "--json", "-"]), 1)


if __name__ == "__main__":
    unittest.main()
