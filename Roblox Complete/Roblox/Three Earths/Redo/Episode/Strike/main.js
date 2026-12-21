import * as T from 'three'
import {suppliedDoom} from './doom.js'
import {V,originals,size,load} from './library.js'
import {pool,U,E,L,A} from './resources.js'
import {coupling,sky} from './fittings.js'
import {initStage} from './stage.js'
import {charges} from './energy.js'
import {acting} from './acting.js'
import {strike} from './strike.js'
import {finish} from './finish.js'

// Court from Section 01, with only the supplied Doom geometry.
export async function setup({canvas,width,height}){
 const renderer=new T.WebGLRenderer({canvas,preserveDrawingBuffer:true,powerPreference:'high-performance'})
 renderer.setSize(width,height,false)
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
 const ids='cannon lumen control earth cable rock stone plate floor wall socket connector M2 M7 S30 S19 hammer axe'.split(' ')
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
 const props=scene.children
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
 c.actors=[doom]
 for (const o of props) if(o.name==='M2'&&o.position.z===-61)o.position.z=-74
 const floor=props.filter(o=>o.name==='floor')
 scene.updateMatrixWorld(true)
 const ground=(x,z)=>new T.Raycaster(V(x,4,z),V(0,-1,0)).intersectObjects(floor,true)[0].point.y
 for(const m of props.filter(m=>m.name==='M2'))m.traverse(o=>{if(o.isMesh){o.material=o.material.clone();o.material.color.setScalar(o.geometry.attributes.position.count<150?.05:.39)}})
 const rest=(ground(-.5,2)+ground(.5,2))/2
 let earth
 originals.earth.traverse(o=>{if(o.isMesh&&o.material.map)earth=o.material.map})
 const wet={time:{value:0},earth:{value:earth},clouds:{value:await new T.TextureLoader().loadAsync('../Opening 01/Clouds/cloud_combined_2048.jpg')}}
 const puddle=m=>{
   const mat=m.clone()
   mat.onBeforeCompile=s=>{
    Object.assign(s.uniforms,wet)
    s.vertexShader='varying vec3 worldPos;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nworldPos=(modelMatrix*vec4(transformed,1.)).xyz;')
    s.fragmentShader='uniform float time; uniform sampler2D earth,clouds; varying vec3 worldPos;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
    vec2 p=worldPos.xz-vec2(.5,7.9);
    float dist=length(p);
    float edge=length(p*vec2(.64,.52))+.042*sin(p.x*13.+p.y*6.)+.035*sin(p.x*6.-p.y*12.)+.024*sin(p.y*19.);
    float wetness=1.-smoothstep(.88,1.,edge);
    float wave=dist-time*.079;
    float ripple=sin(wave*27.)*exp(-abs(wave)*3.5);
    vec2 coord=(p+vec2(.06,.92))*vec2(2.68,1.35);
    coord+=vec2(.055,.33)*ripple+.015*sin(38.*p.y+.4*time+12.*p.x);
    float rad=length(coord);
    vec3 axis=normalize(vec3(coord,sqrt(max(.0001,1.-dot(coord,coord)))));
    vec2 uvv=vec2(.523+atan(axis.x,axis.z)*.159155,.46+asin(axis.y)*.31831);
    vec3 terrain=texture2D(earth,uvv).rgb;
    terrain=mix(terrain,vec3(.97),texture2D(clouds,uvv).r*.7);
    vec3 reflection=mix(vec3(.023,.052,.087),terrain*(.48+.49*max(0.,axis.z-.45*axis.x)),1.-smoothstep(.956,1.,rad));
    reflection+=vec3(.18,.48,.94)*exp(-abs(1.-rad)*13.);
    reflection+=max(0.,ripple)*vec3(.21,.38,.57);
    outgoingLight=mix(outgoingLight,reflection+.09*outgoingLight,.92*wetness);
    #include <opaque_fragment>`)
   }
   return mat
 }
 for(const o of floor)if(o.position.x===0&&o.position.z===9.98)o.traverse(m=>{if(m.isMesh)m.material=puddle(m.material)})
 const cape=root.getObjectByName('Handle2'),capePos=cape.geometry.attributes.position
 const base=capePos.data.array.slice()
 function drape(f,z,sway,wind){
   const a=capePos.data.array
   for(let i=0;i<a.length;i+=8){
     const x=base[i],y=base[i+1],depth=base[i+2]
     const w=E(3.72,.18,y)*E(.22,-.48,depth)
     const flap=Math.sin(f*.122+y*1.5+x*.9)
     a[i]=x+w*(wind*(-1.03+.12*flap)+.12*sway)
     a[i+1]=y+w*(.12+Math.abs(sway)*.095+wind*(.12+flap*.07))
     a[i+2]=depth-w*(.24*sway+.28*Math.abs(sway)+wind*(.45+flap*.23))
   }
   capePos.data.needsUpdate=true
 }
 sun.position.set(-19,23,14);sun.target.position.set(0,1,5);sun.intensity=3.12
 rim.color.set(0xadcbff);rim.position.set(13,9,-18);rim.intensity=2.36
 fill.color.set(0xb8d0ff);fill.groundColor.set(0x8374af);fill.intensity=1.09
 scene.fog.density=.012
 key.color.set(0x98ffda);key.distance=4;key.decay=2


 // Static court is kept in the arrival pool. Only effects and weapons reset.
 Object.assign(c,pool(scene),{rest,drape})
 const warm=new T.DirectionalLight(0xffd79e,1.83)
 warm.position.set(-12,14,-15);scene.add(warm)
 charges(c);acting(c);wet.time.value=400
 const play=strike(c)
 return {draw(f){
   c.f=f;c.reset();c.best=0;key.intensity=0
   c.fx={grade:'court',bloom:.18,vignette:.24}
   play(f)
   for(const o of scene.children)if(o.isSprite&&o.visible)o.material.opacity=f>=3246?.25:.145
   key.intensity=Math.min(key.intensity,11)
   renderer.setRenderTarget(c.pass.target);renderer.render(scene,camera);c.pass.show(c.fx)
 }}
}
