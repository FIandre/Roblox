import * as T from './three.js'
import {end} from './actors.js'
import {restore} from './plasma.js'

// 78 s onward in the surveyed Chuo-dori street coordinate system. The intact
// span is 12 m behind the reveal. Re-use the canopy's panes and beam courses.
const {sin,cos,PI}=Math
const r=i=>{let t=sin(i*91.8417+32.71)*47512.52;return t-Math.floor(t)}
const mix=(a,b,k)=>a+(b-a)*k
const saved=new WeakMap()
const R=-.506, Z=.31, X=-48.44
const chalk=[0x555665,0x95939a,0x7a7c85,0x5b626d,0x3a454d,0x8e827c]
function prepare(scene) {
 const affected=[]
 scene.getObjectByName('Shinjuku').traverse(o=>{
  if(!o.isInstancedMesh||!o.name.startsWith('Chuo-dori')) return
  for(let i=0;i<o.count;i++){
   const m=new T.Matrix4(),p=new T.Vector3(),q=new T.Quaternion(),b=new T.Vector3()
   o.getMatrixAt(i,m);m.decompose(p,q,b)
   if(p.z>-15||p.x>-17||p.x<-44||p.y<1.25||b.x>6||b.z>6)continue
   let id=p.x+p.y*191+i*.71
   affected.push({o,i,p,q,b,t:1924+(-p.x-18)*1.41+9*r(id),id})
  }
 })
 // Shared seamless noise field. Billboard cells sit at individual world
 // depths so architecture, shafts, figures and other clouds break them up.
 let W=256,A=new Uint8Array(W*W)
 for(let i=0;i<W*W;i++){
  let x=i%W,y=i>>8,amp=.55,v=0
  for(let k=4;k<=128;k*=2){
   let a=x*k/W,b=y*k/W,u=a%1,w=b%1
   let n=(dx,dy)=>r(((Math.floor(a)+dx)%k)+1271*((Math.floor(b)+dy)%k)+k)
   u*=u*(3-2*u);w*=w*(3-2*w)
   v+=mix(mix(n(0,0),n(1,0),u),mix(n(0,1),n(1,1),u),w)*amp
   amp*=.46
  }
  A[i]=Math.min(255,v*253)
 }
 let tex=new T.DataTexture(A,W,W,T.RedFormat);tex.minFilter=tex.magFilter=T.LinearFilter;tex.wrapT=tex.wrapS=T.RepeatWrapping;tex.needsUpdate=true
 let geo=new T.PlaneGeometry(1,1),cells=[]
 function make(){
  let o=new T.Mesh(geo,new T.ShaderMaterial({
    depthWrite:false,transparent:true,
    uniforms:{sm:{value:tex},phase:{value:new T.Vector2()},strength:{value:1},base:{value:new T.Color()},sun:{value:new T.Color()}},
    vertexShader:`varying vec2 coord;
    void main(){
     coord=uv;
     vec4 c=modelViewMatrix*vec4(0.,0.,0.,1.);
     c.xy+=position.xy*vec2(length(modelMatrix[0].xyz),length(modelMatrix[1].xyz));
     gl_Position=projectionMatrix*c;
    }`,
    fragmentShader:`uniform sampler2D sm;uniform float strength;uniform vec2 phase; uniform vec3 base,sun; varying vec2 coord;
    void main(){
     vec2 p=coord-.5;
     float l=length(p)*2.;
     if(l>1.) discard;
     vec2 q=p*.78+phase;
     float n=texture2D(sm,q).r;
     float h=texture2D(sm,-p*1.11+phase.yx+n*.19).r;
     float noise=.67*n+.33*h;
     float mass=1.-l+(noise-.51)*.86;
     float a=smoothstep(.0,.49,mass)*smoothstep(.0,.22,1.-l);
     float rim=smoothstep(.08,.55,l)*smoothstep(.09,.49,mass);
     vec3 c=mix(base,sun,clamp(.16+coord.y*.46+(noise-.5)*.83+.20*rim,0.,1.));
     gl_FragColor=vec4(c,a*strength);
    }`
  }))
  o.frustumCulled=false;o.name='Street • rolling silicate dust';scene.add(o);return o
 }
 return {affected,make,cells}
}
export function bank(ctx){
 const {scene,f,fx,u,lin,pulse,e}=ctx
 let rig=saved.get(scene)
 if(!rig){rig=prepare(scene);saved.set(scene,rig)}
 const {make,cells,affected}=rig
 for(let o of cells)o.visible=false
 let count=0
 function cloud(id,x,y,z,w,h,alpha,shade=0x343744,light=0xcac2b9){
  if(alpha<.004)return
  let b=cells[count]??=make();count++
  b.visible=true;b.position.set(x,y,z);b.scale.set(w,h,1)
  let m=b.material.uniforms
  m.phase.value.set(id*7.35%1+(f-1932)*.0023,id*11.23%1-(f-1932)*.0039)
  m.strength.value=alpha;m.base.value.set(shade);m.sun.value.set(light)
 }
 return {cloud,affected}
}
function spill(ctx){
 const {scene,f,fx,u,lin,pulse,e}=ctx
 const {cloud,affected}=bank(ctx)
 // Break the actual imported arcade, sweeping from the far corner into the avenue.
 for(let {o,i,p,q,b,t,id} of affected){
  let s=Math.min(3,Math.max(0,(f-t)/30)),v=2.1+2.6*r(id+9)
  let hit=(v+Math.sqrt(v*v+31*(p.y-R)))/15.5,d=Math.min(s,hit),air=Math.min(1,d/hit)
  let y=p.y+v*d-7.75*d*d+.17*air
  if(s>hit)y+=Math.abs(sin((s-hit)*15))*Math.exp(-(s-hit)*6)*.58
  let x=p.x+d*(r(id+3)-.5)*7,z=p.z+d*(4.5+5.13*r(id+4))
  let rot=new T.Quaternion().setFromEuler(new T.Euler(air*(PI*.5+PI*2*(i%2)),air*(r(id+5)-.5)*7,air*(r(id+15)-.5)*.52)).multiply(q)
  o.setMatrixAt(i,new T.Matrix4().compose(new T.Vector3(x,y,z),rot,b))
  o.instanceMatrix.needsUpdate=true
 }
 // Precipitation from higher courses. No random spawn in the camera path.
 for(let i=0;i<175;i++){
  let sign=i%6?1:-1,j=sign===1?1:0,sz=.18+r(i+131)**3*1.86
  let t=1917+50*r(i+5),u0=Math.max(0,(f-t)/30),life=.67+r(i+10)*1.43
  let d=Math.min(u0,life),y=R+(life-d)*(6.95*(life+d)-1.8)+.159*sz
  let x=-22-23*r(i+9)+(r(i+14)-.5)*d*8.4,z=(j?-19.4:18.5)+sign*(4.5+4.7*r(i+100))*d
  if(Math.abs(z-Z)<2.2)z=Z-sign*2.2
  let o=fx.item(i%3?'box':'stone',[x,y,z],chalk[i%6],[sz,.26*sz,.8*sz],1,'solid')
  o.rotation.set(i*PI+d*3.14*(1-d/life),i+1.5*d,r(i+18)*.64-1.7*d*(1-d/life))
 }
 if(f<2130){
  for(let i=0;i<17;i++){
   let t=1924+i*2.4,d=lin(t,t+83),k=u(t,t+11)*(1-u(t+63,t+145))
   let x=-20-i*1.43,y=.8+6.1*r(i)+5*d,z=-17+6*d
   cloud(i,x,y,z,8.2+6*d,8+10*d,k*.89)
   cloud(i+43,x+1,y*.45,z+2,6+8*d,4+6*d,k*.78,0x494652,0xe9d5be)
  }
  for(let i=0;i<9;i++) {
   let t=1924+2.4*i,d=lin(t,t+61)
   cloud(i*3.5,-26-i*2.5,1+d*3,15-d*6,14,9,.8*(1-u(2008,2100)))
  }
 }
 // A single cornice falls, touches down on cue, breaks into smaller pieces.
 for(let j=0;j<2;j++){
  let hit=j?2004:1971,v=lin(hit-42,hit),ground=R+.55,jolt=pulse(hit+1,3),travel=lin(hit,hit+27)
  let pos=j?[-46.96,.01,-3.08]:[-40.1,.01,-4.22]
  let x=pos[0]+(1-v)*9,z=pos[2]-(1-v)*7
  let y=ground+21*(1-v*v)+.58*sin(PI*travel)*(1-travel)
  let b=fx.item('box',[x,y,z],0x767987,[3.8,1.05,1.5],1,'solid')
  b.rotation.set(.11+.73*(1-v),.47+v*1.9,.1+(1-v)*3.34)
  // Window reveal, scored coping and shattered corners stay rigid until contact.
  for(let i=0;i<12;i++){
   let side=i%2?1:-1,chip=i>3
   let p=new T.Vector3(...(chip?[side*1.84,.35-.67*r(i),.46*sin(i*3.51)]:[0,i<2?.49:-.46,side*.728]))
   p.applyQuaternion(b.quaternion).add(b.position)
   let fly=chip?lin(hit,hit+19+i):0
   p.y+=fly*(1-fly)*(.54+i*.42)-fly*(p.y-R-.042)
   p.x+=side*(1.3+r(i))*fly;p.z+=fly*(r(i+5)-.5)*4.3
   let chipSize=.087+.12*r(i+6)
   let g=fx.item(chip&&i%3?'stone':'box',p.toArray(),chip?chalk[i%6]:i>1?0x565767:0xa29c9f,chip?[chipSize,chipSize*.58,chipSize*.84]:[3.77,.061,.14],1,'solid')
   g.quaternion.copy(b.quaternion)
   if(chip){g.rotateY(i*.6+fly*3);g.rotateX(i*.4+fly*8)}
  }
  let k=u(hit+1,hit+9)*(1-u(hit+13,hit+37))
  for(let i=0;i<5;i++){
   let theta=i*1.62,r=.43+travel*(1.3+rng(i)*1.82)
   cloud(i+82,x+r*cos(theta),.27+travel*(.86+i*.21),z+r*sin(theta),2+6*travel,1.8+4*travel,k*(j?.68:.48),0x52505a,0xf3e1d3)
  }
  if(f>=hit&&f<hit+46)fx.dust(hit,[x,R+.19,z],1.39,46,36)
  e.kick+=jolt*.58;e.blur+=jolt*.16
 }
 function rng(i){return r(i+213)}
 // Chips and fractured paving remain still long after the large clouds leave.
 for(let i=0;i<126;i++){
  const d=i%2?1:-1,z=Z+d*(.7+6.5*r(i+33)**1.4),sz=.05+r(i+54)**3*.34
  let b=fx.item(i%5?'stone':'box',[-55.3+12.6*r(i+930),R+.12*sz,z],chalk[i%6],[sz,.45*sz,1.47*sz],1,'solid')
  b.rotation.set(r(i)*.47,r(i+405)*6.2,.61*r(i+226))
 }
 return cloud
}

// All acting uses the retained body joints and the actual cast face decals.
function survivor(ctx,cloud){
 const {f,e,fx,u,act,pulse,camera,shot}=ctx
 let time=(f-1932)/30
 if(f<2017){
  camera([1932,-12,18.4,10.8,-27.4,6.95,-16.9,68,7],
         [1948,-21.65,10.5,6.81,-34.1,6.04,-13.4,64,2.4],
         [1971,-33.12,3.16,1.68,-40.44,1.44,-4.65,62,-4.3],
         [1984,-37.12,1.46,1.18,-42.63,1.06,-3.92,59,-1],
         [2004,-43.06,.6,.42,-46.96,.56,-3.08,67,2.1],
         [2017,-45.27,.55,-.11,-47.73,.53,-1.53,68,0])
  e.blur+=.08+.16*u(1979,2004);e.shock=.25
 }
 if(f<2030){
  // A fast, near-lens layer carries the move through the debris into the close-up.
  let k=u(2006,2016)*(1-u(2017,2024))
  for(let i=0;i<7;i++)cloud(53+i,-46.66+.21*i,.15+.35*r(i),-.98+sin(5*i)*.27,5.1,4.24,k*.89,0x4c545d,0xe0e6e3)
 }
 for(let i=0;i<13;i++){
  let d=(f-2017)*.013
  cloud(8*i,-44.71+i*.48,1.18+r(i)*2.2,5*sin(i*7.11)-d,8.7,7.2,.81*u(2004,2014)*(1-u(2156,2244)),0x414858,0xc1d7dc)
 }
 if(f<2017)return
 const spent=[11,-7,22,-16,10,12,-39,14,-9,14,15,-19,7,10,-6]
 const stand=[5,-3,8,12,-11,-9,-14,11,-8,9,13,-14,7,4,-4]
 const headUp=[0,2,3,-5,-33,4,-4,10,-7,6,11,-12,7,-3,2]
 let gait=Math.cos((f-2034)*PI/27)
 let w=26*gait
 const step=[10,-5-2*gait,18,7*gait,11,-4,-38-.45*w,17,w*.47,9,-w,w,6,2,-3]
 let s=act('s',[
  [2017,X+1.21,0,Z,-87,step],[2034,X+.78,0,Z,-87,step],
  [2061,X+.19,0,Z,-91,step],[2072,X,0,Z,-93,spent],
  [2098,X,0,Z,-91,[12,-5,16,-12,7,12,-32,16,-4,9,11,-12,6,4,-6]],
  [2120,X,0,Z,-92,[12,-6,13,-10,-18,10,-10,15,-7,6,15,-19,8,4,-6]],
  [2143,X,0,Z,-88,stand],[2166,X,0,Z,-90,[2,1,6,1,-22,0,-11,13,-6,8,13,-14,7,2,0]],
  [2191,X,0,Z,-90,headUp],[2314,X,0,Z,-90,headUp],
  [2388,X,0,Z,-89,[2,0,0,-3,-4,2,-13,11,-5,6,10,-12,7,4,0]]
 ])
 s.root.position.y+=R
 s.head.rotation.z+=.105*pulse(2134,16)
 // Keep the original right arm, including the distal stripes. Only the left
 // wrist sheds ash. The open left shoulder presents that side to the lens.
 const reach=.763
 const show=1-u(2098,2163)
 s.ra.rotation.x+=show*(.25+.11*(1-u(2078,2095)))
 s.ra.rotation.z+=show*.085
 s.la.rotation.x-=show*(.95-.47*u(2045,2094))
 s.la.rotation.z+=show*(.23+.59*u(2042,2089))
 restore(ctx,s,reach)
 const armExtent=joint=>{
  const mesh=joint.children.find(o=>o.isMesh),p=mesh.geometry.attributes.position
  let lo=99,hi=-99
  for(let i=0;i<p.count;i++){lo=Math.min(lo,p.getY(i));hi=Math.max(hi,p.getY(i))}
  return [+((hi-lo)/2).toFixed(3),!!mesh.userData.damage]
 }
 e.arms={right:armExtent(s.ra),left:armExtent(s.la)}
 // Follow the damaged arm, allow the whole figure to clear, then rise into the smirk.
 let fore=s.la.localToWorld(new T.Vector3(0,.30-2*reach+.085,0)).toArray()
 let head=end(s,'head')
 let root=s.root.position.toArray()
 let around=u(2049,2090),face=u(2089,2135)
 let aim=fore.map((q,i)=>mix(mix(q,root[i]+[0,.91,.032][i],around),head[i]+[0,-.064,0][i],face))
 if(f<2173){
  shot([2017,...aim,-36,4,1.44,42,4],
       [2041,...aim,-44,-3,1.27,43,2],
       [2051,...aim,-51,-5,1.24,45,1],
       [2088,...aim,-92,3,4.31,49.4,1.4],
       [2096,...aim,-101,6,4.16,48.1,1.6],
       [2113,...aim,-118,9,1.92,39,1.7],
       [2137,...aim,-128,3,1.47,37,-1.2],
       [2158,...aim,-137,-6,1.57,39,-.8],
       [2173,...aim,-154,-8,1.81,50,-3.4])
 }
 e.kick+=.061*pulse(2034,3)+.084*pulse(2061,2.6)
 const ash=u(2000,2016)*(1-u(2158,2195))
 // Thin front ribbons cross the lens, the broad rear cells remain behind him.
 for(let i=0;i<7;i++){
  let a=i*1.3,d=(f-2017)*.017,thick=1-u(2014+i*2,2036+i*2)
  let x=root[0]-.42+.19*sin(a+d),z=Z+.81+.12*cos(a+2*d)
  cloud(i*9,x,.05+1.19*r(i+99)+.16*sin(a+d*1.8),z,1.86+.7*sin(i),1.65,ash*(.043+.46*thick),0x576271,0xdce9ef)
 }
 for(let i=0;i<12;i++){
  let t=(i*.761+time*.32)%1,k=sin(PI*t)
  let q=fore.map((v,j)=>v+[.18*cos(i*5.12+2*t),.48*t-.09,.2*sin(i*5.12+4*t)][j])
  cloud(i+41,...q,.066+t*.325,.099+t*.51,.42*ash*k,0x5f6473,0xc1d5de)
 }
 for(let i=0;i<14;i++){
  const k=(time*.122+i*.736)%1,x=X-4.46+r(i*7.12)*7.97
  cloud(49+i,x,-.36+1.3*r(i+4),-5+10*k,3,1.14,.22*sin(PI*k)*(1-u(2202,2263)),0x72808d,0xdceaf2)
 }
 fx.light([head[0]-1.54,head[1]+.48,head[2]-.8],0xffe8da,1.64*ash,4.2)
 fx.light([head[0]+.24,head[1]+.7,head[2]+1.08],0x98e5ff,1.7*ash,3.7)
 if(f<2173)return
 // Continue down past the elbow and pick up the descending figure on the far side.
 let gx=-55.64+.71*u(2291,2387),gz=Z+.18
 let gy=12.94-9.36*u(2212,2389)-3.33*u(2310,2390)-.25*u(2392,2428)-.19*u(2427,2460)
 let drift=.057*sin(f*.071)
 let h=act('h',[
  [2173,gx,gy,gz,87,[0,5,0,-12,23,13,26,6,19,4,9,-15,4,12,-10]],
  [2301,gx,gy,gz,83,[-4,-3,2,5,21,-6,23,6,23,5,-13,13,4,11,-13]],
  [2369,gx,gy,gz,82,[-2,-4,1,1,10,-3,20,3,19,3,-10,13,4,17,-15]],
  [2392,gx,gy,gz,86,[2,-3,-2,-6,-6,8,18,4,16,5,-10,12,5,14,-14]],
  [2404,gx,gy,gz,93,[2,2,-4,5,-6,-7,-52,8,14,5,-11,14,6,7,-14]],
  [2416,gx,gy,gz,98,[1,5,1,6,-9,-8,-115,1,16,5,-13,11,6,-5,-17]],
  [2434,gx,gy,gz,95,[2,4,2,4,-12,-3,-101,3,19,6,-13,11,6,2,-15]],
  [2459,gx,gy,gz,92,[-1,0,1,3,-7,-7,-107,4,17,4,-13,11,6,5,-15]]
 ])
 h.head.rotation.z+=.10*pulse(2417,14)
 h.head.position.y=4.16-h.H+.17*u(2351,2394)
 h.root.position.y+=drift
 let hhead=end(h,'head'),hy=hhead[1],ey=hy-.11
 let zoom=pulse(2351,4),snap=pulse(2385,3.7)
 if(f<2240){
  let sc=1.81*Math.cos(-8*PI/180)
  camera([2173,aim[0]+sc*sin(-154*PI/180),aim[1]-.252,aim[2]+sc*cos(-154*PI/180),...aim,50,-3.4],
   [2186,X-.19,.61,Z-2.02,X-.17,.81,Z,60,-3.1],
   [2200,X+1.12,.51,Z-1.11,X-.37,.79,Z-.14,76,3.4],
   [2214,X+1.51,.48,Z-.65,X-5.49,4.91,Z+.37,83,1.2],
   [2240,X+1.3,.4,Z-.51,gx,hy-3.87,gz,81,-.4])
  e.pan=.18*pulse(2203,5.8)
  e.focus=mix(1.67,15,u(2202,2219))
 }else{
  camera([2240,X+1.3,.4,Z-.51,gx,hy-3.87,gz,81,-.4],
   [2289,X+.36,.32,Z-1.25,gx,hy-2.96,gz,78,.92],
   [2343,X-.81,.75,Z-.69,gx,hy-1.05,gz,69,.4],
   [2353,X-1.76,.95,Z-.52,gx,hy-.57,gz-.071,32.2,-1.2],
   [2360,X-1.75,.95,Z-.52,gx,hy-.57,gz-.071,34.2,-.51],
   [2381,X-2.02,1.01,Z-.18,gx,hy-.56,gz-.071,37.5,1],
   [2389,gx+1.67,hy-.12,gz+.26,hhead[0],ey,hhead[2],36.5,-1.88],
   [2396,gx+1.87,hy-.14,gz+.35,hhead[0],ey-.055,hhead[2],38,-1.2],
   [2419,gx+2.74,hy-.19,gz+.11,hhead[0],ey-.207,hhead[2]+.194,41.2,1.7],
   [2459,gx+2.73,hy-.1,gz+.225,hhead[0],ey-.19,hhead[2]+.197,40.5,-.44])
 }
 e.blur+=.33*zoom+.56*snap
 let god=u(2205,2225)*(1-u(2351,2429))
 let glare=pulse(2274,8.7)
 e.sun=(.38+.47*glare)*god
 e.white=.083*god+.091*glare
 e.point=[gx-4.9,hy+(hy-.5)*.59+1.82*pulse(2274,29),gz+3.1-1.61*u(2296,2354)]
 fx.haze([gx-.67,hy+.79,gz+.4],0xe4f5ff,16,.19*god)
 fx.haze(e.point,0xfff6ed,13.7,(.83+.71*glare)*god)
 fx.light([gx-.91,hy+.95,gz-.5],0xb1ddff,3.25+god*3.2,7)
 fx.light([gx+1.02,hy+.43,gz+.4],0xffe7d1,1.17*u(2335,2398),3.5)
 for(let i=0;i<34;i++){
  let d=(i*.33431+f*.0093)%1,p=[gx+2.4*sin(i*7.7),gy-2+4*d,gz+1.75*cos(i*4.07)]
  let w=.006+.007*r(i)*sin(d*PI)
  fx.item('spray',p,0xc8eeff,[w,.028,w],.44*sin(d*PI),'air')
 }
}
export function ash(ctx){
 let {f,e,fx,u,stage}=ctx
 stage('street')
 e.fog=.016+.039*u(1960,2015)-.048*u(2091,2214)+.003*u(2214,2300)
 e.charge=.31-.21*u(2070,2214)
 let cloud=spill(ctx)
 survivor(ctx,cloud)
 for(let i=0;i<85;i++){
  let d=(f*.0093+i*.257)%1,y=.16+6*(1-d)**2,x=-57+13*r(i*17)
  let size=(.005+.03*r(i+172))*(1-.7*u(2178,2272))
  let pos=[x,y,Z-4+8*r(i+21)+sin(i+4*d)]
  let o=fx.item('box',pos,i%7?0x565463:0xf7eadb,[size,size*.23,size*.64],sin(d*PI)*.83,'solid')
  o.rotation.set(i*12+f*.11,2*i+f*.08,d*3)
 }
}


// The purple vapour is left behind the fast pressure front. Heavy building
// dust rolls out along the ground and a warmer layer lifts off the rim.
// All motion is in city coordinates, including across the cut to overhead.
export function drift(ctx,eddy){
 const {f,e,u,fx}=ctx
 const age=f-1764, seconds=age/30
 const {cloud}=bank(ctx)
 const ash=u(1767,1782)*(1-.62*u(1822,1928))
 const ion=u(1766,1779)*(1-.76*u(1804,1905))
 e.plume=[+ion.toFixed(3),+ash.toFixed(3)]
 if(age<=0)return
 // Different slip velocities separate the loose grey aggregate from the
 // backlit vapour. Leave a channel through the middle of the fire.
 for(let i=0;i<81;i++){
  const seed=39.3+i*5.13,delay=3+10.5*r(seed)
  const t=Math.max(0,(age-delay)/30)
  if(!t)continue
  let heavy=i%4===0,edge=i%3===0
  const speed=1-Math.exp(-t*(heavy?2.2:1.49))
  let a=2.4*i+.14*Math.sin(seed)+(.45+.23*r(seed+1))*speed
  let d=(edge?59:30)+19*r(seed+8)+(heavy?59:26)*speed
  let x=-12+cos(a)*d+(6+4*r(seed+9))*t,z=134+sin(a)*d-4.8*t
  const h=6+(heavy?6:12)*r(seed+5)+speed*(heavy?12:49)*r(seed+4)+
          t*(heavy?3:3+7*r(seed+6))
  const size=(29+43*r(seed+7))*(.64+.56*speed+.12*t)
  // Leave breaks between drifting clouds, especially on the near side
  // where the ignited trench leads into the crater.
  const pocket=.62+.38*cos(4*a-.6*t)
  const foreground=Math.max(0,cos(a+.83))
  const alpha=(.57+.43*r(seed+3))*Math.min(1,5*t)*(.51+.49*pocket)*(1-.70*foreground**4)
  const q=[x,h,z]
  if(heavy){
   cloud(seed,x,h,z,size*1.53,size*.81,ash*.60*alpha,0x312139,0xd7b8c4)
  }else{
   cloud(seed,x,h,z,size*1.18,size,ion*.34*alpha,
         edge?0x361451:0x4c1167,edge?0x997bc9:0xd277ef)
   if(i%2)eddy(fx,q,size*1.35,ion*.20*alpha,i,t*25)
   if(i%5===0)fx.haze(q,0xb73bff,size*1.99,ion*alpha*.36)
  }
 }
 // Ash escapes the cooling centre in short turbulent plumes caught in the wind.
 for(let i=0;i<128;i++){
  const k=i*7.53+19,life=.76+1.21*r(k),t=(seconds/life+r(k+1))%1
  let a=i*2.4+t*.75,d=22+r(k+7)*60+22*t
  const h=5+(14+72*r(k+5))*t
  let q=[-12+cos(a)*d+t*18,h,134+sin(a)*d-4*t]
  let w=(.28+1.44*r(k+2)**3)*sin(PI*t)
  if(w<.01)continue
  let o=fx.item('box',q,i%4?0x321b49:0xff95df,[1.4*w,.66*w,w],ash*sin(t*PI),i%4?'solid':'air')
  o.rotation.set(a-t*4,i+3*t,t*7)
 }
}

