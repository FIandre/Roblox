import * as T from './three.js'
const r=Math.PI/180
function joint(parent,x=0,y=0,z=0){let g=new T.Group;parent.add(g);g.position.set(x,y,z);return g}
// pelvis pitch and bank, spine pitch and twist, head pitch and yaw, right and left arm lift and spread, R/L stride, leg spread, arm swings toward target
export const poses={
 stand:[0,0,1,0,-3,0,3,4,3,4,1,-2,4,0,0],
 look:[1,-5,0,15,-26,-10,-7,6,11,12,-8,14,6,0,0],
 ready:[6,-5,9,-25,-12,20,22,32,-56,14,18,-33,17,7,-18],
 cock:[15,-9,8,-48,-20,37,62,49,-86,21,34,-41,18,10,-20],
 hit:[12,4,4,37,-12,-32,-101,2,41,23,-33,48,12,-5,25],
 left:[10,-5,4,-35,-12,30,36,26,-104,1,43,-36,11,-21,5],
 upper:[-7,15,-9,32,1,-32,-130,5,33,26,-62,39,14,6,0],
 cast:[2,4,-4,22,0,-21,-93,5,6,32,-23,23,8,0,0],
 blue:[-8,-12,4,-22,-3,17,16,34,-90,8,19,-17,8,0,5],
 brace:[12,-2,6,1,0,-3,-122,7,-116,5,31,-33,12,27,-28],
 sign:[0,0,0,0,3,2,-126,2,-124,3,6,-3,6,35,-35],
 void:[2,-8,3,11,-8,-16,-134,0,9,11,-4,8,6,31,0],
 hung:[-5,6,5,-12,19,12,16,14,6,9,24,-8,9,0,0],
 strafe:[30,26,5,-42,-24,32,51,31,-78,33,46,-76,14,0,0],
 fly:[57,12,7,-31,-46,17,44,21,-124,12,20,-60,12,0,0],
 dive:[76,-32,5,29,-52,-30,-128,23,31,50,-46,17,14,0,0],
 skid:[38,-15,5,-32,-26,26,25,55,-74,7,31,-93,17,0,0],
 sweep:[33,28,10,46,-36,-38,-95,60,31,42,-78,47,28,-38,8],
 kick:[-25,-14,-5,15,14,-11,76,42,-52,31,-126,32,12,0,0],
 recoil:[-29,-19,-6,26,2,-12,-19,44,6,51,-56,-26,17,0,0],
 hurt:[20,16,26,-16,11,7,-54,13,38,21,10,-53,24,33,0],
 blown:[-63,-26,4,-21,12,18,-66,61,-25,22,-31,-94,26,0,0],
 leap:[23,-15,11,30,-28,-23,-148,6,32,56,-72,34,24,5,0],
 kneel:[25,-5,18,-12,21,5,-31,25,-21,22,-89,63,18,10,-9],
 floor:[-89,-8,0,4,-2,40,5,75,2,32,-13,-4,7,0,0],
 sit:[0,0,1,0,2,0,-21,8,-13,9,-88,-88,6,9,-8],
 wave:[2,11,3,14,-6,-9,-9,0,-147,32,10,0,4,0,0],
 prayer:[-8,0,-8,0,-12,0,-36,84,-46,89,3,-13,10,0,0],
 split:[5,0,3,0,-8,2,-91,29,-94,30,-19,14,6,22,-22],
 point:[4,2,2,16,-3,-12,-89,0,3,26,-9,12,7,2,0]
}
export async function cast(scene){
 const index=await (await fetch('./bodies.json')).json(),data=await (await fetch('./bodies.bin')).arrayBuffer(),mats={},loader=new T.TextureLoader,images={}
 await Promise.all([...new Set(index.map(q=>q[4]).filter(Boolean))].map(async k=>{let m=await loader.loadAsync(k);m.colorSpace=T.SRGBColorSpace;m.anisotropy=4;m.wrapS=m.wrapT=T.RepeatWrapping;images[k]=m}))
 let list={}
 for(let [name,part,offset,count,file] of index){
 let a=list[name],isM=name==='Mahoraga',isD=name==='DamagedMeguna',isG=name==='Ceremony'||name==='Gojo',s=isM?.155:isD?.26:isG?.332:name==='Agito'?.393:name==='Biwa'?.19:name==='Rabbits'?.197:.34
 if(!a){
 let root=joint(scene); root.name=name
 let base=joint(root);base.scale.setScalar(s)
 let H=isM?7.35:isD?2.86:isG?2.1:2,sh=isM?13.7:isD?4.9:isG?3.88:3.7,X=isM?2.86:isD?1.58:1.5
 let hips=joint(base,0,H,0),chest=joint(hips),head=joint(chest,0,(isM?15.6:isD?5.35:isG?4.16:3.98)-H,0)
 let ra=joint(chest,-X,sh-H),la=joint(chest,X,sh-H),rl=joint(hips,-X/3),ll=joint(hips,X/3)
 let wheel=joint(chest,0,(isM?19.5:5.71)-H,isM?0:-.74)
 a=list[name]={root,base,hips,chest,head,ra,la,rl,ll,wheel,H,s}
 root.updateMatrixWorld(true)
 }
 let buf=new Float32Array(data,offset,count*8),raw=new T.BufferGeometry(),pos=new Float32Array(count*3),nor=new Float32Array(count*3),uv=new Float32Array(count*2)
 if(isD&&part.includes('Ultimate'))buf=new Float32Array(await(await fetch('./sanswheel.bin')).arrayBuffer())
 let j= /wheel/.test(part)?a.wheel: /^(Right|Left)/.test(part)?(/Arm|Hand|shoulder/.test(part)?(part.startsWith('Right')?a.ra:a.la):(part.startsWith('Right')?a.rl:a.ll)):/Head|Hair|hair|Face|Ears|Antlers|Accessory/.test(part)&&!part.includes('fur')?a.head:a.chest
 if(['Biwa','Rabbits'].includes(name))j=a.base
 if(part==='Gojo Haori')j=a.chest
 let p=j.getWorldPosition(new T.Vector3).multiplyScalar(1/s)
 for(let i=0;i<count;i++){
 let u=i*8
 pos[3*i]=buf[u]-p.x-(isM?.44:0);pos[3*i+1]=buf[u+1]-p.y-(isM?1.13:0);pos[3*i+2]=buf[u+2]-p.z-(isM?5.44:0)
 nor.set(buf.subarray(u+3,u+6),3*i);uv.set(buf.subarray(u+6,u+8),2*i)
 }
 for(let [key,x,n] of [['position',pos,3],['normal',nor,3],['uv',uv,2]])raw.setAttribute(key,new T.BufferAttribute(x,n))
 let m=mats[file]??=new T.MeshPhongMaterial({map:images[file]||null,color:file?0xffffff:0xe5efff,side:T.DoubleSide,alphaTest:.38,shininess:15,specular:0x171522,emissiveMap:images[file]||null,emissive:0x24222c})
 let o=new T.Mesh(raw,m);o.name=part;o.castShadow=true;o.receiveShadow=true;j.add(o)
 if(part==='Gojo Haori'||isM&&j!==a.wheel&&!/moxuluo_(body|yumao)/i.test(part)) o.userData.flex={p:pos.slice(),origin:p,coat:!isM,legs:part==='role_moxuluo_skin'?new Uint8Array(await(await fetch('./legs.bin')).arrayBuffer()):null}
 }
 for(let a of Object.values(list))a.root.visible=false
 return list
}
const v=new T.Vector3,mat=new T.Matrix4
export function move(a,f,xyz,heading,pose,scale=1){
 let {root,hips,chest,head,ra,la,rl,ll,wheel}=a
 let [pitch,bank,lean,twist,nod,yaw,right,rs,left,ls,leg,other,stride,rsw,lsw]=pose
 let b=Math.sin(f*.159+xyz[0]*.08)
 root.visible=true;root.position.set(...xyz); root.rotation.set(0,heading*r,0);root.scale.setScalar(scale)
 hips.rotation.set(pitch*r,0,bank*r,'ZXY');chest.rotation.set((lean+b*.85)*r,twist*r,0,'YXZ')
 head.rotation.set((nod+b*1.5)*r,yaw*r,-bank*.28*r,'YXZ')
 ra.rotation.set(right*r,rsw*r,-(rs+b)*r,'YXZ');la.rotation.set(left*r,lsw*r,(ls+b)*r,'YXZ')
 rl.rotation.set(leg*r,0,-stride*r);ll.rotation.set(other*r,0,stride*r)
 wheel.visible=false;wheel.rotation.set(0,0,0)
 if(Math.abs(xyz[1])<.001 && Math.abs(pitch)<53 && !['Mahoraga','Biwa','Rabbits'].includes(root.name)&&pose!==poses.sit){
 let low=9
 for(let limb of [ll,rl])for(let x of [-.48,.48])for(let z of [-.47,.47])low=Math.min(low,limb.localToWorld(new T.Vector3(x,-a.H,z)).y)
 root.position.y-=low
 }
 rl.visible=ll.visible=ra.visible=la.visible=true;ra.scale.setScalar(1);la.scale.setScalar(1)
 for(let o of chest.children)if(o.userData.flex){
 let {p,origin,coat,legs}=o.userData.flex,d=o.geometry.attributes.position
 for(let arm of [ra,la]){arm.updateMatrix();arm.skin=mat.copy(arm.matrix).multiply(new T.Matrix4().makeTranslation(...arm.position.clone().negate().toArray())).clone()}
 let legmats=legs?[null,...[rl,ll].map(b=>new T.Matrix4().makeRotationFromEuler(chest.rotation).invert().multiply(new T.Matrix4().makeRotationX(b.rotation.x*.64)))]:null
 for(let i=0;i<p.length;i+=3){
 let x=p[i],y=p[i+1],z=p[i+2],h=y+origin.y
 let w=coat?Math.min(1,Math.max(0,(Math.abs(x)-.98)*2.65))*Math.min(1,Math.max(0,(h-1.63)*2)):Math.min(1,Math.max(0,(Math.abs(x)-1.84)*.73))*Math.min(1,Math.max(0,(h-4.4)*.8))*Math.min(1,Math.max(0,14.8-h))
 v.set(x,y,z)
 if(legs&&legs[i/3])v.applyMatrix4(legmats[legs[i/3]]);else if(w){v.applyMatrix4(x<0?ra.skin:la.skin);v.set(x+(v.x-x)*w,y+(v.y-y)*w,z+(v.z-z)*w)}
 if(coat&&h<2.2)v.z-=(2.2-h)*(.13+.18*Math.sin(f*.19+x*1.2))
 d.setXYZ(i/3,v.x,v.y,v.z)
 }
 d.needsUpdate=true;o.frustumCulled=false
 }
 return a
}
export function end(a,side='ra'){return a[side].localToWorld(new T.Vector3(0,side==='head'?.51:side==='chest'?1:side==='wheel'?0:a.root.name==='Mahoraga'?-6.4:-1.63,0)).toArray()}
