"""Classify proposed asset changes. Decisions belong to the caller."""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import re

from inventory import IMAGES, MODELS, is_texture


MAX_TEXT = 2 * 1024**2
CODE = {".py", ".mjs", ".cjs", ".js", ".jsx", ".ts", ".tsx", ".lua", ".luau", ".html", ".ps1"}
IGNORED = {"asset-manager", "tests", "test", "fixtures", "docs", "documentation", "node_modules",
           "vendor", ".git", ".codex", ".claude", "__pycache__"}
MODEL_EXT = "(?:" + "|".join(re.escape(e) for e in sorted(MODELS, key=len, reverse=True)) + ")"
GEOMETRY = re.compile(
    r"\bnew\s+(?:\w+\.)?(?:[A-Za-z0-9_]*Geometry|ExtrudeBufferGeometry)\s*\("
    r"|\b(?:bpy\.)?ops\.mesh\.(?:primitive_\w+_add|extrude_\w+|spin|screw|skin_root_mark)\s*\("
    r"|\b(?:bpy\.)?data\.meshes\.new(?:_from_object)?\s*\(|\.from_pydata\s*\("
    r"|\bbmesh\.ops\.(?:create_|extrude_)\w+\s*\(|\.verts\.new\s*\("
    r"""|\bInstance\.new\s*\(\s*["'](?:Part|MeshPart|SpecialMesh|WedgePart|CornerWedgePart|TrussPart|UnionOperation|Seat|VehicleSeat)["']"""
    r"|:Create(?:EditableMesh|MeshPart)Async\s*\(|:CreateEditableMesh\s*\(",
    re.I,
)
MODEL_TARGET = re.compile(
    r"""(?P<q>["'\x60])(?P<value>[^"'\x60\r\n$]{1,520}?""" + MODEL_EXT +
    r"""|(?:\./)?(?:cast|fort|town|pier|vorath)/(?:studio|m6|\d+)\.(?:json|bin)|rbxassetid://\d+)(?P=q)""",
    re.I,
)
EXPORT = re.compile(
    r"\b(?:bpy\.)?ops\.(?:export_scene\.\w+|wm\.(?:save_as_mainfile|save_mainfile|obj_export|collada_export|usd_export|stl_export))\s*\("
    r"|\b(?:bpy\.)?data\.libraries\.write\s*\(", re.I)
PATCH_FILE = re.compile(r"^\*\*\* (Add|Update|Delete) File: (.+?)\r?$", re.M)
COMMAND = r"""(?:"[^"\r\n]+"|'[^'\r\n]+'|[^\s;|&<>"']+)"""
SYNC = re.compile(
    r"""(?:^|[;&|\n])\s*(?:&\s*)?"""
    r"""(?:(?:\$(?:py|python)|["']?(?:[^'"\s;|&]*[/\\])?(?:python[\d.]*|py)(?:\.exe)?["']?|"""
    r"""["'][^"'\r\n;|&]*[/\\]python[\d.]*(?:\.exe)?["'])(?:\s+-(?:[XW]\s+\S+|[\w.-]+))*\s+)?"""
    r"""(?:["'](?:[^"'\r\n;|&]*[/\\])?sync_engine_assets\.py["']|(?:[^\s"';|&]*[/\\])?sync_engine_assets\.py)(?=\s|$|[;&|])""",
    re.I,
)
RUNNER = re.compile(r"""(?:^|[;\n&|])\s*(?:&\s*)?(?:(?:["']?[^\r\n"';|&]*?[/\\])?(?:python[\d.]*|py|node|blender|pwsh|powershell)(?:\.exe)?["']?|\$(?:blender|py|python))(?=\s|$)""", re.I)
WRITE_CMD = re.compile(r"(?i)^\s*(?:Set-Content|Add-Content|Out-File|Copy-Item|Move-Item|New-Item|Rename-Item|cp|mv|copy|tee|touch|ni|sc)\b")
SHOT_FIELD = re.compile(r'''"(background|slug|glb|builtin|id)"\s*:\s*"([^"\r\n]+)"''')
TRANSFER = re.compile(r"(?:^|/)(?:film|butterfly sample)/(?:(?:town|pier|fort)/\d+\.(?:json|b64)|"
                      r"(?:vorath/m6|cast/studio)\.(?:json|bin|mtl))$", re.I)


def asset_output(target):
    path = Path(target.casefold())
    if path.suffix in MODELS or TRANSFER.search(target):
        return True
    if path.suffix in IMAGES:
        dirs = path.parts[:-1]
        return (is_texture(dirs,path.name) or "textures" in dirs or
                bool(re.search(r"_(diffuse|normal|lightmap|albedo|roughness|basecolor)(_[rgba])?$", path.stem)))
    return False


def record(target, kind, detail, refs=()):
    return {"target": target, "kind": kind, "detail": detail,
            "refs": list(dict.fromkeys(refs))}


def scoped(value, root, cwd):
    """Normalize local paths without following links outside the workspace."""
    name = str(value or "").strip().strip("\"'").replace("\\", "/")
    if not name or name.startswith("//") or "\0" in name:
        return None
    try:
        path = (cwd / name).resolve()
        return path.relative_to(root).as_posix()
    except (ValueError, OSError, RuntimeError):
        return None


def excluded(target):
    p = Path(target)
    return (any(s.casefold() in IGNORED for s in p.parts)
            or bool(re.search(r"(?:^test_|^spec_|[._-](?:test|spec)\.)", p.name, re.I)))


def read(root, target):
    if not target or excluded(target):
        return ""
    try:
        path = (root / target).resolve(strict=True)
        if path.is_relative_to(root) and path.is_file() and path.stat().st_size <= MAX_TEXT:
            with path.open("rb") as f:
                raw = f.read(MAX_TEXT + 1)
            if len(raw) <= MAX_TEXT:
                return raw.decode("utf-8-sig").replace("\r\n", "\n")
    except (OSError, ValueError, RuntimeError):
        pass
    return ""


def is_shot(target):
    p = Path(target)
    return (p.suffix.lower() == ".json" and
            (p.parent.name.lower() == "shots" or
             (p.name.lower() in {"story.json", "set.json", "anim.json"}
              and "episodes" in target.lower().split("/"))))


def shot_sources(text):
    from manage import shot_refs
    try:
        return [str(value) for value in shot_refs(json.loads(text))]
    except (TypeError, ValueError, AttributeError, RecursionError):
        # Partial patch hunks occasionally lack the full parent object.
        refs = []
        for match in SHOT_FIELD.finditer(text):
            key, value = match.groups()
            if key == "glb":
                refs.append(value)
            elif key == "builtin":
                refs.append("builtin/" + value)
            elif key in {"background", "slug"}:
                refs.append(f"assets/backgrounds/{value}.glb")
            elif key == "id":
                prefix = text[:match.start()]
                if prefix.rfind('"cast"') > max(prefix.rfind('"props"'), prefix.rfind("]")):
                    refs.append(f"assets/chars/{value}.glb")
        return refs


def refs(text):
    return [m["value"].replace("\\", "/") for m in MODEL_TARGET.finditer(text)]


def code(text):
    return "\n".join(x for x in text.splitlines() if not x.lstrip().startswith(("#", "//", "-- ", "* ")))


def classify(target, before, after):
    if not target or excluded(target) or before == after:
        return []
    suffix = Path(target).suffix.lower()
    if asset_output(target):
        return [record(target, "model-write", "Direct 3D asset write")]
    if is_shot(target):
        existing = set(shot_sources(before))
        new = [s for s in shot_sources(after) if s not in existing]
        return [record(target, "shot", "New shot asset binding", new)] if new else []
    if suffix not in CODE and target != "inline" and not target.startswith("live:"):
        return []
    before, after = code(before), code(after)
    out = []
    old_counts = Counter(m[0] for m in GEOMETRY.finditer(before))
    for operation in GEOMETRY.finditer(after):
        old_counts[operation[0]] -= 1
        if old_counts[operation[0]] < 0:
            out.append(record(target, "geometry", "New geometry via " + operation[0][:80]))
            break
    old_refs = set(refs(before))
    new = [s for s in refs(after) if s not in old_refs]
    if new:
        out.append(record(target, "source", "New model path", new))
    if len(EXPORT.findall(after)) > len(EXPORT.findall(before)):
        out.append(record(target, "model-write", "Blender asset export or save"))
    return out


def patch_changes(patch, root, cwd):
    headers = list(PATCH_FILE.finditer(patch))
    for num, header in enumerate(headers):
        operation, name = header.groups()
        if operation == "Delete":
            continue
        end = headers[num+1].start() if num+1 < len(headers) else len(patch)
        block = patch[header.end():end].strip("\r\n")
        move = re.search(r"^\*\*\* Move to: (.+?)\r?$", block, re.M)
        target = scoped(move[1] if move else name, root, cwd)
        if not target or excluded(target):
            continue
        if asset_output(target):
            yield record(target, "model-write", "Patch writes a 3D asset")
            continue
        if Path(target).suffix.lower() not in CODE and not is_shot(target):
            continue
        old = read(root, scoped(name, root, cwd)) if operation == "Update" else ""
        updated = old
        previous, proposed = [], []
        matched = bool(old)
        for hunk in re.split(r"^@@.*$", block, flags=re.M):
            lines = [line for line in hunk.splitlines() if line[:1] in {"+", "-", " "}]
            if not any(line[0] == "+" for line in lines):
                continue
            original = "\n".join(line[1:] for line in lines if line[0] != "+")
            replacement = "\n".join(line[1:] for line in lines if line[0] != "-")
            previous.append(original)
            proposed.append(replacement)
            if original and original in updated:
                updated = updated.replace(original, replacement, 1)
            else:
                matched = False
        if matched:
            yield from classify(target, old, updated)
        elif proposed:
            yield from classify(target, "\n".join(previous), "\n".join(proposed))


def shell_changes(command, root, cwd):
    if "*** Begin Patch" in command and "apply_patch" in command:
        yield from patch_changes(command, root, cwd)
        return
    if SYNC.search(command):
        yield record("inline", "unsafe-sync", "Bulk background overwrite via sync_engine_assets.py")
    inline = RUNNER.search(command) or re.search(r"(?im)\|\s*(?:&\s*)?(?:python[\d.]*|py|node|\$py)\b", command)
    here = re.search(r"(?im)^\s*cat\s+>{1,2}\s*(" + COMMAND + r")\s*<<", command)
    if here:
        target = scoped(here[1], root, cwd)
        if target:
            yield from classify(target, read(root, target), command[here.end():])
    if inline:
        if re.search(r"(?i)(?:^|\s)(?:-c|-e|--eval|--python-expr|-command|-(?=\s|$))\b|<<|@['\"]|(?:^|\n)\s*(?:import bpy|from bpy\b)", command):
            # Model filenames passed as read-only import inputs are fine.
            executable = re.sub(r"""(?:console\.log|print)\(\s*(["'])(?:(?!\1).)*\1\s*\)""", "", command)
            for r in classify("inline", "", executable):
                if r["kind"] != "source" or GEOMETRY.search(command) or EXPORT.search(command):
                    yield r
        for match in re.finditer(r"(?:^|\s)(?:--python|-P)\s+(" + COMMAND + r")", command):
            target = scoped(match[1], root, cwd)
            if target and target.lower().endswith(".py") and not excluded(target):
                if re.search(r"(?:^|\s)(?:--help|-h)(?:\s|$)", command[match.end():]):
                    continue
                script = read(root, target)
                if GEOMETRY.search(script):
                    yield from classify(target, "", script)
    for part in re.split(r"[\n;|&]+", command):
        if WRITE_CMD.match(part):
            tokens = re.findall(COMMAND, part)
            if not tokens:
                continue
            operation = tokens[0].lower()
            positional = [s for s in tokens[1:] if not s.startswith("-")]
            if not positional:
                continue
            is_copy = operation in {"copy", "copy-item", "move-item", "cp", "mv", "rename-item"}
            candidate = positional[-1] if is_copy else positional[0]
            flag = r"(?:destination|newname)" if is_copy else r"(?:filepath|literalpath|path)"
            named = re.search(r"(?i)\s-" + flag + r"\s+(" + COMMAND + r")",part)
            if named:
                candidate = named[1]
            target = scoped(candidate, root, cwd)
            if target and is_copy and ((root/target).is_dir() or candidate.strip("'\"").endswith(("/", "\\"))):
                source = re.search(r"(?i)\s-(?:literalpath|path)\s+(" + COMMAND + r")",part)
                base = Path((source[1] if source else positional[0]).strip("'\"")).name
                if base:
                    target = scoped(base, root, root/target)
            if not target or excluded(target):
                continue
            if asset_output(target):
                yield record(target, "model-write", "Shell writes a 3D asset")
            elif not is_copy and (Path(target).suffix.lower() in CODE or is_shot(target)):
                yield from classify(target, read(root, target), command)
        for m in re.finditer(r"(?i)(?:>{1,2}\s*|--output(?:=|\s+)|(?:writeFileSync|writeFile|open)\(\s*)(" + COMMAND + r")", part):
            if m[0].startswith("open(") and not re.match(r"""\s*,\s*["'][wax]""", part[m.end():]):
                continue
            target = scoped(m[1], root, cwd)
            if target and not excluded(target) and asset_output(target):
                yield record(target, "model-write", "Explicit model output")


WRAPPED = re.compile(
    r"""\btools\.(?P<name>apply_patch|exec_command|mcp__(?:blender|roblox\w*)_\w+)\s*\(\s*"""
    r"""(?:\{[^{}]{0,500}?\b(?:cmd|command|code|script|source)["']?\s*:\s*)?"""
    r"""(?:String\.raw\s*)?(?P<quote>["'\x60])(?P<body>(?:\\[\s\S]|(?!(?P=quote))[^\\])*)(?P=quote)""",
    re.I)


def nested_changes(command, root, cwd):
    """Read common literal Codex tool wrappers without running any JavaScript."""
    matches = list(WRAPPED.finditer(command))
    if not matches:
        yield from shell_changes(command, root, cwd)
        return
    for match in matches:
        name = match["name"]
        body = match["body"]
        if "String.raw" not in match[0][:match.start("body")-match.start()]:
            body = re.sub(r"""\\([\\'"nr\x60])""",
                          lambda m: {"n":"\n", "r":"\r"}.get(m[1],m[1]), body)
        if name == "apply_patch":
            yield from patch_changes(body, root, cwd)
        elif name == "exec_command":
            yield from shell_changes(body, root, cwd)
        else:
            yield from changes({"tool_name":name, "cwd":str(cwd), "tool_input":{"code":body}}, root)


def changes(event: dict, root: Path) -> list[dict]:
    root = Path(root).resolve()
    tool = str(event.get("tool_name", "")).lower()
    raw = event.get("tool_input", {})
    ti = raw if isinstance(raw, dict) else {"input": str(raw)}
    cwd = Path(ti.get("workdir") or event.get("cwd") or root)
    if not cwd.is_absolute():
        cwd = root / cwd
    if "apply_patch" in tool:
        items = patch_changes(str(ti.get("input") or ti.get("patch") or ti.get("command") or ""), root, cwd)
    elif tool in {"edit", "write", "multiedit"}:
        target = scoped(ti.get("file_path"), root, cwd)
        if not target or excluded(target):
            return []
        if asset_output(target):
            return [record(target, "model-write", "Direct 3D asset write")]
        if Path(target).suffix.lower() not in CODE and not is_shot(target):
            return []
        old = read(root, target)
        if tool == "write":
            new = str(ti.get("content", ""))
        else:
            new = old
            for edit in (ti.get("edits") or [ti]):
                before, after = edit.get("old_string", ""), edit.get("new_string", "")
                if before and before in new:
                    new = new.replace(before, after, -1 if edit.get("replace_all") else 1)
                else:
                    new += "\n" + after
        items = classify(target, old, new)
    elif "blender" in tool or "roblox" in tool or tool.endswith(("execute_luau", "run_code")):
        code_text = ti.get("code") or ti.get("script") or ti.get("source") or ti.get("command") or ""
        # Inspecting a model in Blender or Studio may open a source by name.
        # A source switch in persisted scene code is checked separately.
        items = [r for r in classify("live:" + event["tool_name"], "", str(code_text))
                 if r["kind"] != "source" or GEOMETRY.search(str(code_text))
                 or EXPORT.search(str(code_text))
                 or re.search(r"\.(?:MeshId|TextureID|TextureId)\s*=(?!=)", str(code_text))]
    elif tool in {"bash", "powershell", "shell", "shell_command", "exec_command",
                  "functions.exec_command", "run_command", "functions.exec"}:
        command = ti.get("command") or ti.get("cmd") or ti.get("input") or ti.get("code") or ti.get("script") or ""
        if isinstance(command, list):
            command = " ".join(str(x) for x in command)
        inspect = nested_changes if tool == "functions.exec" else shell_changes
        items = inspect(str(command), root, cwd)
    else:
        return []
    result = []
    for item in items:
        if item not in result:
            result.append(item)
    return result
