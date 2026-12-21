from pathlib import Path
import json,sys,bpy
home=Path(__file__).resolve().parents[1]
for role in json.loads((home/'Checks/Binding.json').read_bytes()):
 name=role['name']
 if '--' in sys.argv and name not in sys.argv[sys.argv.index('--')+1:]:continue
 f=home/'Blender'/(name+'.blend')
 if not f.exists():continue
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False)
 s=bpy.context.scene
 s.render.filepath=str(f.with_suffix('.png'))
 s.cycles.samples=6
 bpy.ops.render.render(write_still=True)
 print('REVIEWED',name,flush=True)
