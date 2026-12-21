from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import shutil
here=Path(__file__).resolve().parent
out=here.parent/'Review'
(out/'Angles').mkdir(exist_ok=True)
for src in (here/'Work').glob('* 3q.png'):shutil.copyfile(src,out/'Angles'/src.name.replace(' 3q',''))
fonts=Path('C:/Windows/Fonts')
paper='#F6F4EE';ink='#132533';accent='#08695C'
def write(x,y,label,size,style='segoeui',color=ink):
 font=ImageFont.truetype(str(fonts/(style+'.ttf')),size)
 draw.text((x,y),label,font=font,anchor='lt',fill=color)
def sheet(views,name,top,display):
 global draw
 width=494;gap=20;margin=38
 img=Image.new('RGB',(margin*2+width*len(views)+gap*(len(views)-1),margin+78+width+123),paper)
 draw=ImageDraw.Draw(img)
 write(margin,30,top,43,'georgiab')
 title=ImageFont.truetype(str(fonts/'seguisb.ttf'),20)
 draw.text((img.width-margin,49),display,font=title,anchor='rt',fill=accent)
 for i,(view,heading,description) in enumerate(views):
  x=margin+(width+gap)*i
  y=103
  pic=Image.open(out/(view+'.png')).convert('RGBA')
  panel=Image.new('RGB',pic.size,'#485462');panel.paste(pic,mask=pic.getchannel('A'))
  img.paste(panel.resize((width,width),Image.Resampling.LANCZOS),(x,y))
  write(x,y+width+24,heading,31,'segoeuib',accent if i==1 else ink)
  write(x,y+width+72,description,23,'segoeui','#354655')
 img.save(out/name,quality=96,subsampling=0,optimize=True)
sheet([('Current','Current','About 113 × 108 px on the face'),('Blue smirk','Blue smirk','416 × 416 px  ·  Closest new design'),('Original HD','Original HD','1024 × 1024 px  ·  Same artwork')],'Compare.jpg','Sukuna in Megumi’s body','P02     /     FACE REVIEW')
sheet([('Blue smirk','Blue smirk','Blue-gray eyes and a darker skin tone'),('Red smirk','Red smirk','Four red eyes and bolder markings'),('Red glare','Red glare','Bright eyes and a stern expression')],'Alternatives.jpg','Three alternate designs','P02     /     416 × 416 PX EACH')
