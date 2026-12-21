import * as T from 'three'
import {finish} from './finish.js'
// Shots 29–30. Source geometry and native scales are from the approved imports.
// Coordinates refer to library.js groups after bottom centering.
const pi = Math.PI
const green = 0x22ff9e
const projection = [-3.70, 4.85, 2.75]
const displayWidth = 2.15
const pitchX = 4.56, pitchZ = 2.16
const sets = new WeakMap()

// The chamber's long axis is local X. The unbroken floor in front of
// the circular stair lies at Y=.3, centered about local Z=.35.
function chamber(c) {
  const {T, set} = c
  const room = c.originals.H01.clone()
  room.rotation.y = -pi/2
  room.scale.setScalar(20.4)
  room.position.set(.35*20.4, -.3*20.4, -5.95*20.4)
  const phase = {value:0}
  room.traverse(o=>{
    if (!o.isMesh) return
    o.castShadow = false
    const m = o.material = o.material.clone()
    // Darken the chamber outside the beam on the seat. Contact under
    // each standing performer follows the same pitch as its instance.
    m.customProgramCacheKey = ()=>'H01-aisle'
    m.onBeforeCompile = sh=>{
      sh.uniforms.uRanks = phase
      sh.vertexShader = 'varying vec3 aisle;\n'+sh.vertexShader.replace('#include <begin_vertex>',
        '#include <begin_vertex>\naisle = (modelMatrix*vec4(position,1.)).xyz;')
      sh.fragmentShader = 'varying vec3 aisle;uniform float uRanks;\n'+sh.fragmentShader.replace('#include <opaque_fragment>',`
        vec2 cell = vec2(4.56,2.16);
        vec2 spot = floor(aisle.xz/cell+.5);
        vec2 d = (aisle.xz-spot*cell)/vec2(2.12,.88);
        float man = float(abs(spot.x)<=12. && spot.y>=-44. && spot.y<=49. && (spot.y<=-3. || abs(spot.x)>1.5));
        float footsteps = man * uRanks * (1.-smoothstep(.09,1.2,dot(d,d)));
        float radius = length(aisle.xz);
        float shade = 1.-smoothstep(2.,5.,radius);
        float pool = exp(-.010*radius*radius);
        float surface = 1.-smoothstep(.05,.24,abs(aisle.y));
        outgoingLight *= vec3(.072,.095,.135);
        outgoingLight += surface * (vec3(.011,.13,.078)*pool + vec3(.005,.026,.025)*uRanks);
        outgoingLight *= 1.-.84*surface*max(footsteps,shade);
        #include <opaque_fragment>`)
    }
  })
  // Seat surface ≈ 51 units, front armrest ≈ 80. Measured at the two
  // actual arm contacts. The seating axis is 3.3 units left of center.
  const seat = c.originals.H03.clone()
  seat.position.set(.142,0,0)
  seat.scale.setScalar(.043)
  set.add(room,seat)
  const decor = {phase,time:{value:0},army:null}
  sets.set(set,decor)
  return decor
}

// Wake the light on the real hood and face atlas. The two highlights
// stay on the original mesh even for the farthest rows in the crane shot.
function rankSurface(source, time, head) {
  const m = source.clone()
  m.customProgramCacheKey = ()=>head?'rank-hood':'rank-mail'
  m.onBeforeCompile = sh=>{
    sh.uniforms.uFrame = time
    sh.vertexShader = 'varying vec3 localPart; varying float lit; uniform float uFrame;\n'+sh.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      localPart = position;
      // The neck pivot stays fixed by the head rotation.
      vec3 p = (instanceMatrix*vec4(0.,4.,0.,1.)).xyz;
      vec2 rank = floor(p.xz/vec2(4.56,2.16)+.5);
      float distanceInRows = max(abs(rank.x)*1.9,abs(rank.y));
      float beat = 5227.+.31*(distanceInRows-17.);
      if (distanceInRows<=17.) beat=5211.+.84*(distanceInRows-7.);
      if (distanceInRows<=7.) beat=5194.+1.4*(distanceInRows-3.);
      if (rank.x == -1. && rank.y == -3.) beat=5176.;
      lit = smoothstep(beat-1.,beat+2.,uFrame);
    `)
    sh.fragmentShader = 'varying vec3 localPart; varying float lit;\n' + sh.fragmentShader.replace('#include <opaque_fragment>',`
      outgoingLight *= vec3(.041,.061,.080)+lit*vec3(.09,.28,.28);
      ${head?`
      vec2 delta = vec2(abs(localPart.x)-.212,localPart.y-4.57);
      vec2 aa = min(.08*fwidth(delta),vec2(.035));
      vec2 footprint = delta/(vec2(.124,.065)+aa);
      float front = smoothstep(.39,.56,localPart.z);
      float iris = exp(-dot(footprint,footprint));
      float spill = exp(-21.*dot(delta,delta));
      outgoingLight += lit * front * (vec3(.29,8.6,3.1)*iris+vec3(.005,.57,.22)*spill);
      `:''}
      #include <opaque_fragment>`)
  }
  return m
}

function ranks(c,decor) {
  const {T,set} = c
  const army = new T.Group()
  const {root,s} = c.actors[7]
  const parts = []
  // Eleven owner-supplied meshes, both original atlases.
  const mats = new Map()
  root.traverse(o=>{
    if(!o.isMesh)return
    const head=o.parent===c.actors[7].b.Head
    const id=o.material.uuid+String(head)
    if(!mats.has(id))mats.set(id,rankSurface(o.material,decor.time,head))
    parts.push([o.geometry,head,mats.get(id)])
  })
  if(parts.length!==11)throw Error('Incomplete owner import')
  const neck = new T.Matrix4().makeTranslation(0,4,0)
  const inverse = new T.Matrix4().makeTranslation(0,-4,0)
  const tilt = new T.Matrix4()
  // Batches share all buffers and can be culled separately during the
  // pull. Leave the aisle and the area around the throne free.
  for (let z0=-44; z0<=49; z0+=8) {
    for (let x0=-12;x0<=12;x0+=9) {
      const matrices = []
      for (let row=z0;row<Math.min(z0+8,50);row++) {
        for (let column=x0;column<Math.min(x0+9,13);column++) {
          if (row>=-2 && Math.abs(column)<2) continue
          const x = column*pitchX, z = row*pitchZ
          const a = new T.Matrix4().makeScale(s,s,s).setPosition(x,.003,z)
          const b = a.clone().multiply(neck)
            .multiply(tilt.makeRotationX(-.21-.21*c.U(-55,100,z))).multiply(inverse)
          matrices.push([a,b])
        }
      }
      for (const [geometry,head,surface] of parts) {
        const pack = new T.InstancedMesh(geometry,surface,matrices.length)
        matrices.forEach((pair,i)=>pack.setMatrixAt(i,pair[head?1:0]))
        pack.computeBoundingSphere()
        army.add(pack)
      }
    }
  }
  set.add(army)
  return army
}

// The owner’s R6 performers have rigid block ends. The whole gauntlet
// lifts and taps once, with the lowest corner meeting the actual armrest.
function seated(c,f) {
  const {E}=c
  const tap = E(4802,4810,f)-E(4810,4814,f)
  const command = E(5010,5031,f)-E(5073,5100,f)
  const turn = E(4841,4874,f), reply = E(4938,4977,f)
  const bend = E(4971,5009,f)-E(5010,5042,f)
  const original = 1.157
  c.actor(7,0,.65,-.58,0,{
    ll:pi/2,rl:pi/2,wide:.008, l:original, r:original+.145*tap+.97*command
  })
  const {body,b} = c.actors[7]
  // Eliminate generic standing sway for the measured seated contacts.
  body.rotation.set(0,0,0)
  b['Left Arm'].rotation.x=-original
  b['Right Arm'].rotation.x=-original-.17*tap-.94*command
  b['Right Arm'].rotation.z = -.065-.17*command
  b['Left Arm'].rotation.z = .065
  b.Head.rotation.set(.135-.09*turn+.074*bend-.046*command,
    -.48+.18*turn+.28*reply-.35*command,
    -.022+.127*turn-.10*reply-.07*bend,'YXZ')
}

function reveal(c,f) {
  const {cam,L,U,E,A,fx} = c
  const [x,y,z] = projection
  const dist = displayWidth*(16/9)/2/Math.tan(22*pi/180)
  const slip = Math.sin(pi*U(4710,4755,f))
  const back = E(4753,4787,f)
  const sweep = E(4769,4809,f)
  const edge = E(4753,4761,f)
  const signal = E(4810,4814,f)-E(4814,4824,f)
  const rest = E(4798,4836,f)
  const finish = [-.71-.37*rest,4.56-.17*rest,4.17-.26*rest]
  c.screen(projection,displayWidth,[0,0,0])
  // Keep the plate exactly registered for f4710, then expose the edges.
  const depth=dist*(1-.012*slip+.34*back)
  if (edge>0) {
    const corners=[[-1,-1],[-1,1],[1,1],[1,-1]].map(([i,j])=>
      [x+i*displayWidth*.5,y+j*displayWidth*8/9,z+.015])
    corners.forEach((pt,i)=>c.beam(pt,corners[(i+1)%4],green,.009,.75*edge))
  }
  cam(A([x+.47*back,y-.24*back,z+depth],finish,sweep),
      A([x+.22*back,y-.07*back,z],[-1.655,3.87,.84],sweep),
      L(44,39,sweep))
  if (f<=4755) fx.grade='none'
  fx.bloom=.29*edge
  fx.vignette=.26*edge
  fx.blur=.055*Math.sin(pi*sweep)
  c.key.position.set(-2.92,4.74,2.12)
  c.key.color.set(green)
  c.key.intensity=5.4*edge+4.2*signal
  c.key.distance=7
  if (signal>0) c.shine([-1.75,3.49,1.01],green,.37,signal*.77)
}

function reply(c,f) {
  const {E,L,U,cam} = c
  const drift = U(4836,5010,f)
  const lean = E(4836,4884,f)
  const amused = E(4938,4999,f)
  // During the 60-frame pause the dolly continues a mere fraction of
  // a stud. No dialogue, score, or incidental movement fills the silence.
  const v = .36*lean+.16*drift+.48*amused
  cam([L(-1.87,-.39,v),L(4.38,4.92,v),L(6.29,5.43,v)],
    [-.055,5.09+.119*v,-.21],L(39.5,34.8,v))
  c.key.position.set(-2.9,5.71,2.1)
  c.key.color.set(0x45ffb6)
  c.key.intensity=8.8-1.95*amused
  c.key.distance=7
  c.fx.bloom=.31
  c.fx.vignette=.29
}

// Reuse the same 3D triangle and actual miniature barrels as the courtyard.
// Finish at the exact camera-to-globe ratio of the following space cut.
function override(c,f) {
  const {E,A,L} = c
  const u = E(5013,5044,f), align=E(5045,5099,f)
  const [x,y,z] = projection
  const r=.40,d=1.978*r,layout=d/336.42*1.21
  const trip = E(5039,5042,f)
  const bright = E(5040,5042,f)-E(5042,5056,f)
  const fade = E(5082,5099,f)
  c.cam(A(A([-.24,4.03,6.71],[-2.77,5.07,8.34],u),[x+.43*r,y-.338*r,z+12.9*r],align),
    A(A([-.96,4.99,.21],[x,y,z],u),[x+.43*r,y-.338*r,z],align),L(49,47.7,align))
  const faceLight=0x41fc98
  const color = new c.T.Color(0x61cafa).lerp(new c.T.Color(green),trip).getHex()
  const lens = E(5013,5027,f)
  for (const [i,[a,b]] of [[357,1208],[786.52,847.59],[259.64,655.82]].entries()) {
    const px=x+(a-467.72)*layout, py=y-(b-903.14)*layout
    const scale = d*(.53+.035*bright)*lens*(1-fade)
    c.earth(px,py,z,d*.999,[.03,2.94,-1.64][i]+.00089*(f-210),true)
    if (scale>.002) {
      const g=c.take('hall-icons',()=>{
        const group=c.originals.cannon.clone()
        group.traverse(o=>{
          if (o.isMesh) {
            o.material=o.material.clone()
            o.castShadow=o.receiveShadow=false
          }
        })
        return group
      })
      g.position.set(px+.046,py-.35*scale,z+.56*d)
      g.rotation.set(-1.04,.74,-.39,'YXZ')
      g.scale.setScalar(scale)
      g.traverse(o=>{
        if (!o.isMesh) return
        // Cool scan light becomes emerald simultaneously on all barrels.
        if (o.material.emissive) {
          o.material.emissive.set(color)
          o.material.emissiveIntensity=.19+.54*trip+.6*bright
        }
      })
      c.ring([px,py,z+d*.53],color,.38+.044*bright,.74*lens*(1-fade),[pi/2,0,0])
      c.shine([px+.126,py+.19,z+.66*d],color,.33,.25+bright)
    }
  }
  const surge=E(5039,5042,f)-E(5042,5060,f)
  if (surge>0) c.ring([x,y,z+.41],faceLight,.33+1.9*E(5039,5060,f),surge*.56,[pi/2,0,0])
  c.key.position.set(-2,5.56,2.83)
  c.key.intensity=6.6+11*bright
  c.key.color.set(color)
  c.key.distance=6
  c.fx.bloom=.27+.21*bright
}

function armyReveal(c,f,decor) {
  const {E,L,U} = c
  const u=U(5160,5249,f)
  // Slow the first part of the withdrawal until the lone pair of eyes
  // can be seen to the left of the chair. Accelerate and lift thereafter.
  const travel=E(0,1,u**1.53)
  const rise=E(0,1,u**1.78)
  const reveal=E(5160,5187,f)
  const final=E(5210,5244,f)
  const pos=[-.4*(1-reveal),4.62+1.3*reveal+126*rise,8.86+5*reveal+98*travel]
  const look=[0,4.43-1.47*travel,-.25-3.25*travel]
  c.cam(pos,look,47+9*reveal+16*travel)
  c.scene.fog.density=L(.011,.00355,E(5160,5235,f))
  c.sun.intensity=.62
  c.fill.intensity=.28
  c.rim.intensity=1.2+1.1*final
  c.fx.bloom=.40
  c.fx.vignette=.30
  c.fx.blur=.081*Math.sin(travel*pi)
  const first=E(5175,5178,f)-E(5183,5194,f)
  if(first>0){
    for(const sign of [-1,1]) c.shine([-4.56+.212*sign,4.70,-5.95],green,.61,first*1.3)
  }
  // Keep the commander visible in the center of the field of lights.
  c.key.position.set(-.86,7.24,2.82)
  c.key.color.set(0x8ff9ce)
  c.key.distance=10.7
  c.key.intensity=21+23*reveal
  decor.army ??= ranks(c,decor)
  decor.army.visible=true
  decor.phase.value=1
  decor.time.value=f
}

export function hall(c,f) {
  const decor=sets.get(c.set)??chamber(c)
  decor.phase.value=0
  if(decor.army) decor.army.visible=false
  c.scene.fog.density=.012
  c.sun.position.set(-18,19,48)
  c.sun.color.set(0xffebca)
  c.sun.intensity=1.02
  c.rim.position.set(31,13,-11)
  c.rim.intensity=2.48
  seated(c,f)
  if(f<4836) reveal(c,f)
  else if(f<5010) reply(c,f)
  else if(f<5100) override(c,f)
  else if(f>=5160) armyReveal(c,f,decor)
}

export async function prepare(c){
 const {renderer,scene,camera,width,height,frames,take}=c
 const out=finish(renderer,width,height)
 if(new URLSearchParams(location.search).get('part')==='Reveal'){
   frames[2]=await new T.TextureLoader().loadAsync('../Opening 01/Clouds/cloud_combined_2048.jpg')
 const plane=new T.PlaneGeometry(1,1)
 c.sheet=(m,position,width,rotation=[0,0,0],opacity=1)=>{
  const g=take('projection',()=>new T.Mesh(plane,new T.MeshBasicMaterial({transparent:true,side:T.DoubleSide,fog:false})))
  g.material.map=m;g.material.opacity=opacity;g.position.fromArray(position);g.scale.set(width,width*16/9,1);g.rotation.set(...rotation,'YXZ');return g
 }
 c.screen=(pos,w,r)=>c.sheet(c.filmframe.texture,pos,w,r)
 const globe=()=>{
   let o=c.originals.earth.clone(),n
   o.traverse(x=>{if(x.isMesh)n=x})
   const m=n.material=n.material.clone()
   m.roughness=.86;m.fog=false
   m.onBeforeCompile=s=>{
     s.uniforms.mapCloud={value:frames[2]}
     s.vertexShader='varying vec3 earthLocal;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nearthLocal=position;')
     s.fragmentShader='uniform sampler2D mapCloud; varying vec3 earthLocal;\n'+s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
      vec3 pl=normalize(earthLocal);
      vec2 cs=vec2(fract(0.5+atan(pl.z,pl.x)/6.283185),.5+asin(pl.y)/3.14159);
      float clouds=texture2D(mapCloud,cs).r;
      diffuseColor.rgb=mix(diffuseColor.rgb*vec3(1.35,1.12,1.22),vec3(.99,.995,1.),.79*clouds);
     `).replace('#include <opaque_fragment>',`float edge=pow(1.-max(0.,dot(normalize(vViewPosition),normalize(vNormal))),3.);
       outgoingLight+=vec3(.08,.48,1.4)*edge+diffuseColor.rgb*.34;
       #include <opaque_fragment>`)
   }
   // Original triangle edges light up on the same registered mesh.
   const line=new T.Mesh(n.geometry,new T.MeshBasicMaterial({color:0x43ddff,transparent:true,opacity:.24,wireframe:true,depthWrite:false,blending:T.AdditiveBlending}))
   line.name='Holo';n.add(line);line.scale.setScalar(1.003)
   let pivot=new T.Group();pivot.add(o);o.position.y=-498.32
   return pivot
 }
 c.earth=(x,y,z,d,rot=0,holo=false)=>{
    let o=take('globe',globe);o.scale.setScalar(d/1000);o.position.set(x,y,z);o.rotation.set(.12,rot,0,'YXZ')
    let l=o.getObjectByName('Holo');l.visible=holo;l.parent.material.color.set(holo?0x058ba8:0xffffff)
    if(l.parent.material.emissive)l.parent.material.emissive.set(holo?0x032939:0x000000)
    return o
 }

 }
 const actor=c.actors[7]
 const silver=new T.PointLight(0xb3e3fe,0,6.75,2)
 scene.add(silver)
 return f=>{
    c.stage('hall',f)
    hall(c,f)
    const army=f>=5160
    silver.position.set(1.89,6.34,1.57)
    silver.intensity=army?2.95:4.8*c.E(4754,4818,f)
    c.sun.target.position.set(0,3,0)
    c.sun.shadow.normalBias=.009
    if(army)c.sun.castShadow=false
    c.fx.vignette=army?.28:c.fx.vignette
    renderer.setRenderTarget(out.target)
    renderer.render(scene,camera)
    out.show(c.fx)
 }
}
