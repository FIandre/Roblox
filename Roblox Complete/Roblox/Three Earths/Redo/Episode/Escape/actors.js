import {stage,S,D,M} from './stage-ny.js'
import {keys} from './keys.js'
import {V} from './library.js'
export async function setup(opts){
 const {r,scene,set,cam,at,head,root,b,pose,place,ground,plant,rings,glint,key,bounce}=await stage(opts)
 const shot=new URLSearchParams(location.search).get('shot')
 const deck=ground(1.15,16.7),seat=ground(.11,11.32,set.bay.children[6])
 const arm=b['Right Arm'],off=b['Left Arm']
 function sync(f){
   rings.power(990+(f-3750)*1.75)
   const t=(f-3750)/149
   const [lean,sway,tilt,nod,turn,cant,wrist]=keys([
     [3750, 11,1,3, 11,7,2,-8],
     [3757,  6,6,0,-6,20,-5,-18],
     [3764,  2,8,-2,-13,26,-6,-21],
     [3771,  3,7,-1,-9,24,-4,-16],
     [3781,  1,8,0,-12,24,-3,-13],
     [3792,  4,6,3,-3,19,2,-8],
     [3804,  7,5,3,-8,22,2,-12],
     [3816,  6,6,1,-14,26,-1,-16],
     [3836,  3,7,-1,-8,22,-3,-15],
     [3857,  5,6,1,-7,24,-2,-11],
     [3870,  4,6,1,-8,25,-2,-9],
     [3876,  1,8,-2,-11,28,-5,-15],
     [3886,  2,7,-2,-10,26,-3,-13],
     [3892, -2,5,1,  6,15,3,-8],
     [3899,  5,6,2,  5,21,3,-13]
   ],f)
   pose([[lean,sway,tilt],[nod,turn,cant],[wrist,6,-9],[-13,3,10],[0,0,-3],[0,0,4]])
   place(1.15,deck,16.7,1,6,0,2.8);plant()
   const face=head(),dist=M(13.15,9.8,t)
   // Track the center of the imported helmet even as the neck turns.
   const bearing=-.085+.068*t
   const look=face.clone().add(V(0,-.46+.19*t,0))
   at([look.x+dist*Math.sin(bearing),look.y-1.54+.37*t,look.z+dist*Math.cos(bearing)],look.toArray(),40)
   const sweep=(f-3750)*.079
   glint(face.x+Math.sin(sweep-1.9)*3,face.y+.75+.55*Math.cos(sweep),face.z+2.45,17+23*(.5+.5*Math.sin(sweep-.72))**2)
   bounce.position.set(1,6.7,14.75);bounce.intensity=12+11*Math.sin(sweep+.4)
   if(Math.abs(540*face.project(cam).x)>1)throw Error('Split center')
 }
 function rest(f){
   const t=(f-4558)/17,sink=S(4558,4565,f)
   const [torso,nod,tilt,spread,armangle,leg,down]=keys([
    [4558, 33, 7,  3,23,-37,-44, .62],
    [4562, 43,12, -3,19,-55,-66, .23],
    [4565, 34,17, -5,15,-34,-78, 0],
    [4568, 11,15, -4,10,-12,-75, 0],
    [4572, -6, 4, -3, 8,  6,-73, 0],
    [4575,-11,-5, -4, 6, 10,-72, 0]
   ],f)
   pose([[torso,1,tilt],[nod,-6+18*t,3-9*t],[armangle,-5,-spread],[armangle+7,5,spread],[leg-8,-7,-3],[leg+4,8,4]])
   place(.14,seat+down-1.74,11.68+.47*(1-sink),1,2)
   const legs=['Right Leg','Left Leg']
   for(const [i,k] of legs.entries()){
    const hip=b[k].getWorldPosition(V())
    const legMesh=root.getObjectByName(i?'4':'2')
    const pos=legMesh.geometry.attributes.position
    let edge=-1e6
    for(let j=0;j<pos.count;j++){
     const p=V().fromBufferAttribute(pos,j).applyMatrix4(legMesh.matrixWorld)
     edge=Math.max(edge,(p.z<=11.69?seat:deck)-p.y)
    }
    if(edge>0){root.position.y+=edge;root.updateMatrixWorld(true)}
   }
   key.position.set(-2.4,6.54,10.5);key.intensity=14
   glint(3.4,4.82,15,6+3*t)
   at([4.34-.54*t,3.94-.35*t,21.95-.4*t],[.1,2.93+.24*(1-sink),11.96],53,-.022+.017*t)
 }
 return {draw(f){
   if(shot==='Sync'&&f>=3750&&f<3900)sync(f)
   else if(shot==='Rest'&&f>=4558&&f<4576)rest(f)
   else throw Error('Out of assigned range')
   r.render(scene,cam)
 }}
}
