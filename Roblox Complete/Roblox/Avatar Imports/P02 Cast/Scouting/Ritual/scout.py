import json,sys,urllib.request as web,urllib.parse as enc,time,concurrent.futures as cf,re
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
raw=Path('Evidence')
raw.mkdir(exist_ok=True)
pic=Path('Previews')
pic.mkdir(exist_ok=True)
def request(url):
    for i in range(3):
        try:
            return web.urlopen(url,timeout=18).read()
        except Exception as e:
            if getattr(e,'code',0) in (400,401,403,404) or i==2: raise
            time.sleep(i*3+2)
def api(host,**args):
    url='https://'+host+'?'+enc.urlencode(args,safe=',')
    return dict(url=url,**json.loads(request(url)))
def save(f,obj):
    f.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def search(term):
    try:
        if term.startswith("cat:"):
            term=term[4:]
            cats=api('catalog.roblox.com/v1/search/items/details',Category=1,Keyword=term,Limit=30)
            save(raw/(term+'.catalog.json'),cats)
            print('CAT',term,[(x['id'],x['name']) for x in cats['data'][:14]],flush=True)
            return
        results=api('apis.roblox.com/toolbox-service/v1/marketplace/10',keyword=term)
        ids=','.join(str(x['id']) for x in results['data'])
        if ids:
            details=api('apis.roblox.com/toolbox-service/v1/items/details',assetIds=ids)
            summary=[(x['asset']['id'],x['asset']['name']) for x in details['data']]
            results['details']=details
        else: summary=[]
        save(raw/(term+'.models.json'),results)
        print('MODEL',term,summary[:12],flush=True)
    except Exception as exc: print(term,'ERROR',exc,flush=True)
def grab(p):
    i=p['targetId']
    if p.get('imageUrl'):
        f=pic/f'{i}.png'
        if not f.exists(): f.write_bytes(request(p['imageUrl']))
        print('Preview',i,f.stat().st_size,flush=True)
    else: print('missing',i,p['state'])
def preview(numbers):
    res=api('thumbnails.roblox.com/v1/assets',assetIds=','.join(map(str,numbers)),size='420x420',format='Png',isCircular='false')
    save(raw/(str(numbers[0])+'.thumbs.json'),res)
    with cf.ThreadPoolExecutor(max_workers=4) as ex: list(ex.map(grab,res['data']))
if __name__=='__main__':
    if sys.argv[1]=='pic':preview(sys.argv[2:])
    else:
        with cf.ThreadPoolExecutor(max_workers=4) as ex: list(ex.map(search,sys.argv[1:]))
