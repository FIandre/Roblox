import * as T from './three.js'

// Actual SJSkyline bays and their untextured roof fittings. The atlas for
// the first tower also contains the original impact tower, outside this range.
// [atlas ID, roof X, max Y, roof Z, wall triangle range, roof triangle range]
export const blocks=[
 [638,54.3,214.8,-.5,437,856,27262,27307],
 [636,147.3,205.9,152.8,3059,3438,25663,25686],
 [634,32.7,121.2,312,463,1666,24944,25039],
 [646,-211,128.9,17,5999,6535,68658,68663],
 [639,6,202.5,-127.1,4657,5152,68552,68595],
 [632,285.6,134,214.8,3702,4313,23727,23838],
 [648,-394.7,172.3,-2.2,865,2702,38087,38146]
]
const saturate=x=>Math.max(0,Math.min(x,1)),smooth=x=>(x=saturate(x),x*x*(3-2*x))
const random=k=>{const s=Math.sin(97.231*k+18)*12387.932;return s-Math.floor(s)}
// Preserve atlas interpolation through the two sides of each fracture.
function plane(poly,y,sign){
 const out=[]
 for(let i=0;i<poly.length;i++){
  const a=poly[i],b=poly[(i+1)%poly.length],ia=sign*(a[1]-y)>=0,ib=sign*(b[1]-y)>=0
  if(ia)out.push(a)
  if(ia!==ib){const t=(y-a[1])/(b[1]-a[1]);out.push(a.map((v,k)=>v+(b[k]-v)*t))}
 }
 return out
}
function hull(vertices){
 const points=vertices.slice().sort((a,b)=>a[0]-b[0]||a[2]-b[2])
 const side=list=>{
  const path=[]
  for(const c of list){
   while(path.length>1){
    const a=path[path.length-2],b=path[path.length-1]
    if((b[0]-a[0])*(c[2]-a[2])-(c[0]-a[0])*(b[2]-a[2])>.0001)break
    path.pop()
   }
   path.push(c)
  }
  path.pop();return path
 }
 return [...side(points),...side(points.reverse())]
}
function capture(src,roof,changes,lo,hi,x,h,z){
 const attr=src.geometry.attributes,p=attr.position,t=attr.uv||attr.color,v=new T.Vector3()
 const out=[],indices=[],values=[]
 for(let j=lo;j<=hi;j++){
  const polygon=[]
  for(let i=j*3;i<3*j+3;i++){
   v.fromBufferAttribute(p,i).applyMatrix4(roof)
   polygon.push([v.x-x,v.y,v.z-z,t.getX(i),t.getY(i),attr.uv?0:t.getZ(i)])
  }
  if(Math.max(...polygon.map(a=>a[1]))<.46*h||polygon.some(a=>Math.hypot(a[0],a[2])>=50))continue
  out.push(polygon)
  for(let i=j*9;i<j*9+9;i++){indices.push(i);values.push(p.array[i])}
 }
 changes.push(on=>{
  // Collapse the superseded triangles in the original buffer, preserving
  // indices for all other survey work and restoring them on a backwards seek.
  for(let i=0;i<indices.length;i++)p.array[indices[i]]=on?values[i-i%9+i%3]:values[i]
  p.needsUpdate=true
 })
 return out
}
function sections(sets,h,cut,group,base){
 const parts=[],n=4
 for(let i=0;i<n;i++){
  const heights=[0,.22,.545,.728,1],a=heights[i]*h,b=heights[i+1]*h,middle=.5*(a+b)
  const band=new T.Group();group.add(band)
  band.position.set(base.x,middle,base.z)
  const upper=[],lower=[]
  for(const [src,polys] of sets){
   const pos=[],info=[],uv=!!src.geometry.attributes.uv
   for(let poly of polys){
    if(i>0)poly=plane(poly,a,1)
    if(i<n-1)poly=plane(poly,b,-1)
    for(let q of poly){
     if(Math.abs(q[1]-a)<.00001&&i>0)lower.push(q)
     if(Math.abs(q[1]-b)<.00001&&i<n-1)upper.push(q)
    }
    for(let k=1;k<poly.length-1;k++)for(const q of [poly[0],poly[k],poly[k+1]]){
     pos.push(q[0],q[1]-middle,q[2]);info.push(q[3],q[4]);if(!uv)info.push(q[5])
    }
   }
   if(!pos.length)continue
   const g=new T.BufferGeometry()
   g.setAttribute('position',new T.Float32BufferAttribute(pos,3))
   g.setAttribute(uv?'uv':'color',new T.Float32BufferAttribute(info,uv?2:3))
   g.computeVertexNormals()
   const obj=new T.Mesh(g,src.material);obj.name=src.name+' • sheared storeys '+i;band.add(obj)
  }
  for(const edge of [upper,lower]){
   const cap=hull(edge),pos=[]
   if(cap.length<3)continue
   for(let k=1;k<cap.length-1;k++)for(const q of [cap[0],cap[k],cap[k+1]])pos.push(q[0],q[1]-middle,q[2])
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.computeVertexNormals()
   band.add(new T.Mesh(g,cut))
  }
  parts.push({band,middle,edge:upper})
 }
 return parts
}
export function windDamage(sj){
 sj.updateMatrix()
 const roof=sj.matrix.clone(),changes=[],towers=[],chunks=[]
 const layer=new T.Group();layer.name='Secondary wave • sheared Shinjuku floors'
 layer.matrixAutoUpdate=false;layer.matrix.copy(roof).invert();layer.visible=false;sj.add(layer)
 const cut=new T.MeshLambertMaterial({color:0x38383f,side:T.DoubleSide,emissive:0x090516})
 const fittings=sj.getObjectByName('SJSkyline • solid')
 for(const [id,x,h,z,l,r,lo,hi] of blocks){
  const src=sj.getObjectByName('SJSkyline • Towers_data'+id+'_0.jpg')
  if(!src||!fittings)throw Error('Missing Shinjuku wind layer '+id)
  const main=capture(src,roof,changes,l,r,x,h,z)
  const top=capture(fittings,roof,changes,lo,hi,x,h,z)
  const parts=sections([[src,main],[fittings,top]],h,cut,layer,{x,z})
  const dx=x+12,dz=z-134,d=Math.hypot(dx,dz)
  const nx=dx/d,nz=dz/d,start=1884+d/7.1
  const axis=new T.Vector3(-nz,0,nx)
  const tower={id,x,h,z,nx,nz,start,parts,axis}
  towers.push(tower)
  // Launch fragments from actual roof and window vertices. Larger fragments
  // follow wider arcs, with a secondary spray when the detached courses land.
  const launch=main.concat(top).flat().filter(p=>p[1]>h*.5)
  for(let j=0;j<226;j++){
   const k=id*401+j*13,edge=parts[j%3].edge,source=(j%5<=2&&edge.length)?edge:launch,p=source[Math.floor(random(k)*source.length)]
   const size=.68+Math.pow(random(k+1),2.4)*6.6,speed=1.14+random(k+2)*4.35
   const delay=random(k+3)*21+(j%7===0?33:0)
   const cross=(random(k+4)-.5)*6.2,slab=j%6===0
   chunks.push({tower,delay,k,p,speed,cross,lift:random(k+5)*4.7-1.36,
    size:new T.Vector3(size*(slab?1.94:1.32),size*(slab?.28:.79),size*(slab?1.43:.73))})
  }
 }
 const debris=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshPhongMaterial({emissive:0x090813,shininess:14}),chunks.length)
 debris.name='Secondary wave • masonry and roof fittings';debris.frustumCulled=false;layer.add(debris)
 const part=new T.Object3D(),colour=new T.Color(),rot=new T.Quaternion(),up=new T.Vector3(0,1,0)
 const tones=[0x444a58,0x9c989b,0x32374a,0xaba49f,0x778096,0xb5bec8,0x303444]
 let previous=false,settled=false
 return function update(realFrame,scene){
  const active=realFrame>=1884
  if(active!==previous){for(const apply of changes)apply(active);previous=active;layer.visible=active}
  if(!active){settled=false;return}
  if(settled&&realFrame>=2052)return
  settled=realFrame>=2052
  for(const {parts,id,x,h,z,nx,nz,start,axis} of towers){
   const age=realFrame-start
   for(let i=0;i<parts.length;i++){
    const {band,middle}=parts[i],k=id*5+i
    const t=Math.max(0,age-(3-i)*2.31),weight=i/3
    const hit=37+21*weight+random(k)*6
    const progress=saturate(t/hit),failure=smooth((t-5)/(hit-5))
    const rebound=Math.max(0,t-hit),shock=Math.sin(.47*rebound)*Math.exp(-.148*rebound)
    const lean=(.03+.16*weight)*Math.sin(saturate(t/20)*Math.PI)
    const angle=(.029+(.46+random(k+1)*.97)*weight)*failure+lean-.086*shock
    band.quaternion.setFromAxisAngle(axis,angle).multiply(rot.setFromAxisAngle(up,(random(k+2)-.5)*.49*failure))
    const travel=h*(.02+weight*(.28+random(k+3)*.36))*(.36*smooth(t/21)+failure*.64)
    const side=(random(k+4)-.5)*failure*weight*49
    const floor=h*(.128+.028*i)+weight*4
    const y=middle+(floor-middle)*progress*progress+Math.abs(shock)*(3+weight*4)
    band.position.set(x+nx*travel-nz*side,y,z+nz*travel+nx*side)
   }
  }
  debris.visible=!settled
  if(settled)return
  let visible=0
  for(const {tower,delay,k,p,speed,cross,lift,size} of chunks){
   const {x,z,nx,nz,h,start}=tower,t=realFrame-start-delay
   if(t<0)continue
   const vx=nx*speed-nz*cross,vz=nz*speed+nx*cross
   const tGround=(lift+Math.sqrt(lift*lift+.22*p[1]))/.11
   const tDrop=Math.min(t,tGround),after=t-tDrop
   const reach=45*(1-Math.exp(-tDrop/45))+4*(1-Math.exp(-after/16))
   const y=Math.max(size.y*.4,p[1]+lift*tDrop-.055*tDrop*tDrop)+9*Math.abs(Math.sin(after*.243))*Math.exp(-after*.084)
   part.position.set(x+p[0]+vx*reach,y,z+p[2]+vz*reach)
   const spin=tDrop+.37*Math.min(18,after)
   part.rotation.set(.15*spin+k*.16,.11*spin+3.77*k,.19*spin+k)
   part.scale.copy(size).multiplyScalar(.14+.86*smooth(t/5));part.updateMatrix()
   debris.setMatrixAt(visible,part.matrix);debris.setColorAt(visible,colour.set(tones[k%tones.length]));visible++
  }
  debris.count=visible;debris.instanceMatrix.needsUpdate=true
  if(debris.instanceColor)debris.instanceColor.needsUpdate=true
 }
}
