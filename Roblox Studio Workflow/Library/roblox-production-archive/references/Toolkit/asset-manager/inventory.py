"""Local asset discovery. The index records names only, never approval or provenance."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import stat
import tempfile
import time
import zipfile


MODELS = frozenset("""
    .blend .fbx .dae .obj .glb .gltf .mesh .rbxm .rbxmx .rbxl .rbxlx
    .3ds .abc .usd .usda .usdc .usdz .ply .stl .3mf .ma .mb .c4d .max .skp .vox
""".split())
IMAGES = frozenset(".png .jpg .jpeg .webp .tga .tif .tiff .dds .hdr .exr .ktx .ktx2".split())
EXCLUDE = frozenset("""
    .git .hg .svn .obsidian .claude .codex .agents .render-profiles .regular-tree-check
    worktrees .worktrees _worktrees __pycache__ .cache cache caches cached node_modules
    venv .venv envs site-packages virtualenv libs vendor .pytest_cache .mypy_cache
    browser browsers chromium chrome ms-playwright playwright firefox __macosx
    voice_clone ffmpeg frames previews renders thumbnails thumbs screenshots
    private _private photos photographs profile_photos headshots student_photos
    refs references refs_people portraits .trash
""".split())
SENSITIVE = re.compile(r"(?:^|[ _.-])(?:photos?|photographs?|selfies?|private|headshots?|portraits?)(?:$|[ _.-])")
SKIP_GROUP = re.compile(r"(?:^|[ _.-])(?:frames?|worktrees?|cache|venv|browser|chromium|playwright)(?:$|[ _.-])")
MAX_DEPTH = 40
MAX_FOLDERS = 60000
MAX_FILES = 500000
MAX_ZIP_MEMBERS = 60000
MAX_ZIP_BYTES = 2 * 1024**3


def skip_folder(name: str) -> bool:
    key = name.casefold()
    return (key in EXCLUDE or key.startswith(("refs_", ".render-", ".venv", ".git-"))
            or bool(SENSITIVE.search(key) or SKIP_GROUP.search(key)))


def is_texture(folder: tuple[str, ...], name: str) -> bool:
    """Only allow texture locations with an identifiable 3D purpose."""
    if not folder or SENSITIVE.search(name) or name.startswith(("frame_", "preview_", "proof_")):
        return False
    if folder[-1].endswith(".fbm") or "roblox_catalog" in folder or "roblox_upload" in folder:
        return True
    if folder[-2:] in (("film", "cast"), ("butterfly sample", "cast")):
        return name.endswith("_diff.png")
    if folder[:3] in (("butterfly sample","dragon","azhdaha"),
                      ("butterfly sample","props","source")):
        return True
    if folder[-2:] == ("faces", "current") or folder[-3:] == ("faces", "out", "current"):
        return name.endswith("_face.png")
    if "assets" in folder:
        i = folder.index("assets") + 1
        if i < len(folder) and folder[i] in {"faces", "hair", "sky", "env", "textures", "materials"}:
            return True
        if folder[i:] == ("chars",) or folder[i:] == ("props",):
            return any(token in name for token in ("_tex", "_diff", "_shirt", "_pants", "_face"))
    if "textures" in folder and any(n in folder for n in (
        "jr_studio", "gwen_outfit_package", "james_texture_upgrade_v1", "models", "materials",
        "characters", "backgrounds", "props", "3d", "blender", "roblox_client"
    )):
        return True
    if "roblox_hair_package" in folder or "hair" in folder:
        return name.endswith(("_diff.png", "_tex.png", "_basecolor.png"))
    return False


def include(folder: tuple[str, ...], name: str, siblings: set[str]) -> bool:
    if name.startswith((".", "~", "._")) or SENSITIVE.search(name):
        return False
    stem, ext = os.path.splitext(name)
    if ext in MODELS:
        return True
    if ext in IMAGES:
        return is_texture(folder, name)
    if ext != ".json":
        return False
    if name == "m6 studio parts.json" and folder[-1:] == ("m6 motion",):
        return True
    if len(folder) >= 2 and folder[-2] in {"film","butterfly sample"} and folder[-1] in {"cast","vorath"}:
        return stem in {"studio", "m6"} and stem + ".bin" in siblings
    if len(folder) >= 2 and folder[-2] in {"film","butterfly sample"} and folder[-1] in {"town", "pier", "fort"}:
        return stem.isdecimal() and stem + ".b64" in siblings
    return False


def archive_paths(path: Path, label: str):
    """Only list ZIP metadata. Archive candidates must be reviewed before extraction."""
    if path.stat().st_size > MAX_ZIP_BYTES:
        raise ValueError("ZIP exceeds scan limit")
    with zipfile.ZipFile(path) as z:
        if len(z.filelist) > MAX_ZIP_MEMBERS:
            raise ValueError("ZIP member limit")
        by_folder = {}
        for member in z.infolist():
            if (member.is_dir() or member.file_size <= 0 or member.flag_bits & 1
                    or stat.S_ISLNK(member.external_attr >> 16)):
                continue
            parts = member.filename.replace("\\", "/").split("/")
            if len(parts) > MAX_DEPTH or any(
                p in {"", ".", ".."} or p.endswith((".", " ")) or ":" in p or "!" in p
                or not p.isprintable() for p in parts
            ):
                continue
            folder = tuple(parts[:-1])
            if not any(skip_folder(part) for part in folder):
                by_folder.setdefault(folder, []).append(parts[-1])
        for folder, names in by_folder.items():
            keys = tuple(p.casefold() for p in folder)
            siblings = {n.casefold() for n in names}
            for n in names:
                if include(keys, n.casefold(), siblings):
                    yield label + "!/" + "/".join((*folder, n))


def scan(root: Path) -> dict:
    root = Path(root).resolve(strict=True)
    paths, errors = set(), []
    links = folders = entries = 0
    stack = [(root, ())]
    while stack:
        directory, parts = stack.pop()
        folders += 1
        if folders > MAX_FOLDERS or entries >= MAX_FILES:
            errors.append("Inventory limit exceeded. Coverage is partial.")
            break
        if len(parts) >= MAX_DEPTH:
            errors.append("/".join(parts) + " (depth limit)")
            continue
        names = []
        try:
            with os.scandir(directory) as listing:
                for entry in listing:
                    entries += 1
                    if entries > MAX_FILES:
                        errors.append("Entry limit exceeded. Coverage is partial.")
                        stack.clear()
                        break
                    try:
                        if entry.is_symlink():
                            links += 1
                            continue
                        info = entry.stat(follow_symlinks=False)
                        if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                            links += 1
                            continue
                        if stat.S_ISDIR(info.st_mode):
                            if not skip_folder(entry.name):
                                stack.append((Path(entry.path), parts + (entry.name,)))
                        elif stat.S_ISREG(info.st_mode) and info.st_size:
                            names.append(entry.name)
                    except OSError as exc:
                        errors.append(f"{'/'.join(parts) or '.'} ({type(exc).__name__})")
        except OSError as exc:
            errors.append(f"{'/'.join(parts) or '.'} ({type(exc).__name__})")
        keys = tuple(p.casefold() for p in parts)
        siblings = {n.casefold() for n in names}
        for name in names:
            key = name.casefold()
            if key.endswith(".zip") and not SENSITIVE.search(key):
                label = "/".join((*parts, name))
                try:
                    paths.update(archive_paths(directory / name, label))
                except (zipfile.BadZipFile, OSError, ValueError, NotImplementedError, EOFError) as exc:
                    errors.append(f"{label} ({type(exc).__name__})")
            elif include(keys, key, siblings):
                paths.add("/".join((*parts, name)))
    return {"paths": sorted(paths, key=lambda p: (p.casefold(), p)),
            "errors": sorted(set(errors)), "skipped_links": links}


def load(root: Path) -> dict:
    path = Path(root) / "asset-manager" / "inventory.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if not (isinstance(data, dict) and isinstance(data.get("paths"), list)
            and all(isinstance(p, str) for p in data["paths"])
            and isinstance(data.get("errors"), list) and isinstance(data.get("skipped_links"), int)):
        raise ValueError("Invalid inventory. Run inventory.py to rebuild it.")
    return data


def main():
    folder = Path(__file__).resolve().parent
    dest = folder / "inventory.json"
    start = time.monotonic()
    data = scan(folder.parent)
    temp = None
    try:
        with tempfile.NamedTemporaryFile("w", dir=folder, prefix=".inventory-", suffix=".tmp",
                                         encoding="utf-8", delete=False) as stream:
            temp = Path(stream.name)
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        os.replace(temp, dest)
    finally:
        if temp:
            temp.unlink(missing_ok=True)
    archived = sum("!/" in p for p in data["paths"])
    print(f"{len(data['paths']) - archived} local assets, {archived} ZIP candidates, "
          f"{data['skipped_links']} skipped links, {len(data['errors'])} errors, "
          f"{time.monotonic() - start:.2f} s")
    for issue in data["errors"][:10]:
        print(issue)


if __name__ == "__main__":
    main()
