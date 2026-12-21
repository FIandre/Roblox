"""Retrieve listed public CC0 audio downloads and record source provenance."""
from pathlib import Path
import sys, urllib.request as req, urllib.parse as url, hashlib, json, re, html, concurrent.futures as cf, time
P=Path(__file__).resolve().parent
getsha=lambda x:hashlib.sha256(x).hexdigest()
def valid(page):
 z=url.urlsplit(page)
 if z.scheme!='https' or z.hostname!='opengameart.org' or (not z.path.startswith(('/sites/default/files/','/content/','/node/'))):raise ValueError(page)
def get(page,limit):
 valid(page)
 for n in range(3):
  try:
   with req.urlopen(req.Request(page,headers={'User-Agent':'Audio asset review / CC0'}),timeout=30) as f:
    valid(f.geturl())
    data=f.read(limit+1)
    if len(data)>limit:raise ValueError('oversize file')
    return data
  except Exception as e:
   if n==2:raise
   time.sleep(2+n)
def collect(slug):
 folder=P/slug
 if (folder/'manifest.json').exists():
  cache=json.loads((folder/'manifest.json').read_text(encoding='utf8'))
  for item in cache['sources']:
   target=folder/item['file']
   if not re.fullmatch(r'[0-9]+[.][a-z0-9]+',target.name) or target.parent!=folder:raise ValueError(target)
   data=target.read_bytes() if target.exists() else get(item['url'],item['bytes'])
   if getsha(data)!=item['sha256']:raise ValueError('Remote version changed')
   if not target.exists():target.write_bytes(data)
  return
 root='https://opengameart.org/'
 link=root+('node/'+slug if slug.isnumeric() else 'content/'+slug)
 b=get(link,600000)
 h=b.decode('utf8')
 def meta(key):return html.unescape(re.search(r'<meta name="dcterms\.'+key+r'" content="([^"]+)"',h).group(1))
 title=meta('title')
 creator=meta('creator')
 cc=re.findall(r"<div class='license-name'>([^>]+)</div>",h)
 if cc!=['CC0'] or 'creativecommons.org/publicdomain/zero/1.0/' not in h:raise ValueError(cc)
 start=h.index('field-name-field-art-files')
 table=h[start:].split('<ul class="links inline"')[0]
 links=re.findall(r'<a href="([^"]+)" type="([^;]+); length=(\d+)"[^>]+download="([^"]+)"',table)
 assert links
 sizes=sum(int(x[2]) for x in links)
 assert sizes<85_000_000
 desc=re.search(r'field-name-field-copyright-notice.+?field-item even">(.+?)</div>',h,re.S)
 desc=html.unescape(re.sub(r'<[^>]+>',' ',desc.group(1))).strip() if desc else ''
 notice=dict(bank=title,creator=creator,source=link,license='CC0 1.0',terms='https://creativecommons.org/publicdomain/zero/1.0/',credit=desc,sources=[],page_sha256=getsha(b))
 print('FOUND',slug,title,creator,cc,len(links),sizes,desc[:260],flush=True)
 folder.mkdir(exist_ok=True)
 for j,(href,mime,length,name) in enumerate(links):
  ext=Path(name).suffix.lower()
  if ext not in ['.wav','.flac','.ogg','.mp3','.zip','.7z','.aif','.aiff']:continue
  dest=folder/(f'{j+1:02d}'+ext)
  href=html.unescape(href)
  data=dest.read_bytes() if dest.exists() else get(href,int(length)+12)
  if len(data)!=int(length):raise ValueError((name,len(data),length))
  if not dest.exists():dest.write_bytes(data)
  notice['sources'].append(dict(url=href,name=html.unescape(name),file=dest.name,bytes=len(data),sha256=getsha(data)))
 assert notice['sources']
 (folder/'manifest.json').write_text(json.dumps(notice,ensure_ascii=False,indent=2),'utf8')
 print('OK',slug,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as executor:
  tasks={executor.submit(collect,x):x for x in sys.argv[1:]}
  for f in cf.as_completed(tasks):
   if f.exception():print('FAILED',tasks[f],repr(f.exception()),flush=True)
