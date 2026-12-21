"""Classifier regressions. Run python -I -B asset-manager/test_changes.py.

Tool requests are inert test data. Only temporary .py and .json fixtures are written.
"""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from changes import changes


class ChangeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name).resolve()
        cls.shot = "Campus Animation/_Packages/jr_studio/engine/shots/S01.json"
        cls.data = {"background": {"slug": "pagoda"}, "cast": [{"id": "nixon"}],
                    "props": [{"id": "book", "glb": "assets/props/book.glb"}],
                    "camera": {"zoom": 23}}
        path = cls.root / cls.shot
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(cls.data, indent=2), encoding="utf-8")
        (cls.root / "main.py").write_text("import bpy\nbpy.ops.mesh.primitive_cube_add()\n",
                                          encoding="utf-8")

    def check(self, tool, payload, kind=None, refs=None):
        event = {"tool_name": tool, "tool_input": payload, "cwd": str(self.root)}
        result = changes(event, self.root)
        if kind is None:
            self.assertEqual(result, [])
            return
        matches = [row for row in result if row["kind"] == kind]
        self.assertTrue(matches, f"Missing {kind} in {result!r}")
        for row in matches:
            self.assertTrue(row["target"])
            self.assertTrue(row["detail"])
            self.assertIsInstance(row["refs"], list)
        if refs is not None:
            self.assertEqual([ref for row in matches for ref in row["refs"]], refs)

    def test_safe_shell(self):
        for command in (
            'Get-Content main.py', 'rg "new THREE.BoxGeometry(1)" main.js',
            'Get-Content "path/tools/sync_engine_assets.py"', 'Get-Content sync_engine_assets.py',
            'git status', 'Get-ChildItem "assets/chars/*.glb"', 'rg primitive_cube_add main.py',
            'python -c \'print(open("x.obj", "r").read())\'', 'python -c \'print("x.obj")\'',
            r'.\AssetTools.ps1 audit --input "character.fbx" --report on.json',
            r'.\AssetTools.ps1 guides --input model.blend --out new',
            'blender --background --python main.py -- --help',
            'blender --background --python scripts/retopo.py -- --help',
            'python -c "import bpy; bpy.ops.wm.open_mainfile(filepath=\'x.blend\')"',
            '& $py script.py --help', 'node -e "console.log(\'new THREE.BoxGeometry(\')"',
        ):
            with self.subTest(command=command):
                self.check("Bash", {"command": command})

    def test_bulk_sync(self):
        for command in (
            'python "path/tools/sync_engine_assets.py"', 'python sync_engine_assets.py',
            '& $py -I "path/tools/sync_engine_assets.py"', 'python C:/jr/tools/sync_engine_assets.py',
            '& $py "C:/path with spaces/tools/sync_engine_assets.py"',
            '& "C:/Program Files/Python/python.exe" -I "C:/path with spaces/tools/sync_engine_assets.py"',
            'python -I -B -X utf8 tools/sync_engine_assets.py',
        ):
            with self.subTest(command=command):
                self.check("exec_command", {"cmd": command}, "unsafe-sync")

    def test_shell_model_writes(self):
        for command in (
            'Copy-Item -LiteralPath "a.glb" -Destination "b.glb"',
            'Copy-Item foo.glb -Destination .', 'echo foo > dummy.obj',
            'python -c \'open("x.obj", "wb").write(b"foo")\'',
        ):
            with self.subTest(command=command):
                self.check("Bash", {"command": command}, "model-write")

    def test_shell_generation(self):
        for command in (
            'python -c "import bpy; bpy.ops.mesh.primitive_cube_add()"',
            'node -e "new THREE.BoxGeometry(1)"', 'blender -b --python "main.py"',
            'Set-Content model.js "const a = new THREE.BoxGeometry(1)"',
            'cat > model.js <<EOF\nconst a = new T.BoxGeometry(5)\nEOF',
        ):
            with self.subTest(command=command):
                self.check("Bash", {"command": command}, "geometry")

    def test_wrapped_requests(self):
        self.check("functions.exec", {
            "input": 'await tools.mcp__blender__execute_blender_code({code:"bpy.ops.mesh.primitive_cube_add()"})'
        }, "geometry")
        self.check("functions.exec", {
            "input": 'await tools.exec_command({cmd:"Set-Content file.glb x"})'
        }, "model-write")

    def test_live_tools(self):
        blender = "mcp__blender__execute_blender_code"
        self.check(blender, {"code": "bpy.ops.mesh.primitive_cube_add()"}, "geometry")
        self.check(blender, {"code": 'bpy.ops.import_scene.fbx(filepath="actor.fbx")'})
        self.check(blender, {"code": "bpy.ops.object.camera_add()"})
        self.check("mcp__Roblox_Studio__execute_luau", {"code": 'local x=Instance.new("Part")'}, "geometry")

    def test_protected_files(self):
        for target in ("generated.rbxm", "Campus Animation/Roblox Asset Review/Film/pier/14569360395.json",
                       "assets/faces/smile.png", "Campus Animation/_Packages/jr_studio/engine/assets/faces/kits/nixon/grin.png"):
            with self.subTest(target=target):
                self.check("Write", {"file_path": target, "content": "{}"}, "model-write")

    def test_scene_code(self):
        for name in ("notes.md", "tests/addon.js", "asset-manager/tool.py"):
            with self.subTest(name=name):
                self.check("Write", {"file_path": name, "content": "new THREE.BoxGeometry(1)"})
        self.check("Write", {"file_path": "addon.js", "content": "new T.BoxGeometry(1)"}, "geometry")
        self.check("Write", {"file_path": "addon.js", "content": "new THREE.PerspectiveCamera(1)"})
        self.check("Write", {"file_path": "addon.js", "content": 'fetch("models/hero.glb")'},
                   "source", ["models/hero.glb"])

    def test_whole_shot(self):
        def replace(**kwargs):
            return {"file_path": self.shot, "content": json.dumps({**self.data, **kwargs})}
        self.check("Write", replace(camera={"zoom": 45}))
        self.check("Write", replace(cast=[{"id": "joe"}]), "shot", ["assets/chars/joe.glb"])
        self.check("Write", replace(props=[{"id": "light", "builtin": "desk_lamp"}]),
                   "shot", ["builtin/desk_lamp"])

    def test_shot_edits(self):
        for old, new, expected in (
            ("nixon", "james", "assets/chars/james.glb"), ("23", "4", None),
            ("pagoda", "campus", "assets/backgrounds/campus.glb"),
            ("book.glb", "lamp.glb", "assets/props/lamp.glb"),
        ):
            with self.subTest(old=old):
                self.check("Edit", {"file_path": self.shot, "old_string": old, "new_string": new},
                           "shot" if expected else None, [expected] if expected else None)
        self.check("MultiEdit", {"file_path": self.shot, "edits": [
            {"old_string": "23", "new_string": "45"},
            {"old_string": "nixon", "new_string": "james"},
        ]}, "shot", ["assets/chars/james.glb"])

    def test_patch_deltas(self):
        for path, old, new, kind in (
            (self.shot, '      "id": "nixon"', '      "id": "james"', "shot"),
            (self.shot, '    "zoom": 23', '    "zoom": 54', None),
            ("src/scene.js", "foo()", "new T.SphereGeometry(2)", "geometry"),
            ("src/scene.js", "new T.SphereGeometry(2)", "bar()", None),
        ):
            with self.subTest(path=path, new=new):
                patch = f"*** Begin Patch\n*** Update File: {path}\n@@\n-{old}\n+{new}\n*** End Patch"
                self.check("apply_patch", {"input": patch}, kind)


if __name__ == "__main__":
    unittest.main()
