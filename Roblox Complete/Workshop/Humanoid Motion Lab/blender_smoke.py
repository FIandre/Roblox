import bpy
from pathlib import Path
import json, sys
from mathutils import Vector
base = Path(__file__).resolve().parent
sys.path.insert(0,str(base/'humanoid-motion'/'scripts'))
from sample_blender import sample
from check_motion import audit
scene = bpy.context.scene
scene.render.fps = 24
scene.render.fps_base = 1
bpy.ops.object.armature_add()
ob=bpy.context.object
ob.name='Rig'
ob.data.name='Fixture'
bpy.ops.object.mode_set(mode='EDIT')
b=ob.data.edit_bones[0]
b.name="Foot.L"
b.head=(0,0,.07)
b.tail=(0,.13,.07)
b.roll=0
b=ob.data.edit_bones.new("Thigh.L")
b.head=(0,0,.8)
b.tail=(0,.3,.8)
bpy.ops.object.mode_set(mode='OBJECT')
deck=bpy.data.objects.new("Deck",None)
scene.collection.objects.link(deck)
constraint=ob.constraints.new("COPY_LOCATION")
constraint.target=deck
for f in range(10,14):
    deck.location.x=(f-10)/10
    deck.keyframe_insert(data_path="location",frame=f)
scene.frame_set(4,subframe=.25)
config=json.loads((base/'humanoid-motion'/'examples'/'blender-map.json').read_text())
data=sample(config)
print("CONSTRAINED SAMPLES",data)
assert scene.frame_current==4 and abs(scene.frame_subframe-.25)<.0001
assert audit(data)['status']=='within limits'
assert abs(data['tracks']['sole'][-1][0]-.3)<.0001
pose=ob.pose.bones["Foot.L"]
for f in range(10,14):
    pose.location.x=.03 if f==12 else 0
    pose.keyframe_insert(data_path='location',frame=f)
data=sample(config)
assert audit(data)['results'][0]['flagged']==[12]
print('BLENDER SAMPLE VERIFIED')
