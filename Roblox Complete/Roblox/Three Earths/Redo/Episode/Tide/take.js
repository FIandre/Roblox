// Talokan return. One episode clock, raw light pass for Director.
import * as T from 'three'
import {buildBasin} from './basin.js'
import {portrait} from './portraits.js'
import {load,src,size,originals} from './library.js'
import {lightBasin} from './basin-light.js'
import {finish} from './finish.js'

import {charges} from './energy.js'
import {dome} from './fittings.js'
const d=Math.PI/180,V=(...p)=>new T.Vector3(...p)
const ramp=(t,s,e)=>T.MathUtils.smoothstep(t,s,e)
// Monotone cubic timing, with continuous velocities across unlike key spacings.
function track(rows,t){
  let i=0
  while(i+2<rows.length&&t>rows[i+1][0])++i
  const a=rows[i],b=rows[i+1],h=b[0]-a[0],u=T.MathUtils.clamp((t-a[0])/h,0,1),v=1-u
  return a.slice(1).map((x,j)=>{
    j++
    const slope=k=>(rows[k+1][j]-rows[k][j])/(rows[k+1][0]-rows[k][0])
    function tangent(k){
      if(!k)return slope(k)
      if(k===rows.length-1)return slope(k-1)
      const l=slope(k-1),r=slope(k)
      return l*r>0?2*l*r/(l+r):0
    }
    return x*v*v*(1+2*u)+b[j]*u*u*(1+2*v)+h*u*v*(v*tangent(i)-u*tangent(i+1))
  })
}


// Four rigid tracks. Body, head, left shoulder, right shoulder. The feet
// remain on the actual ground even while the wall pushes Namor backward.
const effort=[
 [3540,16,-8,-3, -27,12,2, -122,10,6, -70,-15,-9],
 [3552,19,-7,-5, -34,3,6, -126,12,6, -95,-17,-10],
 [3564,13,-1,-2, -29,-9,2, -118,12,8, -121,-9,-6],
 [3574,22,-3,-2, -42,11,3, -131,8,5, -138,-8,-6],
 [3581,25,-4,-5, -32,16,6, -142,11,6, -144,-10,-7],
 [3585,18,-5,-8, -14,6,10, -115,11,8, -115,-14,-9],
 [3591,-7,7,6, 17,3,-4, -68,19,14, -55,-21,-19],
 [3596,3,3,2,  7,9,-3, -86,17,13, -82,-15,-13],
 [3600,21,-3,-3, -25,23,4, -126,13,9, -134,-9,-10],
 [3606,16,-5,-4, -40,34,6, -116,19,8, -104,-14,-11],
 [3612,10,-4,-2, -37,31,4, -106,17,11, -93,-16,-11],
 [3618,12,-5,-1, -43,15,3, -115,14,10, -101,-14,-9],
 [3634,4,0,-2, -46,21,4, -106,18,8, -108,-14,-11],
 [3640,-7,3,2, -50,14,0, -121,14,6, -96,-19,-14],
 [3649,5,-5,-3, -52,18,2, -107,17,10, -108,-17,-11],
 [3675,3,-5,-1, -49,9,3, -99,14,8, -84,-19,-10],
 [3690,6,-6,-3, -48,18,4, -84,15,8, -81,-20,-11],
 [3708,8,-5,-2, -43,25,2, -76,17,8, -61,-19,-13],
 [3718,8,-7,-3, -34,13,3, -77,19,9, -56,-19,-13],
 [3724,12,-9,-3, -21,2,4, -73,19,11, -48,-21,-13],
 [3732,10,-8,-2, -24,8,3, -71,15,10, -42,-22,-11],
 [3742,8,-9,-1, -14,5,2, -66,17,8, -38,-18,-10],
 [3750,8,-7,-2, -13,4,2, -64,16,9, -37,-16,-9],
 [3766,9,-7,-2, -18,4,3, -68,17,9, -35,-15,-10],
 [3783,8,-8,-1, -13,3,2, -62,17,7, -36,-17,-9],
 [3791,6,-7,-1, -14,3,2, -58,14,7, -33,-16,-9],
 [3798,9,-6,-3, -12,8,4, -65,16,7, -37,-17,-12],
 [3808,8,-7,-2, -16,8,2, -63,17,7, -36,-16,-10],
 [3815,11,-8,-3, -9,8,3, -72,18,9, -42,-17,-12],
 [3823,9,-6,-2, -15,6,2, -70,16,8, -37,-16,-11],
 [3854,8,-6,-1, -14,5,2, -65,15,9, -35,-18,-10],
 [3870,7,-6,-2, -15,4,2, -62,14,8, -35,-17,-10],
 [3885,9,-7,-1, -14,6,1, -67,15,9, -37,-17,-10],
 [3892,8,-7,-2, -18,2,3, -69,16,9, -37,-16,-11],
 [3899,9,-7,-2, -18,1,3, -68,16,9, -36,-16,-10],
 [4332,6,-3,-1, -39,18,2, -91,13,8, -55,-18,-11],
 [4355,1,-2,-1, -48,16,2, -86,17,8, -54,-18,-12],
 [4540,6,-5,-2, -29,11,3, -78,14,9, -43,-17,-11],
 [4544,4,-4,-2, -28,9,4, -73,15,9, -41,-18,-11],
 [4551,11,-6,-1, -6,4,2, -33,9,6, -22,-10,-6],
 [4555,10,-6,-1, -3,3,2, -13,6,4, -12,-6,-4],
 [4557,9,-6,-1, -5,3,2, -9,5,3, -11,-6,-3]
]
function act(rig,f){
 const a=track(effort,f)
 ;['Torso','Head','Left Arm','Right Arm'].forEach((name,i)=>{
   const [x,y,z]=a.slice(i*3,i*3+3)
   rig.b[name].rotation.set(x*d,y*d,z*d,'YXZ')
 })
 const [x,z]=track([[3540,1.5,33.9],[3581,1.5,33.9],[3585,1.53,33.61],[3593,1.97,27.6],[3602,2.38,20.5],[3610,2.48,18.29],[3614,2.5,18.19],[4557,2.5,18.19]],f)
 rig.root.position.x=x;rig.root.position.z=z
 rig.root.updateMatrixWorld(true)
}


const dive=[
 [3540,0,0,0,186.14461484077964,90,0,45,0],
 [3549,-1,2,4.5,159,88,1,47,-2],
 [3559,-10,8,18,89,82,11,52,-5],
 [3566,-11,8,23,50,73,34,65,-8],
 [3572,-4,5,28,23,66,79,74,-5],
 [3578,1.5,3.2,33.85,11,33,103,72,1],
 [3585,1.6,2.1,34.25,7.16,1,99,71,3],
 [3591,1.6,2.32,31.31,7.08,-3,87,69,1],
 [3596,2.18,2.97,27.8,6.76,2,71,68,-2],
 [3602,2.56,3.87,24.81,5.03,7,51,66,-4],
 [3608,2.46,4.25,23.82,3.51,10,36,62,-2],
 [3616,2.46,4.4,23.25,3.25,14,32,61,0]
]
const sweep=[
 [3617,1.6,7,6.1,14,-24,14,84,-4],
 [3621,1.42,8,6.52,14.5,-23,20,90,-5],
 [3630,.45,13,4.7,17.55,-36,37,93,-4],
 [3640,-1.8,18.7,3,23.45,-42,57,99,1],
 [3655,-.93,18.3,1,24,-37,89,101,4],
 [3671,-.34,17.8,.6,24.5,-31,128,99,1],
 [3684,0,17,0,25,-28,156,96,-2],
 [3697,0,16,0,26,-24,173,94,-3]
]
const answer=[
 [3698,2.8,3.54,23.62,6.9,1,74,75,3],
 [3710,2.61,3.7,23.49,5.88,1,64,68,2],
 [3721,2.46,4.02,23.23,4.94,-2,47,65,0],
 [3732,2.46,4.16,23.25,4.44,3,34,63,-1],
 [3749,2.46,4.27,23.24,4.13,4,23,61,0]
]
const fire=[
 [4332,.1,19,0,20,-16,36,78,-6],
 [4337,.05,22,0,21,-16,40,81,-4],
 [4342,0,27,0,23,-16,48,86,-2],
 [4350,0,35,0,26,-21,61,89,1],
 [4355,0,41,0,29,-25,67,90,2]
]
function camera(f,w,h,b){
 if(f===3540)return portrait(0,w,h,b)
 let [x,y,z,r,e,a,l,k]=track(f<3617?dive:f<3698?sweep:f<3750?answer:fire,f)
 if(f>=3750&&f<3900){
   const center=b.namor.b.Head.localToWorld(V(0,.49,.05))
   const q=(f-3750)/150
   x=center.x-.008;y=center.y-.17;z=center.z+.08
   r=6.38-1.17*q;e=3;a=26-4*q;l=56;k=0
 }
 if(f>=4540){
   const q=(f-4540)/17
   x=2.41;y=4.32-.28*q;z=23.22
   r=4.21+.34*q;e=1+4*q;a=29-5*q;l=58;k=0
 }
 if(f<3617)z-=4.69*ramp(f,3584,3613)
 if(f>=3698&&f<3750||f>=4540)z-=4.69
 const c=new T.PerspectiveCamera(l,w/h,.025,1800)
 c.position.set(x+r*Math.cos(e*d)*Math.sin(a*d),y+r*Math.sin(e*d),z+r*Math.cos(e*d)*Math.cos(a*d))
 if(f>=3640&&f<3670)c.position.y+=.19*Math.exp(-(f-3640)/9)*Math.sin((f-3640)*1.2)
 c.lookAt(x,y,z);c.rotateZ(k*d);c.updateMatrixWorld(true)
 return c
}
function bindSurf(b){
 const time={value:0},pressure={value:0}
 b.water.traverse(m=>{
   if(!m.isMesh)return
   const mat=m.material,prev=mat.onBeforeCompile,key=mat.customProgramCacheKey()
   mat.customProgramCacheKey=()=>key+'-wavePhase1'
   mat.onBeforeCompile=function(sh,r){
     prev.call(this,sh,r)
     Object.assign(sh.uniforms,{elapsed:time,pulse:pressure})
     if(!sh.fragmentShader.includes('float seaD = seaR + seaP.y;'))throw Error('Unexpected water shader')
     sh.fragmentShader='uniform float elapsed,pulse;\n'+sh.fragmentShader
       .replace('float seaD = seaR + seaP.y;', 'float seaD = seaR + seaP.y + elapsed*(2.0+seaLip) - pulse*seaLip*1.15;')
       .replace('9.0 * seaA + 0.48', '9.0 * seaA - elapsed*2.2 + 0.48')
       .replace('27.0 * seaA + 0.47', '27.0 * seaA + elapsed*1.45 + 0.47')
       // Press a traveling ripple into the existing water light at the bracer.
       .replace('float seaRoll =',`
         float fromPalm = length(seaP.xy - vec2(3.25,3.46));
         float wave = fromPalm - 17.0*(elapsed-1.4);
         float push = pulse * seaLip * smoothstep(28.,35.,seaP.z) * exp(-wave*wave*.24);
         seaD += push * .74;
         float seaRoll =`)
       .replace('float seaCrest = seaLip', 'float seaCrest = .60*push + seaLip')
   }
 })
 const ring=b.water.children[0];let m
 ring.traverse(o=>{if(o.isMesh)m=o})
 const points=m.geometry.attributes.position,src=points.clone(),M=m.matrixWorld.clone(),I=M.clone().invert()
 return f=>{
   const t=time.value=(f-3540)/30
   pressure.value=ramp(f,3578,3586)-ramp(f,3586,3601)

   const dent=ramp(f,3540,3555),spill=ramp(f,3551,3586),collapse=ramp(f,3583,3639),brace=ramp(f,3619,3640),spread=ramp(f,3640,3698)
   for(let i=0;i<src.count;i++){
     const p=V().fromBufferAttribute(src,i).applyMatrix4(M),a=Math.atan2(p.x,p.z),r=Math.hypot(p.x,p.z)
     if(r>45)continue
     const sector=ramp(Math.cos(a+.64-.21*collapse),.69-.61*spread,.999)
     const wave=.69*Math.sin(7*a-2.4*t)+.38*Math.sin(12*a+3*t)
     const foot=r-5.5*sector*spill*(1-brace)
     const lip=r+wave*.38-sector*(8*dent+11*spill+8.5*collapse-3*spread)
     const h=p.y+wave+sector*(2.6*dent-12*spill+11.8*brace)
     const R=27.75*brace
     if(p.y>1)p.y=Math.max(h,R*(foot-lip)/Math.sqrt(Math.max(1,foot*foot-R*R))+.3*brace)
     p.x*=p.y>1?lip/r:foot/r;p.z*=p.y>1?lip/r:foot/r
     points.setXYZ(i,...p.applyMatrix4(I).toArray())
   }
   points.needsUpdate=true;m.geometry.computeVertexNormals()
 }
}

function power(scene){
 const key=new T.PointLight(0x9edfff,0,9,2);scene.add(key)
 const pool={},counts={}
 const h={scene,originals,key,take:(type,fn)=>{
   const i=counts[type]||0;counts[type]=i+1
   const q=pool[type]??=[]
   if(!q[i]){q[i]=fn();scene.add(q[i])}
   q[i].visible=true;return q[i]
 }}
 charges(h)
 h.reset=()=>{
    for(const id in pool){counts[id]=0;for(const o of pool[id])o.visible=false}
    h.best=0;key.intensity=0
 }
 return h
}
function caustics(obj,shell,clock,strength,shadow){
 obj.traverse(m=>{
  if(!m.isMesh)return
  const a=m.material=m.material.clone(),old=m.material.onBeforeCompile
  if(shell){a.transparent=true;a.side=T.DoubleSide;a.opacity=.49;a.depthWrite=false;m.castShadow=false;m.receiveShadow=true}
  a.customProgramCacheKey=()=>shell?'waterShield':'wetReflections'
  a.onBeforeCompile=(s,r)=>{
   old.call(a,s,r)
   Object.assign(s.uniforms,{phase:clock,field:strength});if(shell)s.uniforms.planeShade=shadow
   s.vertexShader='varying vec3 tPos;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\ntPos=(modelMatrix*vec4(transformed,1.)).xyz;')
   s.fragmentShader=(shell?'uniform sampler2D planeShade;':'')+'varying vec3 tPos; uniform float phase, field;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 loc=tPos*${shell?'0.47':'2.7'};
    float phi=loc.y + .48*loc.x+.24*loc.z-.6*sin(.9*loc.x+phase*3.) + phase*4.;
    float wave=sin(phi)+.37*sin(phi*2.45+phase*2.)+.18*sin(3.4*loc.z-phase*1.82);
    float streak=exp(-wave*wave*24.)+.23*exp(-wave*wave*2.2);
    float edge=pow(1.-abs(dot(normalize(normal),normalize(vViewPosition))),2.);
    ${shell?`
     float radius=length(tPos.xz);
     float sweep=length(tPos-vec3(-7.,24.,9.))-max(0.,phase-3.33)*19.;
     float shock=exp(-sweep*sweep*.65);
     outgoingLight+=vec3(.015,.42,.96)*(.38+edge*2.2+streak*.57)+vec3(.58,2.43,3.)*shock;
     if(phase>3.33&&phase<4.74){
       vec2 coord=tPos.xz+(41.5-tPos.y)*vec2(-35.,29.)/51.;
       coord+=vec2(wave,sin(phi*.61))*.32;
       vec2 uvShade=.5+coord*vec2(1.,-1.)/72.;
       vec2 stepUV=vec2(.0018,0.); float filterJet=(texture2D(planeShade,uvShade-stepUV).r+texture2D(planeShade,uvShade+stepUV).r+texture2D(planeShade,uvShade-stepUV.yx).r+texture2D(planeShade,uvShade+stepUV.yx).r)*.25;
       float u=filterJet*smoothstep(3.33,3.51,phase)*(1.-smoothstep(4.12,4.35,phase));
       outgoingLight*=1.-.91*u;
       diffuseColor.a+=.68*u;
     }
     diffuseColor.a*=(.78+.25*streak+edge)*smoothstep(.08,2.5,length(tPos-cameraPosition));
     if(phase>26.4&&phase<28.&&tPos.y>24.&&radius<smoothstep(26.4,26.67,phase)*3.32)discard;`
    :`outgoingLight+=field*vec3(.005,.102,.165)*(.72*streak+edge*1.14+.06);`}
    #include <opaque_fragment>`)
  }
 })
}
function check(f,c,w,h,b){
 const project=p=>{const t=p.clone().project(c);return [(1+t.x)*540,(1-t.y)*960]}
 const box=name=>new T.Box3().setFromObject(b.namor.root.getObjectByName(name),true)
 const feet=['Suit2','Suit4'].map(k=>box(k).min.y)
 if(Math.max(...feet.map(Math.abs))>1e-8)throw Error('Foot drift')
 const result={f,feet,eye:c.position.toArray(),head:project(b.namor.b.Head.localToWorld(V(0,.54,.45))),arm:project(b.namor.b['Left Arm'].localToWorld(V(0,-1.5,0)))}
 let reach=0
 b.namor.root.traverse(m=>{
   if(!m.isMesh)return
   const a=m.geometry.attributes.position,p=V()
   for(let i=0;i<a.count;i++){
     p.fromBufferAttribute(a,i).applyMatrix4(m.matrixWorld)
     reach=Math.max(reach,Math.hypot(p.x,p.z))
   }
 })
 result.margin=37-reach
 if(f===3540)result.axis=project(V())
 console.log('FRAME '+JSON.stringify(result))
}
export async function setup({canvas,width:w,height:h}){
 const renderer=new T.WebGLRenderer({canvas,preserveDrawingBuffer:true,powerPreference:'high-performance'})
 renderer.setSize(w,h,false)
 const b=await buildBasin(),{scene}=b
 scene.background=new T.Color(0x86d4ea);scene.fog=new T.FogExp2(0x86d4ea,.001)
 const {fx,spray,sun,fill,rim}=lightBasin(b,renderer,await load('S19')),pass=finish(renderer,w,h)
 scene.updateMatrixWorld(true)
 const origin=spray.position.clone(),surf=bindSurf(b)


 src.W3='Sets/Water/W3.glb'
 await load('W3')
 const shell=dome(),jet=b.jet.clone(),clock={value:0},strength={value:0}
 scene.add(shell,jet)
 // Project the actual passing J3 and refract its silhouette with the surface.
 const aerial=new T.Scene(),projection=new T.OrthographicCamera(-36,36,36,-36,.1,150)
 const silhouette=new T.WebGLRenderTarget(1024,1024),passJet=jet.clone()
 aerial.overrideMaterial=new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide})
 aerial.background=new T.Color(0);aerial.add(passJet)
 projection.position.set(0,100,0);projection.up.set(0,0,-1);projection.lookAt(0,0,0)
 caustics(shell,true,clock,strength,{value:silhouette.texture});caustics(b.namor.root,false,clock,strength)
 const H=power(scene),cyan=0x51dbff,foam=0xc3faff
 let muzzle
 b.cannon.traverse(o=>{if(o.isMesh&&o.material.name==='weapon_light')muzzle=new T.Box3().setFromObject(o,true).getCenter(V())})
 console.log('TIP',muzzle.toArray(),size.W3)
 return {draw(f){
  const t=clock.value=(f-3540)/30,shield=ramp(f,3619,3640),hit=ramp(f,3638,3640)-ramp(f,3640,3650)
  const flash=f>=4332&&f<4356
  const roll=ramp(f,3640,3680),wake=f-3640
  H.reset();act(b.namor,f);surf(f)
  spray.position.copy(origin);spray.position.x+=.68*Math.sin(t*2.1)
  b.namor.root.updateMatrixWorld(true)
  jet.visible=false // Only the projected silhouette reads through the crest.
  const u=(f-3632)/54
  jet.position.set(-39+64*u,41+Math.sin(u*3.14)*2,22-18*u)
  jet.scale.setScalar(1.83);jet.rotation.set(.02,1.85,-.21*Math.sin(u*3.14),'YXZ')
  if(f>=3639&&f<3685){
    passJet.position.copy(jet.position);passJet.scale.copy(jet.scale);passJet.quaternion.copy(jet.quaternion)
    renderer.setRenderTarget(silhouette);renderer.render(aerial,projection)
  }
  strength.value=shield*(.87+.18*Math.sin(t*8.62))+.31*(ramp(f,3870,3872)-ramp(f,3872,3880))
  shell.visible=f>=3619
  const R=.2+26.85*shield+(wake<0?0:.49*Math.sin(.54*wake)*Math.exp(-.046*wake))
  shell.position.set(1.7*(1-shield),R+4.5*(1-shield)-.12*shield,9.5*(1-shield))
  shell.rotation.set(Math.PI,t*.09,0,'YXZ')
  shell.scale.setScalar(R/size.W3[1])
  sun.intensity=2.37-.68*shield;fill.intensity=1.38-.19*shield;rim.intensity=1.36+.55*shield
  fill.color.set(0xc8f5ff).lerp(new T.Color(0x85ceff),shield)
  scene.background.set(0x86d4ea).lerp(new T.Color(0x12488c),shield)
  scene.fog.color.copy(scene.background)
  fx.flash=.27*hit;fx.tint=0xb5f5ff
  fx.bloom=.16+.095*shield
  fx.blur=.19*(ramp(f,3545,3567)-ramp(f,3567,3586))+.17*hit
  const spill=ramp(f,3548,3582),collapse=ramp(f,3583,3639)
  if(f<3704){
   for(let i=0;i<9;i++){
    const a=-.64+.21*collapse+(i-4)*(.043+.15*roll)
    const r=36-18*spill-7*collapse+5*roll+1.4*Math.cos(2*i+t*4)
    const h=25-9*spill+9*shield+Math.sin(t*3+1.32*i)*1.43
    H.cloud([r*Math.sin(a),h,r*Math.cos(a)],7+2.6*Math.cos(i+t),(.1+.74*spill)*(1-ramp(f,3667,3704)),foam,a+t*.52)
   }
   for(let i=0;i<7;i++){
    const u=ramp(f,3552+i*2,3592+i*2)
    H.cloud([-15+i*1.5,22-21*u*u,27-8*u],6+5*u,.86*Math.sin(Math.PI*u),foam,i+.04*f)
   }
  }
  if(f>=3583&&f<3627){
   for(let i=0;i<7;i++){
     const j=ramp(f,3582+i*3,3604+i*3)
     H.cloud([1.43+.57*Math.sin(i*1.75)+.68*j,.19+.51*j,33.8-2.18*i+1.25*j],2.43+j*1.2,.68*Math.sin(Math.PI*j),0xcdf4ff,i+t*2.2)
   }
  }
  if(f>=3619&&f<3677){
   const arc=ramp(f,3619,3661)*1.41
   H.ring([shell.position.x,shell.position.y+R*(Math.cos(arc)-1),shell.position.z],cyan,R*Math.sin(arc),.46*(1-ramp(f,3654,3677)))
   H.shine([1.7,5.4,9.5],cyan,8,1.4*(1-ramp(f,3621,3638)))
   H.burst([1.7,5.4,9.5],foam,4,(f-3619)/15,18)
   H.burst([-7,24,9],cyan,11,(f-3640)/22,18)
   if(f>=3640)H.shine([-7,24,9],cyan,16,1.24*(1-ramp(f,3640,3658)))
  }
  if(flash){
   const q=f-4332,r=ramp(q,-1,6),y=muzzle.y
   const tip=y+1.54+q*q*.69
   H.shine([0,y+.35,0],foam,10+5*r,1.21+.48*Math.sin(q*.8))
   H.beam([0,y-.11,0],[0,tip,0],cyan,.67+1.52*r+.19*Math.cos(q*1.23),1.23)
   if(q>2){
    H.ring([0,26.84,0],cyan,3+(q-3)*1.04,.9*(1-ramp(q,6,19)))
    H.shine([0,26.94,0],0xe8ffff,14,1.34*(1-ramp(q,4,11)))
    H.burst([0,26.7,0],foam,14,(q-3)/20,22)
   }
   fx.flash=.25*(ramp(q,0,3)-ramp(q,3,8));fx.bloom=.34;fx.blur=.22*r
  }
  const c=camera(f,w,h,b)
  check(f,c,w,h,b)
  renderer.setRenderTarget(pass.target);renderer.render(scene,c);pass.show(fx)
 }}
}

