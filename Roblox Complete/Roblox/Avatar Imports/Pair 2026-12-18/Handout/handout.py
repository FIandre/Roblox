"""Build the Director handout from the saved photos, renders and P02 cast notes."""
from pathlib import Path
import argparse
import csv
import json
import subprocess
from PIL import Image
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--layout", action="store_true", help="Check type and profile framing before the renders arrive.")
args = parser.parse_args()
here = Path(__file__).resolve().parent
base = here.parents[1]
review = here / "Verification"
review.mkdir(exist_ok=True)
path = review / "Director.pdf"
subjects = [
    dict(uid="7600721691", title="GOJO", handle="gojo349220",
         accent="#205184", ground="#D9E4F0", rule="#C0CDD9",
         face=(343,203,173), blender=(456,336,245), meshes=15,
         notes="Bright blue eyes show under the pale, spiked hair. A silver tassel hangs at the chest. The checked black scarf trails down the back of the white haori.",
         difference="The haori hides both upper arms. The export omits those meshes and keeps both shoulder pivots.",
         items=[("Shirt",14209247957), ("Pants",14209258718), ("JacketAccessory",94429574434499), ("HairAccessory",110686884087484)]),
    dict(uid="10149751091", title="SUKUNA", handle="salaadk1ng",
         accent="#8B2E42", ground="#EADBDC", rule="#D6C3C5",
         face=(341,179,177), blender=(462,325,249), meshes=16,
         difference="The profile shows one arm raised. In the Blender file, both arms rest at the sides.",
         notes="The pink hair sweeps back above dark forehead markings. Thin stripes frame the red eyes. A high red collar and gold buttons stand out against the navy uniform.",
         items=[("Shirt",14608526616), ("Pants",14919137077), ("HairAccessory",140386239203240)]),
]
for alias, name in [("Display","georgiab"),("Serif","georgia"),("Body","segoeui"),
                    ("Bold","segoeuib"),("Mono","consola")]:
    pdfmetrics.registerFont(TTFont(alias, "C:/Windows/Fonts/" + name + ".ttf"))
W,H=A4
L = 33
R = W-L
width = R-L
ink = "#191F2B"
secondary = "#40495B"
sheet = "#FFFDFC"
canvas=Canvas(str(path),pagesize=A4,pageCompression=1)
canvas.setTitle("GOJO and SUKUNA | Avatar snapshots and P02 cast review | 18 December 2026")
canvas.setSubject("Two static Blender imports and the outstanding P02 cast requirements")
canvas.setAuthor("Avatar Imports")
canvas.setCreator("Director handout")
def rect(x,y,w,h,col):
    canvas.setFillColor(HexColor(col))
    canvas.rect(x,H-y-h,w,h,stroke=0,fill=1)
def measure(s,font,size,tracking=0):
    return pdfmetrics.stringWidth(s,font,size) + tracking*max(0,len(s)-1)
def line(x,y,s,size=11.0,font="Body",color=ink,align="left",tracking=0,limit=None):
    w=measure(s,font,size,tracking)
    if limit is not None:
        assert w <= limit+.001,(w,limit,s)
    x-=w*dict(left=0,center=.5,right=1)[align]
    assert x>=L-.01 and x+w<=R+.01,(x,w,s)
    body=canvas.beginText(x,H-y)
    body.setFillColor(HexColor(color))
    body.setCharSpace(tracking)
    body.setFont(font,size)
    body.textOut(s)
    body.setCharSpace(0)
    canvas.drawText(body)
    return w
def paragraph(x,y,s,size=11,leading=15,limit=None,nmax=4):
    limit=limit or R-x
    lines=[""]
    for word in s.split():
        test=(lines[-1]+" "+word).strip()
        if measure(test,"Body",size)<=limit:
            lines[-1]=test
        else:
            lines.append(word)
    assert len(lines)<=nmax,(len(lines),lines)
    for i,ln in enumerate(lines):
        line(x,y+leading*i,ln,size,limit=limit)
    return len(lines)

class Proof:
    def __init__(self,filename):
        self.raw=ImageReader(str(filename))
        with Image.open(filename) as im:
            assert "A" in im.getbands(), filename
            self.w,self.h=im.size
            left,top,right,bottom=im.getchannel("A").getbbox()
        self.center=((left+right)*.5,(top+bottom)*.5)
        self.dx=right-left
        self.dy=bottom-top
    def frame(self,x,y,w,h,center,zoom):
        # The source stays intact. A PDF clipping path frames the selected detail.
        ox=x+w*.5-center[0]*zoom
        oy=y+h*.5-center[1]*zoom
        canvas.saveState()
        clip=canvas.beginPath()
        clip.rect(x,H-y-h,w,h)
        canvas.clipPath(clip,stroke=0,fill=0)
        canvas.drawImage(self.raw,ox,H-oy-self.h*zoom,self.w*zoom,self.h*zoom,mask="auto")
        canvas.restoreState()

for number,doc in enumerate(subjects,1):
    uid=doc["uid"]
    folder=base/uid
    src=folder/"Source"
    def read(name):
        return json.loads((src/f"{name}.json").read_text(encoding="utf-8-sig"))
    account=read("Account")
    description=read("Appearance")
    studio=read("Studio")
    thumbnail=read("Thumbnail")["data"][0]
    assert uid==str(account["id"])==str(thumbnail["targetId"])
    assert thumbnail["state"]=="Completed"
    title=account["displayName"]
    assert title==doc["title"] and account["name"]==doc["handle"]
    assert description["playerAvatarType"]==studio["rig"]=="R15"
    assert studio["name"]==f"{title} {uid}"
    wardrobe={v["assetType"]["name"]:v["id"] for v in description["assets"]
              if not v["assetType"]["name"].endswith("Animation")}
    assert wardrobe==dict(doc["items"]),wardrobe
    assert set(wardrobe.values()) == {studio["pants"],studio["shirt"],*(a["AssetId"] for a in studio["accessories"])}
    assert all(abs(v-studio["scales"][k])<1e-5 for k,v in description["scales"].items())
    profile=Proof(src/"Profile.png")
    photos=[profile]
    if not args.layout:
        assert (folder/"Avatar.blend").is_file()
        photos += [Proof(folder/"Preview.png"), Proof(folder/"Back.png")]
        assert doc["blender"]
    accent,ground,rule=doc["accent"],doc["ground"],doc["rule"]
    url=studio["profile"]
    bookmark="user-"+uid
    canvas.bookmarkPage(bookmark)
    canvas.addOutlineEntry(title+"  /  "+uid,bookmark,level=0)
    rect(0,0,W,H,sheet)
    rect(L,26,width,2.4,accent)
    line(L,48,"DIRECTOR   /   AVATAR REFERENCE",9.2,"Bold",accent,tracking=1.15)
    line(R,48,f"18 DECEMBER 2026       {number:02d}  /  03",9.2,"Bold",accent,"right",1.05)
    line(L,101,title,39.8,"Display",ink,limit=261)
    line(R,79,"@"+account["name"]+"   /   R15",13,"Bold",ink,"right")
    w=line(R,100,url[8:],10.7,"Body",accent,"right")
    rect(R-w,102.8,w,.5,accent)
    canvas.linkURL(url,(R-w,H-106,R,H-87),relative=0,thickness=0)

    gap=6
    fw=(width-2*gap)/3
    fy,fh=121,220
    visible=min([fh-18]+[(fw-12)*p.dy/p.dx for p in photos])
    for i,caption in enumerate(("ROBLOX PROFILE","BLENDER FRONT","BLENDER BACK")):
        fx=L+(fw+gap)*i
        rect(fx,fy,fw,fh,ground)
        if i<len(photos):
            p=photos[i]
            p.frame(fx,fy,fw,fh,p.center,visible/p.dy)
        line(fx+fw/2,fy+fh+17,caption,8.9,"Bold",secondary,"center",.95,fw)

    detail_width=(fw-gap)/2
    for i,(box,name) in enumerate([(doc["face"],"PROFILE"),(doc["blender"],"BLENDER")]):
        x=L+i*(detail_width+gap)
        rect(x,385,detail_width,77,ground)
        if i<len(photos):
            cx,cy,span=box
            photos[i].frame(x,385,detail_width,77,(cx,cy),detail_width/span)
        line(x+detail_width/2,477,name,8.2,"Bold",secondary,"center",.85,detail_width)
    nx=L+fw+gap+12
    line(nx,402,"Face and outfit",18.5,"Serif")
    paragraph(nx,425,doc["notes"],11.3,15.4)

    line(L,520,"Reuse in Blender",19.2,"Serif")
    line(R,519,f"Avatar Imports/{uid}/Avatar.blend",10.8,"Mono",accent,"right")
    rect(L,533,width,.75,rule)
    steps=[
        ("Open","Use File > Open to inspect the model. Save a working copy before making changes."),
        ("Append",f"In another scene, use File > Append > Avatar.blend > Collection > {title} {uid}."),
        ("Position",f"Select “Avatar | {title}” to move the whole model. Check textures in Material Preview."),
    ]
    for i,(label,txt) in enumerate(steps):
        y=555+i*26
        line(L,y,label,11.3,"Bold",accent)
        line(L+78,y,txt,11.05)

    line(L,653,"Saved item IDs",19.2,"Serif")
    line(R,652,f"{uid}/Source/Appearance.json",10.1,"Mono",secondary,"right")
    rect(L,665,width,.75,rule)
    iw=width/len(doc["items"])
    for i,(kind,item) in enumerate(doc["items"]):
        x=L+i*iw
        label=kind.removesuffix("Accessory")
        if label=="Jacket":
            label="Haori"
        line(x,687,label.upper(),9.1,"Bold",accent,tracking=.86,limit=iw-4)
        line(x,706,str(item),11.6,"Mono",ink,limit=iw-4)
    line(L,735,doc["difference"],10.9,"Body",secondary)
    rect(L,755,width,1,accent)
    line(L,778,f'Static mesh only     /     {doc["meshes"]} mesh groups     /     15 joint pivots     /     No armature',11.5,"Bold",ink)
    line(L,799,"The live profile can change. Use this saved snapshot for the outfit. Pose and lighting may differ.",11,"Body",secondary)
    canvas.showPage()

production = base.parent / "Gojo vs Sukuna" / "P02" / "Production"
def indexed_csv(name,key):
    with (production/name).open(encoding="utf-8-sig",newline="") as stream:
        return {row[key]:row for row in csv.DictReader(stream)}
groups=indexed_csv("Cue sheet.csv","Group")
assets=indexed_csv("Source decisions.csv","ID")
fps=24
assert groups["F02"]["Out exclusive"]=="04:30"
assert int(groups["F02"]["Out frame exclusive"])==fps*270
assert all(assets[term]["P02 status"]=="HOLD" for term in [
    "Gojo","Sukuna","Ritual","Mahoraga","Agito","Memory","Shadows","Witnesses","Wheel"])
assert int(groups["A04"]["Change frame"])==472
assert int(groups["D03"]["Change frame"])==4740
def trigger(group,digits):
    frame=int(groups[group]["Change frame"])
    minute,frame2=divmod(frame,60*fps)
    return f"{minute:02d}:{frame2/fps:0{digits+3}.{digits}f}"
accent="#68435A"
rule="#CEC1C8"
canvas.bookmarkPage("P02")
canvas.addOutlineEntry("P02 cast review","P02",level=0)
rect(0,0,W,H,sheet)
rect(L,26,width,2.4,accent)
line(L,48,"DIRECTOR   /   CAST REFERENCE",9.2,"Bold",accent,tracking=1.15)
line(R,48,"18 DECEMBER 2026       03  /  03",9.2,"Bold",accent,"right",1.05)
line(L,101,"P02 cast review",32.5,"Display")
line(R,80,"PROPOSED EDIT",9.3,"Bold",accent,"right",1)
line(R,101,"04:30   /   24 fps",13,"Bold",ink,"right")
line(L,131,"The proposal adds eight named roles and a younger version of Gojo.",13,"Body")
line(L,164,"CUE",9.2,"Bold",accent,tracking=.8)
line(L+66,164,"TIME",9.2,"Bold",accent,tracking=.8)
line(L+166,164,"CAST AND REQUIRED DETAILS",9.2,"Bold",accent,tracking=.8)
needs=[
    ("A01","A01","Ijichi, Utahime and Gakuganji",
     "The opening ritual includes Gakuganji’s instrument."),
    ("A03","A03","Uraume",
     "Uraume is on the opposite rooftop in Shinjuku."),
    ("B07","B07","Mahoraga and Megumi’s soul",
     "Mahoraga carries a blade and the adaptation wheel. Megumi’s soul appears beneath the wheel."),
    ("C04","E03","Mahoraga returns",
     "The blade emerges from the floor in C04. Mahoraga and the wheel are destroyed in E03."),
    ("D01","D03","Agito",
     f'Gojo defeats the horned, merged beast at {trigger("D03",1)} in D03.'),
    ("F01","F01","Geto and younger Gojo",
     "The airport memory needs a separate face for younger Gojo."),
]
y=174
for a,b,role,info in needs:
    rect(L,y,width,.68,rule)
    line(L,y+18,a if a==b else a+"–"+b,10.7,"Bold",accent,limit=62)
    line(L+66,y+18,groups[a]["In"]+"–"+groups[b]["Out exclusive"],11.1,"Mono",ink,limit=96)
    line(L+166,y+18,role,11.6,"Bold",ink)
    n=paragraph(L+166,y+34,info,10.95,14.4,nmax=2)
    y+=46.5+(n-1)*14.4
assert y<505,y
rect(L,y,width,.68,rule)
line(L,y+23,"Witness cutaways and other airport friends are optional. The rabbits and water jet are separate effects.",10.7,"Body",secondary)
line(L,561,"Lead models on hold",19.2,"Serif")
rect(L,573,width,.75,rule)
cw=(width-26)/2
for i,(label,detail) in enumerate([
    ("GOJO",f'In A04 at {trigger("A04",2)}, Gojo drops his robe and scarf. Use the separate file below for the uncovered arms and torso.\n7600721691/Body without Haori/Avatar.blend'),
    ("SUKUNA","P02 calls for Sukuna in Megumi’s body, with a light wrap and armbands. The supplied profile has pink hair and wears Yuji’s uniform."),
]):
    x=L+i*(cw+26)
    line(x,596,label,10.8,"Bold",accent,tracking=.85)
    if label=="GOJO":
        note,filename=detail.split("\n")
        count=paragraph(x,616,note,11.25,15.3,cw,nmax=4)
        line(x,616+15.3*count+2,filename,10.4,"Mono",accent,limit=cw)
    else:
        paragraph(x,616,detail,11.25,15.3,cw,nmax=5)
rect(L,711,width,1,accent)
line(L,736,"Both imports use R15. R6 is a proposal. No cast assets have P02 approval.",11.8,"Bold",ink)
line(L,771,"SOURCE FILES",9.1,"Bold",accent,tracking=.9)
line(L,790,"Gojo vs Sukuna / P02 / Production",10.9,"Mono",secondary)
line(R,790,"Source decisions.csv   +   Cue sheet.csv",10.9,"Mono",secondary,"right")
canvas.showPage()

canvas.save()
reader=PdfReader(str(path))
assert len(reader.pages)==len(reader.outline)==3
for i,(page,doc) in enumerate(zip(reader.pages,subjects),1):
    s=page.extract_text()
    assert all(t in s for t in (doc["handle"],doc["uid"],"Avatar | "+doc["title"],"18 DECEMBER 2026",
                                "BLENDER FRONT","BLENDER BACK","Static mesh only","Appearance.json"))
    assert all(str(v) in s for _,v in doc["items"])
    assert page["/Annots"][0].get_object()["/A"]["/URI"]==f'https://www.roblox.com/users/{doc["uid"]}/profile'
    assert len(page.images)==(1 if args.layout else 3),len(page.images)
    print(i,doc["title"],len(page.images),"source images. Profile link and identifiers verified.")
cast=reader.pages[2].extract_text()
assert all(t in cast for t in ("Ijichi","Utahime","Gakuganji","Uraume","Megumi","Mahoraga",
    "Agito","Geto","younger Gojo","00:19.67","03:17.5","04:30","24 fps","R15","R6"))
subprocess.run(["pdftoppm","-r","135","-png",str(path),str(review/"Director")],check=True)
if not args.layout:
    path=path.replace(here/"Director.pdf")
print(path, path.stat().st_size,"bytes")
