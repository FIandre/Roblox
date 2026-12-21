from pathlib import Path
import json,hashlib
uid='7600721691'
base=Path(__file__).resolve().parents[2]/uid
src=base/'Body without Haori'/'Source'
info=json.loads((base/'Source'/'Studio.json').read_text(encoding='utf-8-sig'))
info['name']='GOJO 7600721691 | Body without Haori'
info['source']='GojoBody, an export-only Studio clone of GOJO 7600721691, translated -12 on Studio X. Metadata rebased from the original Studio snapshot. No changes to body, shirt, pants or hair.'
info['removed']='Gojo Haori accessory 94429574434499 only'
info['root'][0]-=12
for field in ('attachments','parts'):
    del info[field]['Accessory (Generated Accessory)']
info['accessories']=[a for a in info['accessories'] if a['AssetId']!=94429574434499]
for field in ('parts','joints'):
    for p in info[field].values():p['position'][0]-=12
for pair in [('Handle1','Handle1'),('Gojobody1','Gojo76007216911')]:
    assert (src/'OBJ'/(pair[0]+'_diff.png')).read_bytes()==(base/'Source'/'OBJ'/(pair[1]+'_diff.png')).read_bytes()
(src/'Studio.json').write_text(json.dumps(info,indent=2))
