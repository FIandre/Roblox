"""Compare the decoded master frames before and after rebinding the face."""
from release import *
from PIL import Image, ImageFont, ImageDraw
before=ROOT.parent/'Flashpoint 09'/'Gojo vs Sukuna - Flashpoint 09.mp4'
def stamp(n):
 return n/24 if n<1536 else 64+(n-1536)/30
def frame(file,n):
 seconds=stamp(n)
 args=[*FF,'-v','error','-ss',f'{seconds-.0001:.6f}','-i',file,'-frames:v','1','-an','-pix_fmt','rgb24','-f','rawvideo','-']
 full=Image.frombytes('RGB',(1080,1920),sp.check_output(args))
 expected=FRAMES/f'{n:04}.jpg'
 if file==before:expected=ROOT.parent/'Flashpoint 09/Build/renders/print'/expected.name
 # Confirm alignment using an area above the titles.
 def sample(a):return np.asarray(a.crop((0,0,1080,1350)).resize((120,150)),dtype='f')
 error=float(np.abs(sample(full)-sample(Image.open(expected))).mean())
 assert error<5,(n,error)
 return full
def font(size,bold=False):
 return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',size)
board=Image.new('RGB',(1600,786),'#f6f4ee')
draw=ImageDraw.Draw(board)
for j,(movie,title) in enumerate([(before,'Flashpoint 09'),(OUT,'Flashpoint 10   /   Original HD')]):
 x=24+784*j
 draw.text((x,22),title,fill=('#233347' if not j else '#08695C'),font=font(37,True),anchor='lt')
 im=frame(movie,685)
 board.paste(im.crop((125,698,893,1398)),(x,68))
board.save(ROOT/'Face comparison.jpg',quality=97,subsampling=0)
evidence=Image.new('RGB',(1360,1110),'#171c2a')
for i,n in enumerate([685,1402,2037,2038,2071,2091]):
 im=frame(OUT,n)
 preview=im.resize((305,542),Image.Resampling.LANCZOS)
 x=16+(i%3)*448
 y=8+(i//3)*552
 evidence.paste(preview,(x,y))
 ImageDraw.Draw(evidence).multiline_text((x+315,y+6),f'f{n}\n{stamp(n):.3f}s',fill='white',font=font(21))
evidence.save(ROOT/'Build/Decoded faces.jpg',quality=95,subsampling=0)
print('All seven decoded frames aligned')
