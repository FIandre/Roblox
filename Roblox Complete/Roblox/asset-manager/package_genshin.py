"""Publish downloaded listings as self-contained Blender collections.

From the Roblox workspace use Blender 4.2 with
--background --factory-startup --disable-autoexec --python-exit-code 1
--python asset-manager/package_genshin.py -- [606769 ...]
No IDs means every fully staged listing. Reruns skip unchanged assets.
"""
from pathlib import Path
from types import SimpleNamespace
import hashlib
import json
import os
import re
import runpy
import sys
import traceback
import bpy
import numpy as np
from mathutils import Vector

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent / "Asset Library" / "Genshin Impact"
BLENDS = ROOT / "Blender"
REPORTS = ROOT / "Reports"
CATS = BLENDS / "blender_assets.cats.txt"
BOOK = json.loads((BASE / "genshin.json").read_text("utf-8-sig"))
lib = SimpleNamespace(**runpy.run_path(str(BASE.parent / "blender-asset-library/scripts/library.py")))
audit = SimpleNamespace(**runpy.run_path(str(BASE.parent / "game-asset-workflow/scripts/audit.py")))


def rel(f):
    return f.relative_to(ROOT).as_posix()


def digest(f):
    with f.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def safe(name):
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", name).strip(" .")


def inspect(c):
    meshes = {}
    for obj in sorted(c.all_objects, key=lambda o:o.name):
        if obj.type != "MESH":
            continue
        mesh = obj.data
        xyz = audit.read(mesh.vertices, "co", 3, np.float32)
        tri = audit.read(mesh.loop_triangles, "vertices", 3)
        lib.require(np.isfinite(xyz).all(), "Nonfinite coordinates on " + obj.name)
        meshes[obj.name] = dict(
            geometry=audit.fingerprint(xyz, tri), vertices=len(xyz), triangles=len(tri),
            uv={l.name:audit.fingerprint(audit.read(l.data, "uv", 2, np.float32)) for l in mesh.uv_layers},
            materials=[s.material.name if s.material else None for s in obj.material_slots],
            vertex_groups=len(obj.vertex_groups), shape_keys=len(mesh.shape_keys.key_blocks) if mesh.shape_keys else 0,
            hidden=obj.hide_render and obj.hide_viewport)
    lib.require(meshes, "No meshes in " + c.name)
    return dict(**lib.stats(c, "collection"), geometry=meshes,
                triangles=sum(o["triangles"] for o in meshes.values()),
                visible_triangles=sum(o["triangles"] for o in meshes.values() if not o["hidden"]))


def preserve_variants(c):
    """Hide only explicitly named UV copies with matching surface and transform."""
    rows = inspect(c)["geometry"]
    hidden = []
    for name, details in rows.items():
        alt = re.fullmatch(r"(.+)_UV[1-9]\d*(?:\.\d{3})?",name,flags=re.I)
        if not alt:
            continue
        choices = [key for key in rows if re.sub(r"\.\d{3}$","",key) == alt.group(1)]
        if len(choices)!=1:
            continue
        parent = choices[0]
        obj, orig = c.all_objects[name], c.all_objects[parent]
        if (rows[parent]["geometry"] == details["geometry"] and
                np.array_equal(obj.matrix_world, orig.matrix_world) and
                obj.parent == orig.parent and rows[parent]["uv"] and details["uv"]):
            obj.hide_render = obj.hide_viewport = True
            hidden.append(name)
    return hidden


def deformation(c):
    """Check one weighted vertex per armature on the disposable appended copy."""
    checks = []
    for rig in (ob for ob in c.all_objects if ob.type == "ARMATURE"):
        result = {"armature":rig.name, "moved":False}
        checks.append(result)
        for obj in c.all_objects:
            if obj.type != "MESH" or obj.hide_viewport or obj.find_armature() != rig:
                continue
            vertex = next((v for v in obj.data.vertices if v.groups), None)
            if vertex is None:
                continue
            index = max(vertex.groups, key=lambda w:w.weight).group
            bone = rig.pose.bones.get(obj.vertex_groups[index].name)
            if bone is None:
                continue
            def point():
                graph = bpy.context.evaluated_depsgraph_get()
                return obj.evaluated_get(graph).data.vertices[vertex.index].co.copy()
            rest, old = point(), bone.location.copy()
            try:
                bone.location.x += 0.1
                moved = (point() - rest).length
            finally:
                bone.location = old
            result.update(bone=bone.name, mesh=obj.name, vertex=vertex.index,
                          moved=moved > 1e-8, restored=(point()-rest).length < 1e-5)
            if result["moved"]:
                break
    return checks


def validate(path, report):
    lib.open_blend(path)
    lib.require(report["collections"][0] in bpy.context.scene.collection.children, "Default asset is missing on open")
    for name in report["collections"]:
        c = bpy.data.collections[name]
        lib.require(c.asset_data and c.asset_data.catalog_id == report["catalog_id"], "Missing catalog metadata")
        lib.require(c.asset_data.author == report["author"], "Missing attribution")
        lib.require(set(report["tags"]) <= {t.name for t in c.asset_data.tags}, "Missing search tags")
        lib.require(inspect(c) == report["stats"][name], "Reopen changed original geometry, UVs or rig")
        if name in report["previews"]:
            lib.require(c.preview and min(c.preview.image_size) > 0, "Preview lost on reopen")
    report["packed_images"] = lib.validate_dependencies(False)["packed"]
    lib.require(report["packed_images"] == len(report["image_sources"]), "Texture count changed")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(path), link=False, assets_only=True) as (source, to):
        lib.require(set(source.collections) == set(report["collections"]), "Asset Browser collections mismatch")
        to.collections = list(source.collections)
    for c in to.collections:
        bpy.context.scene.collection.children.link(c)
    bpy.context.view_layer.update()
    for c in to.collections:
        lib.require(inspect(c) == report["stats"][c.name], "Append changed original geometry, UVs or rig")
        for check in deformation(c):
            report["rig_checks"].append(check)
            if not (check["moved"] and check.get("restored")):
                report["warnings"].append("Check deformation manually for " + check["armature"])
    # Append records a source-library handle in the test session even when every data-block is local.
    lib.require(not any(x.library for x in bpy.data.user_map()), "Append left linked data")
    check = lib.images(False)
    lib.require(check["packed"] == report["packed_images"] and not any(check[k] for k in ("missing", "unpacked", "linked")),
                "Append changed packed images: "+str(check))


def frame_main(collection):
    """Store a useful initial view while leaving the original placement untouched."""
    points = np.array([tuple(o.matrix_world @ Vector(p)) for o in collection.all_objects
                       if o.type=="MESH" and not o.hide_viewport for p in o.bound_box])
    lo, hi = points.min(axis=0), points.max(axis=0)
    center, diameter = (lo+hi) / 2, float(np.linalg.norm(hi-lo))
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            view=area.spaces.active
            view.region_3d.view_location = center
            view.region_3d.view_distance = max(0.05, diameter*1.3)
            view.clip_end = max(view.clip_end, diameter*5)
            view.clip_start = min(view.clip_start, max(0.0001, diameter/1000))
            view.shading.color_type = 'TEXTURE'
            view.overlay.show_overlays = False
    bpy.ops.object.select_all(action='DESELECT')
    return {"min":lo.tolist(), "max":hi.tolist()}


def package(row, uid, source, files):
    section, name = row["section"], row["name"]
    out = BLENDS / section / f"{uid} {safe(name)}.blend"
    info = REPORTS / f"{uid}.json"
    models = sorted((f for f in files if f.suffix.lower()==".fbx"), key=lambda f:(len(f.parts),f.as_posix()))
    lib.require(models, "No FBX")
    previews = [ROOT / "Previews" / f"{uid}.png"] + [ROOT / "Previews" / "Variants" / f"{uid}-{f.stem}.png" for f in models[1:]]
    version = {rel(f):digest(f) for f in files}
    for preview in previews:
        if preview.is_file():
            version[rel(preview)] = digest(preview)
    category = "Genshin Impact/" + section
    cat_id, original, extra = lib.catalog_entry(CATS, category)
    if out.exists():
        before = json.loads(info.read_text("utf-8"))
        lib.require(before["blend_sha256"] == digest(out) and before["verified"], "Output edited, keep it intact")
        if (version == before.get("inputs") and before["catalog_id"] == cat_id and
                before.get("pipeline") == digest(Path(__file__))):
            print("UNCHANGED",uid)
            return
    report = dict(id=uid, name=name, blend=rel(out), collections=[], verified=False,
                  catalog=category, catalog_id=cat_id, warnings=[], source=row["url"], terms=BOOK["terms"],
                  author=f'{row["submitter"]} (uploader) | The Models Resource',
                  tags=["Genshin Impact", section, uid, "The Models Resource", *row["aliases"]],
                  inputs=version, models={}, previews={}, image_sources={}, stats={},
                  hidden_uv_copies=[], hidden_proxies=[], rig_checks=[], blender=bpy.app.version_string, pipeline=digest(Path(__file__)))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.context.scene.collection
    for index, f in enumerate(models):
        current = set(bpy.data.objects)
        result = bpy.ops.import_scene.fbx(filepath=str(f), use_image_search=False)
        lib.require("FINISHED" in result, "Unable to import " + rel(f))
        bpy.context.view_layer.update()
        alias = re.sub(r'([a-z])([A-Z])', r'\1 \2', f.stem)
        title = name if not index else f"{name} - {alias}"
        if uid=="612947":
            title = [name, f"{name} - Stool", f"{name} - Teapot and cups"][index]
        c = bpy.data.collections.new(title[:62])
        for ob in sorted(set(bpy.data.objects)-current, key=lambda o:o.name):
            c.objects.link(ob)
            for user in list(ob.users_collection):
                if user != c:
                    user.objects.unlink(ob)
        root.children.link(c)
        bpy.context.view_layer.update()
        report["hidden_uv_copies"].extend(preserve_variants(c))
        if section == "Points of Interest":
            # Visibility changes invalidate Blender's live collection iterator.
            for ob in list(c.all_objects):
                if ob.type == "MESH" and re.search(r"_(ShadowMesh|Ocl)(?:$|\.)",ob.name,re.I):
                    ob.hide_render = ob.hide_viewport = True
                    report["hidden_proxies"].append(ob.name)
        preview = previews[index]
        meta = SimpleNamespace(kind="collection", author=report["author"], tags=report["tags"],
            description=f'Genshin Impact | {section} | {uid}. Uploaded by {row["submitter"]}. Non-commercial study. {row["url"]}',
            preview=preview if rel(preview) in version else None)
        lib.mark(c, meta, cat_id)
        if meta.preview:
            report["previews"][c.name] = rel(preview)
        c["source_page"] = row["url"]
        c["source_file"] = rel(f)
        c["usage_terms"] = BOOK["terms"]
        report["collections"].append(c.name)
        report["models"][c.name] = rel(f)
        report["stats"][c.name] = inspect(c)
        if index:
            root.children.unlink(c)
        c.use_fake_user=True
    if report["hidden_uv_copies"]:
        report["warnings"].append("Coincident alternate UV meshes retained with viewport and render visibility off. See hidden_uv_copies.")
    if report["hidden_proxies"]:
        report["warnings"].append("Shadow and occlusion proxies retained with viewport and render visibility off. See hidden_proxies.")
    for image in bpy.data.images:
        if image.source != "FILE" or not image.users:
            continue
        path = Path(bpy.path.abspath(image.filepath)).resolve()
        lib.require(path.is_relative_to(source) and path.is_file(), "Unexpected image source " + str(path))
        report["image_sources"][image.name] = rel(path)
    if not report["image_sources"]:
        report["warnings"].append("No image references imported from the FBX. Inspect source materials before use.")
    report["unique_png_files"] = len(set(report["image_sources"].values()))
    lib.validate_dependencies(True)
    bpy.context.view_layer.update()
    report["bounds"]=frame_main(bpy.data.collections[report["collections"][0]])
    bpy.context.preferences.filepaths.save_version=0
    out.parent.mkdir(exist_ok=True, parents=True)
    with lib.temporary_blend(out.parent) as staged:
        bpy.ops.wm.save_as_mainfile(filepath=str(staged), copy=True, compress=True, relative_remap=True, check_existing=False)
        validate(staged, report)
        report["blend_sha256"] = digest(staged)
        report["verified"] = True
        lib.commit_catalog(CATS, original, extra)
        os.replace(staged, out)
    info.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print("VERIFIED", uid, name, "collections", len(models), "packed images", report["packed_images"], report["warnings"], flush=True)


def main():
    args = sys.argv[1:sys.argv.index("--")]
    lib.require(bpy.app.background and "--factory-startup" in args and "--disable-autoexec" in args,
                "Use a fresh background process with factory settings and scripting disabled")
    ids = set(sys.argv[sys.argv.index("--")+1:])
    BLENDS.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    failures = []
    for row in BOOK["listings"]:
        uid = row["url"].strip("/").split("/")[-1]
        if ids and uid not in ids:
            continue
        source = ROOT / "Sources" / row["section"] / uid
        files = sorted(f for f in source.rglob("*") if f.is_file())
        if len(files) != row["file_count"]:
            if ids:
                failures.append(uid)
            print("PENDING",uid,len(files),row["file_count"])
            continue
        try:
            package(row, uid, source, files)
        except Exception:
            traceback.print_exc()
            failures.append(uid)
    if failures:
        raise RuntimeError("Failed listings " + ", ".join(failures))


if __name__ == "__main__":
    main()
