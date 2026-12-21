"""Rebuild the portable library index from matching, independently checked package and intake reports."""
from pathlib import Path
from hashlib import sha256
from urllib.parse import quote
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from intake_genshin import BOOK, LIB, ident, record_json


def need(ok, why):
    if not ok:
        raise ValueError(why)


def digest(rel):
    path=(LIB/rel).resolve(strict=True)
    need(path.is_relative_to(LIB.resolve()), f"Invalid local path {rel}")
    return sha256(path.read_bytes()).hexdigest()


def row(item):
    key=ident(item)
    intake=f"Intake/{key}.json"
    report=f"Reports/{key}.json"
    src,pkg=[json.loads((LIB/p).read_text(encoding="utf-8")) for p in (intake, report)]
    need(src["id"]==pkg["id"]==key and src["url"]==pkg["source"]==item["url"],key)
    need(pkg["verified"] and pkg["blend_sha256"]==digest(pkg["blend"]), f"Check package {key}")
    need(all(r["moved"] and r["restored"] for r in pkg["rig_checks"]),f"Check rig {key}")
    catalog=(LIB/'Blender/blender_assets.cats.txt').read_text(encoding="utf-8")
    need(pkg["catalog_id"]+":"+pkg["catalog"]+":" in catalog, f"Catalog entry missing {key}")
    root=src["source_dir"]
    raw={root+'/'+e['path']:e['sha256'] for e in src['files']}
    need(len(raw)==item['file_count'], f"File count changed {key}")
    need(raw=={k:v for k,v in pkg["inputs"].items() if k.startswith("Sources/")},f"Source changed {key}")
    for p,h in pkg["inputs"].items():
        need(digest(p)==h,f"Source or preview changed {p}")
    need(set(pkg['image_sources'].values())<=set(raw),f"Foreign map in {key}")
    variants=[]
    for name in pkg['collections']:
        stat=pkg["stats"][name]
        model=pkg['models'][name]
        dae=str(Path(model).with_suffix('.dae').as_posix())
        thumb=pkg["previews"][name]
        need(model in raw and dae in raw and thumb in pkg['inputs'],f"Missing companion for {model}")
        tris=sum(g["triangles"] for g in stat["geometry"].values() if not g["hidden"])
        need(tris>0,"No visible faces "+name)
        variants.append(dict(collection=name,fbx=model,dae=dae,preview=thumb,bones=stat["bones"],
                             triangles=tris,meshes=stat['meshes']))
    need(len(variants)==src['counts']['fbx']==src['counts']['dae'],f"Missing variant in {key}")
    return dict(id=key,name=item['name'],section=item['section'],url=item['url'],submitter=item['submitter'],
                aliases=item['aliases'],parts=item.get('parts',[]),status='review-only',source_dir=root,
                intake=intake,report=report,counts=src['counts'],archive_sha256=src['archive_sha256'],
                fbx=[v['fbx'] for v in variants],dae=[v['dae'] for v in variants],preview=variants[0]['preview'],
                variants=variants,rig_checks=len(pkg['rig_checks']),
                **{k:pkg[k] for k in ('catalog','catalog_id','collections','verified','blend','blend_sha256',
                                       'packed_images','warnings','hidden_proxies','hidden_uv_copies')})


def link(label,path):
    return f"[{label}]({quote(path, safe='/')})"


def write_guide(assets,totals):
    lines=[
        "# Genshin Impact · 3D asset library","",
        "[Browse all models](index.html) · [Contact sheet](Previews/Index.jpg) · [Agent manifest](manifest.json) · [Blender library](Blender/)","",
        f"{len(assets)} source listings · {totals['collections']} Blender collections · {totals['rig_checks']} checked rigs · {totals['png']} original texture files",
        "",
        "## Choose a model","",
        "Search from the Roblox workspace. Open the preview for the exact collection, especially when one listing contains several models.",
        "",
        "```powershell",r".\AssetTools.ps1 find --genshin --json",r'.\AssetTools.ps1 find --genshin "Geovishap"',r'.\AssetTools.ps1 find "stone lantern"',"```",
        "",
        "For Blender, append the named collection from the listed file. Opening a multi-model file shows its primary subject. Use **File → Append → Collection** for the other entries. The [Blender folder](Blender/) is the root for Asset Browser catalogs. Keep the file with its catalog. Use a working copy for edits.",
        "",
        "For a script, read `assets[].variants[]` from [manifest.json](manifest.json). Join each relative path to the folder containing the manifest. Pass the exact collection name and its parent’s `blend` path, or load that variant’s original FBX with its texture folder. DAE provides a second format for the same model. The CLI returns paths relative to the Roblox workspace.",
        "",
        "Technical verification covers Blender 4.2.3 LTS. Every package reopened and its marked collections appended into an empty file. Reports record geometry, UVs, linked image sources, embedded previews and reversible pose checks. A rig check tests a representative joint. It does not establish animation coverage or compatibility with a game engine.",
        "",
        "The library supports private review. Keep an existing production’s chosen design. Hold uncertain matches. For cinematic work the builder may develop a separate draft under independent review. Each listing links to The Models Resource. Adverse56 is the uploader. The [site terms]("+BOOK['terms']+") prohibit commercial use of these game assets, including monetized videos. Download access alone does not grant publication rights.",
        "",
        "![One representative per listing](Previews/Index.jpg)",""]
    section=None
    for i,a in enumerate(assets):
        if a['section']!=section:
            section=a['section']
            lines+=['## '+section,'','| Collection | Preview | Package | Source files | Records |',
                     '| --- | --- | --- | --- | --- |']
        for v in a['variants']:
            refs=[v['collection'],link('View',v['preview']),link('Blender',a['blend']),
                  ' · '.join([link('FBX',v['fbx']),link('DAE',v['dae']),link('Folder',a['source_dir']+'/')]),
                  ' · '.join([f"[{a['id']}]({a['url']})",link('Files',a['intake']),link('Checks',a['report'])])]
            lines+=['| '+' | '.join(refs)+' |']
        if i+1==len(assets) or assets[i+1]['section']!=section:
            lines+=['']
    lines+=["## Source and display notes","",
            "- Original files are preserved under `Sources/<section>/<listing ID>`. Each intake record lists its ZIP name, archive digest and individual SHA-256 values. The original ZIPs remain in Downloads. The library works without them.",
            "- The Cat folder includes seven alternate texture folders. The tea table, stool and tea service are separate collections. The Narwhal bundle contains six subjects. Compare the three Dvalin previews before choosing one.",
            "- Overlapping alternate UV meshes and named shadow or occlusion meshes remain in the Blender files with visibility off where recorded. Check `hidden_uv_copies` and `hidden_proxies` before changing them. Original UVs and transforms remain intact.",
            "- Blender packs the files its imported materials reference. Separate effect maps and other unused textures remain in Sources. Preview lighting and imported materials approximate the appearance. The game’s shaders are outside this library.",
            "",
            "For maintenance, [rebuild and check the index](../../asset-manager/index_genshin.py) after a verified change. This checks all original source, preview and package digests against intake and Blender reports. Keep extractions and packaging separate from production files.",""]
    (LIB/'README.md').write_text('\n'.join(lines),encoding='utf-8')


def build():
    assets=[row(r) for r in BOOK["listings"]]
    totals={k:sum(r["counts"][k] for r in assets) for k in ('fbx','dae','png')}
    totals.update(listings=len(assets),collections=sum(len(a['collections']) for a in assets),
                  rig_checks=sum(a['rig_checks'] for a in assets),packed_images=sum(a['packed_images'] for a in assets))
    record_json(LIB/'manifest.json',dict(schema=1,game=BOOK['game'],platform=BOOK['platform'],provider=BOOK['provider'],
            directory=BOOK['directory'],terms=BOOK['terms'],scope="Local review, no automatic production substitution",
            paths_relative_to="manifest.json parent",totals=totals,assets=assets))
    write_guide(assets,totals)
    template=HERE/'genshin_gallery.html'
    if template.exists():
        gallery=[{**{k:a[k] for k in ('id','section','name','blend','url','aliases','report','source_dir')},**a['variants'][i]}
                 for i in range(max(len(a['variants']) for a in assets)) for a in assets if i<len(a['variants'])]
        code=template.read_text(encoding="utf-8")
        need(code.count('<!--ENTRIES-->')==1,"Missing gallery placeholder")
        payload=json.dumps(gallery,ensure_ascii=False).replace('<',r'\u003c')
        (LIB/'index.html').write_text(code.replace('<!--ENTRIES-->',payload),encoding='utf-8')
    print(totals)


if __name__=='__main__':
    build()
