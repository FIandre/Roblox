"""Local Codex and Claude Code lifecycle hook. No network or prompt logging."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import manage as m

ROOT = m.ROOT
STATE = m.HOME / ".decisions"
WINDOW = 12 * 3600
WORLD = re.compile(r"\b(?:world ?build(?:er|ing)|map (?:footage|walkthrough|items?|props?|scenery|tour)|"
                   r"(?:props?|scenery|3d items?) (?:in|from|on) (?:this |the |a )?map)\b", re.I)
WORLD_ROUTE = ("Use world-builder/SKILL.md and World Builder/Memory.md for map research. "
               "The coordinator assigns world-builder first, then asset-manager for independent "
               "inspection of the map request. Record actual replies with WorldTools.ps1. "
               "Keep unverified items on HOLD. No self-approval.")
RULE = ("3D asset manager — consult the asset-manager reviewer before authoring. "
        "Use AssetTools.ps1 find and check locally first. For missing assets or requested alternatives, "
        "check Asset Library/Genshin Impact/README.md and use find --genshin first. For gaps check "
        "https://models.spriters-resource.com/pc_computer/genshinimpact/ before looking at other games. "
        "External leads need style and usage review. Preserve established designs. "
        "Verify the real source and compare the requested "
        "look to a specific preview or reference. For cinematic work, follow Departments/Asset Manager/Memory.md. "
        "Hold uncertain candidates. Builders may resolve routine gaps in independent drafts without asking. "
        "Keep independent review and preserve owner-reserved decisions. See asset-manager/WORKFLOW.md.")
ASSET = re.compile(r"\b(?:3d|glb|glTF|blend|blender|rbxm|fbx|mesh(?:es)?|r6|avatars?|rigs?|characters?|props?|"
                   r"assets?|scenery|textures?|scenes?|model(?:s|ling|ing)?|roblox|animation|animate|"
                   r"genshin|spriters resource|models resource|harbou?r|campus|pagoda|butterfly effect)\b", re.I)
COMMON = {"me","oh","girl","kid","mom","dad","child","lamp","windows","road","clock","glass",
          "driver","teacher","meeting","library","van","boat","cast","poster","houses","town",
          "phone","hair","floor","gate","school","water","lake","room","brick","stone","wood","smile"}


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def session(event):
    sid=event.get("session_id")
    return digest(str(sid))[:24] if sid else None


def remember(key, record):
    STATE.mkdir(parents=True,exist_ok=True)
    path=STATE/(key+".json")
    tmp=STATE/(key+f".{os.getpid()}.tmp")
    with tmp.open("x",encoding="utf-8") as stream:
        json.dump(record,stream,ensure_ascii=True)
    os.replace(tmp,path)


def lookup(key):
    try:
        path=STATE/(key+".json")
        row=json.loads(path.read_text(encoding="utf-8"))
        if 0 <= time.time()-row["time"] < WINDOW:
            return row
    except (OSError,TypeError,KeyError,ValueError):
        pass
    return {}


def output(event, text):
    if not text:
        return {}
    return {"hookSpecificOutput":{"hookEventName":event,"additionalContext":text}}


def deny(text):
    return {"hookSpecificOutput":{"hookEventName":"PreToolUse",
                                 "permissionDecision":"deny","permissionDecisionReason":text}}


def project_hint(text, data):
    formatted=" "+m.norm(text)+" "
    if " red tide " in formatted or " butterfly redo " in formatted:
        if any(v in formatted for v in (" campus "," butterfly sample "," m6 ")):
            return None
        return "red-tide"
    hits={k for k,p in data["profiles"].items() if any(" "+m.norm(s)+" " in formatted
                                                for s in [k,*p.get("aliases",[])])}
    return next(iter(hits)) if len(hits)==1 else None


def prompt_context(text, data):
    clean=m.norm(text[:12000])
    padded=" "+clean+" "
    project=project_hint(clean,data)
    world=bool(WORLD.search(clean))
    relevant=bool(ASSET.search(clean) or project or world)
    sample=any(" "+name+" " in padded for name in ("butterfly sample","azhdaha","dahaka"))
    original=any(" "+name+" " in padded for name in ("m6","full moon","three headed","sea dweller"))
    hits=[]
    for row in data["assets"]:
        if project and row["profile"] != project:
            continue
        labels=m.aliases(row)
        if Path(row["path"]).suffix.lower() in m.inventory.MODELS:
            labels.add(m.norm(Path(row["path"]).name))
        for label in labels:
            if len(label)<3 or (label in COMMON and not relevant):
                continue
            if row["profile"]=="harbour" and label=="vorath" and sample!=original and row["path"].startswith("Butterfly Sample/")!=sample:
                continue
            start=padded.find(" "+label+" ")
            if start >= 0:
                hits.append((start,len(label),row))
    if not (relevant or hits):
        return ""
    lines=[RULE]
    if world:
        lines.append(WORLD_ROUTE)
    if project:
        p=data["profiles"][project]
        lines += [f"Likely project {project}. Confirm against the actual brief. "+p["style"],
                  "Read "+p["references"][0]]
        frame=next((r for r in p["references"] if r.lower().endswith((".jpg",".png"))),None)
        if frame:
            lines.append("Visual reference for this production — "+frame)
    else:
        lines += ["Production unresolved. Keep separate projects separate. Do not assume a Roblox style."]
    last=(-1,-1)
    seen=set()
    for start,size,row in sorted(hits,key=lambda t:(t[0],-t[1])):
        if start<last[1] and (start,start+size)!=last:
            continue
        last=(start,start+size)
        key=row["profile"],row["name"],row["path"]
        if key in seen:
            continue
        seen.add(key)
        issue=m.assess(row,data)
        if sum(1 for i,j,_ in hits if i==start and j==size)>1:
            issue=issue or "Ambiguous name. Choose the intended variant."
        prefix="HOLD" if issue or not project else "candidate"
        lines.append(f"{prefix} [{row['profile']} / {row['status']}] {row['name']} — {row['path']}"
                     + (f" • compare {row['preview']}" if row.get("preview") else "")
                     + (f" • {row['note'][:145]}" if row.get("note") else "")
                     + (f" • {issue[:140]}" if issue else ""))
        if len(seen)>=7:
            break
    if not seen:
        lines += ["No reliable automatic name match. Search existing files, aliases and variants before deciding."]
    else:
        lines += ["This shortlist can miss requested items. Search each remaining item before building. "
                  "Hold every unresolved item separately."]
    if " genshin " in padded or " models resource " in padded:
        leads=[]
        for row in m.genshin_catalog()["listings"]:
            labels=[row["name"],row["name"].split(":",1)[0],*row.get("aliases",[]),*row.get("parts",[])]
            spans=[]
            for label in labels:
                term=m.norm(label)
                if term and (start:=padded.find(" "+term+" "))>=0:
                    spans.append((start+1,start+1+len(term)))
            if spans:
                start,end=max(spans,key=lambda t:t[1]-t[0])
                term=padded[start:end].strip()
                local=m.genshin_library([row],term)
                if local:
                    lib=local[0]
                    source=lib["blend"] if lib["verified"] else lib["source_dir"]
                    ref=lib["preview"]
                    label=lib["matched_collection"] or row["name"]
                    note=f"Local collection for review — {label}  {source}  • compare {ref}  • {row['url']}"
                else:
                    note=f"External reference only — {row['name']}  {row['url']}"
                leads.append((start,end,note))
        # Specific phrases take priority over embedded generic aliases.
        lines.extend([line for a,b,line in sorted(leads)
                      if not any(i<=a and b<=j and (i,j)!=(a,b) for i,j,_ in leads)][:4])
        lines.append("Check the live directory, model preview and terms. Commercial uses including "
                     "monetized videos are restricted. "+m.genshin_catalog()["terms"])
    return "\n".join(lines)


def decision(event, text):
    """Only a separate, scoped user response can activate a held operation."""
    reply=re.fullmatch(r"(approve|reject)\s+asset\s+([a-f0-9]{10})(?:\s*\|\s*([^\r\n]{3,240}))?",
                       text.strip(),re.I)
    if not reply:
        return None
    sid=session(event)
    key=reply[2].lower()
    row=lookup(key)
    if not sid or row.get("session")!=sid:
        return "No current asset request matches that code in this chat. Keep the item paused."
    if reply[1].lower()=="reject":
        row["decision"]="rejected"
        remember(key,row)
        return f"User declined {row['target']}. Keep the item paused."
    if not reply[3] or not reply[3].strip() or reply[3].strip().startswith("<"):
        return "The requested look is still missing. Ask for the style or exact reference before replacing this asset."
    if row["decision"]=="rejected":
        return "This proposal was declined. Revisit the design with the user before proposing a different change."
    row.update(decision="draft",time=time.time())
    remember(key,row)
    return (f"User authorized the specific {row['kind']} draft for {row['target']}. "
            "Follow the style in this user message. Check the preview against it. This does not "
            "authorize any other target, publishing, or marking a candidate approved.")


def hold(event, change, why):
    sid=session(event)
    target=change["target"]
    kind=change["kind"]
    msg=f"Asset manager paused {kind} at {target}. {why} "
    if kind=="unsafe-sync":
        return msg+"Use the textured runtime sources. Check the background texture pipeline before any bulk sync."
    if not sid:
        return msg+RULE
    # A grant applies to exactly this proposed edit, never an entire project or shell.
    fingerprint=json.dumps([sid,event["tool_name"],event["tool_input"],target],
                           sort_keys=True,ensure_ascii=True)
    code=digest(fingerprint)[:10]
    cur=lookup(code)
    if cur.get("session")==sid and cur.get("digest")==digest(fingerprint):
        if cur["decision"]=="draft":
            return ""
        if cur["decision"]=="rejected":
            return msg+"This draft was declined. Do not repeat it."
    else:
        remember(code,dict(session=sid,target=target[:300],kind=kind,time=time.time(),
                           digest=digest(fingerprint),decision="pending"))
    return (msg+"Look up the source with AssetTools.ps1 find. Reuse the correct existing asset. "
            "For gaps, check Genshin Impact on The Models Resource with find --genshin and live search. "
            "If a replacement is needed or the style is unclear, describe this proposed asset and ask "
            f"the user to reply 'Approve asset {code} | <style or reference>' or 'Reject asset {code}'. "
            "Only submit the user's chosen draft. Keep other assets moving.")


def pending(event, change, data):
    target=change["target"]
    kind=change["kind"]
    if kind in {"shot", "source"}:
        p=ROOT/target
        engine=next((d for d in p.parents if d.is_relative_to(ROOT) and
                     (d/"src/shot.js").is_file() and (d/"assets").is_dir()),None)
    if kind=="shot":
        result=m.shot_check(change["refs"],data,engine)
        issues=[r["asset"]+" "+r["reason"] for r in result if r["decision"]!="REUSE"]
        if not issues and result and engine:
            return ""
        why=" | ".join(issues) or "Unverified shot or engine path."
    elif kind=="source":
        issues=[]
        sample=target.startswith("Butterfly Sample/")
        project=("red-tide" if target.startswith("Butterfly - Red Tide/") else
                 "harbour" if "Roblox Asset Review/" in target or sample else
                 "campus" if target.startswith("Campus Animation/") else None)
        for ref in change["refs"]:
            rel=m.rel(ref)
            if rel.startswith("assets/") and project=="campus":
                if not engine or m.shot_check([rel],data,engine)[0]["decision"]!="REUSE":
                    issues.append(ref)
                continue
            try:
                source=Path(rel)
                if project=="red-tide" and rel.startswith(("/source/","source/")):
                    source=ROOT/"Butterfly - Red Tide"/rel.lstrip("/")
                elif sample and rel.startswith(("cast/","dragon/","pier/","fort/","town/","props/","vorath/")):
                    source=ROOT/"Butterfly Sample"/source
                elif not source.is_absolute():
                    source=(ROOT if rel.startswith("Campus Animation/") else p.parent) / source
                source=source.resolve(strict=True).relative_to(ROOT).as_posix()
            except (ValueError,OSError):
                issues.append(ref)
                continue
            if project=="red-tide" and not source.startswith("Butterfly - Red Tide/source/"):
                issues.append(ref)
                continue
            if sample:
                if not source.startswith("Butterfly Sample/"):
                    issues.append(ref)
                    continue
                local=source.removeprefix("Butterfly Sample/")
                if local.startswith(("cast/","pier/","town/","fort/")):
                    original="Campus Animation/Roblox Asset Review/Film/"+local
                    if m.same_file(ROOT/source,ROOT/original):
                        source=original
            elif source.startswith("Butterfly Sample/"):
                issues.append(ref)
                continue
            rows=[r for r in data["assets"] if project and r["profile"]==project
                  and source in [r["path"],*r.get("companions",[])] and not m.assess(r,data)]
            if not rows:
                issues.append(ref)
        if change["refs"] and not issues:
            return ""
        why="Verify exact project source and style for "+", ".join(issues)
    else:
        why=change["detail"]
    return hold(event,change,why[:550])


def run(event):
    cwd=Path(event.get("cwd") or ROOT).resolve()
    if not cwd.is_relative_to(ROOT):
        return {}
    name=event.get("hook_event_name")
    if name=="UserPromptSubmit":
        text=event.get("prompt","")
        answer=decision(event,text)
        return output(name,answer if answer is not None else prompt_context(text,m.registry()))
    if name=="SubagentStart":
        if event.get("agent_type")=="world-builder":
            return output(name,"Use world-builder/SKILL.md and World Builder/Memory.md. Inspect map "
                               "views and local variants. Return the packet to the coordinator for "
                               "asset-manager review. Leave decisions and earlier productions untouched.")
        if event.get("agent_type")=="asset-manager":
            return output(name,"You are the asset-manager reviewer. Inspect sources and visuals directly. "
                               "Check local sources first, then Genshin Impact on The Models Resource for gaps. "
                               "Return REUSE or HOLD for each item without building or delegating.")
        return output(name,"For 3D asset work in this workspace only. "+RULE)
    if name!="PreToolUse":
        return {}
    from changes import changes
    edits=changes(event,ROOT)
    if not edits:
        return {}
    data=m.registry()
    problems=[]
    # One decision per target and tool call, even if a mesh and its export are both present.
    edits.sort(key=lambda item: {"unsafe-sync":0,"geometry":1,"model-write":2}.get(item["kind"],3))
    held=set()
    for edit in edits:
        if edit["target"] in held:
            continue
        problem=pending(event,edit,data)
        if problem:
            held.add(edit["target"])
            problems.append(problem)
    if problems:
        return deny("\n".join(dict.fromkeys(problems))[:3000])
    return output(name,"Asset source check passed for the detected change. Compare the actual look before delivery.")


if __name__=="__main__":
    event={}
    try:
        event=json.load(sys.stdin.buffer)
        result=run(event)
    except Exception as exc:
        reason="3D manager could not complete its check ("+type(exc).__name__+"). Inspect asset-manager and run AssetTools.ps1 status."
        if event.get("hook_event_name")=="PreToolUse" and ASSET.search(str(event.get("tool_input",""))):
            result=deny(reason)
        else:
            result={"systemMessage":reason}
    print(json.dumps(result,ensure_ascii=True))
