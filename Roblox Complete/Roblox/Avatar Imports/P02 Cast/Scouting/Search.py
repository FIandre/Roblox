from pathlib import Path
from urllib.request import urlopen,Request
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
import json,io,time,sys,hashlib,math
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent/'Search'
p.mkdir(exist_ok=True,parents=True)
def get(u,f,tries=2):
 if not f.exists():
  for attempt in range(tries):
   try:
    data=urlopen(Request(u,headers={'User-Agent':'RobloxAvatarReview/1.0'}),timeout=9).read()
    if f.suffix=='.json':json.loads(data)
    f.write_bytes(data)
    break
   except Exception as e:
    if '429' in str(e):time.sleep(3)
    if attempt==tries-1:
     if not f.suffix=='.png':print(str(e),u[:105],flush=True)
     return None
    time.sleep(.75)
 return json.loads(f.read_bytes()) if f.suffix=='.json' else f
def batch(ids,k,d,n=150):
 TH='https://thumbnails.roblox.com/v1/'
 for i in range(0,len(ids),50):
  idslice=ids[i:i+50]
  url=TH+('users/avatar?userIds=' if k=='u' else 'assets?assetIds=')+','.join(map(str,idslice))+f'&size={n}x{n}&format=Png&isCircular=false'
  a=get(url,d/('thumbs'+str(n)+'-'+str(i)+'.json'))
  for t in (a or {}).get('data',[]):
   if t.get('imageUrl'):yield t
def search(q,k,top):
 d=p/(k+'-'+q)
 d.mkdir(exist_ok=True)
 u='https://users.roblox.com/v1/users/search?keyword='+quote(q)+'&limit=100' if k=='u' else 'https://apis.roblox.com/toolbox-service/v1/marketplace/10?keyword='+quote(q)+'&limit=60'
 a=get(u,d/'results.json')
 if not a:return
 data=a['data'][:top]
 if not data:return print('none',q)
 ids=[v['id'] for v in data]
 th=list(batch(ids,k,d))
 if not th:return print('thumbs missing',q)
 def dl(t):
  return get(t['imageUrl'],d/(str(t['targetId'])+'.png'))
 with ThreadPoolExecutor(7) as pool:list(pool.map(dl,th))
 w=106;h=116;cols=min(len(ids),10)
 board=Image.new('RGB',(w*cols,h*math.ceil(len(ids)/cols)),(220,227,234));dr=ImageDraw.Draw(board);ft=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',13)
 for i,m in enumerate(ids):
  x=(i%cols)*w;y=h*(i//cols)
  path=d/(str(m)+'.png')
  if path.exists():
   im=Image.open(path).convert('RGBA');im.thumbnail((w-3,h-15));board.paste(im,(x+1,y),im)
  dr.text((x+3,y+h-16),str(i),font=ft,fill='#24313f')
  dr.line((x,y+h-1,x+w-1,y+h-1),fill='white')
 board.save(d/'sheet.jpg',quality=91)
 print(k,q,len(ids),len(th),flush=True)
if __name__=='__main__':
 for q in sys.argv[3:]:search(q,sys.argv[1],int(sys.argv[2]))
