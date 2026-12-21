import * as T from './three.js'

// Four long spans and four bevels of the registered Shinjuku tower. Splits
// interpolate each wall's own texture coordinates, including the reversed ones.
const random=i=>{const x=Math.sin(125.32*i+20.151)*18935.8;return x-Math.floor(x)}
const spans=[1772,1776,1780,1784,1790,1794,1798,1802]
export function splitWall(scene){
 const wall=scene.getObjectByName('SJSkyline • Towers_data638_0.jpg')
 const skyline=scene.getObjectByName('Shinjuku')
 skyline.updateMatrix()
 const point=(g,i)=>{
  const p=new T.Vector3().fromBufferAttribute(g.attributes.position,i).applyMatrix4(skyline.matrix)
  const uv=g.attributes.uv
  return [p.x,p.y,p.z,uv?uv.getX(i):0,uv?uv.getY(i):0]
 }
 const front=point(wall.geometry,1798*3)
 if(Math.abs(front[0]+18.14)>.02||Math.abs(front[3]-.59362)>.001)throw Error('Tower atlas registration')
 const face=[],norm=[],tex=[],colors=[],pivots=[],motion=[],spins=[]
 let serial=0
 const vector=p=>new T.Vector3(p[0],p[1],p[2])
 const project=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t)
 function launch(x,y,z,nx,nz,mass){
  const k=++serial*271
  const press=Math.exp(-.0016*((z-134)**2+(x+16)**2+(y-212)**2))
  const speed=(.77+2.57*random(k+4)**2+press*.62)/Math.sqrt(mass)
  const scatter=(random(k+6)-.5)*.82
  const pop=1584
  // The leading plates peel away from the surface. Heavy bays tumble
  // close to the structure and the lighter shards outrun them.
  const vel=[speed*(nx+nz*scatter),(.04+random(k+23)*.63)*speed-.46,speed*(nz-nx*scatter)]
  const w=1/Math.sqrt(mass)
  const spin=[(random(k+82)-.5)*w,(random(k+211)-.5)*w,(random(k+9)-.5)*w,random(k+36)]
  const origin=[x,y,z,pop]
  return (a,b,c,finish,color=[1,1,1])=>{
   const n=new T.Triangle(vector(a),vector(b),vector(c)).getNormal(new T.Vector3)
   for(const p of [a,b,c]){
    face.push(p[0],p[1],p[2]);norm.push(n.x,n.y,n.z)
    tex.push(p[3],p[4]);colors.push(...color)
    pivots.push(...origin);motion.push(...vel,finish);spins.push(...spin)
   }
  }
 }
 for(const index of spans){
  const all=Array.from({length:6},(_,n)=>point(wall.geometry,index*3+n))
  const a=all[0],b=all[1],d=all.find(q=>q[1]<0&&Math.abs(q[3]-a[3])>.0006)
  const c=all.find(q=>q[1]>200&&Math.abs(q[3]-a[3])>.0006)
  const width=Math.hypot(a[0]-d[0],a[2]-d[2]),nx=(d[2]-a[2])/width,nz=(a[0]-d[0])/width
  const count=Math.max(1,Math.round(width/3.47))
  const rows=51
  const corner=(i,j)=>{
   const k=index*157+i+j*105
   const s=(i+(i>0&&i<count?(random(k)-.5)*.45:0))/count
   const t=(j+(j>0&&j<rows?(random(k+172)-.5)*.42:0))/rows
   return project(project(a,d,s),project(b,c,s),t)
  }
  for(let j=0;j<rows;j++){
   for(let i=0;i<count;){
    const key=index*33+i+j*71
    // Mix full window banks, single panels and broken diagonal halves.
    const size=Math.min(count-i,1+Math.floor(3*random(key)**3))
    const poly=[corner(i,j),corner(i,j+1),corner(i+size,j+1),corner(i+size,j)]
    const shapes=size===1&&random(key+51)<.29?[[poly[0],poly[1],poly[2]],[poly[0],poly[2],poly[3]]]:[poly]
    for(const slab of shapes){
     const [x,y,z]=[0,1,2].map(n=>slab.reduce((s,p)=>s+p[n],0)/slab.length)
     const mass=size*(slab.length===3?.57:1)
     const thickness=(.55+random(key+78)*1.65)*Math.sqrt(mass)
     const back=slab.map(([x,y,z,u,v])=>[x-thickness*nx,y,z-thickness*nz,u,v])
     const tri=launch(x,y,z,nx,nz,mass)
     for(let n=1;n<slab.length-1;n++){
      tri(slab[0],slab[n],slab[n+1],1)
      tri(back[0],back[n+1],back[n],0,[.029,.025,.045])
     }
     for(let n=0;n<slab.length;n++){
      const h=(n+1)%slab.length,edge=n===1?[.26,.20,.27]:[.105,.075,.126]
      tri(slab[n],back[n],slab[h],0,edge)
      tri(slab[h],back[n],back[h],0,edge)
     }
    }
    i+=size
   }
  }
 }
 // Release roof rails and plant from the original two triangle buffers.
 // Group adjacent triangles around a shared pivot to retain equipment shapes.
 const kit=new Map()
 function rooftop(mesh,lo,hi){
  const g=mesh.geometry
  for(let i=lo;i<=hi;i++){
   const q=[0,1,2].map(n=>point(g,i*3+n))
   if(q.some(p=>p[1]<209))continue
   const [x,y,z]=[0,1,2].map(n=>(q[0][n]+q[1][n]+q[2][n])/3)
   const key=[Math.round(x/11),Math.round(y/10),Math.round(z/10)].join('/')
   if(!kit.has(key)){
    const r=Math.max(2,Math.hypot(x-5,z-134))
    kit.set(key,launch(x,y,z,(x-5)/r,(z-134)/r,1.64))
   }
   const rgb=g.attributes.color
   const col=rgb?[rgb.getX(i*3),rgb.getY(i*3),rgb.getZ(i*3)]:[1,1,1]
   kit.get(key)(...q,rgb?0:1,col)
  }
 }
 rooftop(wall,1192,1825)
 const solid=wall.parent.children.find(m=>m.geometry?.attributes.position.count===207657)
 if(solid)rooftop(solid,68490,68545)

 const geometry=new T.BufferGeometry()
 for(const [name,ar,n] of [['position',face,3],['normal',norm,3],['uv',tex,2],['color',colors,3],['pivot',pivots,4],['vel',motion,4],['spin',spins,4]])
  geometry.setAttribute(name,new T.Float32BufferAttribute(ar,n))
 const now={value:0},material=new T.MeshLambertMaterial({map:wall.material.map,vertexColors:true,side:T.DoubleSide,emissive:0x090313})
 material.onBeforeCompile=shader=>{
  shader.uniforms.frame=now
  shader.vertexShader=`uniform float frame;attribute vec4 pivot;attribute vec4 vel,spin;
  varying vec3 fracture;
  mat3 turn(vec3 axis,float a){
   vec3 v=normalize(axis);float s=sin(a),c=cos(a),k=1.-c;
   return mat3(c+v.x*v.x*k,v.x*v.y*k+v.z*s,v.x*v.z*k-v.y*s,
   v.y*v.x*k-v.z*s,c+v.y*v.y*k,v.y*v.z*k+v.x*s,
   v.z*v.x*k+v.y*s,v.z*v.y*k-v.x*s,c+v.z*v.z*k);
  }
`+shader.vertexShader.replace('#include <beginnormal_vertex>',`
   float age=max(0.,frame-pivot.w);
   float t=age+min(age,24.)*4.55;
   float seed=spin.w;
   float floorY=1.8+seed*2.;
   float g=.039+.012*seed;
   float h=max(0.,pivot.y-floorY);
   float hit=(vel.y+sqrt(vel.y*vel.y+4.*g*h))/(2.*g);
   float landed=max(0.,t-hit);
   float flight=min(t,hit);
   float rebound=(2.*g*hit-vel.y)*.19;
   float bounce=min(landed,rebound/g);
   float dx=65.*(1.-exp(-(flight+bounce*.34)/65.));
   vec3 center=pivot.xyz+vel.xyz*vec3(dx,flight,dx);
   center.y=max(floorY,center.y-g*flight*flight)+bounce*(rebound-g*bounce);
   // A fraction of the rubble gets picked up by the expanding dome. The
   // return move sees a new, rising plume over the already empty shaft.
   float a=max(0.,frame-1747.-21.*fract(seed*17.))*step(.69,seed);
   float lift=a*a/(a+6.);
   vec2 dir=normalize(pivot.xz-vec2(5.,134.));
   center.xz+=dir*lift*(.16+.61*fract(71.*seed));
   center.y+=max(0.,lift*(2.15+1.47*fract(seed*31.)-.022*a));
   float angle=.093*length(spin.xyz)*(flight+bounce*.51+.83*lift);
   mat3 rot=turn(spin.xyz,angle);
   float size=step(pivot.w,frame);
   vec3 objectNormal=rot*normal;
   float rim=1.-abs(normalize(normalMatrix*objectNormal).z);
   fracture=vec3(vel.w,clamp(1.-t*.057,0.,1.),rim*rim);
  `).replace('#include <begin_vertex>',`
   vec3 transformed=center+rot*(position-pivot.xyz)*size;
  `)
  shader.fragmentShader='varying vec3 fracture;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
   if(fracture.x>.5){
    #include <map_fragment>
   }
  `).replace('#include <opaque_fragment>',`
   outgoingLight+=vec3(.51,.027,.95)*(.32*fracture.y+.124*fracture.z);
   #include <opaque_fragment>
  `)
 }
 const batch=new T.Mesh(geometry,material)
 batch.name='Shinjuku • broken bays and upper plant'
 batch.frustumCulled=false;scene.add(batch)
 return f=>{batch.visible=f>=1584&&f<1842;now.value=f}
}

