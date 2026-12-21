import * as T from 'three'
import {V,box} from './library.js'
import {buildSkyline} from './skyline.js'
import {shadeBay,illuminate} from './inspector.js'
import {study} from './outer.js'
import {addInside,compartmentLights} from './inside.js'
import {insideLighting} from './inside-light.js'
export const S=(a,b,f)=>T.MathUtils.smoothstep(f,a,b),D=Math.PI/180,M=T.MathUtils.lerp
export async function stage({canvas,width,height}){
 const r=new T.WebGLRenderer({canvas,preserveDrawingBuffer:true,antialias:true,powerPreference:'high-performance'})
 r.setSize(width,height,false);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap
 const scene=new T.Scene(),set=await buildSkyline({scene})
 shadeBay(set.bay);illuminate(scene)
 const data=await addInside({scene,set}),lights=compartmentLights(scene)
 insideLighting(scene,data,lights)('joint')
 const rings=study(set,scene)
 const cam=new T.PerspectiveCamera(50,width/height,.035,1300)
 const at=(eye,target,fov,bank=0,near=.035)=>{
   cam.near=near;cam.position.fromArray(eye);cam.lookAt(...target);cam.rotateZ(bank)
   cam.fov=fov;cam.updateProjectionMatrix();cam.updateMatrixWorld(true)
 }
 const {rig,root}=data,b=rig.b
 function pose(angles){
   const blocks=['Torso','Head','Right Arm','Left Arm','Right Leg','Left Leg']
   blocks.forEach((name,i)=>{
     const [x=0,y=0,z=0]=angles[i]||[]
     b[name].rotation.set(x*D,y*D,z*D,'YXZ')
   })
 }
 function place(x,y,z,scale,yaw=0,tilt=0,roll=0){
   root.scale.setScalar(scale);root.position.set(x,y,z)
   root.rotation.set(tilt*D,yaw*D,roll*D,'YXZ');root.updateMatrixWorld(true)
 }
 const ground=(x,z,node=set.pad)=>{
   const hit=new T.Raycaster(V(x,5,z),V(0,-1,0)).intersectObject(node,true)[0]
   if(!hit)throw Error('Ground outside '+x+' '+z)
   return hit.point.y
 }
 const feet=['2','4'].map(k=>root.getObjectByName(k))
 function plant(){
   const dy=feet.map(foot=>{
     const p=foot.geometry.attributes.position,t=V();let h=Infinity
     for(let j=0;j<p.count;j++)h=Math.min(h,t.fromBufferAttribute(p,j).applyMatrix4(foot.matrixWorld).y)
     return h
   })
   root.position.y+=root.position.y-Math.min(...dy);root.updateMatrixWorld(true)
 }
 const point=(color,range)=>{const l=new T.PointLight(color,0,range,2);scene.add(l);return l}
 const amber=point(0xffb21a,18),bounce=point(0xffea87,9)
 const key=point(0x9ad9ff,13)
 key.intensity=15;key.position.set(-2.8,6.7,13.8)
 const helmet=root.getObjectByName('AntmanHelmet1')
 function glint(x,y,z,p){
   amber.position.set(x,y,z);amber.intensity=p
 }
 function head(){return box(helmet).getCenter(V())}
 return {r,scene,set,cam,at,data,rig,root,b,pose,place,plant,ground,rings,point,lights,glint,head,bounce,key,width,height}
}
