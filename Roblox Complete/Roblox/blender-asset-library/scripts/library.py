"""Publish a single reusable asset from a separate, headless Blender process."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import uuid

import bpy


KINDS = {"collection": "collections", "object": "objects", "material": "materials", "world": "worlds"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--library", type=Path, required=True)
    parser.add_argument("--name", required=True, help="Asset name and output file stem")
    parser.add_argument("--catalog", required=True, help="Slash-separated catalog path")
    parser.add_argument("--tags", nargs="+", default=[])
    parser.add_argument("--author", default="")
    parser.add_argument("--description", default="")
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--kind", choices=KINDS, default="collection")
    parser.add_argument("--select", help="Exact source data-block name in a .blend")
    a = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    a.source = a.source.expanduser().resolve(strict=True)
    a.library = a.library.expanduser().resolve()
    require(a.source.is_file() and a.source.suffix.lower() in {".blend", ".fbx", ".dae", ".gltf", ".glb"},
            "Supply a .blend, .fbx, .dae, .gltf or .glb file.")
    require(a.source.suffix.lower() == ".blend" or (a.kind == "collection" and a.select is None),
            "Select named data-blocks only from a .blend.")
    require(a.kind == "collection" or a.select, "Provide --select for a named material, object or world.")
    require(a.name.strip() and a.name == a.name.strip() and not a.name.endswith(".")
            and not re.search(r'[<>:"/\\|?*\x00-\x1f]', a.name)
            and not re.fullmatch(r"(CON|PRN|AUX|NUL|COM\d|LPT\d)(\..*)?", a.name, re.I),
            "Use a valid single file stem for --name.")
    require(all(p and p == p.strip() and p not in (".", "..") for p in a.catalog.split("/"))
            and not re.search(r"[:\\\x00-\x1f]", a.catalog), "Use a catalog path like Characters/Creatures.")
    a.tags = list(dict.fromkeys(tag.strip() for tag in a.tags))
    require(all(x and len(x.encode("utf8")) <= 63 for x in [a.name, *a.tags]),
            "Names and tags must be non-empty and at most 63 UTF-8 bytes.")
    if a.preview:
        a.preview = a.preview.expanduser().resolve(strict=True)
        require(a.preview.is_file() and a.preview.suffix.lower() in {".jpg", ".jpeg", ".png"},
                "Use a PNG or JPEG as the preview.")
    return a


def catalog_entry(path, name):
    """Preserve comments, order, display names and existing catalog identifiers."""
    require(not path.is_symlink(), "Use a regular catalog file.")
    original = path.read_bytes() if path.exists() else None
    data = original or b""
    rows = [line.strip() for line in data.decode("utf-8-sig").splitlines()
            if line.strip() and not line.lstrip().startswith("#")]
    has_header = bool(rows)
    if has_header:
        require(rows.pop(0) == "VERSION 1", "Expected a Blender VERSION 1 catalog.")
    paths, ids = {}, {}
    for row in rows:
        uid, key, _ = row.split(":", 2)
        uid = str(uuid.UUID(uid))
        require(uid != str(uuid.UUID(int=0)) and key and key not in paths and uid not in ids,
                f"Resolve duplicate or invalid catalog entries first in {path}.")
        paths[key], ids[uid] = uid, key
    if name in paths:
        return paths[name], original, b""
    uid = str(uuid.uuid4())
    newline = b"\r\n" if b"\r\n" in data else b"\n"
    extra = newline if data and not data.endswith(b"\n") else b""
    if not has_header:
        extra += b"VERSION 1" + newline
    extra += f"{uid}:{name}:{name.replace('/', '-')}".encode("utf8") + newline
    return uid, original, extra


def commit_catalog(path, original, extra):
    if original is None:
        with path.open("xb") as handle:
            handle.write(extra)
        return
    with path.open("r+b" if extra else "rb") as handle:
        require(handle.read() == original, "Catalog changed during export. Retry with the updated catalog.")
        if extra:
            handle.write(extra)


def open_blend(path):
    result = bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    require("FINISHED" in result, f"Cannot reopen {path}")


def load_asset(a):
    ext = a.source.suffix.lower()
    source = str(a.source)
    if ext == ".blend":
        open_blend(a.source)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if ext == ".fbx":
            result = bpy.ops.import_scene.fbx(filepath=source, use_image_search=False)
        elif ext == ".dae":
            result = bpy.ops.wm.collada_import(filepath=source)
        else:
            result = bpy.ops.import_scene.gltf(filepath=source, import_pack_images=True)
        require("FINISHED" in result, "Blender could not import the supplied model.")
    blocks = getattr(bpy.data, KINDS[a.kind])
    if a.select:
        item = blocks.get(a.select)
        require(item is not None, f"No {a.kind} named {a.select!r} in {source}.")
    else:
        root = bpy.context.scene.collection
        require(len(root.all_objects), "The imported scene is empty.")
        item = bpy.data.collections.new(a.name)
        for obj in root.objects:
            item.objects.link(obj)
        for child in root.children:
            item.children.link(child)
    require(not item.library, "Choose a local data-block. Make linked dependencies local in a working copy first.")
    require(blocks.get(a.name) in (None, item),
            f"A {a.kind} named {a.name!r} already exists in the source. Select it or choose a different --name.")
    item.name = a.name
    return item


def stats(item, kind):
    if kind == "collection":
        objects = list(item.all_objects)
    elif kind == "object":
        objects = [item]
    else:
        return {}
    return {
        "objects": len(objects),
        "meshes": sum(obj.type == "MESH" for obj in objects),
        "bones": sum(len(obj.data.bones) for obj in objects if obj.type == "ARMATURE"),
        "skinned": sum(obj.type == "MESH" and bool(obj.find_armature()) for obj in objects),
        "parent_links": sum(bool(obj.parent) for obj in objects),
    }


def mark(item, a, uid):
    item.asset_mark()
    meta = item.asset_data
    require(meta is not None, f"Cannot mark {a.kind} as an asset.")
    meta.catalog_id = uid
    if a.author:
        meta.author = a.author
    if a.description:
        meta.description = a.description
    existing = {tag.name for tag in meta.tags}
    for tag in a.tags:
        if tag not in existing:
            meta.tags.new(tag)
    if a.preview:
        with bpy.context.temp_override(id=item):
            result = bpy.ops.ed.lib_id_load_custom_preview(filepath=str(a.preview))
        require("FINISHED" in result, "Unable to assign the supplied preview.")


def images(pack=False):
    report = {"packed": 0, "missing": [], "linked": [], "unpacked": []}
    for img in bpy.data.images:
        if img.source not in {"FILE", "TILED", "MOVIE", "SEQUENCE"}:
            continue
        if img.library:
            report["linked"].append(img.name)
            continue
        if not img.packed_files and pack and img.source in {"FILE", "TILED"}:
            try:
                img.pack()
            except RuntimeError:
                pass
        if img.packed_files:
            report["packed"] += 1
        else:
            path = bpy.path.abspath(img.filepath, library=img.library)
            status = "unpacked" if Path(path).is_file() else "missing"
            report[status].append({"name": img.name, "path": path})
    return report


def validate_dependencies(pack):
    report = images(pack)
    report["linked_libraries"] = [lib.filepath for lib in bpy.data.libraries]
    require(not any(report[key] for key in ("missing", "linked", "unpacked", "linked_libraries")),
            "Resolve external dependencies before publishing. " + json.dumps(report, ensure_ascii=True))
    return report


def write_verified(a, uid, staging, target):
    item = load_asset(a)
    expected = stats(item, a.kind)
    mark(item, a, uid)
    # Isolate this asset and its dependencies before packing. Unrelated scene images stay out.
    bpy.data.libraries.write(str(staging), {item}, path_remap="ABSOLUTE", fake_user=True)
    open_blend(staging)
    item = getattr(bpy.data, KINDS[a.kind])[a.name]
    validate_dependencies(pack=True)
    for block in bpy.data.user_map():
        if block != item and block.asset_data and not block.library:
            block.asset_clear()
    # Include a clean scene so opening a collection library directly also shows the model.
    scene = bpy.data.scenes.new("Asset")
    if a.kind == "collection":
        scene.collection.children.link(item)
    elif a.kind == "object":
        scene.collection.objects.link(item)
    elif a.kind == "world":
        scene.world = item
    bpy.data.libraries.write(str(target), {item, scene}, path_remap="RELATIVE_ALL", fake_user=True)
    open_blend(target)
    item = getattr(bpy.data, KINDS[a.kind])[a.name]
    meta = item.asset_data
    require(meta and meta.catalog_id == uid, "Catalog membership did not survive reopening.")
    tags = [tag.name for tag in meta.tags]
    require(set(a.tags).issubset(tags) and (not a.author or a.author == meta.author)
            and (not a.description or a.description == meta.description), "Asset metadata did not round-trip.")
    require(expected == stats(item, a.kind), "Object or rig counts changed after saving.")
    preview = list(item.preview.image_size) if item.preview else [0, 0]
    require(not a.preview or min(preview) > 0, "Preview did not survive reopening.")
    return {"name": item.name, "kind": a.kind, "catalog": a.catalog, "uuid": uid,
            "tags": tags, "preview": preview, **expected, "images": validate_dependencies(False)}


@contextmanager
def temporary_blend(root):
    # Use the final directory so remapped image paths remain valid after publishing.
    fd, name = tempfile.mkstemp(dir=root, prefix=".asset-", suffix=".blend")
    os.close(fd)
    path = Path(name)
    try:
        yield path
    finally:
        path.unlink(missing_ok=True)


def main():
    require(bpy.app.background and "--" in sys.argv and "--disable-autoexec" in sys.argv[:sys.argv.index("--")],
            "Run a fresh background Blender process with --disable-autoexec.")
    a = arguments()
    a.library.mkdir(parents=True, exist_ok=True)
    out = a.library / (a.name + ".blend")
    cats = a.library / "blender_assets.cats.txt"
    lock = a.library / ".asset-publish.lock"
    lock.mkdir()
    try:
        require(not out.exists() and not out.is_symlink(), f"Output exists. Choose a new --name for {out}.")
        uid, original, extra = catalog_entry(cats, a.catalog)
        with temporary_blend(a.library) as staging, temporary_blend(a.library) as new_file:
            report = write_verified(a, uid, staging, new_file)
            # Both operations fail if another writer created the destination first.
            written = new_file.stat()
            if os.name == "nt":
                os.rename(new_file, out)
            else:
                os.link(new_file, out)
            try:
                commit_catalog(cats, original, extra)
            except BaseException:
                if os.path.samestat(written, out.stat(follow_symlinks=False)):
                    out.unlink()
                raise
        print("ASSET_VERIFIED " + json.dumps({"file": str(out), **report}, ensure_ascii=True))
    finally:
        lock.rmdir()


if __name__ == "__main__":
    main()
