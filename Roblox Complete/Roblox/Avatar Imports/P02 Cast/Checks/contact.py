from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
roles=json.loads((root/'Sources/Studio.json').read_bytes())
order=[0,11,6,5,1,2,3,4,7,8,9,10,12]
im=Image.new('RGB',(1152,5*346+95),'#f5f4f1');dr=ImageDraw.Draw(im)
fnt=lambda face,size:ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',size)
dr.text((24,16),"P02   /   Character sources",font=fnt("georgiab",34),fill='#142037')
dr.text((26,65),"ROBLOX   /   BLENDER REVIEW                                          18 DECEMBER 2026",font=fnt("arialbd",14),fill='#355878')
for i,j in enumerate(order):
 d=roles[j];ph=root/'Blender'/(d['name']+'.png');x=i%4*288+12;y=i//4*346+98
 if not ph.exists():continue
 a=Image.open(ph).convert('RGBA');a.thumbnail((264,278));dr.rounded_rectangle((x,y,x+264,y+274),9,fill='#d7e2eb' if i<10 else '#e6dcd3');im.paste(a,(x+(264-a.width)//2,y),a)
 label=d['label'] if i!=0 else 'Sukuna in Megumi’s body'
 if i==12: label='Rabbit Escape · mesh only'
 dr.text((x+3,y+281),label,font=fnt("arialbd",17),fill='#142037')
 dr.text((x+3,y+305),d['rig']+'   /   '+d['kind'].upper()+'  '+d['asset'],font=fnt('consola',14),fill='#30485e')
dr.text((315,1494),'Supplementary sources',font=fnt('georgiab',24),fill='#142037')
dr.multiline_text((315,1540),'The damaged Sukuna profile, biwa and rabbit swarm are separate references.\nThe rabbit texture was unavailable in Studio. Agito has no snake tail.\nThe R6 and R15 labels describe the original Roblox rigs. The Blender files\ncontain static meshes with packed textures where available.',font=fnt('arial',18),fill='#34435a',spacing=10)
dr.text((315,1700),'Source IDs and side-by-side references are in the accompanying guide.',font=fnt('arialbd',16),fill='#355878')
im.save(root/'Cast.jpg',quality=94,subsampling=0)
