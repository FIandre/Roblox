from PIL import Image, ImageDraw
from pathlib import Path
import sys
d=Path(sys.argv[1])
files=sorted(d.glob('*.png'))
n=min(6,len(files))
w,h=162,288
sheet=Image.new('RGB',(w*n,((len(files)+n-1)//n)*(h+16)))
draw=ImageDraw.Draw(sheet)
for i,p in enumerate(files):
    x=i%n*w;y=i//n*(h+16)
    sheet.paste(Image.open(p).convert('RGB').resize((w,h)),(x,y));draw.text((x+6,y+h),p.stem)
sheet.save(d.with_suffix('.jpg'),quality=94)
