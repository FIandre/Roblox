from Info import *
up=p.parent/'Users';up.mkdir(exist_ok=True)
def user(ids):
 df=up/str(ids[0]);df.mkdir(exist_ok=True)
 th=list(batch(ids,'u',df,720))
 def part(t):
  uid=t['targetId'];d=up/str(uid);d.mkdir(exist_ok=True)
  (d/'thumb.json').write_text(json.dumps(t))
  get(t['imageUrl'],d/'Avatar.png')
  info=get(f'https://avatar.roblox.com/v1/users/{uid}/avatar',d/'Appearance.json')
  if info:print(uid,info['playerAvatarType'],' '.join(v['name'][:36] for v in info['assets'] if 'Animation' not in v['assetType']['name']).encode('ascii','replace'),flush=True)
 with ThreadPoolExecutor(3) as ex:list(ex.map(part,th))
 w=252;cols=4
 im=Image.new('RGB',(w*cols,(w+18)*math.ceil(len(ids)/cols)),(224,227,230));dr=ImageDraw.Draw(im);ft=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',14)
 for i,m in enumerate(ids):
  ph=up/str(m)/'Avatar.png'
  if not ph.exists():continue
  x=i%cols*w;y=(i//cols)*(w+18);a=Image.open(ph).convert('RGBA');a.thumbnail((w,w));im.paste(a,(x,y),a);dr.text((x+6,y+w),str(m),font=ft,fill='black')
 im.save(up/(str(ids[0])+'.jpg'),quality=92)
if __name__=='__main__':user([int(v) for v in sys.argv[1:]])
