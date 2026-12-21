"""Audit a local Studio OBJ bundle without loading a scene. Python 3.9+."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import stat
import sys


def local(path):
    raw = str(path).replace("\\", "/")
    if raw.startswith("//") or "://" in raw or "\0" in raw:
        raise ValueError("Local path required")
    return Path(path)


def relative_file(root, folder, name):
    """Resolve references component by component without opening links or devices."""
    raw = name.strip().replace("\\", "/")
    if not raw or raw.startswith("/") or ":" in raw or "\0" in raw:
        raise ValueError("Invalid reference")
    here = folder
    for part in raw.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if here == root:
                raise ValueError("Outside bundle")
            here = here.parent
            continue
        if part.endswith((" ", ".")) or re.match(
            r"^(?:con|prn|aux|nul|conin\$|conout\$|(?:com|lpt)[0-9¹²³]) *(?:\.|$)", part, re.I
        ):
            raise ValueError("Unsupported reference")
        here = here / part
        info = here.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError("Linked reference")
    if not here.is_file():
        raise OSError("Missing file")
    return here


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def records(path):
    with path.open(encoding="utf-8-sig") as handle:
        for line_no, text in enumerate(handle, 1):
            row = text.split("#", 1)[0].split(None, 1)
            if row:
                yield line_no, row[0].lower(), row[1].strip() if len(row) > 1 else ""


def unquote(name):
    if len(name) > 1 and name[0] == name[-1] and name[0] in "\"'":
        return name[1:-1]
    return name


def map_name(text):
    fixed = {"-mm": 2, **dict.fromkeys(
        "-bm -blendu -blendv -boost -clamp -imfchan -texres -type -cc -colorspace".split(), 1)}
    while text.startswith("-"):
        key, text = text.split(None, 1)
        if key in ("-s", "-o", "-t"):
            for index in range(3):
                parts = text.split(None, 1)
                if not parts:
                    raise ValueError("Missing image")
                first, rest = parts if len(parts) == 2 else (parts[0], "")
                try:
                    float(first)
                except ValueError:
                    if index == 0:
                        raise
                    break
                text = rest
        elif key in fixed:
            for _ in range(fixed[key]):
                _, text = text.split(None, 1)
        else:
            raise ValueError("Unsupported map option")
    if not text:
        raise ValueError("Empty image name")
    return unquote(text)


def checked_index(raw, size):
    if not re.fullmatch(r"[+-]?[0-9]+", raw):
        return False
    number = int(raw)
    return number != 0 and -size <= number <= size


def audit(source):
    path = local(source)
    if path.suffix.lower() != ".obj" or path.is_symlink() or not path.is_file():
        raise ValueError("Select a local OBJ file")
    root = path.parent.resolve(strict=True)
    path = root / path.name
    report = {"obj_sha256": digest(path), "groups": {}, "materials": {},
              "libraries": {}, "maps": {}, "issues": {}, "vertices": 0, "normals": 0,
              "uv_points": 0, "faces": 0, "corners": 0, "uv_corners": 0}
    declared, used = {}, {}
    libraries = []
    obj, group, material = "", "", ""

    def issue(code, line, where="OBJ"):
        record = report["issues"].setdefault(code, {"count": 0, "examples": []})
        record["count"] += 1
        if len(record["examples"]) < 6:
            record["examples"].append(f"{where} line {line}")

    def label(name):
        if any(c in name for c in ("/", "\\", ":", "\0")):
            return "redacted-" + hashlib.sha256(name.encode()).hexdigest()[:10]
        return name

    def linked(folder, name, line, kind, where):
        try:
            file = relative_file(root, folder, name)
            key = file.relative_to(root).as_posix()
            if key not in report[kind]:
                if file.stat().st_size == 0:
                    issue(f"empty_{kind}", line, where)
                report[kind][key] = digest(file)
            return file
        except ValueError:
            issue(f"blocked_{kind}", line, where)
        except OSError:
            issue(f"missing_or_unreadable_{kind}", line, where)
        return None

    for n, op, arg in records(path):
        if op in ("v", "vt", "vn"):
            key, minimum = {"v": ("vertices", 3), "vt": ("uv_points", 2),
                            "vn": ("normals", 3)}[op]
            report[key] += 1
            try:
                fields = arg.split()
                if len(fields) < minimum or not all(math.isfinite(float(x)) for x in fields):
                    raise ValueError
            except ValueError:
                issue(f"bad_{key}", n)
        elif op == "mtllib":
            # Accept an unquoted path containing spaces or several .mtl names.
            names = re.split(r"(?i)(?<=\.mtl)\s+", arg)
            if arg.startswith('"'):
                names = re.findall(r'"[^"]*"|\S+', arg)
            libraries.extend((n, unquote(s)) for s in names)
        elif op == "o":
            obj = arg
            group = ""
        elif op == "g":
            group = arg
        elif op == "usemtl":
            material = arg
        elif op == "f":
            items = arg.split()
            report["faces"] += 1
            row = report["groups"].setdefault(label(group or obj or "(unnamed)"),
                                               {"faces": 0, "corners": 0, "uv_corners": 0})
            row["faces"] += 1
            if len(items) < 3:
                issue("short_face", n)
            if material:
                used.setdefault(material, n)
            else:
                issue("unassigned_material", n)
            for token in items:
                row["corners"] += 1
                report["corners"] += 1
                parts = token.split("/")
                if len(parts) > 3 or not parts[-1]:
                    issue("bad_corner_syntax", n)
                    continue
                if not checked_index(parts[0], report["vertices"]):
                    issue("bad_vertex_index", n)
                if len(parts) < 2 or not parts[1]:
                    issue("missing_uv", n)
                elif checked_index(parts[1], report["uv_points"]):
                    row["uv_corners"] += 1
                    report["uv_corners"] += 1
                else:
                    issue("bad_uv_index", n)
                if len(parts) == 3 and not checked_index(parts[2], report["normals"]):
                    issue("bad_normal_index", n)
    if not report["faces"]:
        issue("no_faces", 0)
    if not libraries:
        issue("no_library", 0)
    seen = set()
    for line, name in libraries:
        f = linked(root, name, line, "libraries", "OBJ")
        if not f or f in seen:
            continue
        seen.add(f)
        where = f.relative_to(root).as_posix()
        current = None
        for n, op, arg in records(f):
            if op == "newmtl":
                if not arg or arg in declared:
                    issue("empty_or_duplicate_material", n, where)
                declared[arg] = n
                current = report["materials"].setdefault(label(arg), [])
            elif op.startswith("map_") or op in ("bump", "disp", "decal", "refl", "norm"):
                if current is None:
                    issue("map_before_material", n, where)
                try:
                    target = map_name(arg)
                except ValueError:
                    issue("bad_map_options", n, where)
                    continue
                img = linked(f.parent, target, n, "maps", where)
                if current is not None:
                    current.append({"slot": op, "line": n,
                                    "file": img.relative_to(root).as_posix() if img else None})
    for name, n in used.items():
        if name not in declared:
            issue("unknown_material", n)
    report["status"] = "review" if report["issues"] else "checked"
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("obj")
    parser.add_argument("--json", metavar="REPORT", help="new JSON path or - for stdout")
    args = parser.parse_args(argv)
    try:
        result = audit(args.obj)
        data = json.dumps(result, ensure_ascii=True, indent=2)
        if args.json == "-":
            print(data)
        else:
            if args.json:
                with local(args.json).open("x", encoding="utf-8") as out:
                    out.write(data + "\n")
            print(f"{result['status']} | {len(result['groups'])} groups | "
                  f"{result['faces']} faces | {result['uv_corners']}/{result['corners']} "
                  f"UV corners | {len(result['maps'])} maps")
            for key, issue in result["issues"].items():
                print(key, issue["count"], "|", ", ".join(issue["examples"]))
        return int(result["status"] == "review")
    except FileExistsError:
        print("Report already exists. Choose a new filename.", file=sys.stderr)
    except (OSError, ValueError, RuntimeError):
        print("Cannot read the local OBJ bundle or create the report. Check names, paths and UTF-8.",
              file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
