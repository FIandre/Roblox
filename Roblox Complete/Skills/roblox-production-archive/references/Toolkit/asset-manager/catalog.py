"""Build the local Obsidian reference note from the register. No source files are copied."""
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote
import os
import tempfile


def clean(value):
    return " ".join(str(value).split()).replace("|",r"\|").replace("[",r"\[").replace("]",r"\]")


def url(path):
    if Path(path).is_absolute() or ".." in Path(path).parts:
        raise ValueError("Expected a source in this vault")
    return "../"+quote(path,safe="/-._")


def link(path, label=None):
    return f"[{clean(label or Path(path).name)}]({url(path)})"


def preview(row):
    if not row.get("preview"):
        return "Inspect source"
    return f"![{clean(row['name'])}\\|145]({url(row['preview'])})"


def render(data):
    assets=data["assets"]
    lines=["# 3D source guide","",
           f"{len(assets)} documented entries · {sum(bool(r.get('preview')) for r in assets)} with previews","",
           "[Search the visual library](../Asset%20Library/index.html) · [Category indexes](../Asset%20Library/README.md)","",
           "Search this note for a name or alias. Open the evidence and confirm the production first. "
           "A face or material swatch only shows that detail. When the source or style is unclear, "
           "hold the candidate. For cinematic work, the builder can resolve routine gaps in a separate draft under independent review.","",
           "Use `.\\AssetTools.ps1 check --project harbour Nixon` or "
           "`.\\AssetTools.ps1 check --project campus Nixon` for a live version check. "
           "This note is a snapshot. Update the [registry](registry.json) and run "
           "`.\\AssetTools.ps1 catalog` to refresh it. See the [review workflow](WORKFLOW.md).","",
           "## Genshin Impact library","",
           "Browse the "+link("Asset Library/Genshin Impact/README.md","local collection")+
           " for previews, Blender collections, original files and credits. "
           "Run `.\\AssetTools.ps1 find --genshin` for all listings or "
           "`.\\AssetTools.ps1 find --genshin \"stone lantern\"` for a specific source. "
           "The library is for selection. Existing production bindings stay in effect.","",
           "## Names that need a second look","",
           "| Search | First source | Second source |",
           "| --- | --- | --- |"]
    names=defaultdict(list)
    for row in assets:
        for alias in [row["name"],*row.get("aliases",[])]:
            key=alias.casefold()
            if row not in names[key]:
                names[key].append(row)
    for label,rows in names.items():
        if len(rows)<2:
            continue
        def tile(row):
            return (preview(row)+"<br>"+row["profile"].title()+" · "+link(row["path"],row["name"])
                    +"<br>"+row["status"])
        lines.append("| **"+clean(label)+"** | "+tile(rows[0])+" | "+"<br>".join(map(tile,rows[1:]))+" |")
    for project,profile in data["profiles"].items():
        group=[r for r in assets if r["profile"]==project]
        lines+=["",f"## {project.title()}","",profile["style"],"",
                " · ".join(link(ref) for ref in profile["references"]),""] 
        for kind in dict.fromkeys(r["kind"] for r in group):
            lines += [f"### {project.title()} · {kind.title()}","",
                      "| Preview | Name and source | Status and evidence |",
                      "| --- | --- | --- |"]
            for r in sorted((r for r in group if r["kind"]==kind),key=lambda x:x["name"].casefold()):
                identity="**"+clean(r["name"])+"**<br>"+link(r["path"])
                if r.get("aliases"):
                    identity+="<br>"+clean(" · ".join(r["aliases"]))
                evidence="**"+clean(r["status"])+"** · "+link(r["evidence"],"Evidence")
                if r.get("note"):
                    evidence+="<br>"+clean(r["note"])
                lines.append("| "+preview(r)+" | "+identity+" | "+evidence+" |")
            lines.append("")
    return "\n".join(lines)


def write(data):
    path=Path(__file__).resolve().parent/"3D source guide.md"
    text=render(data)
    with tempfile.NamedTemporaryFile("w",dir=path.parent,encoding="utf8",delete=False) as f:
        tmp=Path(f.name)
        f.write(text)
    try:
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)
    print(path)
