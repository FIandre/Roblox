import * as T from './three.js'
// Movie set additions for the two roadsides with no local Street LOD3 and
// for the high Shibuya service terrace. All values in local set metres.
export function decor(shinjuku,shibuya){
 let seed=231031
 const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
 const box=new T.BoxGeometry(1,1,1)
 function kit(parent,label){
  const batch=new Map()
  function block(id,x,y,z,w,h,d,c,turn=0,bank=0,tilt=0){
   let q=new T.Matrix4().makeRotationFromEuler(new T.Euler(tilt,turn,bank,'YXZ'))
   q.scale(new T.Vector3(w,h,d));q.setPosition(x,y,z)
   if(!batch.has(id))batch.set(id,[])
   batch.get(id).push([q,new T.Color(c)])
  }
  function bake(){
   let layer=new T.Group();layer.name=label;parent.add(layer)
   for(const [id,instances] of batch){
    const mat=id==='lamp'?new T.MeshBasicMaterial({color:new T.Color(1.42,1.33,1.19)}):id==='pane'?new T.MeshPhongMaterial({specular:0x92a7b6,shininess:45,emissive:0x0e1e2b}):new T.MeshPhongMaterial({specular:0x353537,shininess:20})
    const obj=new T.InstancedMesh(box,mat,instances.length);obj.name=label+' • '+id
    instances.forEach(([q,c],i)=>{obj.setMatrixAt(i,q);obj.setColorAt(i,c)})
    obj.castShadow=id==='steel'||id==='stone';obj.receiveShadow=id!=='lamp';layer.add(obj)
   }
   return layer
  }
  return [block,bake]
 }
 const [tile,cap]=kit(shibuya,'Shibuya • service terrace')
 const zinc=0x8da5b6,steel=0x3d536c,base=0x26354a,cream=0xdfd5c8
 tile('stone',0,-3.121,0,22,6.062,15.4,0x394c5c)
 for(let i=-13;i<=13;i++)for(let k=-9;k<=9;k++){
  let c=[0x979fa7,0x9ea6ae,0x9fa6ae,0x9da3a8][(i*17+k*k+333)%4]
  tile('stone',i*.8,-.05,k*.8,.795,.10,.795,c)
 }
 for(let s of [-1,1]){
  tile('steel',s*10.881,.205,0,.229,.59,15.4,steel)
  tile('stone',s*10.881,.551,0,.237,.134,15.4,zinc)
  // Keep the south rail intact. The stair and escalator meet the north edge.
  for(const [left,right] of s===1?[[-10.805,10.805]]:[[-10.805,-2.35],[4.58,10.805]]){
   tile('steel',(left+right)/2,.205,s*7.666,right-left,.59,.224,steel)
   tile('stone',(left+right)/2,.551,s*7.666,right-left+.01,.134,.226,zinc)
  }
  for(let z of [-4.75,5.6]){
   tile('steel',s*10.33,.28,z,.34,.56,.34,steel)
   tile('steel',s*10.33,1.51,z,.111,2.02,.111,zinc)
   tile('steel',s*10.33,2.57,z,.27,.225,.27,base)
   tile('lamp',s*10.33,2.74,z,.226,.212,.226,0xff7d51)
  }
  for(let k=0;k<3;k++){
   let x=(9.22-k*.335)*s
   tile('steel',x,.18,0,.124,.172,14.95,steel)
   for(let j=-2;j<=2;j++)tile('steel',x,.155,j*3,.177,.26,.158,zinc)
  }
  for(let j=-2;j<=2;j++)tile('stone',s*8.885,.053,3*j,1.33,.106,.24,base)
 }
 cap()
 const [put,bake]=kit(shinjuku,'Chuo-dori • canopy and curb detail')
 const [damage,bakeBurn]=kit(shinjuku,'Chuo-dori • storm wreckage')
 const [windows,bakeG]=kit(shinjuku,'Chuo-dori • arcade glass')
 const [damage2,bakeR]=kit(shinjuku,'Chuo-dori • last break')
 const dim=0x354e5a
 for(const s of [-1,1]){
  const z=s*17.6
  put('stone',-21,-.17,z+3.85*s,54,.54,10,0x7f8793)
  put('stone',-21,2.81,z+6.62*s,53.98,5.49,4.61,0x28323d)
  put('stone',-21,6.54,z+6.5*s,54.84,1.34,10.01,0x7e8892)
  put('steel',-21,6.54,z+1.32*s,55.08,.52,.425,0x2e4054)
  put('stone',-21,7.58,z+6.22*s,54.84,.76,10.48,0xbcc1c4)
  for(let i=-8;i<=2;i++){
   const x=i*5-5
   const broken=rand()<.32
   let shade=rand()<.5?0x477289:0x335873
   for(let j of [-1.8,-.6,.6,1.8]){
    let shatter=rand()<.25
    let window=broken&&shatter?damage:shatter?damage2:windows
    window('pane',x+j,2.77,z+4.11*s,1.141,4.9,.115,shade)
    put('steel',x+j+.62,2.77,z+4.013*s,.081,5.31,.104,steel)
    for(let y of [.35,1.18,4.3,5.28])put('steel',x+j,y,z+3.925*s,1.243,.095,.112,base)
   }
   put('stone',x+2.51,3,z+1.97*s,.62,5.92,.77,0xa7adb2)
   put('steel',x+2.51,.57,z+1.97*s,.684,1.12,.828,steel)
   put('stone',x+2.51,5.37,z+1.97*s,1.24,.83,1.11,0x727f8a)
   put('steel',x,5.6,z+4.005*s,5.15,.67,.81,rand()<.5?steel:0x556372)
   put('lamp',x,5.84,z+2.29*s,3.6,.042,.093,cream)
   for(let y of [6.12,6.32,6.56,6.78])put('steel',x,y,z+1.079*s,4.91,.071,.082,zinc)
   for(let j=0;j<7;j++){
    let w=.27*rand()+.16
    damage2('steel',x-2+j*.68,5.71,z+3.55*s,w,.14,.055,0xabc3c5)
   }
  }
  for(let i=-3;i<=2;i++){
   const x=-7+i*16,z=s<0?-10.61:12.91
   if(x<-50) continue
   put('stone',x,.16,z,.51,.74,.51,0x858585)
   put('steel',x,.78,z,.239,.54,.239,steel)
   put('steel',x,4.48,z,.127,7.1,.127,dim)
   put('steel',x,7.9,z-.74*s,.137,.116,1.66,steel)
   put('steel',x,7.56,z-.611*s,.099,.105,1.39,steel,0,0,-s*.51)
   put('steel',x,7.86,z-2.16*s,.38,.205,1.55,base)
   put('lamp',x,7.763,z-2.16*s,.297,.035,1.413,cream)
   put('steel',x,4.71,z,.53,.663,.065,0x324e84)
   put('steel',x,4.71,z-s*.035,.28,.037,.029,0xabc2d8)
   put('steel',x,4.71,z-s*.035,.038,.27,.029,0xabc2d8)
  }
  for(let i=-15;i<=5;i++){
   const x=i*3.5+1.75,z=s<0?-7.5:10.93
   if(x>5)continue
   put('steel',x,.51,z,.089,.91,.089,0x647684)
   put('steel',x,.841,z,.106,.11,.106,0xf4b955)
   put('steel',x-1.75,.961,z,3.493,.057,.063,0xa4adb6)
   put('steel',x-1.75,.432,z,3.5,.047,.048,0x6b8089)
  }
 }
  // Street-level detail for the surveyed blank outer walls.
 for(const side of [-1,1]){
  const z=side*17.7
  for(let i=0;i<2;i++){
   let y=9.92+i*3.86
   put('stone',-21,y,z+side*5.5,54,3.86,5.33,0x283648)
   put('steel',-21,y-1.77,z+side*2.76,54.54,.264,.651,base)
   put('stone',-21,y+1.51,z+side*2.71,54.54,.86,.651,0x97989b)
   for(let b=0;b<27;b++){
    let x=-47+b*2
    let color=[0x193349,0x33516d,0x4c6276,0x27506a,0x566578,0x5c6c7a][Math.floor(rand()*6)]
    let win=rand()<.44?damage2:windows
    win('pane',x,y-.19,z+side*2.7,1.99,2.62,.14,color)
    put('steel',x-1,y-.19,z+side*2.64,.092,2.74,.19,steel)
    put('steel',x,y+.48,z+side*2.612,2,.051,.136,base)
    if(b%4===0)put('stone',x-.991,y,z+side*2.46,.23,3.92,.46,0x939ca6)
   }
  }
  for(let j=0;j<15;j++){
   const x=7.8+3.6*j
   put('stone',x,3.05,side*10.62,3.58,7.02,.84,0x777e87)
   put('stone',x,6.61,side*10.62,3.62,.19,1.02,0xb3b6b3)
   put('steel',x,3.08,side*10.13,3.61,.178,.081,base)
   put('steel',x,6.12,side*10.13,3.61,.104,.086,steel)
   for(let k of [-1,1]){
    put('steel',x+k*1.1,3.85,side*10.13,.093,.091,.087,0x42474a)
    put('steel',x+k*1.1,2.35,side*10.13,.093,.091,.087,0x42474a)
   }
   if(j%2===1){
    put('steel',x,4.55,side*10.081,2.117,.416,.152,steel)
    put('lamp',x,4.53,side*9.992,1.942,.19,.092,cream)
   }
  }
  put('steel',29,6.832,side*10.1,46,.14,.16,base)
  put('steel',29,7.214,side*10.1,46,.08,.16,zinc)
  for(let k=0;k<29;k++)put('steel',6+k*1.606,6.965,side*10.124,.077,.6,.079,steel)
  for(let k=0;k<6;k++){
   const x=-44+k*9.5
   let accent=[0x8c452a,0x20827e,0x354862,0x767077,0xb19566,0x344558][k]
   put('steel',x,4.99,side*18.3,5.5,.86,.91,accent)
   put('lamp',x,4.58,side*18.44,5.13,.048,.36,cream)
   for(let j=0;j<8;j++)put('steel',x-2.27+j*.62,4.94,side*17.81,.23+rand()*.25,.23+rand()*.22,.094,0xc2b8ac)
   for(let j of [-1,1]){
    put('steel',x+j*2.45,2.27,side*18.66,.103,4.47,.119,steel)
    put('steel',x+j*2.45,4.11,side*18.64,.099,1.37,.095,base,0,0,-side*.87)
   }
  }
  // Westbound shade below the viaduct, tied to the existing deck.
  put('stone',12,5.46,side*9.854,2.19,11.3,.576,0x6d7277)
  put('steel',12,.65,side*9.795,2.39,1.3,.765,steel)
  put('steel',12,1.49,side*9.781,2.39,.22,.782,0xc59346)
  put('steel',12,9.85,side*9.44,1.98,3.93,.72,steel,0,0,side*-.46)
 }
 const body=bake(),partial=bakeBurn(),front=bakeG(),more=bakeR()
 return f=>{partial.visible=f<287;more.visible=f<1572;front.visible=f<5728;body.visible=true}
}


