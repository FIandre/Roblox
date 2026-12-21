from compression import zstd
from struct import unpack_from
from pathlib import Path
import json,hashlib
def unpack(block):
 if block.startswith(bytes.fromhex('28b52ffd')): return zstd.decompress(block)
 # LZ4 block
 i=0
 out=bytearray()
 def readlen(n):
  nonlocal i
  if n==15:
   while True:
    a=block[i];i+=1;n+=a
    if a!=255:break
  return n
 while i<len(block):
  flag=block[i];i+=1
  n=readlen(flag>>4);out+=block[i:i+n];i+=n
  if i==len(block):break
  off=unpack_from('<H',block,i)[0];i+=2
  for _ in range(4+readlen(flag&15)):out.append(out[-off])
 return bytes(out)
p=Path(__file__).resolve().parent.parent/'GOJO and SUKUNA.rbxm'
raw=p.read_bytes()
assert raw[:8]==b'<roblox!'
i=32;data=[];counts={}
while i<len(raw):
 tag,c,u,_=unpack_from('<4sIII',raw,i);i+=16
 b=raw[i:i+(c or u)];i+=len(b)
 if c:b=unpack(b)
 assert len(b)==u
 if tag==b'INST':
  nl=unpack_from('<I',b,4)[0];nm=b[8:8+nl].decode();counts[nm]=unpack_from('<I',b,9+nl)[0]
 data.append(b)
blob=b''.join(data)
names=['GOJO 7600721691','SUKUNA 10149751091']
print(counts,[k.encode() in blob for k in names])
assert all(k.encode() in blob for k in names) and counts['Humanoid']==2 and counts['Accessory']==3
assert len(raw)==i and tag.startswith(b'END')
p.with_name('Native verification.json').write_text(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'names':names,'instances':counts},indent=2))
