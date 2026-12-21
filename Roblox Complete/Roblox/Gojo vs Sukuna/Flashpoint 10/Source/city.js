// Tokyo 4.2 district adapter. The native file stays registered to the survey.
// The camera and the actors work in metres in a recentered Y-up frame per set.
import * as T from './three.js'
import {decor} from './citydecor.js'
const clamp=x=>Math.max(0,Math.min(1,x))
const ease=t=>(t=clamp(t),t*t*(3-2*t))
const M=values=>new T.Matrix4().set(...values)
const X=(x,y,z)=>new T.Vector3(x,y,z)
const group=(parent,name)=>{const g=new T.Group;g.name=name;parent.add(g);return g}
function pin(obj,mat){mat.decompose(obj.position,obj.quaternion,obj.scale);obj.updateMatrix()}
function useGrit(m){

 m.onBeforeCompile=s=>{
  s.vertexShader='varying vec2 roadUV;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nroadUV=position.xz;')
  s.fragmentShader='varying vec2 roadUV;\nfloat grit(vec2 u){vec3 h=fract(u.xyx*vec3(.1031,.103,.0973));h+=dot(h,h.zxy+33.33);return fract((h.x+h.y)*h.z);}\nfloat rn(vec2 p){vec2 i=floor(p),q=fract(p);q=q*q*(3.-2.*q);return mix(mix(grit(i),grit(i+vec2(1,0)),q.x),mix(grit(i+vec2(0,1)),grit(i+vec2(1,1)),q.x),q.y);}\n'
   + s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
    vec2 r=roadUV;
    float gritMask=1.-smoothstep(.005,.07,length(fwidth(r)));
    float rgb=rn(r*.82)*.17+rn(r*3.)*.10+rn(r*16.)*.055+gritMask*(rn(r*205.)-.5)*.43;
    float lanes=smoothstep(.18,.95,cos((r.y+1.81)*3.78+sin(.152*r.x)*.23+rgb*.47));
    float seams=1.-smoothstep(.017,.053+fwidth(r.x),abs(fract(r.x*.098+rn(r*.71)*.015)-.5)*9.);
    diffuseColor.rgb*=.792+rgb-.084*lanes-.30*seams;`)
 }
 return m
}
function material(info,map){
 let mode=info.kind
 const base={side:T.DoubleSide,vertexColors:!map}
 if(map){
  base.map=map
  if(map.userData.hasAlpha)base.alphaTest=.44
  base.color=new T.Color().setScalar(mode==='ground'?.74:1.12)
  base.emissive=new T.Color(1,1,1)
  base.emissiveMap=map;base.emissiveIntensity=mode==='ground'?.014:.051
 }
 if(mode==='glow')return new T.MeshBasicMaterial({...base,color:new T.Color(2.4,2.05,1.68)})
 if(mode==='glass')return new T.MeshPhongMaterial({...base,specular:0x708596,shininess:64,emissive:0x0c1724})
 if(mode==='gallery')return new T.MeshPhongMaterial({...base,specular:0x3e3834,shininess:28,emissive:0x201e19})
 let m=new T.MeshLambertMaterial(base)
 return mode==='asphalt'?useGrit(m):m
}
// Adapt a screened concourse beneath an adjacent podium using the WB03/WB04 palette.
// Recessed joints, tiled piers and double-depth glazing follow the 232.03 walkway.
function concourse(district){
 const g=group(district,'West concourse • gallery')
 const box=new T.BoxGeometry(1,1,1),batch={}
 const cube=(id,x,y,z,w,h,d,c,rot=0)=>{
  let q=new T.Matrix4().makeRotationY(rot);q.scale(X(w,h,d));q.setPosition(x,y,z)
  ;(batch[id]??=[]).push([q,new T.Color(c)])
 }
 const panel=0xb8bdbe,steel=0x3d536c,base=0x26354a,cream=0xdfd5c8
 cube('stone',0,-.15,0,45,.26,27,0x474b51)
 for(let i=-23;i<=23;i++)for(let k=-14;k<=14;k++){
  let c=[0xbababc,0xb5b4b3,0xb4b2b1,0xb7b5b4][(i*17+k*k+333)%4]
  cube('tile',i,-.014,k,.991,.028,.991,c)
 }
 for(let s of [-1,1])for(let x of [-17.8,-10.8,-3.8,3.8,10.8,17.8]){
  const z=s*5.2
  cube('stone',x,3.79,z,.96,7.58,.96,0x5d666b)
  for(let i=0;i<8;i++){
   const y=.56+i*.95,c=i===0?0x617584:i===7?0x8c9aaa:0xb5b6b3
   cube('stone',x,y,z,.995,.935,.995,c)
   cube('stone',x,y,z,1.021,.934,.968,c)
  }
  cube('steel',x,.112,z,1.12,.224,1.12,steel)
  cube('steel',x,.28,z,1.04,.058,1.04,base)
  cube('steel',x,1.06,z,1.04,.024,1.04,0x95774b)
  cube('steel',x,7.06,z,1.31,.18,1.31,steel)
  cube('stone',x,7.48,z,1.46,.66,1.46,panel)
  for(let sign of [-1,1]){
   cube('steel',x,3.86,z+sign*.51,.338,4.25,.061,steel)
   cube('light',x,4.11,z+sign*.557,.099,3.46,.049,cream)
  }
 }
 cube('stone',0,7.98,0,46,.56,25,base)
 for(let i=-11;i<=11;i++){
  cube('stone',2*i,7.69,0,1.962,.11,24.88,0x677889)
  cube('steel',2*i,7.59,0,.06,.13,24.88,steel)
 }
 for(let s of [-1,1]){
  cube('stone',0,7.38,s*5.2,46,.67,1.12,0x475566)
  cube('light',0,7.09,s*4.52,46,.05,.10,cream)
  for(let i=-10;i<11;i++){
   cube('steel',i*2,3.8,s*11.24,.085,7.6,.16,steel)
   cube('glass',i*2+.995,3.84,s*11.24,1.935,7.5,.037,i%3?0x20364a:0x365270)
   for(let h of [.4,1.1,5.15,6.65])cube('steel',i*2+1,h,s*11.24,2,.066,.18,base)
   cube('stone',i*2+1,.19,s*11.12,1.97,.38,.46,panel)
  }
  cube('steel',0,5.43,s*11.03,43,.42,.37,base)
  for(let i=-10;i<=10;i++)cube('light',2*i,5.45,s*10.83,1.47,.051,.048,cream)
 }
 for(const [id,parts] of Object.entries(batch)){
  const mat=id==='light'?new T.MeshBasicMaterial({color:new T.Color(2.3,2.3,2.1)}):new T.MeshPhongMaterial({specular:id==='tile'?0x4c4852:id==='glass'?0x9eaab4:0x22262d,shininess:id==='tile'?29:48,emissive:id==='glass'?0x0c1425:0x050812})
  const obj=new T.InstancedMesh(box,mat,parts.length);obj.name='Concourse • '+id
  parts.forEach(([q,c],i)=>{obj.setMatrixAt(i,q);obj.setColorAt(i,c)})
  obj.castShadow=id==='steel'||id==='stone';obj.receiveShadow=id!=='light';g.add(obj)
 }
 return g
}
// A persistent debris trail made from the Plaza tower's aluminum fins, porcelain,
// glass and concrete. Center strip kept clear for all foot contacts.
function streetDamage(parent){
 const g=group(parent,'Central avenue • aftermath'),geom=new T.BoxGeometry()
 let seed=224
 let rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
 let mat=new T.MeshPhongMaterial({specular:0x343744,shininess:21})
 let batches=[]
 for(let j=0;j<4;j++){
  const n=[220,390,550,515][j]
  const inst=new T.InstancedMesh(geom,mat,n)
  for(let i=0;i<n;i++){
   const sign=rand()<.5?-1:1, x=(rand()-.5)*75
   const z=sign*(5.25+rand()**1.7*10.6)
   let h=(.04+rand()**4)*(j+1)*.285*(.6+.6*rand())
   if(Math.abs(z)<6)h*=.32
   const w=h*(.69+1.4*rand()),d=h*(1+3*rand())
   const q=new T.Quaternion().setFromEuler(new T.Euler((rand()-.5)*.72,rand()*6,(rand()-.5)*.9))
   const m=new T.Matrix4().compose(X(x,h*.27-.03,z),q,X(w,h,d))
   inst.setMatrixAt(i,m);inst.setColorAt(i,new T.Color([0x9ca2a6,0xb6a99c,0x807e7c,0x505a69,0x486477,0x43434b,0x30465a][i%7]))
  }
  inst.receiveShadow=true;inst.castShadow=true;g.add(inst);batches.push(inst)
 }
 return f=>{batches.forEach((v,i)=>v.visible=f>=[278,1312,2080,5738][i])}
}
export async function city(scene){
 const [idx,data]=await Promise.all([fetch('./city.json').then(q=>q.json()),fetch('./city.bin').then(q=>q.arrayBuffer())])
 const textures=await Promise.all(idx.maps.map(async m=>{
  const obj=new Blob([new Uint8Array(data,m.at,m.bytes)],{type:m.mime})
  const pic=await createImageBitmap(obj,{resizeWidth:m.w,resizeHeight:m.h,resizeQuality:'high',imageOrientation:'flipY',premultiplyAlpha:'none'})
  const map=new T.Texture(pic);map.name=m.name;map.flipY=false;map.userData.hasAlpha=m.mime==='image/png'
  map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;map.needsUpdate=true;return map
 }))
 const sj=group(scene,'Shinjuku'),sb=group(scene,'Shibuya'),hall=group(scene,'WB04')
 const survey=group(sb,'Shibuya • registered city');survey.position.y=-5.25
 const br=group(sj,'WB01 • Chuo-dori'),pivot=group(sj,'WB03 • NW split'),groups={}
 pin(br,M(idx.bridge));pin(pivot,M(idx.upper))
 const door=group(scene,'WB04 • 3 E'),apron=group(br,'Damaged supports'),span=group(br,'Ejected center span')
 for(const info of idx.meshes){
  const k=info.group;let parent=sj
  if(k.startsWith('SB'))parent=survey
  if(k==='hall')parent=hall
  if(k==='door')parent=door
  if(k==='towerUpper'||k==='window')parent=pivot
  if(['stairs','aprons','span'].includes(k))parent=br
  if(k==='broken')parent=apron
  if(k==='dropped')parent=span
  const g=groups[k]??=group(parent,k)
  const n=info.count,at=info.at,v=at+12*n,uv=(v+3*n+3)&~3
  const geo=new T.BufferGeometry()
  geo.setAttribute('position',new T.BufferAttribute(new Float32Array(data,at,n*3),3))
  geo.setAttribute('normal',new T.BufferAttribute(new Int8Array(data,v,n*3),3,true))
  if(info.map>=0)geo.setAttribute('uv',new T.BufferAttribute(new Uint16Array(data,uv,n*2),2,true))
  else{
   const raw=new Uint8Array(data,uv,n*4),color=new Uint8Array(n*3)
   for(let i=0,j=0;i<raw.length;i+=4){color[j++]=raw[i];color[j++]=raw[i+1];color[j++]=raw[i+2]}
   geo.setAttribute('color',new T.BufferAttribute(color,3,true))
  }
  geo.computeBoundingSphere()
  const obj=new T.Mesh(geo,material(info,textures[info.map]))
  obj.receiveShadow=info.kind!=='glow';obj.castShadow=info.shadow&&info.kind!=='glow'
  obj.name=k+' • '+(textures[info.map]?.name??info.kind);g.add(obj)
 }
 const ruin=streetDamage(sj),gallery=concourse(scene),curb=decor(sj,sb)
 const frames=Object.fromEntries(Object.entries(idx.frames).map(([k,v])=>[k,M(v)]))
 const top=M(idx.upper)
 function place(set,f) {
  sb.visible=set==='ritual'
  gallery.visible=set==='gallery'
  hall.visible=door.visible=set==='hall'
  door.position.set(1.755,.015,.322);door.rotation.set(0,1.396263,0)
  sj.visible=Object.hasOwn(frames,set)||gallery.visible
  if(!sj.visible)return
  pin(sj,frames[set]||frames.street);if(gallery.visible) sj.position.y-=.49
  // Preserve the WB03 window, then knock it out as in the Tower sample.
  groups.window.visible=f<1170
  pin(pivot,top)
  const drop=ease((f-1015)/174),settle=ease((f-1195)/114)
  if(!hall.visible){
   pivot.translateX(drop*3.3+settle*6).translateZ(-drop*1.33).translateY(-1.7*drop-4.5*settle)
   pivot.rotateZ(-drop*.126-settle*.081);pivot.rotateY(-drop*.034)
   pivot.scale.y=1-ease((f-5724)/34)*.70
  }
  groups.span.visible=groups.aprons.visible=f<812
  apron.visible=f>=812;span.visible=f>=812
  const fall=clamp((f-812)/26),lift=ease((f-840)/25),speed=clamp((f-862)/32)**1.35,smash=ease((f-894)/22)
  span.position.set(-1.4*lift-31.3*speed+1.22*smash,-5.10*fall*fall+.45*lift+14*speed-7*smash,-25.4*speed+.37*smash)
  span.rotation.set(.063*fall+.31*lift+.56*speed,.115*lift+.08*speed,.040*fall-.052*lift+.24*speed)
  ruin(gallery.visible?0:f);curb(f)
 }
 place.door=door;place.span=span;place.gallery=gallery;place.shinjuku=sj
 return place
}



