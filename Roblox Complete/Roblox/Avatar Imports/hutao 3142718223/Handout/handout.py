"""Draw the Director's A4 character reference from the saved source evidence."""
import argparse
import json
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from PIL import Image
from pypdf import PdfReader
import subprocess

here = Path(__file__).resolve().parent
root = here.parent
src = root / "Source"
review = here / "Verification"
review.mkdir(exist_ok=True)
cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("--blend", default="Avatar.blend")
cli.add_argument("--preview", default="Preview.png")
cli.add_argument("--box", nargs=4, type=float, help="Visible extent in the preview, in pixels (left top right bottom)")
cli.add_argument("--collection",default="hutao 3142718223")
args = cli.parse_args()
assert args.collection and (root / args.blend).is_file() and (root / args.preview).is_file()
assert all((src/"OBJ"/n).is_file() for n in ("Avatar.obj","Avatar.mtl"))
assert len(list((src/"OBJ").glob("*.png"))) == 6
if not args.box:
    with Image.open(root/args.preview) as preview:
        assert "A" in preview.getbands(), "Specify --box for an opaque proof."
        args.box = preview.getchannel("A").getbbox()
    assert args.box
pdf = review / "Layout.pdf"
def read(name):
    return json.loads((src / (name + ".json")).read_text(encoding="utf-8-sig"))
who, st, look = map(read, ("Account", "Studio", "Appearance"))
appearance = st["appearance"]
assert who["id"] == 3142718223 and who["displayName"] == "hutao"
assert appearance["rig"] == look["playerAvatarType"] == "R15"
assert len(appearance["ids"]) == 5 and len(st["finalPlacement"]["joints"]) == 15
outfit = set(appearance["body"] + appearance["clothes"] + [v["AssetId"] for v in appearance["ids"]])
assert outfit == {v["id"] for v in look["assets"] if v["assetType"]["name"] != "MoodAnimation"}
profile = st["profile"] + "?friendshipSourceType=PlayerSearch"
for alias, file in {"Body": "segoeui", "Bold":"segoeuib", "Display": "georgiab", "Serif": "georgia", "Mono": "consola"}.items():
    pdfmetrics.registerFont(TTFont(alias, "C:/Windows/Fonts/" + file + ".ttf"))
W, H = A4
left = 34
right = W-left
width = right-left
ink, red, muted = "#281E26", "#982D36", "#564D55"
paper, line = "#FFFCF8", "#D3C7BF"
c = Canvas(str(pdf), pagesize=A4, pageCompression=1)
c.setCreator("Director handout")
c.setAuthor("Avatar reference")
c.setTitle("hutao | Director's character reference | 16 December 2026")
c.setSubject("R15 wardrobe, proportions and Blender handoff for Roblox user 3142718223")
def rect(x, y, w, h, col):
    c.setFillColor(HexColor(col))
    c.rect(x, H-y-h, w,h,stroke=0,fill=1)
def measure(t,font,size,space=0):
    return pdfmetrics.stringWidth(t,font,size) + max(0,len(t)-1)*space
def txt(x,y,t,size=11.4,font="Body",color=ink,align="left",space=0,limit=None):
    w = measure(t,font,size,space)
    if limit:
        assert w <= limit + 0.1, (w, limit, t)
    x -= w*{"left":0,"right":1,"center":.5}[align]
    assert x >= left - .1 and x+w <= right+.1, (t,x,w)
    b = c.beginText(x,H-y)
    b.setFont(font,size)
    b.setFillColor(HexColor(color))
    b.setCharSpace(space)
    b.textOut(t)
    b.setCharSpace(0)
    c.drawText(b)
    return w
def rows(x,y,t,size=11.4,leading=15.5,limit=None,font="Body",color=ink):
    limit = limit or (right-x)
    lines = [""]
    for word in t.split():
        joined = (lines[-1]+" "+word).strip()
        if measure(joined,font,size) <= limit:
            lines[-1] = joined
        else:
            lines.append(word)
    for i,ln in enumerate(lines):
        txt(x,y+i*leading,ln,size,font,color,limit=limit)
    return len(lines)

rect(0,0,W,H,paper)
rect(left,28,width,2.3,red)
txt(left,50,"DIRECTOR   /   CHARACTER REFERENCE",9,"Bold",red,space=1.15)
txt(right,50,"16 DECEMBER 2026",9,"Bold",red,"right",1.15)
txt(left,103,who["displayName"],44,"Display")
txt(right,80,"@" + who["name"] + "    /    R15",13,"Bold",ink,"right")
link = st["profile"].removeprefix("https://")
lw = txt(right,101,link,10.6,"Body",red,"right")
rect(right-lw,103.4,lw,.45,red)
c.linkURL(profile,(right-lw,H-106,right,H-88),relative=0,thickness=0)
views = [
    ("ROBLOX PROFILE",src/"Profile.png",(276,121,486,610),"#DCD2CE"),
    ("STUDIO FRONT",src/"Studio front.jpg",(437,85,823,886),"#D3E0E5"),
    ("STUDIO BACK",src/"Studio back.jpg",(370,27,848,871),"#D3E0E5"),
]
views.append(("BLENDER",root/args.preview,args.box,"#DCD2CE"))
gap = 5
fw = (width-gap*(len(views)-1))/len(views)
fy,fh = 124,224
for i,(cap,path,box,bg) in enumerate(views):
    fx = left + (fw + gap) * i
    raw = ImageReader(str(path))
    w,h = raw.getSize()
    x0,y0,x1,y1 = box
    scale = min(fh*.903/(y1-y0),(fw-8)/(x1-x0))
    ox,oy = fx+fw/2-(x0+x1)*scale/2, fy+fh*.481-(y0+y1)*scale/2
    if path.suffix.lower() == ".jpg":
        oy = max(fy+fh-h*scale,min(oy,fy))
    rect(fx,fy,fw,fh,bg)
    c.saveState()
    p = c.beginPath()
    p.rect(fx,H-fy-fh,fw,fh)
    c.clipPath(p,stroke=0,fill=0)
    c.drawImage(raw,ox,H-oy-h*scale,w*scale,h*scale,mask="auto")
    c.restoreState()
    txt(fx+fw/2,fy+fh+17,cap,8.8,"Bold",muted,"center",.95,limit=fw)
txt(left,408,"Use the saved outfit",20,"Serif")
txt(right,407,"Avatar Imports / hutao 3142718223",10.6,"Mono",muted,"right")
rect(left,422,width,.65,line)

model = args.blend
group = args.collection
steps = [
    ("Open "+model+" in Blender and save a working copy.",
     "The live profile can change. Use this copy to keep the same R15 body and all five accessories."),
    ("To add the avatar to an existing scene, use File > Append.",
     "Open "+model+", choose Collection > "+group+" and click Append."),
    ("Move “Avatar | hutao” to place all 20 parts together. Check textures in Material Preview.",
     "This static model has 15 pivots and no armature. Source/Studio.json lists the joint positions."),
]
for i,(title,step) in enumerate(steps):
    y = 444+i*44
    txt(left,y,f"{i+1:02d}",11.3,"Bold",red)
    txt(left+29,y,title,11.6,"Bold",ink,limit=width-29)
    txt(left+29,y+16,step,11.1,"Body",ink,limit=width-29)
txt(left,594,"Continuity checks",20,"Serif")
rect(left,608,width,.65,line)
checks = [
    ("Face and hat", "Keep the orange Plum Blossom Eyes visible under the Walnut Hair fringe. The red flowers on the Hutao Hat sit on the avatar’s left."),
    ("Silhouette", "Keep the slim torso, block legs, embroidered coat tails and red sock bands. Source/Appearance.json lists the original scales and item IDs."),
    ("Red Ghost", "The white ghost floats behind the avatar’s right shoulder. In front view, look for its red markings on the viewer’s left."),
]
for i,(head,body) in enumerate(checks):
    y = 629+i*46
    txt(left,y,head,11.2,"Bold",red)
    assert rows(left+99,y,body,11.1,15.4) <= 2
rect(left,769,width,.8,red)
txt(left,789,"If a part is missing, check Source/OBJ and ask the owner before replacing it.",11.3,"Bold",ink)
txt(left,807,"The owner decides whether to cast this avatar. Check publication rights separately.",10.4,"Body",muted)
c.showPage()
c.save()
reader = PdfReader(str(pdf))
assert len(reader.pages)==1
page=reader.pages[0]
contents=page.extract_text()
assert all(phrase in contents for phrase in [who["name"],str(who["id"]),"16 DECEMBER 2026","Red Ghost","Studio.json","Appearance.json"])
assert page["/Annots"][0].get_object()["/A"]["/URI"] == profile
assert all(s in contents for s in (model,group,"BLENDER"))
subprocess.run(["pdftoppm","-singlefile","-r","135","-png",str(pdf),str(review/pdf.stem)],check=True)
pdf = pdf.replace(here/"Director.pdf")
print(pdf.name, pdf.stat().st_size, "bytes, 1 page, profile link verified")
