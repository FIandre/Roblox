"""Integration checks against the real read-only sources. Decisions use isolated temp folders."""
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import manage as m
import guard
import catalog

SHOT = m.ENGINE+"shots/F03.json"
SCRIPT = m.ENGINE+"src/review-fixture.js"
CUBE = "const example = new THREE.BoxGeometry(1,2,3)"


def request(tool, payload, session=None):
    return {"cwd":str(m.ROOT), "hook_event_name":"PreToolUse", "session_id":session,
            "tool_name":tool, "tool_input":payload}


def prompt(text, sid=None):
    return {"hook_event_name":"UserPromptSubmit","cwd":str(m.ROOT),"session_id":sid,"prompt":text}


def result(event):
    out=guard.run(event)
    assert "systemMessage" not in out, out
    return out.get("hookSpecificOutput",{})


def denial(event):
    data=result(event)
    if data.get("permissionDecision")=="deny":
        return data["permissionDecisionReason"]
    return ""


class Sources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=m.registry()

    def test_productions(self):
        a=m.resolve("Nixon",None,self.data)
        self.assertEqual(a["decision"], "HOLD")
        self.assertEqual({x["profile"] for x in a["candidates"]}, {"harbour","campus","red-tide"})
        for project,ext in [("harbour",".rbxm"),("campus",".glb"),("red-tide","cast/studio.json")]:
            r=m.resolve("Nixon",project,self.data)
            self.assertEqual(r["decision"],"REUSE")
            self.assertTrue(r["candidates"][0]["path"].endswith(ext))

    def test_names_and_variants(self):
        self.assertEqual(m.resolve("Bel","campus",self.data)["candidates"][0]["name"],"Christabel")
        for q in ("Pagoda","pagoda_interior.glb","pagoda_hall.glb","purple mechanical giraffe"):
            with self.subTest(q=q):
                self.assertEqual(m.resolve(q,"campus",self.data)["decision"],"HOLD")
        self.assertEqual(m.resolve("pagoda.glb","campus",self.data)["decision"],"REUSE")

    def test_vorath_cuts(self):
        self.assertEqual(m.resolve("Vorath","harbour",self.data)["decision"],"HOLD")
        for query,ext in [("M6",".blend"), ("Azhdaha","az.glb")]:
            row=m.resolve(query,"harbour",self.data)
            self.assertEqual(row["decision"],"REUSE")
            self.assertTrue(row["candidates"][0]["path"].endswith(ext))
        context=result(prompt("Use Vorath in Butterfly Sample"))["additionalContext"]
        self.assertIn("dragon/az.glb",context)
        self.assertNotIn("Full Moon.blend",context)

    def test_red_tide_handoff(self):
        kit=m.ROOT/"asset-manager"/"Butterfly Redo"
        manifest=json.loads((kit/"manifest.json").read_text(encoding="utf-8-sig"))
        files=manifest["files"]
        self.assertEqual(len({row["path"] for row in files}),98)
        for row in files:
            with self.subTest(source=row["path"]):
                src=(kit/row["path"]).resolve()
                self.assertTrue(src.is_relative_to(kit.resolve()))
                self.assertEqual(src.stat().st_size,row["bytes"])
                self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(),row["sha256"])
        note=(kit/"README.md").read_text(encoding="utf-8-sig")
        for link in re.findall(r"\]\(([^)]+)\)",note):
            if "://" not in link:
                path, _, fragment = link.partition("#")
                target = kit/unquote(path) if path else kit/"README.md"
                self.assertTrue(target.exists(),link)
                if fragment and target.suffix.lower()==".md":
                    headings=re.findall(r"^#{1,6}\s+(.+)$",target.read_text(encoding="utf-8-sig"),re.M)
                    self.assertIn(unquote(fragment), {m.norm(h).replace(" ", "-") for h in headings},link)

    def test_red_tide_sources(self):
        self.assertEqual(m.resolve("Vorath","red-tide",self.data)["candidates"][0]["path"],
                         "Butterfly - Red Tide/source/models/az.glb")
        for q in ["M6","butterfly","silver pendant"]:
            self.assertEqual(m.resolve(q,"red-tide",self.data)["decision"],"HOLD")
        for q in ["Girl","Nixon","James","Reinhart","Azhdaha","Classic Lantern"]:
            self.assertEqual(m.resolve(q,"red-tide",self.data)["decision"],"REUSE")
        context=result(prompt("Red Tide with Nixon and Vorath"))["additionalContext"]
        self.assertIn("Butterfly - Red Tide/source/models/az.glb",context)
        self.assertNotIn("Butterfly Sample/dragon/",context)
        def bind(ref):
            return request("Write",{"file_path":"Butterfly - Red Tide/js/example.js",
                                    "content":f'load("{ref}")'})
        self.assertIn("passed",result(bind("/source/models/az.glb"))["additionalContext"])
        self.assertTrue(denial(bind("../../Butterfly Sample/dragon/az.glb")))
        self.assertTrue(denial(bind("/source/models/unknown.glb")))

    def test_prompt_hints(self):
        self.assertEqual(result(prompt("Update the readme")), {})
        mixed=result(prompt("Show Nixon and the boat in harbour and campus"))["additionalContext"]
        for term in ("HOLD [harbour", "HOLD [campus", "Catamaran"):
            self.assertIn(term,mixed)
        known=result(prompt("Use Nixon at the dock in The Butterfly Effect"))["additionalContext"]
        self.assertIn("Nixon - UGC R6.rbxm",known)
        self.assertNotIn("nixon.glb",known)
        self.assertIn("compare ",known)
        self.assertIn("HOLD",result(prompt("Use the Pagoda in campus"))["additionalContext"])
        exact=result(prompt("Use pagoda.glb in campus"))["additionalContext"]
        self.assertIn("candidate [campus / approved] Pagoda",exact)
        self.assertNotIn("Pagoda Hall",exact)

    def test_genshin_leads_are_separate(self):
        result_row=m.resolve("Bamboo Outdoor Tea Table","campus",self.data,discover=True)
        self.assertEqual(result_row["decision"],"HOLD")
        ext=result_row["external"]
        self.assertEqual(ext["status"],"review-only")
        self.assertTrue(ext["listings"][0]["url"].endswith("/612947/"))
        self.assertTrue(all("url" not in r for r in result_row["candidates"]))
        self.assertNotIn("external",m.resolve("Nixon","harbour",self.data,discover=True))
        self.assertEqual(m.external_leads("unknown review fixture")["listings"],[])
        self.assertEqual(m.external_leads("stone lantern")["listings"][0]["file_count"],8)

    def test_genshin_keeps_local_source(self):
        for query,flag in [("Genshin Impact Azhdaha",False),("Azhdaha",True)]:
            r=m.resolve(query,"harbour",self.data,discover=True,genshin=flag)
            self.assertEqual(r["decision"],"REUSE")
            self.assertEqual(r["candidates"][0]["path"],"Butterfly Sample/dragon/az.glb")
            self.assertTrue(r["external"]["listings"][0]["url"].endswith("/519628/"))
        context=result(prompt("Find the stone lantern from Genshin Impact"))["additionalContext"]
        self.assertIn("Local collection for review",context)
        self.assertIn("Asset Library/Genshin Impact/Blender/Furniture/615915",context)
        self.assertIn("/615915/",context)
        self.assertNotIn("/615914/",context)
        self.assertIn("monetized videos",context)
        for query,preview in [("Geovishap","588322-Geovishap"),("Dvalin","328740-Dvalin"),
                              ("stool","612947-BambooOutdoorTeaTable2")]:
            note=result(prompt("Find the Genshin Impact "+query))["additionalContext"]
            self.assertIn("Previews/Variants/"+preview+".png",note)
            item,=m.resolve(query,None,self.data,discover=True)["library"]
            self.assertTrue(item["preview"].endswith(preview+".png"))
            self.assertEqual(item["matched_collection"],item["variants"][0]["collection"])
            self.assertEqual(item["fbx"][0],item["variants"][0]["fbx"])
            self.assertEqual(Path(item["fbx"][0]).stem,Path(item["dae"][0]).stem)

    def test_genshin_browse(self):
        all_rows=m.resolve("Genshin Impact",None,self.data,discover=True)
        self.assertEqual(all_rows["decision"],"HOLD")
        self.assertEqual(all_rows["candidates"],[])
        self.assertEqual(len(all_rows["external"]["listings"]),len(m.genshin_catalog()["listings"]))
        self.assertEqual(m.external_leads("606769")["listings"][0]["name"],"Cat")
        furniture=[r for r in m.genshin_catalog()["listings"] if r["section"]=="Furniture"]
        self.assertEqual(len(m.external_leads("Furniture")["listings"]),len(furniture))

    def test_genshin_local_discovery(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(m,"ROOT",Path(tmp).resolve()), \
                patch.object(m,"find_files",return_value=[]):
            folder=m.ROOT/m.GENSHIN_LIBRARY
            record=dict(id="606769", name="Cat", section="Animals", verified=True,
                        blend_sha256=hashlib.sha256(b"test").hexdigest(),
                        blend="Blender/Animals/606769 Cat.blend",preview="Previews/606769.png",
                        fbx=["Sources/Animals/606769/Cat/Cat.fbx"],dae=["../unrelated.dae"],
                        collections=["Cat"],warnings=["Check materials"])
            for name in [record["blend"],record["preview"],record["fbx"][0],"../unrelated.dae"]:
                p=folder/name
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes(b"test")
            (folder/"manifest.json").write_text(json.dumps({"assets":[record]}),encoding="utf8")
            row=m.resolve("kitten","campus",self.data,discover=True)
            self.assertEqual(row["decision"],"HOLD")
            item,=row["library"]
            self.assertEqual(item["status"],"review-only")
            self.assertTrue(item["verified"])
            self.assertEqual(item["dae"],[])
            self.assertEqual(item["preview"],(m.GENSHIN_LIBRARY/record["preview"]).as_posix())
            self.assertEqual(item["fbx"],[(m.GENSHIN_LIBRARY/record["fbx"][0]).as_posix()])
            self.assertNotIn("library",m.resolve("Cat","campus",self.data))
            (folder/record["blend"]).write_bytes(b"changed")
            self.assertFalse(m.resolve("Cat",None,self.data,discover=True)["library"][0]["verified"])
            (folder/record["blend"]).write_bytes(b"")
            item,=m.resolve("Cat",None,self.data,discover=True,genshin=True)["library"]
            self.assertFalse(item["verified"])
            self.assertIsNone(item["blend"])
            self.assertEqual(item["collections"],[])

    def test_complete_genshin_library(self):
        root=m.ROOT/m.GENSHIN_LIBRARY
        items=m.genshin_library(m.genshin_catalog()["listings"])
        self.assertEqual(len(items),15)
        self.assertEqual(sum(len(a["collections"]) for a in items),24)
        for item in items:
            with self.subTest(item=item["name"]):
                self.assertTrue(item["verified"] and item["intake"] and item["report"])
                self.assertEqual(item["collections"],[v["collection"] for v in item["variants"]])
                self.assertEqual(len(item["fbx"]),len(item["dae"]))
                self.assertTrue(all(v["preview"] for v in item["variants"]))
        guide=(root/"README.md").read_text(encoding="utf8")
        for url in re.findall(r"\]\(([^)]+)\)",guide):
            if "://" not in url:
                self.assertTrue((root/unquote(url)).exists(),url)
        html=(root/"index.html").read_text(encoding="utf8")
        data=json.loads(html.split('id="data" type="application/json">',1)[1].split('</script>',1)[0])
        self.assertEqual({x["collection"] for x in data},{c for a in items for c in a["collections"]})
        for v in data:
            for key in ("preview","blend","fbx","dae","report","source_dir"):
                self.assertTrue((root/v[key]).exists(),v[key])

    def test_public_listings(self):
        rows=m.genshin_catalog()["listings"]
        self.assertEqual(len({r["url"] for r in rows}),len(rows))
        for row in rows:
            self.assertRegex(row["url"],r"^https://models\.spriters-resource\.com/pc_computer/genshinimpact/asset/[0-9]+/$")
            self.assertTrue(row["submitter"] and row["formats"] and row["file_count"]>0)
            self.assertNotIn("path",row)

    def test_vault_guide(self):
        note=catalog.render(self.data)
        self.assertEqual((m.HOME/"3D source guide.md").read_text(encoding="utf8"),note)
        paths=set(re.findall(r"\]\(([^)]+)\)",note))
        self.assertGreater(len(paths),150)
        for path in paths:
            resolved=(m.HOME/unquote(path)).resolve()
            self.assertTrue(resolved.is_relative_to(m.ROOT) and resolved.is_file(),path)

    def test_missing_or_changed(self):
        row=m.resolve("Nixon","harbour",self.data)["candidates"][0]
        self.assertIn("Missing",m.assess(dict(row,preview="missing-for-test.png"),self.data))
        for path in (row["path"],next(p for p in row["companions"] if p.endswith("_diff.png"))):
            with patch.dict(m.baseline(),{path:"changed"}):
                self.assertIn("Changed",m.assess(row,self.data))

    def test_f03_and_runtime(self):
        scene=json.loads((m.ROOT/SHOT).read_text(encoding="utf-8-sig"))
        r=m.shot_check(m.shot_refs(scene),self.data,m.ROOT/m.ENGINE)
        self.assertEqual(len(r),6)
        self.assertTrue(all(item["decision"]=="REUSE" for item in r))
        r=m.shot_check(["assets/chars/nixon.glb"],self.data,m.ROOT/"missing-engine")
        self.assertEqual(r[0]["decision"],"HOLD")


class Guard(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.folder=Path(td.name)
        self.enterContext(patch.object(guard,"STATE",self.folder))

    def test_real_shot_change(self):
        def edit(bg):
            return request("Edit",{"file_path":SHOT,"old_string":'"chaoshi_interior"',
                                   "new_string":json.dumps(bg)})
        for bad in ("pagoda_interior","pagoda_hall","wrong-name"):
            self.assertTrue(denial(edit(bad)))
        self.assertIn("passed",result(edit("pagoda"))["additionalContext"])
        self.assertEqual(result(request("Edit",{"file_path":SHOT,"old_string":'"duration": 8.0333',
                                                "new_string":'"duration": 8.05'})),{})

    def test_code_and_duplicate_engine(self):
        def write(target):
            return request("Write", {"file_path":target,"content":'load("assets/chars/nixon.glb")'})
        self.assertIn("passed",result(write(SCRIPT))["additionalContext"])
        self.assertTrue(denial(write("Campus Animation/_Work/new_engine/src/x.js")))
        self.assertTrue(denial(write("Campus Animation/Roblox Asset Review/Film/new.js")))
        self.assertTrue(denial(request("apply_patch",{"input":
                        f"*** Begin Patch\n*** Add File: {SCRIPT}\n+{CUBE}\n*** End Patch"})))

    def test_sample_binding(self):
        def bind(ref):
            return request("Write",{"file_path":"Butterfly Sample/review-fixture.js",
                                    "content":f'load("./{ref}")'})
        self.assertIn("passed",result(bind("dragon/az.glb"))["additionalContext"])
        self.assertIn("passed",result(bind("cast/studio.json"))["additionalContext"])
        self.assertTrue(denial(bind("vorath/m6.json")))

    def test_live_and_sync(self):
        self.assertTrue(denial(request("mcp__blender__execute_blender_code",
                                        {"code":"bpy.ops.mesh.primitive_cube_add()"})))
        self.assertTrue(denial(request("mcp__Roblox_Studio__execute_luau",
                                        {"code":'local p=Instance.new("Part")'})))
        self.assertEqual(result(request("mcp__blender__execute_blender_code",
                                        {"code":"print(bpy.context.scene.name)"})),{})
        msg=denial(request("Bash",{"command":"python -I -B -X utf8 tools/sync_engine_assets.py"},"test"))
        self.assertIn("unsafe-sync",msg)
        self.assertNotIn("Approve asset",msg)
        self.assertEqual(list(self.folder.iterdir()),[])

    def test_scope_expiry_and_privacy(self):
        event=request("Write",{"file_path":SCRIPT,"content":CUBE+'; load("unknown.glb")'},"test-only")
        msg=denial(event)
        self.assertEqual(msg.count("Approve asset "),1)
        key=re.search("Approve asset ([a-f0-9]{10})",msg)[1]
        token=f"Approve asset {key}"
        full=token+" | private sample style"
        for text,sid in [(token,"test-only"),(token+" | <reference>","test-only"),
                         (full,"other"),("example "+full,"test-only")]:
            result(prompt(text,sid))
            self.assertTrue(denial(event))
        result(prompt(full,"test-only"))
        self.assertFalse(denial(event))
        self.assertTrue(denial(dict(event,session_id="different")))
        self.assertTrue(denial(request("Write",{"file_path":SCRIPT,"content":CUBE+" "},"test-only")))
        metadata=(self.folder/(key+".json")).read_text(encoding="utf8")
        for secret in ("private sample style","test-only","BoxGeometry","unknown.glb"):
            self.assertNotIn(secret,metadata)
        with patch.object(guard.time,"time",return_value=json.loads(metadata)["time"]+guard.WINDOW+5):
            self.assertTrue(denial(event))

    def test_rejection(self):
        event=request("Write",{"file_path":"fixture.blend","content":"test"},"fixture")
        key=re.search("Approve asset ([a-f0-9]{10})",denial(event))[1]
        result(prompt("Reject asset "+key,"fixture"))
        self.assertIn("declined",denial(event))


class Hosts(unittest.TestCase):
    def test_map_roles_stay_separate(self):
        agent = tomllib.loads((m.ROOT / ".codex/agents/world-builder.toml").read_text(encoding="utf8"))
        self.assertEqual(agent["name"], "world-builder")
        self.assertTrue((m.ROOT / ".claude/agents/world-builder.md").is_file())
        item = result(prompt("Find the scenery in this map walkthrough"))["additionalContext"]
        self.assertIn("world-builder", item)
        self.assertIn("asset-manager", item)
        self.assertNotIn("world-builder", result(prompt("Find the stone lantern"))["additionalContext"])
        def start(role):
            return result(dict(cwd=str(m.ROOT), hook_event_name="SubagentStart",
                               agent_type=role))["additionalContext"]
        self.assertIn("coordinator", start("world-builder"))
        self.assertIn("without building or delegating", start("asset-manager"))

    def test_installed_commands(self):
        agent=tomllib.loads((m.ROOT/".codex/agents/asset-manager.toml").read_text(encoding="utf8"))
        self.assertEqual(agent["name"],"asset-manager")
        self.assertTrue((m.ROOT/".claude/agents/asset-manager.md").is_file())
        for f in [".codex/hooks.json",".claude/settings.json"]:
            hooks=json.loads((m.ROOT/f).read_text(encoding="utf-8-sig"))["hooks"]
            for e in [prompt("Use Nixon on the dock for The Butterfly Effect"),
                      {"hook_event_name":"SubagentStart","cwd":str(m.ROOT)},
                      request("Bash",{"command":"Set-Content dummy.glb x"})]:
                name=e["hook_event_name"]
                handlers=[h for group in hooks[name]
                          if re.search(group.get("matcher",""),e.get("tool_name",""))
                          for h in group["hooks"] if "asset-manager/guard.py" in h["command"]]
                self.assertEqual(len(handlers),1)
                args=shlex.split(handlers[0]["command"])
                # Only launch this test's Python and the local guard, never arbitrary config commands.
                self.assertEqual(Path(args[0]).resolve(), Path(sys.executable).resolve())
                self.assertEqual(args[1:-1],["-I","-B","-X","utf8"])
                self.assertEqual(Path(args[-1]).resolve(),m.HOME/"guard.py")
                r=subprocess.run(args,input=json.dumps(e),text=True,encoding="utf8",
                                 capture_output=True,timeout=10,check=True)
                out=json.loads(r.stdout)["hookSpecificOutput"]
                self.assertEqual(out["hookEventName"],name)
                if name=="PreToolUse":
                    self.assertEqual(out["permissionDecision"],"deny")
                else:
                    self.assertIn("asset-manager",out["additionalContext"])


if __name__=="__main__":
    unittest.main()
