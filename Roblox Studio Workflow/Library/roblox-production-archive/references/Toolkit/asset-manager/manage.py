"""Resolve workspace assets. Only a documented source in the right production can pass."""
from __future__ import annotations
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
from pathlib import Path
import json
import re
import sys

HOME = Path(__file__).resolve().parent
ROOT = HOME.parent
sys.path.insert(0, str(HOME))
import inventory

ENGINE = "Campus Animation/_Packages/jr_studio/engine/"
USABLE = {"approved", "in-use"}
GENSHIN_LIBRARY = Path("Asset Library/Genshin Impact")


def norm(text):
    return " ".join(re.findall(r"[a-z0-9]+", str(text).casefold()))


def rel(s):
    return str(s).replace("\\", "/").removeprefix("./")


def present(path):
    if not path or "!/" in path:
        return False
    try:
        p = (ROOT / path).resolve(strict=True)
        return p.is_relative_to(ROOT) and p.is_file() and p.stat().st_size > 0
    except (OSError, ValueError):
        return False


def registry():
    data = json.loads((HOME / "registry.json").read_text(encoding="utf-8-sig"))
    if not data.get("profiles") or not data.get("assets"):
        raise ValueError("Missing profiles or source records")
    return data


@lru_cache(maxsize=1)
def baseline():
    return json.loads((HOME / "source-hashes.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=512)
def sha(path, modified_ns, size):
    # Reuse only during one command or hook process. The stats invalidate changed files.
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def intact(path):
    try:
        p = ROOT / path
        info = p.stat()
        return sha(p, info.st_mtime_ns, info.st_size) == baseline().get(path)
    except OSError:
        return False


def aliases(row):
    return set(filter(None, map(norm, [row["name"], *row.get("aliases", [])])))


def exact(row, query):
    path = rel(query).casefold()
    if "/" in path:
        return row["path"].casefold() == path
    if Path(path).suffix.lower() in inventory.MODELS | {".json"}:
        return Path(row["path"]).name.casefold() == path
    return norm(query) in aliases(row)


def versioned(row):
    """Pin actual production inputs. Notes, preview frames and scene code may evolve."""
    yield row["path"]
    for name in row.get("companions", []):
        if any(part in name for part in ("/previews/", "/stills/")):
            continue
        if Path(name).suffix.lower() in inventory.MODELS | {".bin",".json",".b64",".mtl",".png"}:
            yield name


def assess(row, data):
    profile = data["profiles"][row["profile"]]
    required = [row["path"], row["evidence"], *row.get("companions", []), *profile["references"]]
    if row.get("preview"):
        required.append(row["preview"])
    missing = [p for p in dict.fromkeys(required) if not present(p)]
    if missing:
        return "Missing source or evidence — " + ", ".join(missing)
    if row["status"] not in USABLE:
        return f"Status {row['status']}. Check the user's direction before substituting or treating this as final."
    for name in versioned(row):
        if not intact(name):
            return "Changed or unverified source version — " + name
    if not profile.get("style") or not profile.get("references"):
        return "Style evidence missing."
    return ""


def candidates(query, data, project):
    q = norm(query)
    words = set(q.split())
    if not q:
        return []
    ranked = []
    for r in data["assets"]:
        if project and r["profile"] != project:
            continue
        names = aliases(r) | {norm(Path(r["path"]).stem)}
        hit = exact(r, query)
        score = max((len(words & set(n.split())) / max(len(words),len(n.split()))
                     for n in names if n), default=0)
        if hit or score:
            ranked.append((hit, score, r["status"] in USABLE, r))
    return [r[-1] for r in sorted(ranked, key=lambda i:i[:3], reverse=True)]


def find_files(query, data, limit=6):
    """Search filenames first. Never infer approved status from a filename."""
    keys = set(norm(Path(rel(query)).stem).split())
    if not keys:
        return []
    known = {r["path"].casefold() for r in data["assets"]}
    found, seen = [], set()
    for file in inventory.load(ROOT)["paths"]:
        if file.casefold() in known:
            continue
        stem = norm(Path(file).stem)
        tokens = set(stem.split())
        if not tokens.intersection(keys) or not keys.issubset(set(norm(file).split())):
            continue
        prior = (int(tokens == keys)*10 + int(keys <= tokens)*4 +
                 int(file.startswith(ENGINE))*2 + int(Path(file).suffix.lower() in inventory.MODELS)*2
                 - int("!/" in file)*3 - int("archive" in file.casefold())*3)
        found.append((-prior,len(file),file))
    sample = []
    for _, _, path in sorted(found):
        # Collapse repeated engine copies in discovery only. Paths remain in the snapshot.
        key = path.rsplit("/assets/",1)[-1] if "/assets/" in path else path
        if key in seen or not present(path.split("!/")[0]):
            continue
        seen.add(key)
        sample.append(path)
        if len(sample) == limit:
            break
    return sample


@lru_cache(maxsize=1)
def genshin_catalog():
    return json.loads((HOME / "genshin.json").read_text(encoding="utf-8"))


def external_leads(query):
    """Only search public listing metadata saved locally. Keep it out of approval checks."""
    catalog = genshin_catalog()
    q = norm(Path(rel(query)).stem)
    browse = q in {"genshin", "genshin impact"}
    q = re.sub(r"^genshin(?: impact)?\b", "", q).strip()
    words = set(q.split())
    ranked = []
    for row in catalog["listings"]:
        name = norm(row["name"])
        labels = [name, *map(norm, row.get("aliases", [])), *map(norm, row.get("parts", [])),
                  norm(row["section"]), Path(row["url"]).name]
        if not browse and (not words or not any(words <= set(s.split()) for s in labels)):
            continue
        rank = 0 if q == name else 1 if q in labels else 2
        ranked.append((rank, name, row))
    return {**{k:v for k,v in catalog.items() if k != "listings"},
            "status":"review-only", "listings":[row for _,_,row in sorted(ranked)]}


def matching_variant(variants, query):
    """Prefer a unique named part over its group's cover image."""
    term = norm(Path(rel(query)).stem)
    term = re.sub(r"^genshin(?: impact)?\b", "", term).strip()
    if term == "tea service":
        term = "teapot and cups"
    if not term:
        return None
    def labels(v):
        name = v["collection"]
        return {norm(name), norm(name.split(" - ", 1)[-1]), norm(Path(v["fbx"]).stem)}
    exact = [v for v in variants if term in labels(v)]
    if len(exact)==1:
        return exact[0]
    partial = [v for v in variants if set(term.split()) <= set(norm(v["collection"]).split())]
    return partial[0] if len(partial)==1 else None


def genshin_library(listings, query=""):
    """Match the curated public IDs to local, nonempty models. Never register a binding."""
    manifest = ROOT / GENSHIN_LIBRARY / "manifest.json"
    if not listings or not manifest.is_file():
        return []
    library = manifest.parent
    try:
        assets = json.loads(manifest.read_text(encoding="utf-8-sig"))["assets"]
        records = {str(a["id"]):a for a in assets}
    except (OSError, ValueError, KeyError, TypeError):
        return []

    def file(path, folder, suffix):
        if not isinstance(path,str) or Path(path).suffix.lower()!=suffix:
            return None
        try:
            p = (library / path).resolve(strict=True)
            if p.is_relative_to(library / folder) and p.is_file() and p.stat().st_size:
                return p.relative_to(ROOT).as_posix()
        except (OSError, ValueError):
            pass
        return None

    result = []
    for row in listings:
        key = Path(row["url"]).name
        asset = records.get(key)
        if not asset or (asset.get("name"),asset.get("section")) != (row["name"],row["section"]):
            continue
        folder = Path("Sources") / row["section"] / key
        models = {fmt:[p for value in asset.get(fmt) or [] if (p:=file(value,folder,"."+fmt))]
                  for fmt in ("fbx","dae")}
        blend = file(asset.get("blend"),Path("Blender") / row["section"],".blend")
        if blend and not Path(blend).name.startswith(key+" "):
            blend = None
        if not (blend or any(models.values())):
            continue
        checked = False
        if blend and asset.get("verified") is True and asset.get("blend_sha256"):
            p = ROOT / blend
            try:
                stat = p.stat()
                checked = sha(p,stat.st_mtime_ns,stat.st_size) == asset["blend_sha256"]
            except OSError:
                pass
        variants = []
        for v in asset.get("variants",[]):
            if not isinstance(v,dict) or v.get("collection") not in (asset.get("collections") or []):
                continue
            fbx = file(v.get("fbx"),folder,".fbx")
            if fbx and fbx in models["fbx"]:
                variants.append({"collection":v["collection"],"fbx":fbx,
                                 "preview":file(v.get("preview"),"Previews",".png")})
        focus=matching_variant(variants,query)
        if focus:
            variants.sort(key=lambda v:v!=focus)
            models["fbx"].sort(key=lambda f:f!=focus["fbx"])
            models["dae"].sort(key=lambda d:Path(d).with_suffix(".fbx").as_posix()!=focus["fbx"])
        cover=file(f"Previews/{key}.png","Previews",".png") if asset.get("preview") else None
        result.append({"id":key, "name":row["name"], "section":row["section"], "url":row["url"],
                       "submitter":row["submitter"], "status":"review-only", **models,
                       "source_dir":(GENSHIN_LIBRARY / folder).as_posix() if any(models.values()) else None,
                       "intake":file(f"Intake/{key}.json","Intake",".json"),
                       "report":file(f"Reports/{key}.json","Reports",".json"),
                       "preview":focus["preview"] if focus else cover,
                       "matched_collection":focus["collection"] if focus else None,
                       "blend":blend,
                       "verified":checked,"variants":variants,
                       "collections":(asset.get("collections") or []) if blend else [],
                       "warnings":asset.get("warnings") or []})
    return result


def resolve(query, project, data, discover=False, genshin=False):
    browse = discover and norm(query) in {"genshin","genshin impact"}
    lookup = re.sub(r"^genshin(?:\s+impact)?\s+", "", query, flags=re.I) if discover and not browse else query
    rows = candidates(lookup, data, project)
    matches = [r for r in rows if exact(r,lookup)]
    if browse:
        reason = "Library overview. Select a source and confirm the intended production and style."
    elif not matches:
        reason = "No exact documented match. Search aliases, the current inventory and production bindings."
    elif len(matches) > 1:
        reason = "Multiple productions or variants. Resolve the intended production and version."
    elif not project:
        reason = "Confirm the production and style from the brief. Pass --project for a decision."
    else:
        reason = assess(matches[0], data)
    result = {"asset":query, "decision":"HOLD" if reason else "REUSE",
              "reason":reason, "candidates":[] if browse else matches or rows[:5]}
    if project in data["profiles"]:
        result["style"] = data["profiles"][project]["style"]
        result["references"] = data["profiles"][project]["references"]
    if discover:
        leads = external_leads(lookup)
        result["library"] = genshin_library(leads["listings"],lookup)
        if result["library"] and not matches and not browse:
            result["reason"] = "Local library match. Check its preview and the project brief before selecting it."
        paths = {p for a in result["library"] for p in [a["blend"], *a["fbx"], *a["dae"]]}
        result["unverified"] = [] if browse else [p for p in find_files(lookup,data) if p not in paths]
        if genshin or browse or lookup != query or not matches or result["library"]:
            result["external"] = leads
    return result


def shot_refs(shot):
    if not isinstance(shot,dict):
        raise ValueError("Expected a shot object")
    bg = shot.get("background")
    if isinstance(bg,dict):
        bg = bg.get("slug")
    if bg:
        yield f"assets/backgrounds/{bg}.glb"
    for cast in shot.get("cast", []):
        yield cast.get("glb") or f"assets/chars/{cast.get('id', '')}.glb"
    for prop in shot.get("props", []):
        yield prop.get("glb") or "builtin/" + str(prop.get("builtin",""))


def shot_check(refs, data, engine=None):
    results = []
    for ref in dict.fromkeys(refs):
        q = rel(ref)
        if q.startswith("builtin/") and q[8:] in {"desk_lamp","clock","flashlight"}:
            path = ENGINE+"src/fx.js"
            ok = present(path) and (engine is None or same_file(engine/"src/fx.js", ROOT/path))
            results.append({"asset":q,"decision":"REUSE" if ok else "HOLD",
                            "reason":"Existing engine implementation" if ok else "Verify this engine copy",
                            "candidates":[{"name":q[8:], "status":"in-use","profile":"campus","path":path,
                                           "evidence":path,"note":"Existing builtin"}]})
            continue
        path = ENGINE + q if q.startswith("assets/") else q
        result = resolve(path,"campus",data)
        if result["decision"]=="REUSE" and engine is not None:
            if not q.startswith("assets/") or not same_file(engine/q, ROOT/path):
                result.update(decision="HOLD",reason="Runtime copy missing or different from the recorded source.")
        results.append(result)
    return results


def same_file(a,b):
    try:
        if not a.resolve(strict=True).is_relative_to(ROOT) or a.stat().st_size != b.stat().st_size:
            return False
        if a.samefile(b):
            return True
        left, right = a.stat(), b.stat()
        return sha(a,left.st_mtime_ns,left.st_size) == sha(b,right.st_mtime_ns,right.st_size)
    except OSError:
        return False


def show(results):
    for r in results:
        print(f"{r['decision']}  {r['asset']}  {r['reason']}")
        for x in r["candidates"]:
            print(f"  [{x['profile']} / {x['status']}] {x['name']}  {x['path']}")
            print("    Evidence  " + x["evidence"])
            if x.get("preview"):
                print("    Compare  " + x["preview"])
            if x.get("note"):
                print("    "+x["note"])
            if x.get("companions"):
                paths=x["companions"]
                print("    Related  "+" | ".join(paths[:6]))
                if len(paths)>6:
                    print(f"    + {len(paths)-6} companion files. Use --json for the complete list.")
        if library := r.get("library"):
            print("  [local Genshin library / review only] "+(GENSHIN_LIBRARY/"manifest.json").as_posix())
            for item in library:
                print(f"    {item['name']}  ({item['section']}, #{item['id']})")
                if item["matched_collection"]:
                    print("      Matched collection  "+item["matched_collection"])
                if item["preview"]:
                    print("      Compare  "+item["preview"])
                if item["blend"]:
                    state = "verified" if item["verified"] else "unverified"
                    print(f"      Blender ({state})  "+item["blend"])
                if item["collections"]:
                    print("      Collections  "+" | ".join(map(str,item["collections"])))
                if len(item["variants"]) > 1:
                    for v in item["variants"]:
                        print(f"      {v['collection']}  →  {v['preview'] or v['fbx']}")
                if item["intake"]:
                    print("      Source inventory  "+item["intake"])
                if item["report"]:
                    print("      Package report  "+item["report"])
                for fmt in ("fbx","dae"):
                    for path in item[fmt]:
                        print(f"      {fmt.upper()}  "+path)
                for note in item["warnings"]:
                    print("      Review  "+str(note))
        for file in r.get("unverified",[]):
            print("  [unverified] "+file)
        if ext := r.get("external"):
            print("  [external review only] "+ext["provider"]+" / "+ext["game"])
            for row in ext["listings"]:
                print(f"    {row['name']}  ({row['section']})  {row['url']}")
                print(f"      {row['formats']}  |  {row['file_count']} files  |  uploaded by {row['submitter']}")
            if not ext["listings"]:
                print("    No match in the shortlist. Check the live directory before declaring a miss.")
            print("    Game directory  "+ext["directory"]+"  "+ext["more"])
            print("    Verify style and use terms before selection. "+ext["terms"])
    for style in dict.fromkeys(r.get("style") for r in results if r.get("style")):
        print("Style  " + style)
        print("Read  " + " | ".join(next(r["references"] for r in results if r.get("style")==style)))
    if any(r["decision"]=="HOLD" for r in results):
        print("Hold unresolved candidates. For cinematic work, follow Departments/Asset Manager/Memory.md for independent review and separate drafts.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["find","check","status","scan","catalog"])
    parser.add_argument("names",nargs="*")
    parser.add_argument("--project")
    parser.add_argument("--shot",type=Path)
    parser.add_argument("--json",action="store_true")
    parser.add_argument("--genshin", action="store_true",
                        help="Find local Genshin Impact models and source pages. Omit names to browse the shortlist.")
    args = parser.parse_intermixed_args()
    if args.genshin and args.command!="find":
        parser.error("Use --genshin with find.")
    if args.genshin and not args.names:
        args.names = ["Genshin Impact"]
    if args.command=="scan":
        inventory.main()
        return 0
    data=registry()
    if args.command=="catalog":
        import catalog
        import library_index
        library_index.write(data)
        catalog.write(data)
        return 0
    if args.command=="status":
        idx=inventory.load(ROOT)
        book=genshin_catalog()["listings"]
        shelf=genshin_library(book)
        found={a["id"] for a in shelf if a["verified"] and a["preview"] and a["report"] and
               a["intake"] and len(a["variants"])==len(a["collections"])==len(a["fbx"])==len(a["dae"])>0
               and all(v["preview"] for v in a["variants"])}
        incomplete=[a["name"] for a in book if Path(a["url"]).name not in found]
        report={"sources":dict(Counter(r["profile"] for r in data["assets"])),
                "genshin":{"listings":len(shelf),"verified_packages":len(found),
                           "collections":sum(len(a["collections"]) for a in shelf),"incomplete":incomplete},
                "statuses":dict(Counter(r["status"] for r in data["assets"])),
                "with_preview":sum(bool(r.get("preview")) for r in data["assets"]),
                "pinned_files":len(baseline()),
                "local":sum("!/" not in p for p in idx["paths"]),
                "archived":sum("!/" in p for p in idx["paths"]),
                "scan_errors":idx["errors"],"skipped_links":idx["skipped_links"],
                "broken":[[r["name"],msg] for r in data["assets"]
                          if (msg:=assess(r,data)).startswith(("Missing","Changed","Style"))]}
        print(json.dumps(report,indent=2,ensure_ascii=False))
        return int(bool(report["broken"] or report["scan_errors"] or incomplete))
    if args.project and args.project not in data["profiles"]:
        parser.error("Unknown project. Available styles are "+", ".join(data["profiles"])+". Use find without a project for discovery.")
    results = [resolve(q,args.project,data,args.command=="find",args.genshin) for q in args.names]
    if args.shot:
        if args.project not in (None,"campus"):
            parser.error("--shot applies to the campus engine")
        path=args.shot.resolve(strict=True)
        shot=json.loads(path.read_text(encoding="utf-8-sig"))
        engine=next((p for p in path.parents if (p/"assets").is_dir() and (p/"src/shot.js").is_file()),None)
        entries=shot_check(shot_refs(shot),data,engine)
        if not entries or engine is None:
            entries.append(dict(asset=path.name,decision="HOLD",reason="Verify engine root and shot bindings.",candidates=[]))
        results.extend(entries)
    if not results:
        parser.error("Provide one or more quoted asset names or --shot FILE")
    if args.json:
        print(json.dumps(results,indent=2,ensure_ascii=False))
    else:
        show(results)
    return 2 if args.command=="check" and any(r["decision"]=="HOLD" for r in results) else 0


if __name__=="__main__":
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
