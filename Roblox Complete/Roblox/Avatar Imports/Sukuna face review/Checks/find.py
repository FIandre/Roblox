import sys
from pathlib import Path
sys.path.insert(0,str(Path('../P02 Cast/Scouting').resolve()))
import Info
from Info import *
data=Path('Search');Info.dest=data/'Info';Info.dest.mkdir(exist_ok=True);Info.p=data/'results'
def searchface(k,q,top):
 dir=data/(str(k)+' '+q)
 dir.mkdir(exist_ok=True)
 u='https://apis.roblox.com/toolbox-service/v1/marketplace/'+str(k)+'?keyword='+quote(q)+'&limit=60'
 a=get(u,dir/'results.json')
 if not a:return []
 ids=[v['id'] for v in a['data'][:top]]
 detail(ids)
 return ids
if __name__=='__main__':
 ids=[17666101141,6753427285,127436175109723,16106794448,90665245733880,17050137215,15543957823,108792828731910]
 for t in [10,13]:
  for k in (['Sukuna Face','Sukuna Head','Ryomen Sukuna'] if t==10 else ['Sukuna face','Meguna face','Ryomen Sukuna Face']):
   o=searchface(t,k,30)
   print(t,k,len(o),flush=True)
   for i in o:
    if re.search('sukun|sukan|megun|jujutsu|ryomen|jjk|face|kaisen|itadori',names(i),re.I) and i not in ids:ids.append(i)
   if len(ids)>64:break
  ids=list(dict.fromkeys(ids));detail(ids)
  (data/('leads'+str(t)+'.txt')).write_text('\n'.join(str(j)+' '+names(i) for j,i in enumerate(ids)))
  if ids:
   pics(ids,150)
   panel(ids,'leads'+str(t),7,148,150)
   print('done',t,len(ids),flush=True)
  ids=[]
