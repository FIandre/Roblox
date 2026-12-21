import * as T from 'three'
import {suppliedDoom} from './doom.js'
import {V,originals,size,load} from './library.js'
import {pool,U,E,L,A} from './resources.js'
import {coupling,sky} from './fittings.js'
import {initStage} from './stage.js'
import {acting} from './acting.js'
import {charges} from './energy.js'
import {finish} from './finish.js'

// Court from Section 01, with only the supplied Doom geometry.
export async function setup({canvas,width,height}){
 const renderer=new T.WebGLRenderer({canvas,preserveDrawingBuffer:true,powerPreference:'high-performance'})
 renderer.setSize(width,height,false)
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
 const part=new URLSearchParams(location.search).get('part')
 const ids='S19 hammer axe cannon lumen control earth cable rock stone plate floor wall socket connector M2 M7 S30'.split(' ')
 if(part!=='Fallen')ids.push('H01','H03')
 for(let i=0;i<ids.length;i+=5)await Promise.all(ids.slice(i,i+5).map(load))
 const frames=[]
 const doom=await suppliedDoom(),camera=new T.PerspectiveCamera(39,width/height,.055,1250),scene=new T.Scene()
 const sun=new T.DirectionalLight(),rim=new T.DirectionalLight(),fill=new T.HemisphereLight(),key=new T.PointLight()
 scene.fog=new T.FogExp2(0xfcd4bc,.012)
 sun.castShadow=true;sun.shadow.mapSize.set(2048,2048)
 Object.assign(sun.shadow.camera,{top:9,bottom:-9,left:-9,right:9,near:.1,far:175})
 sun.shadow.normalBias=.025;sun.shadow.bias=-.00029;sun.shadow.camera.updateProjectionMatrix()
 const water=new T.Group(),dome=new T.Group()
 scene.add(sun,sun.target,rim,fill,key,doom.root)
 const c={renderer,width,height,pass:finish(renderer,width,height),water,dome,sky:sky(),coupling,frames,actors:[],doom,scene,camera,sun,rim,fill,key,...pool(scene),originals,size,V,T,U,E,L,A}
 initStage(c)
 c.stage('court',210)
 const props=[...scene.children]
 const stair=props.find(o=>o.name==='M7')
 stair.position.set(7.52,-.20,-25.3);stair.scale.setScalar(.415);stair.rotation.y=-.36
 const stones=props.filter(o=>o.name==='rock')
 for(const [i,x,z,s,yaw] of [[0,.92,-19.2,2.18,.8],[1,2.3,-20.15,3.26,1.7],[2,3.3,-19.45,1.48,3.1],[3,1.8,-18.67,1.39,2.6],[4,-.77,-19.62,1.2,1.2]]){
    stones[i].position.set(x,-.04,z);stones[i].scale.setScalar(s);stones[i].rotation.y=yaw
 }
 const cannon=props.find(o=>o.name==='cannon')
 cannon.position.x=-10
 for(const o of props){
   if(o.name==='wall'){
     o.traverse(m=>{if(m.isMesh)m.material.side=T.DoubleSide})
     o.scale.setScalar(.55);o.position.y=.012
   }
   if(o.name==='lumen')o.traverse(m=>{if(m.isMesh){m.material.alphaTest=.04;m.material.depthWrite=true;m.material.roughness=1;m.material.emissiveIntensity=.52}})
   if(o.name==='floor')o.traverse(m=>{if(m.isMesh)m.material.roughness=.94})
 }
 rim.color.set(0xb4dbff);rim.intensity=3.2;rim.position.set(18,7,-33)
 fill.groundColor.set(0x818af5);fill.color.set(0xbbd3ff);fill.intensity=1.17
 sun.position.set(-24,26,2);sun.color.set(0xffd8ad);sun.intensity=2.86

 const {root,body,b}=doom,pi=Math.PI
 c.actors=[];c.actors[7]=doom;acting(c);charges(c)
 for (const o of props) if(o.name==='M2'&&o.position.z===-61)o.position.z=-74
 const floor=props.filter(o=>o.name==='floor')
 scene.updateMatrixWorld(true)
 const ground=(x,z)=>new T.Raycaster(V(x,4,z),V(0,-1,0)).intersectObjects(floor,true)[0].point.y
 for(const m of props.filter(m=>m.name==='M2'))m.traverse(o=>{if(o.isMesh)o.material.color.multiplyScalar(.37)})
 const rest=(ground(-.5,2)+ground(.5,2))/2
 const resetCourt=c.reset
 Object.assign(c,pool(scene));charges(c)
 sun.position.set(-19,23,14);sun.target.position.set(0,1,2);sun.intensity=3.12
 rim.color.set(0xadcbff);rim.position.set(13,9,-18);rim.intensity=2.36
 fill.color.set(0xb8d0ff);fill.groundColor.set(0x8374af);fill.intensity=1.09
 scene.fog.density=.013
 const fracture={value:1},spark={value:0},eyes={value:0}
 const head=b.Head
 // Register the light in the actual silver face coordinates. Neither atlas is repainted.
 for(const mesh of head.children){
   const m=mesh.material=mesh.material.clone()
   m.customProgramCacheKey=()=> 'D3107-crack'
   m.onBeforeCompile=sh=>{
     Object.assign(sh.uniforms,{fracture,spark,eyes})
     sh.vertexShader='varying vec3 maskP;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nmaskP=position;')
     sh.fragmentShader=`varying vec3 maskP; uniform float fracture,spark,eyes;
       float facet(vec2 p,vec2 a,vec2 b){
        vec2 ab=b-a,ap=p-a;return length(ap-ab*clamp(dot(ap,ab)/dot(ab,ab),0.,1.));
       }
     `+sh.fragmentShader.replace('#include <opaque_fragment>',`
      vec2 p=maskP.xy-vec2(0.,4.57);
      float z=smoothstep(.37,.51,maskP.z);
      float fissure=min(facet(p,vec2(-.325,.453),vec2(-.179,.245)),facet(p,vec2(-.179,.245),vec2(-.203,.19)));
      fissure=min(fissure,facet(p,vec2(-.203,.19),vec2(.002,.107)));
      fissure=min(fissure,facet(p,vec2(.002,.107),vec2(-.042,.017)));
      fissure=min(fissure,facet(p,vec2(-.042,.017),vec2(.151,-.163)));
      fissure=min(fissure,facet(p,vec2(.151,-.163),vec2(.135,-.239)));
      fissure=min(fissure,facet(p,vec2(.135,-.239),vec2(.318,-.399)));
      fissure=min(fissure,facet(p,vec2(-.042,.017),vec2(-.174,-.154))*1.65);
      float cut=fracture*z*(1.-smoothstep(.006,.016,fissure));
      outgoingLight*=1.-.97*cut;
      outgoingLight+=fracture*z*vec3(.24,.32,.43)*exp(-pow(abs(fissure-.017)*240.,2.));
      outgoingLight+=spark*vec3(5.,6.,5.6)*cut*exp(-16.*dot(p,p));
      vec2 eye=(vec2(abs(p.x),p.y)-vec2(.212,0.))/vec2(.122,.057);
      outgoingLight+=eyes*vec3(.15,5.1,1.66)*z*exp(-dot(eye,eye));
      #include <opaque_fragment>`)
   }
 }
 const cape=body.getObjectByName('Handle2'),fabric=cape.geometry.attributes.position.data
 const base=fabric.array.slice()
 const setCape=f=>{
  for(let i=0;i<base.length;i+=8){
    const x=base[i],y=base[i+1],z=base[i+2],w=E(-.36,-.76,z)*E(3.82,2.1,y)
    const t=E(4431+3*x,4410,f)
    fabric.array[i]=x+w*(.13*x+.17*t)
    fabric.array[i+2]=Math.max(-.812,z+w*(.48+.17*Math.cos(y*3+x*2+.34*f))*t)
  }
  fabric.needsUpdate=true
 }
 const stoneGroup=new T.Group()
 scene.add(stoneGroup)
 for(let i=0;i<23;i++){
  const k=i%3?'rock':'stone',o=originals[k].clone(),a=i*2.3999,r=3.73+.19*(i%7)
  o.position.set(r*Math.cos(a),rest-.014,2.48+r*Math.sin(a));o.rotation.y=a
  o.scale.setScalar(.18+.19*(i%6));stoneGroup.add(o)
 }
 const court=f=>{
   c.reset();c.best=0;c.f=f
   const landing=E(4451,4453,f)-E(4453,4461,f)
   c.actor(7,.12,rest+.826,5,.085,{pitch:-pi*.5,ls:.62,rs:.49,wide:.13})
   body.rotation.set(0,0,0);head.rotation.set(.238,-.17,-.135,'YXZ')
   b['Right Arm'].rotation.set(.072,.05,-.59,'ZXY')
   b['Left Arm'].rotation.set(.062,-.02,.81,'ZXY')
   setCape(f)
   const focus=head.localToWorld(V(0,.536,.52))
   const dust=E(4481,4411,f)
   for(let i=0;i<4;i++)c.cloud([i*2.6-4+.73*(1-dust),.35+.21*i,-.6+i*.26],5+i*.45,.41*dust,0xffd1a5,i)
   if(f>=4452&&f<=4484)c.cloud([2.3,.15,.3],1.4+3*E(4452,4484,f),.55*E(4484,4452,f),0xffc695,.25)
   const p=focus.toArray(),glance=E(4440,4477,f),lower=E(4501,4517,f)
   let fx={grade:'court',bloom:.21,vignette:.22}
   if(f<4540){
     const t=U(4410,4539,f),lift=E(4424,4470,f),fade=E(4510,4539,f)
     c.cam(A(A([4.27,2.44,3.71],[1.31,4.58,5.19],lift),[-.61,4.91,5.47],fade),
       [p[0]-.18*t,p[1]-.07-.15*landing,p[2]+.26*t],46+9*lift-.89*landing+4*fade,-.067+.08*t)
     if(f>=4428){
       const a=E(4428,4444,f)
       // Only the descending hammer head and part of the shaft cross the foreground.
       const m=c.prop('hammer',[-3.8+2.27*a,3.57-2.54*lower+.075*Math.sin(a*3.14),3.08-.56*lower],.92,[.24,-.5,Math.PI-.21-.19*lower])
       m.position.y+=.17*(1-lower)
     }
   }else{
     const u=E(4576,4601,f),v=U(4590,4709,f),drift=v*v*(2-v),withdraw=E(4693,4709,f)
     c.cam(A(A([-.61,4.91,5.47],[.31,5.76,3.35],u),[.20,4.65,2.69],drift),
      [p[0]-.11*(1-u),p[1],p[2]+.14*(1-u)],L(54,43,u)-6*drift+.65*withdraw,.013-.137*u)
     fx={grade:'none',bloom:f>4645?0:.25,vignette:.22*(1-drift),slip:f===4704?.069:0}
     if(f<4596){const j=E(4576,4596,f);c.prop('hammer',[-1.53-1.5*j,1.03-.26*j,2.52],.92,[.24,-.5,Math.PI-.4-.45*j])}
   }
   spark.value=E(4620,4622,f)*E(4629,4623,f)
   eyes.value=E(4623,4626,f)*E(4638,4631,f)*(.81+.19*Math.cos(.92*f))
   if(f>=4621&&f<4632)c.burst(head.localToWorld(V(-.03,.61,.788)).toArray(),0xe3fff6,.62,U(4621,4632,f),7)
   key.color.set(eyes.value>.04?0x62ffc7:0xfadabb)
   key.position.copy(focus).add(V(-.65,1.65,.76));key.distance=4;key.intensity=1.5+2.4*eyes.value
   return fx
 }
 const pass=c.pass
 const present=fx=>{renderer.setRenderTarget(pass.target);renderer.render(scene,camera);pass.show(fx)}
 const hall=part==='Fallen'?null:await (await import('./throne.js')).prepare(c)
 let room=false,hold
 return {draw(f){
   if(f<4710){hold=court(f);present(hold);return}
   if(f===4710){pass.show(hold);return}
   if(!room){
     room=true
     resetCourt();c.reset();stoneGroup.visible=false
     fabric.array.set(base);fabric.needsUpdate=true;fracture.value=0;spark.value=eyes.value=0
     if(f<5010){
       c.filmframe=pass.target

     }
   }
   hall(f)
 }}
}
