"""Collect the standalone Director package and check the archived bytes."""
import json,hashlib,zipfile
from pathlib import Path
pair=Path(__file__).resolve().parents[1]
root=pair.parent
names=['7600721691','10149751091']
out=root/'GOJO and SUKUNA - Director.zip'
files=[pair/'Handout/Director.pdf',pair/'Cast check.md',pair/'GOJO and SUKUNA.rbxm',pair/'Native verification.json']
for name in names:
    files.extend(sorted(f for f in (root/name).rglob('*') if f.is_file() and f.suffix in ('.png','.blend','.obj','.mtl','.json')))
def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()
assert len(files)==len(set(files))
assert json.loads(files[3].read_text())['sha256']==sha(files[2])
for name in names+['7600721691/Body without Haori']:
    base=root/name
    report=json.loads((base/'Source/Verification.json').read_text())
    assert report['blend_sha256']==sha(base/'Avatar.blend')
    for k,v in report['packed_originals'].items():
        assert sha(base/'Source/OBJ'/k)==v
    for r in ['Preview.png','Back.png']:
        assert (base/r).stat().st_size>300000
    assert report['max_error']<1e-5
    print(name,len(report['meshes']),'groups',report['UV corners checked against Studio OBJ'],'UV corners verified')
with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in files:
        z.write(f,f.relative_to(root).as_posix())
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for f in files:
        assert z.read(f.relative_to(root).as_posix())==f.read_bytes()
    print(out, len(z.infolist()),'files',out.stat().st_size,'bytes',sha(out))
