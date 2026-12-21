import {sourceFrame,lensClock,whip,timeline,glide} from './edit.js'
import * as T from './three.js'
import {move,poses,cast,end} from './actors.js'
import {magic,R,B,P,W,Y,K} from './energy.js'
import {finish} from './finish.js'
import {expression,loadFace} from './expression.js'
import {cameraResponse,shutter} from './recoil.js'
import {choreography} from './story.js'
import {arrival,movingShutter} from './arrival.js'
import {smoothReveal} from './glide08.js'
import {bank} from './ash.js'
const scene=new T.Scene(),cam=new T.PerspectiveCamera(49,9/16,.09,8000),sun=new T.DirectionalLight(0xffdfb3),sky=new T.HemisphereLight(0xb8d4ff,0x73609d),rim=new T.DirectionalLight(0x94c9ff),r=Math.PI/180
let actors,fx,place,decorate,renderer,composite,dome,disc,passName
export async function start(width,pass){
 passName=pass;let height=Math.round(width*16/9)
 renderer=new T.WebGLRenderer({preserveDrawingBuffer:true,powerPreference:'high-performance',alpha:false});renderer.setSize(width,height)
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.autoClear=true
 scene.fog=new T.FogExp2(0xa1b9df,.009)
 scene.add(cam,sun,sky,rim,sun.target)
 sun.castShadow=true;sun.shadow.mapSize.set(2048,2048)
 Object.assign(sun.shadow.camera,{near:.1,far:86,left:-11,right:11,top:11,bottom:-11});sun.shadow.camera.updateProjectionMatrix()
 sun.shadow.normalBias=.015;sun.shadow.bias=-.00023;sun.shadow.radius=1.5
 rim.position.set(2,4,-6)
 let skyMat=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{gain:{value:1},horizon:{value:new T.Color(0xadc8ef)},time:{value:0}},vertexShader:`varying vec3 dir;void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`
 varying vec3 dir;uniform float gain,time;uniform vec3 horizon;
 float h(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
 float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
 void main(){vec3 d=normalize(dir);float y=max(.0,d.y);vec2 p=2.7*d.xz/(y+.075)+time*.00085;float v=0.;float a=.54;for(int i=0;i<6;i++){v+=a*n(p);p=mat2(1.81,.91,-.91,1.81)*p;a*=.5;}
 float l=pow(max(dot(d,normalize(vec3(-.8,.69,-.44))),0.),12.);
 vec3 base=mix(horizon,vec3(.036,.131,.215)*gain,smoothstep(0.,.68,y));vec3 cloud=mix(vec3(.059,.10,.156),vec3(1.35,1.29,1.23),smoothstep(.37,.69,v));
 gl_FragColor=vec4(mix(base,cloud*gain,smoothstep(.34,.62,v)*smoothstep(.0,.07,y))+.62*gain*l*vec3(1.7,1.3,.78),1.);}`})
 dome=new T.Mesh(new T.SphereGeometry(1400,40,30),skyMat);dome.renderOrder=-100;scene.add(dome)
 actors=await cast(scene);await loadFace(actors.Meguna);fx=magic(scene);composite=finish(renderer,width,height)
 if(pass!=='rig'){place=await (await import('./city.js')).city(scene);decorate=await (await import('./skyline.js')).install(scene,place)}
 return renderer.domElement
}
const sat=x=>Math.min(1,Math.max(0,x)),mix=(a,b,k)=>a+(b-a)*k,smooth=x=>x*x*(3-2*x),sin=Math.sin,cos=Math.cos
const blend=(a,b,k)=>a.map((x,i)=>mix(x,b[i],k))
function track(f,keys,hard=0){
 if(f<=keys[0][0])return keys[0].slice(1)
 for(let j=1;j<keys.length;j++){let a=keys[j-1],b=keys[j];if(f<=b[0]){let k=(f-a[0])/(b[0]-a[0]);return blend(a.slice(1),b.slice(1),mix(smooth(k),k,hard))}}
 return keys.at(-1).slice(1)
}
function spline(f,ks){
 let j=ks.findIndex(k=>k[0]>=f);if(j<1)return (j<0?ks.at(-1):ks[0]).slice(1)
 let a=ks[j-1],b=ks[j],h=b[0]-a[0],t=(f-a[0])/h
 function v(j,i){if(!j||j>=ks.length-1)return 0
 let s=(ks[j][i]-ks[j-1][i])/(ks[j][0]-ks[j-1][0]),p=(ks[j+1][i]-ks[j][i])/(ks[j+1][0]-ks[j][0]);return s*p>0?2*p*s/(p+s):0}
 return a.map((x,i)=>mix(x,b[i],smooth(t))+h*t*(1-t)*((1-t)*v(j-1,i)-t*v(j,i))).slice(1)
}
const names={g:'Gojo',s:'Meguna',h:'Ceremony',a:'Agito',m:'Mahoraga',d:'DamagedMeguna',y:'YoungGojo',t:'Geto'}
export function draw(n){
 const index=timeline(n)
 const samples=glide(n)||movingShutter(index)||shutter(index)
 if(!samples)return expose(index)
 let data
 for(const sample of samples){
  const info=expose(sample.time,sample,index)
  if(sample.center)data=info
 }
 data.samples=samples.length
 return data
}
let carriedMist=false
function expose(frame,sample,output=frame){
 const index=sourceFrame(frame)
 // The vortex, street performance and final reveal keep their original beat.
 const f=index>=1842?index-120:index
 for(let a of Object.values(actors))a.root.visible=false
 let e=fx.init(f,output),u=(a,b)=>smooth(sat((f-a)/(b-a))),lin=(a,b)=>sat((f-a)/(b-a)),pulse=(a,w)=>Math.exp(-(((f-a)/w)**2))
 if(carriedMist)bank({scene,f})
 carriedMist=false
 let set='street',motion=null,origin=null
 function at(id,xyz,angle,pose='stand',scale=1){
 let actor=actors[names[id]||id]
 return move(actor,f,xyz,angle,typeof pose==='string'?poses[pose]:pose,scale)}
 function act(id,keys,scale=1){
 let val=track(f,keys.map(([when,x,y,z,a,pose])=>[when,x,y,z,a,...(typeof pose==='string'?poses[pose]:pose)]),.21)
 return at(id,val.slice(0,3),val[3],val.slice(4),scale)}
 function orbit(x,y,z,az,pitch,radius,fov=49,bank=0){
 let h=radius*cos(r*pitch);motion=[x+h*sin(az*r),y+radius*sin(pitch*r),z+h*cos(r*az),x,y,z,fov,bank]}
 function shot(...keys){orbit(...spline(f,keys))}
 function camera(...keys){motion=spline(f,keys)}
 function walk(phase,k=1){let d=Math.cos(phase)*k;return [2,1.5*d,1,-6*d,-3,5*d,-26*d,4,26*d,5,29*d,-29*d,2,0,0]}
 function stage(s){set=s}
 for(let a of [actors.Ceremony,actors.Ijichi]){a.rl.position.set(-.5,0,0);a.ll.position.set(.5,0,0)}
 decorate?.(f,index)
 choreography({index,lensFrame:frame,f,e,u,lin,pulse,at,act,orbit,shot,camera,stage,walk,actors,fx,scene,track:(keys,h)=>track(f,keys,h)})
 carriedMist=!!e.spirit
 
 whip(frame,e,orbit)
 motion=arrival(motion,frame,e)
 motion=smoothReveal(f,motion,e,scene)
 expression(actors,f>=2104?730:f)
 if(!motion)throw Error('missing camera at '+f)
 // Let the fragments move past a settled camera after the single hit.
 if(frame>=1554&&frame<1674)e.kick*=1-u(1554,1559)
 let [x,y,z,tx,ty,tz,lens,roll=0]=motion,air=set==='terminal',dark=set==='void',k=e.kick
 if(set==='gallery'){
 let factor=1
 if(y>6.69)factor=Math.min(factor,(6.69-ty)/(y-ty))
 if(Math.abs(z)>4.2)factor=Math.min(factor,(Math.sign(z)*4.2-tz)/(z-tz))
 x=mix(tx,x,factor);y=mix(ty,y,factor);z=mix(tz,z,factor);lens=Math.min(88,2*Math.atan(Math.tan(lens*r*.5)/factor)/r)
 }
 lens=cameraResponse(e,lensClock(frame),lens)
 if(e.recoil||e.framing){
  const {x:dx,y:dy,roll:tilt}=e.recoil||{x:0,y:0,roll:0}
  roll+=tilt
  // Shift the optical centre with the camera and project the glow from
  // the same view matrix as the 3D shell and the moving concrete.
  cam.setViewOffset(1080,1920,1080*dx,1920*(dy+(e.framing||0)),1080,1920)
 }else if(cam.view?.enabled)cam.clearViewOffset()
 let aim=new T.Vector3(tx,ty,tz);cam.position.set(x+.067*k*sin(3.7*f),y+.053*k*cos(6.9*f),z+.031*k*cos(3*f))
 cam.near=f>=168&&f<360?.12:f>=1932?.09:Math.min(12,Math.max(.09,cam.position.distanceTo(aim)*.026));cam.fov=lens*(e.lockLens?1:1-.058*k);cam.updateProjectionMatrix();cam.lookAt(aim);cam.rotateZ((roll+k*2.2*sin(f*4.5))*r)
 // Suppress near-lens streaks before the near plane bisects them.
 if(e.currents){
 const target=new T.Vector3(...end(actors.Ceremony,'head')).sub(cam.position)
 const dist=target.length(),axis=target.normalize(),toward=new T.Vector3()
 for(const o of e.currents){
  toward.subVectors(o.position,cam.position)
  const safe=toward.length()-o.scale.y*.5
  const along=toward.dot(axis)
  const offset=toward.addScaledVector(axis,-along).length()
  const inSight=smooth(sat((dist+.08-along)/.34))*(1-smooth(sat((offset-.29)/.42)))
  const a=smooth(sat((safe-.24)/1.32))*(1-.92*inSight)
  if(a>=1)continue
  o.material.opacity*=a
  o.material.transparent=true
  o.material.depthWrite=false
  if(a<.002)o.visible=false
 }
 }
 let shade=1-.925*Math.max(e.charge,e.shock*.76)
 if(air)shade=1.19
 if(dark)shade=.125
 let inside=set==='hall'||set==='gallery'
 sun.position.copy(aim).add(new T.Vector3(-14,21,10));sun.target.position.copy(aim)
 sun.intensity=4.34*shade;sky.intensity=(inside?1.6:.88)*shade+.155
 sky.color.set(air?0xffefd8:0xbdd0ff);rim.intensity=air?1.5:1.04+e.charge*.46
 scene.fog.density=air?.014:dark?.018:.0067+(.004*(1-shade))
 if(f<51)scene.fog.density=.0026+.0036*u(0,48)
 if(f>=330&&f<408)scene.fog.density=.0027
 scene.fog.color.set(air?0xfff4dd:dark?0x09082c:0xa9c9ee).multiplyScalar(shade)
 scene.fog.density=e.fog??.00187
 scene.fog.color.set(0xb2cfe5).multiplyScalar(shade)
 if(e.aura){scene.fog.color.lerp(new T.Color(0x40175a),e.aura);sky.color.lerp(new T.Color(0xb282ff),e.aura);rim.color.set(0x94c9ff).lerp(new T.Color(0xe19cff),e.aura)}else rim.color.set(0x94c9ff)
 if(set==='hall'){sky.color.set(0xffeed4);sky.intensity=1.2*shade;rim.intensity=.48}
 dome.position.copy(cam.position);let a=dome.material.uniforms;a.gain.value=shade;a.time.value=f;a.horizon.value.copy(scene.fog.color)
 if(dark)dome.visible=false;else dome.visible=true
 scene.background=new T.Color(dark?0x03041c:0xc3d8f1)
 if(inside)fx.light([tx,1.96,tz+1],0xffdfbc,1.25*shade)
 e.focus=e.focus||cam.position.distanceTo(aim);sun.intensity*=1.14;rim.intensity*=1.25
 composite(scene,cam,e,sample)
 if(sample&&!sample.center)return
 let info={set,source:index,cam:[x,y,z,tx,ty,tz,lens,roll],actors:{},impact:e.impact,arms:e.arms,plume:e.plume,recoil:e.recoil,framing:e.framing,negative:e.negative,star:e.star}
 if(e.spirit)info.spirit=e.spirit
 if(e.buff)info.buff=e.buff
 if(e.orbit)info.orbit=e.orbit
 if(e.dive)info.dive=e.dive
 if(e.dive||e.impact||frame>=1914&&frame<1924)info.blur=e.blur
 for(let [id,a] of Object.entries(actors))if(a.root.visible){let p=new T.Vector3(...end(a,'chest')).project(cam);info.actors[id]=p.toArray().map(t=>+t.toFixed(3))}
 return info
}
