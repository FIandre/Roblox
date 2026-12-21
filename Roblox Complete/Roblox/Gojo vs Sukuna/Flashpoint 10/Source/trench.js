// Ground knots were measured on the film's GSI DEM along the sight line.
import * as T from './three.js'
const clamp=t=>Math.min(1,Math.max(0,t)),ease=t=>(t=clamp(t),t*t*(3-2*t)),{sin,cos}=Math
const rand=i=>{let h=sin(i*79.441+21.102)*41458.763;return h-Math.floor(h)}
const heights=[-232.6,-230.8,-231.7,-231.5,-231,-226.8,-230.3,-226.4,-224.6,-219.8,-214.5,-214.6,-214.3,-213.6,-213.4,-214.7,-214.4,-215.7,-215.1,-212.1,-211.2,-210,-212,-216.4,-213.4,-211.6,-216.1,-216,-212.3,-212,-217.5,-214.6,-209.7,-208]
const floor=z=>{let k=Math.min(32,Math.max(0,Math.floor(z*.01)));return heights[k]+(heights[k+1]-heights[k])*ease(.01*z-k)}
const side=z=>-.018*(z-3.6)
// Integrate one continuously accelerating launch. The distance constraint keeps
// the outgoing head on the original sight line at the end of the travelling shot.
const ramp=t=>t+24*Math.expm1(-t/24)
const boost=(3040.2-3.6-.59*287-.00218*287*287)/ramp(287)
const range=t=>.59*t+.00218*t*t+boost*ramp(t)
const radius=z=>.48-32.52*Math.expm1(-Math.max(0,z-3.6)/240)+4*ease((z-312)/1060)
const touchdown=3.6+range(88),brake=57
const contact=floor(touchdown)+radius(touchdown)
const fall=z=>{
 const u=Math.max(0,z-3.6)/(touchdown-3.6)
 return 1.32-(1.32-contact)*u*u*(1+.54/(u+.19))/(1+.54/1.19)
}
const scrape=z=>floor(z)+20.6+1.2*sin(.017*z)
const slope=(fn,z)=>(fn(z+.01)-fn(z-.01))/.02
const enter=slope(fall,touchdown)*brake,exit=slope(scrape,touchdown+brake)*brake
function curve(z) {
 // Tangent-matched compression at contact, then follow the survey terrain.
 const u=(z-touchdown)/brake
 const y=u<0?fall(z):u>=1?scrape(z):contact+(scrape(touchdown+brake)-contact)*ease(u)+u*(1-u)*((1-u)*enter-u*exit)
 return [side(z),y,z,radius(z)]
}
export function path(f){
 return curve(3.6+range(Math.max(0,f-1152)))
}
// Affine UV projection fitted to the actual SB and SJ ground triangles.
// Reuse the GSI ortho from city.bin across the gap between the close mesh crops.
function district(root) {
 const tex=root.getObjectByName('SBGround')?.children[0]?.material.map
 if(!tex)return
 const v=[],uv=[],tri=[]
 for(let j=0;j<=184;j++)for(let i=0;i<=140;i++){
  let x=40*(i-70),z=40*(j-46),u=.50178-.00016479*x-.00003045*z,w=.265163-.00002294*x+.00012415*z
  let y=floor(z)-.76-9*(1-ease((z-735)/118)+ease((z-2770)/162))
  y-=Math.max(0,(Math.abs(x)-70)*.005)
  v.push(x,y,z);uv.push(u,w)
  if(i&&j){let k=j*141+i;tri.push(k-142,k-1,k,k-142,k,k-141)}
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(v,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setIndex(tri);geo.computeVertexNormals()
 let m=new T.MeshLambertMaterial({color:0xdddddd,map:tex,side:2,emissive:0x05060b})
 let mesh=new T.Mesh(geo,m);mesh.name='GSI • distant terrain';root.add(mesh)
}
// Both the head and the cutaway share a swept path in metres. Large shards
// leave the rim as the hot surface arrives and the far edge remains exposed.
function cutter(root,sjFrame) {
 const live={value:new T.Vector4(0,0,-500,0)},samples=new Float32Array(4096*4)
 for(let z=0;z<4096;z++)samples.set(curve(z),4*z)
 let line=new T.DataTexture(samples,4096,1,T.RGBAFormat,T.FloatType);line.needsUpdate=true
 const seen=new Set()
 function install(mat){
  if(!mat||seen.has(mat)||mat.isShaderMaterial)return
  seen.add(mat)
  const old=mat.onBeforeCompile,key=mat.customProgramCacheKey()
  mat.onBeforeCompile=function(s,r){
   old.call(mat,s,r)
   if(!s.vertexShader.includes('#include <project_vertex>'))return
   s.uniforms.cutHead=live;s.uniforms.cutRoute={value:line};s.uniforms.sjFrame=sjFrame
   s.vertexShader='varying vec3 incision;\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
    vec4 cutLocal=vec4(transformed,1.);
    #ifdef USE_INSTANCING
     cutLocal=instanceMatrix*cutLocal;
    #endif
    incision=(modelMatrix*cutLocal).xyz;`)
   s.fragmentShader='varying vec3 incision;uniform float sjFrame;uniform vec4 cutHead;uniform highp sampler2D cutRoute;\n'+s.fragmentShader.replace('#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>
    float cutEdge=2000.,cutFlux=0.;
    vec3 cp=incision;
    float sjHeat=0.,sjEdge=1000.,sjLava=0.,sjPierce=1000.,sjChar=1.;
    if(sjFrame>=2052.){
     vec3 old=vec3(cp.z-70.6484,cp.y-9.8077,-cp.x-38.3007);
     if(old.y>1.&&old.x>-19.&&old.x<30.&&old.z>99.&&old.z<168.)discard;
    }
    if(sjFrame>=1584. && sjFrame<2052. && cp.x<162. && cp.x>-892. && abs(cp.z-134.)<174.) {
      vec3 b=cp-vec3(-12.,0.,134.);
      vec3 ca=fract(floor(b*vec3(.342,.281,.315))*.1031);
      ca+=dot(ca,ca.yzx+33.33);
      float grit=fract((ca.x+ca.y)*ca.z)-.5;
      float baseFail=smoothstep(1584.,1608.,sjFrame);
      sjHeat=1.-smoothstep(1799.,1898.,sjFrame);
      sjLava=smoothstep(1890.,1930.,sjFrame);
      if(cp.x>-19.&&cp.x<30.&&cp.z>99.&&cp.z<168.){
       sjPierce=1584.-sjFrame;
       if(sjPierce<=0.)discard;
      }
      float chute=b.z+sin(b.x*.056)*2.+1.6*sin(b.x*.17);
      float ray=length(vec2(chute,b.x-clamp(b.x,-753.,-98.+90.*baseFail)))-40.+4.2*sin(b.x*.033)+grit*8.;
      float bowl=length(b.xz)+3.*sin(b.x*.19+b.z*.066)+3.*sin(b.z*.41)+grit*11.-95.*baseFail;
      if(baseFail<.001)bowl=999.;
      sjEdge=min(bowl,ray);
      if(min(sjEdge,sjPierce)<0.)discard;
      sjChar=smoothstep(-10.,32.,sjEdge+grit*9.);
    }
    if(cutHead.z>0.&&cp.z>4.&&cp.z<cutHead.z+cutHead.w+6.&&abs(cp.x+.018*cp.z)<60.){
     vec4 pathA=texture2D(cutRoute,vec2((min(cp.z,cutHead.z)+.5)/4096.,.5));
     vec2 cell=floor((cp.xz+vec2(.51,.87)*cp.y)*.42);
     vec3 bits=fract(cell.xyx*.1031);bits+=dot(bits,bits.yzx+33.33);
     float rough=(fract((bits.x+bits.y)*bits.z)-.5)*.117;
     float h=min(pathA.w,cutHead.w);
     float behind=cutHead.z-cp.z;
     float wear=smoothstep(-h,0.,behind);
     float vertical=cp.y-pathA.y;
     float dx=cp.x-pathA.x;
     float dy=vertical*(1.-.96*step(0.,vertical)*smoothstep(626.,733.,cp.z)*wear);
     cutEdge=min(length(vec2(dx,dy))-h+max(0.,-behind)*2.,length(cp-cutHead.xyz)-cutHead.w)+rough*h;
     if(cutEdge<0.)discard;
     cutFlux=exp(-.011*max(0.,behind));
    }`)
   s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
    if(cutEdge<26.){
     outgoingLight*=.07+.93*smoothstep(.85,9.,cutEdge);
     outgoingLight+=vec3(1.72,.269,3.61)*exp(-cutEdge*1.45)*(.18+cutFlux);
     outgoingLight+=vec3(.49,.036,.97)*exp(-cutEdge*.167)*cutFlux;
    }

    if(sjFrame>=1584.){
     outgoingLight*=mix(.082,1.,sjChar);
     if(sjPierce<30.){
      outgoingLight*=.25+.75*smoothstep(.2,11.,sjPierce);
      outgoingLight+=sjHeat*(vec3(1.94,.096,4.1)*exp(-sjPierce*.45)+vec3(.42,.014,1.)*exp(-sjPierce*.105));
     }
     if(sjEdge<34.){
      outgoingLight+=sjLava*vec3(.78,.048,.002)*exp(-sjEdge*1.17)*exp(-max(cp.y,0.)*.062);
      outgoingLight+=sjHeat*vec3(.39,.018,1.)*exp(-sjEdge*.244);
     }
    }
    #include <opaque_fragment>`)
   s.fragmentShader=s.fragmentShader.replace('#include <fog_fragment>',`#include <fog_fragment>
    gl_FragColor.rgb*=mix(1.,.285,(1.-sjChar)*smoothstep(1587.,1610.,sjFrame));`)
  }
  mat.customProgramCacheKey=()=>key+'-ascent-gouge';mat.needsUpdate=true
 }
 const depth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});install(depth)
 root.traverse(o=>{
  if(!o.isMesh)return
  if(Array.isArray(o.material))o.material.forEach(install);else install(o.material)
  if(o.castShadow&&!o.customDepthMaterial)o.customDepthMaterial=depth
 })
 return live.value
}
function gouge(g){
 let v=[],c=[],ix=[],start=touchdown-48
 for(let j=0;j<812;j++)for(let i=0;i<=22;i++){
  let k=j*23+i,z=start+j*3.8+rand(k)*2.7,x=(i-11)*4.1+rand(k+49)*3
  let h=floor(z)-34+x*x*.011+rand(k+78)*6
  let a=.22+rand(k+119)*.74
  v.push(side(z)+x,h,z);c.push(.08*a,.037*a,.139*a)
  if(i&&j)ix.push(k-24,k-1,k,k-24,k,k-23)
 }
 let geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(v,3));geo.setAttribute('color',new T.Float32BufferAttribute(c,3));geo.setIndex(ix);geo.computeVertexNormals()
 let base=new T.Mesh(geo,new T.MeshLambertMaterial({side:2,vertexColors:true,emissive:0x0f0618}))
 g.add(base)
 return z=>geo.setDrawRange(0,Math.max(0,Math.ceil((z+39-start)/3.8))*22*6)
}
export function trench(root,scene){
 district(root)
 const phase={value:0},wave=cutter(root,phase),g=new T.Group,ash=aftermath(scene,phase)
 g.name='Hollow Purple • advancing break';g.visible=false;scene.add(g)
 const scar=gouge(g),emit=fragments(g,root)
 return f=>{
  ash(f)
  g.visible=f>=1152&&f<1440
  if(!g.visible){wave.z=-500;return}
  const p=path(f)
  wave.set(...p);scar(p[2]);emit(f)
 }
}
// Cache the first frame the advancing surface touches each sampled wall or roof.
// Use the same registered mesh and world space as the incision shader. During
// travel this also keeps empty rail / roadway stretches free of facade pieces.
function wallHits(root){
 const hits=[],seen=new Set(),v=new T.Vector3()
 const heads=Array.from({length:288},(_,i)=>path(1152+i))
 const front=new Int16Array(3100)
 for(let z=0,i=0;z<front.length;z++){
  while(i<heads.length&&heads[i][2]+heads[i][3]<z)i++
  front[z]=i
 }
 root.traverse(o=>{
  if(!o.isMesh||!(o.name==='Registered city'||o.name.startsWith('SBSkyline')||o.name.startsWith('SJSkyline')))return
  const p=o.geometry.attributes.position
  for(let k=0;k<p.count;k++){
   const {x,y,z}=v.fromBufferAttribute(p,k).applyMatrix4(o.matrixWorld)
   if(z<20||z>=front.length||Math.abs(x-side(z))>38||y<floor(z)+3)continue
   const cell=Math.floor(x/3)+128*(Math.floor(y/3)+128*Math.floor(z/3))
   if(seen.has(cell))continue
   for(let i=front[Math.floor(z)];i<heads.length;i++){
    const [cx,cy,cz,r]=heads[i]
    if(cz>z+r)break
    if((x-cx)**2+(y-cy)**2+(z-cz)**2>r*r)continue
    seen.add(cell)
    ;(hits[1152+i]??=[]).push([x,y,z])
    break
   }
  }
 })
 return hits
}
function fragments(g,root){
 const impacts=wallHits(root)
 const groups=[],box=new T.BoxGeometry,rock=new T.DodecahedronGeometry(1),dust=new T.PlaneGeometry()
 const smoke=new T.ShaderMaterial({transparent:true,depthWrite:false,vertexShader:`
  varying vec2 v;varying vec3 hue;
  void main(){
   v=uv;
   hue=instanceColor;
   vec4 center=modelViewMatrix*instanceMatrix*vec4(0.,0.,0.,1.);
   center.xy+=position.xy*vec2(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz));
   gl_Position=projectionMatrix*center;
  }`,fragmentShader:`
  varying vec2 v;varying vec3 hue;
  void main(){
   float r=length(2.*v-1.);
   float d=sin(v.y*19.+v.x*8.)*.09+cos(v.x*21.-v.y*11.)*.06;
   gl_FragColor=vec4(hue,.58*(1.-smoothstep(0.,1.,r+d)));
  }`})
 for(let [geo,m,n] of [[box,new T.MeshLambertMaterial({emissive:0x0e061d}),1300],[rock,new T.MeshLambertMaterial({emissive:0x120a1d}),900],[box,new T.MeshBasicMaterial(),1180],[dust,smoke,320]]){
  let mesh=new T.InstancedMesh(geo,m,n);mesh.frustumCulled=false;mesh.setColorAt(0,new T.Color(0xffffff));mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);mesh.count=0;groups.push(mesh);g.add(mesh)
 }
 let scratch=new T.Object3D(),pale=new T.Color()
 function add(i,x,y,z,w,h,d,roll,t,yaw,color){
  let o=groups[i],n=o.count
  if(n>=o.instanceMatrix.count)return
  scratch.position.set(x,y,z);scratch.rotation.set(roll,t,yaw);scratch.scale.set(w,h,d);scratch.updateMatrix()
  o.setMatrixAt(n,scratch.matrix);o.setColorAt(n,pale.set(color));o.count++
 }
 const palette=[0x9e9491,0x3e354a,0x867e87,0x29273a,0x8798ab,0x82748b,0x26364a,0xb2afc1]
 return f=>{
  for(let mesh of groups)mesh.count=0
  for(let j=Math.floor(f);j>=Math.max(1152,f-48);j--){
   let [x,y,z,r]=path(j),t=(f-j)/24
   const wall=impacts[j],grounded=y-r<=floor(z)+.001
   if(!wall&&!grounded)continue
   const layers=wall?Math.min(24,wall.length*3):0
   for(let i=0;i<48+layers;i++){
    let k=300*j+i*37,a=rand(k),b=rand(k+1),s=k%2?1:-1,u=rand(k+2),v=rand(k+3),dt=t-rand(k+4)/24
    if(dt<0||dt>1.96)continue
    const building=i>=48,facade=building&&i%4!==3
    if(!building&&!grounded)continue
    let z0=z+(v-.35)*11,y0=floor(z0),x0=side(z0)+s*Math.sqrt(Math.max(0,r*r-(y-y0)**2))*(.45+.55*v)
    if(building){
     ;[x0,y0,z0]=wall[Math.floor(v*wall.length)]
     s=x0<x?-1:1
    }
    let size=(.14+a**3*(facade?4.7:2.3))*(1-ease((dt-1.25)/.7))
    let rise=13+b*46+(facade?9:0),east=14+rand(k+5)*46
    let X=x0+s*dt*east,Y=y0+rise*dt-31*dt*dt,Z=z0+dt*(37+u*57)
    if(Y<floor(Z)-2)continue
    let j0=facade?0:!building&&i%3===1?1:2
    let hot=j0===2
    if(hot)size*=.19
    let col=hot?(i%2?0xc762ff:0xffcbff):palette[(k+Math.floor(8*u))%8]
    add(j0,X,Y,Z,size*(hot?.28:facade?1.47:.82),size*(hot?.18:.49),size*(hot?7:1.3),hot?-.4:a+dt*6,hot?s*.5:b*5+dt*(6*a-3),dt*8*v,col)
    if(i%9===0&&dt<1.4){
     let h=(8+25*u+dt*23)*(1-ease((dt-.8)/.6))
     add(3,X,Y*.43+y0*.57,Z,h*1.34,h,1,0,0,0,i%2?0x664b8a:0x312143)
    }
   }
  }
  for(let mesh of groups){
   if(mesh.count){mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true}
  }
 }
}

// Shinjuku Center impact in the active SJ frame. All coordinates are metres.
// Register the slag with the original street height on each side of the pit.
function foundation(x,z){
 let knots=[-3.55,-3.6,-3.35,-2.15,-2.1,-1.95,-3.1,-2.3,-2.6,-3.5,-3.8,-4.9,-7.,-10.6,-12.4,-13.,-9.8]
 let i=Math.max(0,Math.min(15,Math.floor(-x/50)))
 let y=x>0?-3.55-.008*x:knots[i]+(knots[i+1]-knots[i])*ease(-x/50-i)
 let d=Math.hypot(x+12,z-134),band=Math.abs(z-134)
 let hit=(1-ease((d-22)/66)),drag=(1-ease((band-4)/38))*(1-ease((x+33)/44))*ease((x+825)/55)
 return y-3.65-37*hit-12*drag*(1-hit)+Math.min(1.,.28+.051*d)*(1.75*sin(.21*x+.12*z)+1.5*cos(.44*z-.091*x)+.91*sin(.75*x))
}
// Write branching faults in world space to one scalar texture. This leaves
// each flow fixed to the street as the camera pulls up through the storm.
function faults(){
 const W=4096,H=1024,R=4,buf=new Uint8Array(W*H)
 function stamp(x,z,r,energy){
  const a=Math.round((x+864)*R),b=Math.round((z+128)*R),n=Math.ceil(r*R)
  for(let j=-n;j<=n;j++)for(let i=-n;i<=n;i++){
   if(a+i<0||a+i>=W||b+j<0||b+j>=H)continue
   const q=Math.sqrt(i*i+j*j)/n
   if(q>=1)continue
   const k=(b+j)*W+a+i
   buf[k]=Math.max(buf[k],Math.round(255*energy*(1-q*q)))
  }
 }
 // Rivulettes widen at intersections, fray into filaments at the outer edge.
 function stream(x,z,angle,distance,w,seed,layers,power=1){
  let drift=0,lean=0
  for(let i=0;i<distance;i+=.30){
   let t=i/distance,j=seed+Math.round(i/.30)*13
   drift=drift*.79+(rand(j)-.5)*.55
   lean=.985*lean+drift*.094
   let theta=angle+drift+lean+.16*sin(i*.56+seed)
   x+=cos(theta)*.30;z+=sin(theta)*.30
   stamp(x,z,Math.max(.22,w*(1-.82*t)*(.78+.26*sin(i*.18)+rand(j+1)*.36)),power)
   if(layers>0&&rand(j+43)<.009&&t>.04){
    let slant=(rand(j+8)>.5?1:-1)*(.28+.47*rand(j+9))
    stream(x,z,theta+slant,Math.min(distance*.5,12+42*rand(j+10)),w*.48,j*12,layers-1,Math.max(.55,power*.94))
   }
  }
 }
 for(let i=0;i<21;i++){
  let a=i*2.3993+.2*rand(i),s=8+9*rand(i+10)
  stream(s*cos(a)-12,s*sin(a),a,35+50*rand(i+11),1.27+3.24*rand(i+12),i*3712,2)
 }
 for(let k=0;k<7;k++){
  let x=-16-k*113
  stream(x,1.6*sin(x*.14),Math.PI,130,5+2*rand(k),k*3381,2)
  for(let i=0;i<8;i++){
   let j=k*79+i
   stream(x-108*rand(j+88),18*rand(j+22)-9,Math.PI+(i%2?.35:-.35),29+rand(j+31)*95,1.2+1.3*rand(j+44),j*77,1,.9)
  }
 }
 let map=new T.DataTexture(buf,W,H,T.RedFormat)
 map.magFilter=T.LinearFilter;map.minFilter=T.LinearMipmapLinearFilter;map.generateMipmaps=true;map.needsUpdate=true
 return map
}
function aftermath(scene,sjFrame){
 const group=new T.Group();group.name='Shinjuku • exposed blast channel';group.visible=false;scene.add(group)
 let pts=[],tris=[],stride=481
 for(let j=0;j<=126;j++)for(let i=0;i<stride;i++){
  let k=j*stride+i,x=-852+i*2+(rand(k)-.5)*1.47,z=8+j*2+(rand(k+471)-.5)*1.45
  let r=Math.hypot(x+12,z-134)
  let y=foundation(x,z)+(rand(k+972)-.5)*(1+ease((r-25)/48)*4)
  pts.push(x,y,z)
  if(i&&j)tris.push(k-stride-1,k-1,k,k-stride-1,k,k-stride)
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(pts,3));g.setIndex(tris)
 const m=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{sjFrame,seams:{value:faults()}},
 vertexShader:`varying vec3 bed;
 void main(){
  bed=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
 }`,
 fragmentShader:`varying vec3 bed;uniform float sjFrame;uniform sampler2D seams;
 float code(vec2 p){
  vec3 h=fract(p.xyx*.1031);
  h+=dot(h,h.yzx+33.33);
  return fract((h.x+h.y)*h.z);
 }
 float grain(vec2 p){
  vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(code(i),code(i+vec2(1.,0.)),f.x),mix(code(i+vec2(0.,1.)),code(i+vec2(1.,1.)),f.x),f.y);
 }
 void main(){
  vec2 p=bed.xz-vec2(-12.,134.);
  vec3 n=normalize(cross(dFdx(bed),dFdy(bed)));
  if(n.y<0.)n=-n;
  float radial=length(p),clock=(sjFrame-1890.)/24.;
  float dRail=length(vec2(p.y,p.x-clamp(p.x,-753.,-8.)));
  if(radial>113.&&dRail>62.)discard;
  float warp=grain(p*.075),sand=grain(p*.41),noise=warp*.59+.28*sand+.13*grain(p*1.37);
  float dist=radial+13.*(noise-.5)+5.*sin(p.x*.15+p.y*.11);
  float lane=abs(p.y+sin(p.x*.057)*4.+(warp-.5)*13.);
  float rock=smoothstep(.3,.73,noise);
  float slope=.43+.57*max(0.,dot(n,normalize(vec3(-.53,.87,.27))));
  float bowl=1.-smoothstep(10.,98.,dist);
  float run=(1.-smoothstep(0.,34.,lane))*(1.-smoothstep(-28.,10.,p.x));
  float d=max(bowl,run*.73);
  vec3 basalt=mix(vec3(.0024,.0016,.0052),vec3(.046,.037,.056),rock)*slope*(1.-d*.42);
  basalt+=vec3(.018,.014,.019)*smoothstep(.82,1.,slope)*grain(p*.77);
  vec2 uv=(bed.xz+vec2(864.,-6.))/vec2(1024.,256.);
  float split=texture2D(seams,uv).r;
  float fringe=texture2D(seams,uv,2.).r;
  float hot=grain(p*.155+vec2(-clock*.34,.14*clock))+grain(p*.35+vec2(.12*clock,-clock*.31))*.43;
  float center=(1.-smoothstep(15.,30.,dist))*smoothstep(.17,.61,hot+.15*warp);
  float sines=sin(.083*p.x+.05*p.y-clock*2.83)*.07+.93;
  float channel=pow(split,.80)*sines*(.76+.47*hot);
  float cracks=pow(max(0.,1.-6.8*abs(.475-noise)),3.8);
  float flicker=grain(p*.104+clock*.27);
  float heat=max(channel,center*.94)+max(bowl,run)*.45*cracks;
  heat=clamp(heat,0.,1.33);
  float flow=smoothstep(1890.,1930.,sjFrame-3.*(warp-.5));
  vec3 molten=vec3(1.65,.052,.001)*heat+vec3(.93,.268,.007)*pow(heat,2.8)+vec3(.82,.21,.026)*pow(heat,6.);
  molten+=vec3(.37,.018,.001)*(fringe*.85+max(bowl,run)*flicker*.49);
  gl_FragColor=vec4(basalt+molten*flow,1.);
 }`})
 let crust=new T.Mesh(g,m);crust.name='GSI street • basalt bowl, cooling seams';group.add(crust)
 const debris=new T.InstancedMesh(new T.DodecahedronGeometry(1),new T.MeshLambertMaterial({emissive:0x0f0608}),2500)
 const t=new T.Object3D(),c=new T.Color()
 for(let i=0;i<debris.count;i++){
  let a=rand(i)*6.283,r=53+rand(i+111)*43,x=r*cos(a)-12,z=r*sin(a)+134
  if(i>=1290){x=-70-714*rand(i+133);z=134+(i%2?1:-1)*(14+24*rand(i+192))}
  let d=rand(i+107)**3*(i<1290?4.9:3.1)+.25
  t.position.set(x,foundation(x,z)+d*.05,z);t.scale.set(d*1.48,d*(.35+.65*rand(i+888)),d*.75)
  t.rotation.set(.74*rand(i+614),a,.95*rand(i+222));t.updateMatrix()
  debris.setMatrixAt(i,t.matrix);debris.setColorAt(i,c.set([0x302936,0x27222e,0x493942,0x413c48,0x211f2c,0x190f16][i%6]))
 }
 debris.name='Scoria rim • masonry';group.add(debris)
 return f=>{
  group.visible=f>=1584&&f<2052
  sjFrame.value=f>=1584?f:0
  debris.visible=f>=1608
 }
}
