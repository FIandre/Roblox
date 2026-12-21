from Search import *
import re
dest=p.parent/'Info';dest.mkdir(exist_ok=True)
def urls(ids):return 'https://apis.roblox.com/toolbox-service/v1/items/details?assetIds='+','.join(map(str,ids))
def detail(ids):
 new=[m for m in dict.fromkeys(ids) if not (dest/(str(m)+'.json')).exists()]
 for j in range(0,len(new),30):
  group=new[j:j+30]
  url=urls(group)
  r=get(url,dest/(hashlib.sha1(url.encode()).hexdigest()+'.batch.json'))
  for v in (r or {}).get('data',[]):
   (dest/(str(v['asset']['id'])+'.json')).write_text(json.dumps(v,ensure_ascii=True,indent=2))
def row(m):
 f=dest/(str(m)+'.json')
 if not f.exists():return {}
 return json.loads(f.read_bytes())
def names(m):
 v=row(m);a=v.get('asset',{})
 return (str(m)+' '+a.get('name','?')+' | '+v.get('creator',{}).get('name','?')+' '+str(a.get('hasScripts','?'))).encode('ascii','replace').decode()
def getid(q,i):return json.loads((p/q/'results.json').read_bytes())['data'][i]['id']
def pics(ids,n=420):
 d=p.parent/('Store'+str(n))
 d.mkdir(exist_ok=True)
 thumbfolder=d/str(ids[0]);thumbfolder.mkdir(exist_ok=True)
 th=list(batch(ids,'m',thumbfolder,n))
 def one(t):return get(t['imageUrl'],d/(str(t['targetId'])+'.png'))
 with ThreadPoolExecutor(5) as ex:list(ex.map(one,th))
def panel(ids,name,cols=5,w=220,n=420):
 d=p.parent/('Store'+str(n));h=w+22
 board=Image.new('RGB',(w*cols,h*math.ceil(len(ids)/cols)),(221,225,229));dr=ImageDraw.Draw(board);ft=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',13)
 for i,m in enumerate(ids):
  x=(i%cols)*w;y=h*(i//cols)
  path=d/(str(m)+'.png')
  if path.exists():
   im=Image.open(path).convert('RGBA');im.thumbnail((w-3,w-3));board.paste(im,(x+1,y),im)
  dr.text((x+3,y+h-20),str(i)+' '+str(m),font=ft,fill='#24313f')
  dr.line((x,y+h-1,x+w-1,y+h-1),fill='white')
 board.save(p.parent/(name+'.jpg'),quality=91)
def shortlist(q,n=45):
 d=p/('m-'+q);d.mkdir(exist_ok=True)
 u='https://apis.roblox.com/toolbox-service/v1/marketplace/10?keyword='+quote(q)+'&limit=60'
 a=get(u,d/'results.json')
 if not a:return []
 ids=[v['id'] for v in a['data'][:n]]
 detail(ids)
 return ids
if __name__=='__main__':
 for q in sys.argv[1:]:
  ids=shortlist(q,30)
  print(q,flush=True)
  print('\n'.join(str(i)+' '+names(m) for i,m in enumerate(ids) if re.search(r'megumi|sukuna|meguna|geto|suguru|utahime|gakuganji|iori|ijichi|shinjuku|student|teen|inventory|megukuna|youn[g]|kenjaku|shikigami|curse|agito|jjk|jjs|jujutsu',names(m),re.I)),flush=True)
