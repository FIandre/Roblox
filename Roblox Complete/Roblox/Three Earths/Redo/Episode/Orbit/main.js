import {charges} from './energy.js'
import {keys} from './curves.js'
import * as T from 'three'
import {suppliedDoom} from './doom.js'
import {V,originals,size,load} from './library.js'
import {pool,U,E,L,A} from './resources.js'
import {coupling,sky} from './fittings.js'
import {initStage} from './stage.js'
import {planted} from './plants.js'
import {finish} from './finish.js'

// Court from Section 01, with only the supplied Doom geometry.
export async function setup({canvas,width,height}){
 const renderer=new T.WebGLRenderer({canvas,preserveDrawingBuffer:true,powerPreference:'high-performance'})
 renderer.setSize(width,height,false)
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
 const ids='cannon lumen control earth cable rock stone plate floor wall socket connector M2 M7 S30 S19 hammer'.split(' ')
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
 charges(c);c.stage('court',210)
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
 for(const m of props.filter(m=>m.name==='M2'))m.traverse(o=>{if(o.isMesh)o.material.color.multiplyScalar(.37)})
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
 const fx={grade:'court',bloom:.18,vignette:.30}
 const shot=(pos,aim,fov,roll=0)=>{
   camera.position.fromArray(pos);camera.lookAt(...aim);camera.rotateZ(roll);camera.fov=fov;camera.updateProjectionMatrix()
 }
 const d={...pool(scene),key,originals};charges(d)
 const {shine,cloud,beam,burst,ring}=d, red=0xff112e, violet=0x9a38ff
 const pulse=(j,p,f,scale=1)=>{
    const t=(f-j)/23
    if(t<-.25||t>=1)return
    const q=E(-.25,.035,t)*(1-E(.05,1,t)),x=p[0],y=p[1],z=p[2]
    shine(p,violet,scale*5.3,q*.69)
    burst(p,0xd397ff,scale*2.7,t*1.44,26)
    for(let i=0;i<4;i++){
      let a=i*2.4+t*1.3,r=scale*(.47+1.42*t)
      cloud([x+Math.cos(a)*r,y+Math.sin(a)*r+.68*t,z+.61*Math.cos(a+.7)],scale*(1.8+1.63*t),q*.94,i%2?0x8345d4:0xb472fa,a)
    }
    ring(p,violet,scale*(.8+2.4*t),q*.35,[1.37,.2+.14*t,-.4])
 }
 for(const [x,z,s,y] of [[-11,21,.83,2.69],[9,24,.65,1.43],[24,6,.71,-1.2]]){
    const wall=originals.M7.clone()
    wall.position.set(x,-.16,z);wall.scale.setScalar(s);wall.rotation.y=y;wall.traverse(m=>m.castShadow=false);scene.add(wall)
 }
 for(const o of props)if(o.name==='M2'&&o.position.z>52)o.visible=false
 scene.fog.density=.016
 const kicker=new T.DirectionalLight(0xffe4bc,1.49)
 kicker.position.set(-9,12,-12);scene.add(kicker)
 const hits=[[2396,1.64,4.62,3.18],[2426,1.97,3,2.41],[2460,1.6,6.17,2.4],[2479,1.8,.88,1.24],[2520,2.77,3,1],[2542,-2.87,3.1,1.85],[2563,-.31,4.73,3.69],[2582,2.61,3.4,1.48],[2604,-2.15,4.1,3.14],[2630,2.25,3.52,1.09]]
 // The first impact drives the ribcage forward. Later the mask catches the flash before the body turns.
 const acting=[
 // frame, body pitch, twist, bank, yaw of gaze, nod, R lift, L lift, shoulder spread, knee flex
 [2398,.017,-.04,0,-.08,.015,.13,.1,.15,0],
 [2411,.01,-.27,.031,-.95,-.12,.33,.23,.29,.008],
 [2415,.36,-.36,-.29,.45,.35,-.23,.73,.48,.19],
 [2421,.42,-.46,-.34,-.15,.41,.12,1.09,.34,.26],
 [2430,.155,-.24,-.04,-.083,.01,.54,.51,.22,.095],
 [2441,.04,.93,.38,-.42,-.13,1.06,-.54,.39,.15],
 [2451,.097,.78,.2,-.19,-.16,.68,-.24,.4,.085],
 [2461,.03,.12,-.04,-.81,-.56,.44,.62,.32,.012],
 [2472,-.14,-.43,-.11,-.88,-.49,.85,.7,.31,.05],
 [2479,-.32,-.54,.34,-.56,.09,1.33,.18,.36,.23],
 [2491,-.025,-.19,.147,-.29,.026,.67,.15,.225,.06],
 [2498,.09,.06,.05,.018,.04,.46,.35,.25,.045],
 [2506,.88,.37,.32,.18,.67,.89,-.43,.35,.57],
 [2513,.93,.41,.28,.02,.74,.81,-.39,.32,.59],
 [2522,.1,-.65,.038,-1.14,.18,.47,.29,.33,.1],
 [2532,.03,-.39,-.36,-.34,-.09,1.29,.36,.32,.18],
 [2542,.16,.61,-.085,1.13,.17,.52,.63,.27,.16],
 [2553,-.04,.39,.34,.14,-.13,.3,1.5,.26,.22],
 [2565,.09,.84,.021,1.66,-.21,.18,.98,.38,.095],
 [2575,.19,.13,-.36,.43,.083,1.23,.9,.28,.19],
 [2586,.05,-.18,-.02,-1.07,.064,.38,.36,.21,.06],
 [2601,.022,.059,.002,.98,-.16,.32,.13,.16,.013],
 [2609,.025,.073,.012,1.045,-.09,.26,.14,.152,.012],
 [2621,.012,-.064,.003,-.78,.128,.29,.07,.133,.013],
 [2631,.02,-.085,.0,-.795,.118,.34,.096,.138,.025],
 [2636,.067,-.23,-.04,-.835,.105,.59,.08,.17,.059],
 [2640,.18,-.731,-.12,-.912,.13,1.525,-.24,.34,.16],
 [2648,.177,-.89,-.17,-.85,.066,1.52,-.45,.42,.193],
 [2656,.013,.29,.15,.87,.07,1.68,.18,.12,.122],
 [2662,.32,1.53,.31,1.9,.08,1.92,.09,.35,.32],
 [2672,.38,1.64,.2,1.84,.06,1.97,.43,.46,.25],
 [2691,.162,.92,.05,1.49,.03,.76,.02,.21,.091],
 [2709,.046,.64,.016,1.03,.05,.29,.12,.13,.019],
 [2732,.02,.13,.008,.21,.038,.14,.17,.13,.006],
 [2745,.09,-.24,-.03,-.824,.11,.41,.16,.158,.023],
 [2761,.12,-.42,-.08,-1.01,.1,1.17,.18,.21,.084]]
 return {draw(f){
   d.reset();d.best=0;key.intensity=0
   const [pitch,yaw,bank,look,nod,right,left,spread,flex]=keys(acting,f)
   root.rotation.y=pi;root.position.set(0,rest+.008,2)
   const step=E(2473,2493,f)-E(2516,2538,f)
   const lift=Math.sin(step*pi),sz=step*1.48
   root.position.z+=sz*.5
   body.position.y=2-flex;body.rotation.set(pitch,yaw,bank,'YXZ')
   b.Head.rotation.set(nod-pitch,look-yaw,-bank*.67,'YXZ')
   b['Right Arm'].rotation.set(-right-pitch,-.12,-spread,'YXZ')
   b['Left Arm'].rotation.set(-left-pitch,.13,spread,'YXZ')
   for(let s of [-1,1]){
     let joint=b[s===1?'Left Leg':'Right Leg'],a=Math.acos(1-flex*.5)
     joint.rotation.set(s*(a+.37*step),.102*s,s*(.021+flex*.145),'YXZ')
     joint.position.y=2*Math.cos(a+.37*step)+.49*Math.abs(Math.sin(a+.37*step))+.003+s*.008+(s===1?.19*lift:0)
   }
   drape(f,2,bank*2,.11+.73*Math.abs(bank)+.84*(E(2646,2660,f)-E(2660,2689,f)))
   for(const [t,...p] of hits)pulse(t,p,f,t===2630?.57:1)
   for(const j of [2414,2478]){
     const pos=j===2414?[.77,3.41,2.3]:[1.62,.08,1.21],t=(f-j)/14
     if(t>=0&&t<1){
        burst(pos,0xffdcaa,3.3,t,21);ring(pos,0xffdfbe,.65+4*t,.66*(1-t)**3,[j===2414?1.3:.03,.16,0])
        if(j===2478)cloud(pos,3.8*t,.82*(1-t),0xd8b897)
     }
   }
   for(const [j,h,x,l] of [[2428,3.2,.95,17],[2498,4.1,.2,17],[2531,3.78,-1.29,9],[2553,4.12,1.4,9],[2573,3.67,-1.37,9]]){
     if(f<j||f>=j+l)continue
     const t=U(j,j+l,f),p=[x+(j===2498?6.7*(.55-t):.65*(.5-t)),h+.4*t,1.26]
     const a=[-5,4.1,-12.7],v=p.map((n,i)=>2*n-a[i])
     beam(a,A(a,v,E(0,.36,t)),red,.11,1-E(.66,1,t))
     shine(p,red,3.1,Math.sin(pi*t)*.72)
     if(j>2520)burst(p,0xff8d57,1.91,t,18)
   }
   if(f>=2637&&f<=2662){
     const fist=b['Right Arm'].localToWorld(V(0,-1.55,0)).toArray()
     shine(fist,violet,2.6,.33);burst(fist,0xc999ff,1.5,(f-2640)/13)
     pulse(2640,fist,f,.62)
   }
   let [ang,radius,y,tx,ty,fov,roll]=keys([
    [2398,-.325,5.54,4.40,.53,4.66,48,-.06],[2413,-.34,8,4.4,-.59,3.31,55,-.045],
    [2431,-.05,9.34,3.45,.15,3.16,55,.053],[2456,.47,10.24,3.4,.51,3.77,55,.081],
    [2471,.78,9.44,2.29,.37,4.23,61,.071],[2486,.94,9.21,3.84,.35,2.76,57,-.08],
    [2510,.38,8.28,2.63,.09,2.92,58,-.088],[2534,-.31,10.2,4.75,.43,3.12,54,.087],
    [2552,-.76,10.61,5.69,-.42,3.53,54,.067],[2566,-.69,9.54,5.28,-.29,3.43,55,-.055],
    [2584,-.32,8.2,4.58,.57,3.55,53,-.052],[2604,.08,6.95,4.14,-.43,3.86,49,.044],
    [2625,.42,5.57,4.3,.31,4.17,45,.03],[2640,.42,5.64,4.04,.61,3.93,53,.018],
    [2648,.76,5.83,3.97,.96,3.67,56,.048],[2661,-.63,10.33,3.72,-1.57,3.35,62,-.125],
    [2667,-1.04,10.73,4.07,-3.64,3.52,62,-.15]
   ],f)
   let shock=Math.max(...[2414,2478,2640,2661].map(j=>f<j?0:Math.exp((j-f)*.39)))
   let wh=E(2652,2660,f)-E(2664,2677,f)
   fx.blur=.035*shock+.12*wh;fx.flash=shock*.092;fx.bloom=.218
   if(f<2664){
      shot([radius*Math.sin(ang),y+.16*shock*Math.sin(2.3*f),2-radius*Math.cos(ang)],[tx,ty,2+.56*step],fov,roll+.029*shock*Math.sin(f*1.4))
   }else if(f<2709){
      const t=E(2660,2701,f),p=A([-2.47,3.7,2.08],[-6.6,2.65,-11.22],t)
      p[1]+=3.8*t*(1-t)
      cloud(p,3+.94*t,.75*(1-E(2693,2710,f)),0x9a50ec,.14*f)
      shine(p,0x983fff,3.4,.44*(1-t))
      for(let j=0;j<5;j++)pulse(2662+j*8,[-2.6-j,3.94-.14*j,1.5-j*3.13],f,.57)
      if(f<2684){
        beam([-6.4,3.96,-12.6],[-1.31,4.11,3.1],red,.12,1-E(2677,2682,f))
        shine([-5.3,3.98,-9],red,3,.38*(1-E(2678,2682,f)))
      }
      burst([-6.5,2.35,-11.16],0xf8bf69,3,(f-2703)/12)
      shot([2.1-4.34*t,4.28+1.3*t,6-10.75*t],p,49+7*t,-.157*(1-t))
   }else{
      let t=E(2709,2742,f)
      shot([-.23+1.47*t,4.45-.64*t,-2.58-1.71*t],[.07+.45*t,4.15-.23*t,1.89],41+4*t,-.031*t)
      if(f>=2733){
        let u=U(2733,2762,f),hp=[9.4-10.37*u,3.66-.19*u,-.96-.9*u]
        const h=d.prop('hammer',hp,.56,[.13,.18,-1.57+2.8*(1-u)])
        h.position.sub(V(0,1.95,0).applyQuaternion(h.quaternion))
        shine([hp[0]+.95,hp[1],hp[2]],0x85cdff,1.8,.29)
        fx.blur=.067*E(2750,2759,f)
      }
   }
   renderer.setRenderTarget(c.pass.target);renderer.render(scene,camera);c.pass.show(fx)
 }}
}
