from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import gzip,json,io
ids=[127436175109723,98135326985110,18629735650,111588297219052,97073489104740,17562150126,17663159004,17130468447,133791314082607]
def check(id):
 a=json.loads(Path(f'Search/Info/{id}.json').read_bytes())
 t=a['asset']['textureId']
 try:
  p=Path('Search')/(str(t)+'.png')
  if not p.exists():
   b=urlopen(f'https://assetdelivery.roblox.com/v1/asset/?id={t}',timeout=10).read()
   if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
   im=Image.open(io.BytesIO(b));p.write_bytes(b)
  im=Image.open(p)
  print(id,t,im.size,im.mode,im.getpixel((0,0)),a['creator']['name'],flush=True)
 except Exception as e:print(id,t,e,flush=True)
with ThreadPoolExecutor(4) as pool:list(pool.map(check,ids))
