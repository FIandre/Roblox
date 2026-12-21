// Absolute 30fps, camera facing +Z. Screen left is positive world X.
// Limited splines, weapon grips, arcs and masonry use the existing fight.js helpers.
const {sin,cos,PI,atan2,hypot,max,min,abs,sqrt}=Math, TAU=2*PI
const ICE=0x83eaff, PALE=0xddfcff, MINT=0x43ff92, GOLD=0xffbc5a,
      RED=0xff253c, POP=0xb478ff, DUST=0xddb297, IRON=0x72baff
const add=(p,x,y,z)=>[p[0]+x,p[1]+y,p[2]+z]
const plus=(a,b)=>a.map((v,i)=>v+b[i])
const sub=(a,b)=>a.map((v,i)=>v-b[i])
const mul=(a,s)=>a.map(v=>v*s)
const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t)
const sat=x=>min(1,max(0,x))
const u=(a,b,f)=>sat((f-a)/(b-a))
function e(a,b,f){let t=u(a,b,f);return t*t*(3-2*t)}
const hash=i=>{const x=sin(i*487.77+91.13)*23657.88;return x-Math.floor(x)}
const hump=(a,b,d,f)=>e(a,b,f)*(1-e(b,d,f))
const windowed=(f,a,b,k)=>e(a-k,a,f)*(1-e(b,b+k,f))
const lift=(a,b,t,h,side=0)=>add(mix(a,b,t),side*4*t*(1-t),h*4*t*(1-t),0)
const nrm=v=>mul(v,1/max(.000001,hypot(...v)))
// Limited Hermite tangents keep the camera moving through a waypoint without overshoot.
function path(f,...keys){
 let i=0
 while(i+1<keys.length && f>keys[i+1][0])i++
 const a=keys[i],b=keys[i+1]
 if(!b||f<=a[0])return a.slice(1)
 const p=keys[i-1],q=keys[i+2],dt=b[0]-a[0],t=(f-a[0])/dt,t2=t*t
 const slope=(v,w)=>v*w<=0?0:2*v*w/(v+w)
 return a.slice(1).map((v,k)=>{
  const j=k+1,w=b[j],d=(w-v)/dt
  const l=p?slope(d,(v-p[j])/(a[0]-p[0])):0
  const r=q?slope(d,(q[j]-w)/(q[0]-b[0])):0
  return v+(w-v)*t2*(3-2*t)+dt*t*(1-t)*((1-t)*l-t*r)
 })
}
function mist(c,p,t,s=1,col=DUST,amount=.52){
 if(t<0||t>=1)return
 const fade=(1-t*t)*amount
 for(let j=0;j<3;j++){
  const a=2.4*j+.3,r=(.22+1.33*t)*s
  c.cloud(add(p,cos(a)*r,(.13+.6*t)*s,sin(a)*r),s*(.69+1.32*t),fade,col,a+.6*t)
 }
}
function arc(c,p,q,col,width=.058,strength=1){
 const v=sub(q,p),m=hypot(...v)
 if(m<.05)return
 let last=p
 for(let i=1;i<=6;i++){
  const j=i*41+Math.floor(c.f/2),k=i===6?0:min(m*.085,.57)
  const next=add(mix(p,q,i/6),k*sin(j*4.7),k*cos(j*1.3),k*sin(j*.9))
  c.beam(last,next,col,width,strength)
  last=next
 }
}
function rubble(c,p,d,n=9,scale=1){
 if(d<0||d>43)return
 for(let i=0;i<n;i++){
  const t=d/(18+hash(53+i)*25)
  if(t>=1)continue
  const r=scale*(.54+t*5.2)*(.6+hash(i)),a=i*2.4
  const h=scale*(1+hash(15+i)*3.1)
  const pos=add(p,r*cos(a),4*t*(1-t)*h,r*sin(a))
  pos[1]=max(.06,pos[1]*(1-t*t))
  c.prop(i%3?'rock':'stone',pos,scale*(.16+hash(i+9)*.47)*(1-e(.77,1,t)),[a+t*6,a-t*5,t*7])
 }
}
function headDelta(c,id,rot){
 const v=id===1?new c.T.Vector3(0,2.91,0):new c.T.Vector3(.37,2.23,0)
 return v.applyEuler(new c.T.Euler(...rot,'YXZ')).toArray()
}

const pulses=(f,...t)=>t.reduce((a,k)=>a+hump(...k,f),0)
const pulse=(f,t,pre,post)=>hump(t-pre,t,t+post,f)
const arm=(c,side)=>c.actors[0].b[side+' Arm'].localToWorld(c.V(0,-1.45,0)).toArray()
const mid=[0,3.43,2],h1=[.40,11.52,-.47],a1=add(h1,.06,.77,.02),h2=[.1,13.10,-.1],a2=add(h2,-.02,.77,.01)
const pair=[1.22,3.46,1.14],pairA=[-1.19,3.78,1.05]
const hinge=[7.96,3.28,-1.3],turnA=add(hinge,-1.25,.04,0)
const blocks=[2780,2851,2980,3120]
function hit(c,p,t,col,s,flash){
 const d=c.f-t;if(d<0||d>=13)return
 const k=d/13
 c.burst(p,col,2.12*s,k,17)
 if(d<8)c.ring(p,col,s*(.25+3.51*k),(1-k)**3*.58,[1.39,.34,.1])
 if(d<4){c.fx.flash=max(c.fx.flash||0,flash*(1-d/4)**2);c.fx.tint=col}
}
function defense(c,f){
 const swat=pulses(f,[2763,2782,2805]),brace=pulses(f,[2828,2849,2875]),dodge=e(2871,2888,f)-e(2899,2924,f)
 const second=pulse(f,2980,13,22),blast=pulse(f,3031,15,19),block=pulse(f,3121,18,22)
 const jolt=blocks.reduce((q,t)=>q+pulse(f,t+4,4,12),0)
 const lunge=pulse(f,2890,16,25),heel=pulse(f,2880,7,8)-pulse(f,2913,9,9)
 const late=e(3227,3249,f),snap=e(3246,3253,f)
 const [look,nod]=path(f,[2760,-.9,0],[2780,-.42,-.1],[2797,-.03,-.73],[2827,.10,-.84],[2853,-.18,-.34],
 [2868,.87,-.06],[2885,1.08,.10],[2915,-.88,.24],[2955,-.81,.03],[2981,-.32,-.06],[3009,.86,.01],[3029,-.9,.12],
 [3046,-.74,.33],[3077,-.2,-.6],[3103,.12,-.86],[3122,.31,-.16],[3140,.94,-.27],[3163,.73,0],[3183,-.81,.01],[3202,-.28,-.03],[3221,-.1,-.25],[3246,.95,.15],[3254,.6,-.54])
 const lean=.03-.18*swat-.16*brace+.08*blast-.22*jolt+.22*dodge+.14*late-.42*snap
 const stance=.135+.14*brace+.13*jolt+.13*blast+.18*block+.16*late
 c.actor(0,-1.92*dodge,0,2+2.26*dodge+.2*second,PI+.21*look,{
   r:.13+1.58*swat+.71*e(2778,2788,f)*(1-e(2789,2800,f))+2.35*brace+1.70*second+1.51*blast+.4*block+.54*late-.5*snap,
   l:.13+.62*swat+.72*brace+.31*second+1.97*block+1.23*late-.8*snap,
   rs:.09+.12*swat+.15*brace+.55*dodge+.37*blast+.63*snap,ls:.10+.36*dodge+.10*block+.31*blast+.56*snap,
   twist:.23*look+.19*swat+.18*brace-.37*block-.23*blast,look:look*.76,nod,tilt:-.085*look-jolt*.13,lean,roll:.25*lunge-.11*second+.16*block-.06*swat-.16*brace,
   rl:heel*.56+.12*brace,ll:-heel*.52+.13*second,wide:stance
 })
 const d=c.actors[0]
 d.root.position.y+=c.rest+.003
 c.drape(f,2,.45*sin(f*.18)+1.12*dodge,.11+.49*swat+.38*jolt+.34*blast+.28*block+.67*late)
 d.root.updateMatrixWorld(true)
}
function contacts(c){
 const pts=[]
 for(const f of blocks){
   c.f=f;defense(c,f)
   const w=arm(c,f===3120?'Left':'Right')
   pts.push(plus(w,({2780:[.84,0,-.04],2851:[.01,.83,-.10],2980:[.74,.06,-.04],3120:[.08,.88,-.1]})[f]))
 }
 console.log('Guard steel',JSON.stringify(pts))
 return pts
}
// Keyed at the steel, with a second angle for the handle and blade plane.
// Catch points are beyond the crop on both sides. The return is a continuous arc.
function tracks([r0,r1,r2,l3]){
 const h=[
 [2750,13,3.03,-1.9,1.84,.15],[2760,8.8,3.41,-.94,1.56,.13],[2777,r0[0]+1.27,r0[1]-.14,r0[2]-.09,1.39,.13],[2780,...r0,1.26,.15],
 [2783,r0[0]-.37,r0[1]+1.47,r0[2]+.03,.71,.18],[2799,1.22,9.36,.26,-.5,.52],[2816,.52,11.33,-.32,.23,.16],
 [2827,...h1,.04,.02],[2831,.39,11.45,-.48,-.05,.07],[2846,r1[0]-.38,r1[1]+1.52,r1[2]-.18,-3.38,.13],[2851,...r1,-3.65,.31],
 [2855,r1[0]+1.16,r1[1]+.84,r1[2]-.7,-4.43,.29],[2883,5.4,8.18,3.12,-7.21,.53],[2912,3.49,5.46,1.24,-10.56,.57],
 [2928,6.01,3.27,-.5,-11.48,.17],[2940,9.56,3.04,-1.46,-13.64,.23],[2944,9.94,3.51,-1.48,-13.38,.27],
 [2951,8.67,3.49,-1.4,-12.73,.18],[2954,...hinge,-12.54,.05],[2966,7.79,4.36,-2.21,-11.26,.35],[3004,11.4,3.78,-2.83,-12.49,.53],
 [3039,8.8,1.17,-2.45,-14.07,.06],[3046,6.92,1.18,-1.73,-13.79,.14],[3051,6.45,2.15,-1.65,-12.25,.23],
 [3077,3.07,10.84,-.78,-8.14,.51],[3097,.31,13.01,-.22,-6.55,.14],[3103,...h2,-6.25,.08],[3106,.09,12.98,-.1,-6.06,.16],
 [3116,l3[0]+.41,l3[1]+2.38,l3[2]-.17,-4.72,.39],[3120,...l3,-4.65,.41],[3126,-3.04,7.25,-1.64,-4.43,.72],
 [3143,1.08,7.85,-3.1,-2.16,.32],[3161,5.15,3.42,-.48,-.25,.17],[3168,5.46,3.74,-.39,-.53,.04],
 [3189,4.64,3.31,-.42,.58,.28],[3210,4.04,3.97,-.32,1.24,.37],[3226,3,6.36,.15,1.49,.31],[3240,1.64,4.12,.69,1.21,.09],
 [3246,...pair,1.25,.27],[3249,1.10,3.49,1.46,1.33,.53],[3259,3.68,4,.07,2.31,.57],[3270,7,3,-2,4.53,.2]]
 const a=[
 [2794,-8.2,6.31,3.1,-.49,-.2],[2809,-4.4,11.74,1,-.28,-.14],[2821,-1.23,13.04,-.19,-1.11,-.2],
 [2827,...a1,-1.57,-.11],[2831,.45,12.33,-.43,-1.63,-.09],[2841,-.37,9.79,.74,-2.06,-.22],[2857,-5.24,5.66,1.41,-.31,.21],
 [2868,-6.19,4.37,-.54,.58,.11],[2884,.02,3.09,.29,4.75,.38],[2904,3.55,3.45,-1.45,9.12,-.19],
 [2939,6,3.46,-1.17,14.28,.1],[2954,...turnA,15.69,0],[2958,6.22,3.41,-1.08,15.25,.04],
 [2976,r2[0]+.92,r2[1]+.22,r2[2]-.13,12.99,.15],[2980,...r2,12.58,.09],
 [2986,r2[0]-1.6,r2[1]+1.37,r2[2]-1.62,11.87,.14],[2996,-2.12,5.46,-1.24,9.13,.36],[3014,-9.02,3.75,-1.83,6.45,.14],
 [3024,-10.23,3.3,-1.9,6.27,.21],[3076,-7.13,4.05,-1,6.56,.28],[3093,-2.65,12.71,.26,6.19,-.04],[3099,-.45,14.24,-.05,5.22,-.09],[3103,...a2,4.71,-.06],
 [3106,.13,13.87,-.1,4.57,.03],[3120,-3.12,6.91,.33,3.37,.17],[3132,-4.82,3.82,1.36,2.65,.17],[3143,-3.87,5.75,2.03,.27,.42],
 [3165,-5.17,3.64,-.50,-.25,.04],[3172,-5.41,3.67,-.53,-.61,.13],[3189,-4.68,3.27,-.43,-.76,.24],[3210,-4.03,3.95,-.33,-1.17,.08],
 [3226,-3.07,6.58,.25,-1.8,.15],[3240,-1.53,4.57,.63,-1.46,.13],[3246,...pairA,-1.49,.25],[3249,-1.19,3.76,1.53,-1.5,.4],[3259,-4.32,4.46,.16,-1.08,.14],[3270,-7.35,3.1,-2,-.22,.08]]
 return (f,id)=>{let [x,y,z,r,yaw]=path(f,...(id===1?h:a));return {p:[x,y,z],rot:[.06*sin(f*.19),yaw,r]}}
}

function lens(c,f,h,a){
 const flight=(p,off,degrees,roll=0)=>c.cam(plus(p,off),p,degrees,roll)
 const on=(n,duration)=>e(n,n+duration,f)
 if(f<=2851){
   const lead=path(f,[2760,5.9,3.48,-7.84],[2778,.46,3.07,-7.05],[2798,2.5,5.82,-8.47],[2828,-.65,11.28,-7.83],[2851,-3.55,4.35,-7.35])
   const q=mix(h,mid,.13*(1-on(2781,18))+.30*on(2836,15))
   const t=add(q,-.57*pulse(f,2827,18,14),.4*pulse(f,2827,16,10),0)
   c.cam(lead,t,61-9*pulse(f,2827,21,17)+6*on(2832,18),-.08+.22*pulse(f,2806,24,20)-.12*on(2834,17))
 }else if(f<2912){
   const q=mix(mix(h,mid,on(2851,10)),a,on(2858,12))
   const t=mix(q,mid,.17*pulse(f,2885,10,13))
   c.cam(path(f,[2851,-3.55,4.35,-7.35],[2869,-5.1,4.07,-8.41],[2886,-1.32,3.29,-8.76],[2912,7.43,3.58,-6.62]),t,67-11*on(2890,22),-.2+.28*on(2851,39))
 }else if(f<=2954){
   const t=mix(h,hinge,.17+.31*on(2930,10))
   c.cam(path(f,[2912,3.28,6.25,-5.4],[2941,7.62,3.4,-7.86],[2954,8.15,2.85,-7.68]),add(t,-.21*on(2941,10),.21,0),56-5*on(2940,14),-.1+.13*on(2912,30))
 }else if(f<3015){
   let track=mix(a,mid,.34*pulse(f,2980,17,15))
   c.cam(path(f,[2954,8.15,2.85,-7.68],[2980,4.46,4.61,-7.13],[2998,-3.4,4.55,-8.22],[3014,-6.55,3.51,-7.45]),add(track,.66-.83*on(2954,11)+.79*on(2998,14),0,0),51+9*on(2955,20),.03+.10*sin((f-2954)*.12))
 }else if(f<3046){
   const v=on(3028,18)
   c.cam([5.86+1.1*v,3.59-2.34*v,-4.49-2.29*v],[.6+6.13*v,3.83-2.48*v,1.46-3.09*v],49+17*v,.03-.15*v)
 }else if(f<=3120){
   const k=on(3046,57),down=on(3106,14)
   const target=add(h,-.22-.55*pulse(f,3103,18,12),.44*pulse(f,3103,12,8),0)
   c.cam(path(f,[3046,6.96,1.25,-6.78],[3077,5.8,6.42,-9.28],[3103,1.32,13.9,-8.28],[3120,-3.41,6.31,-6.24]),mix(target,mid,.21*down),64-18*k+17*down,-.12+.31*k-.32*down)
 }else if(f<3160){
   let v=on(3120,27)
   c.cam(path(f,[3120,-3.41,6.31,-6.24],[3144,1.48,8.6,-10.8],[3159,.14,6.64,-11.84]),mix(l3g(c),mix(mix(h,a,.5),mid,.33*v),v),63+32*v,-.13+.17*v)
 }else if(f<3210){
   const z=on(3160,50)
   c.cam([ .14*(1-z),6.64-3.94*z,-11.84+.41*z],[0,3.59,1.42],95-8*z,.04*(1-z))
 }else if(f<3257){
   const t=on(3210,37),theta=-.56*pulse(f,3226,16,20)+2.55*on(3247,10),radius=11.43-2.78*on(3210,35)+1.73*on(3246,10)
   c.cam([-radius*sin(theta),2.70+4.62*sin(PI*t)+.71*on(3237,10)+4.56*on(3246,10),1.42-radius*cos(theta)],
    [0,3.59+1.56*sin(PI*t)+.55*on(3246,10),1.42+.86*t+2.35*on(3249,7)],87-35*t+14*on(3246,10),.14*sin(PI*t))
 }
}
const l3g=c=>mix(arm(c,'Left'),mid,.17)
function animateWeapons(c,f,track,guards){
 const h=track(f,1),a=track(f,2)
 for(const [id,q,col] of [[1,h,ICE],[2,a,GOLD]]){
   const hammer=id===1
   if(!hammer&&(f<2794||f>3017&&f<3076))continue
   if(hammer&&f>2967&&f<3038)continue
   const {p,rot}=q,grip=sub(p,headDelta(c,id,rot))
   const obj=c.weapon(hammer?'hammer':'axe',grip,rot)
   const bright=e(3165,3176,f)*(1-e(3246,3258,f))
   let tail=p
   const fly=hammer?f<=2940||f>=3046&&f<=3161:f<2851||f>=2868&&f<=3014||f>=3076&&f<3165
   if(fly||f>3189){
     for(let i=1;i<=6;i++){
       const prev=track(f-i*.69,id).p,d=hypot(...sub(tail,prev))
       if(d>.023&&d<1.8)c.beam(tail,prev,col,.064-i*.007,.46-i*.064)
       tail=prev
     }
   }
   if(bright>0){
     const phase=f*.68
     const side=hammer?1:-1
     arc(c,p,grip,ICE,.035,.93*bright)
     arc(c,grip,add(grip,side*2.95,.45*cos(phase),-.42),ICE,.039,.71*bright)
     c.shine(grip,ICE,1.13,.36*bright)
     if(f>3183)arc(c,p,add(p,side*(1.35+.5*sin(phase)),1.03*cos(phase*.55),.21),ICE,.033,.86*bright)
   }
   c.shine(p,bright>.1?ICE:col,1.05+.38*bright,.15+.38*bright)
 }
 for(let i=0;i<guards.length;i++)hit(c,guards[i],blocks[i],ICE,1.08,.056)
 for(const [t,pt] of [[2827,h1],[2954,hinge],[3103,h2]]){
   const mark=t===2954?add(pt,-.84,.02,0):add(pt,0,.42,0)
   hit(c,mark,t,GOLD,.92,.06)
   const age=f-t
   if(age>=0&&age<12)c.burst(mark,PALE,3.85,age/12,11)
 }
 const recall=pulse(f,2912,7,8)+pulse(f,3143,10,10)
 if(recall>0){c.shine(h.p,ICE,2.48,recall*.64);if(f>3120)c.shine(a.p,GOLD,2.12,recall*.53)}
 if(f>=3015&&f<=3048){
    const hand=c.hand(0,'R'),power=e(3015,3029,f)*(1-e(3032,3041,f))
    c.shine(hand,MINT,2.02,power)
    if(f>=3030){
      const to=[12.48,2.47,-3.67],t=u(3030,3046,f)
      const head=mix(hand,to,t),rear=mix(hand,to,u(3036,3048,f))
      c.beam(rear,head,MINT,.22,.85);c.shine(head,MINT,2.35,.77)
      c.ring(head,MINT,.46+.39*t,.42,[1.55,1.14,.13])
    }
 }
 if(f>=3210&&f<3246){
   const k=u(3210,3246,f)
   for(const side of [-1,1])mist(c,[side*5.7,.25,-1.3],k,1.4,DUST,.44)
   if(f>=3230)c.ring([0,.14,2],ICE,6*(1-k)+1.26,k*.33)
 }
 lens(c,f,h.p,a.p)
}

// Fracture the three imported M2 estates by their original face clusters.
// The displacement is local to each timed breach. The surrounding building stays up.
const events=[3268,3288,3305],zAt=f=>2+36.5*u(3248,3321,f)
function estates(c){
 const {T,V}=c,mesh=c.originals.M2.clone()
 mesh.updateMatrixWorld(true)
 mesh.traverse(o=>{
   if(!o.isMesh)return
   const g=o.geometry=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone()
   const attr=g.attributes.position,ids=new Float32Array(attr.count*3),q=V(),p=V(),r=V()
   for(let i=0;i<attr.count;i+=3){
     q.fromBufferAttribute(attr,i).add(p.fromBufferAttribute(attr,i+1)).add(r.fromBufferAttribute(attr,i+2)).multiplyScalar(1/3).applyMatrix4(o.matrixWorld)
     q.set(Math.floor(q.x*1.12)+.5,Math.floor(q.y)+.5,Math.floor(q.z*.79)+.5)
     for(let j=0;j<3;j++)q.toArray(ids,(i+j)*3)
   }
   g.setAttribute('sector',new T.BufferAttribute(ids,3))
   o.frustumCulled=false;o.castShadow=false;o.receiveShadow=false
 })
 return events.map((at,i)=>{
   const house=mesh.clone(),age={value:-1}
   house.position.set([.8,-1.6,1.56][i],-1.5*[.89,.84,.96][i],zAt(at)+3.36)
   house.rotation.y=PI+[-.05,.05,-.12][i]
   house.scale.set([.85,.71,.84][i],[.89,.84,.96][i],.49)
   c.scene.add(house)
   house.traverse(o=>{
     if(!o.isMesh)return
     const mat=o.material=o.material.clone()
     mat.color.setScalar(o.geometry.attributes.position.count<150?.044:i===0?.45:.54);mat.side=T.DoubleSide
     mat.onBeforeCompile=s=>{
       s.uniforms.rupture=age
       s.vertexShader='attribute vec3 sector; uniform float rupture;\n'+s.vertexShader.replace('#include <project_vertex>',`
       vec4 mvPosition=modelMatrix*vec4(transformed,1.);
       vec3 cell=vec3(${house.position.x.toFixed(3)}-sector.x*${(house.scale.x/1.12).toFixed(3)},sector.y*${house.scale.y.toFixed(3)}-4.4,sector.z);
       float seed=fract(sin(dot(sector,vec3(25.,56.,21.)))*2863.);
       float dist=length(cell.xy*vec2(1.,.79));
       float t=max(0.,rupture-dist*.85-.28*(6.-cell.z)-seed*1.8);
       if(t>0. && dist<5.1+seed*1.9){
         vec2 push=normalize(cell.xy+vec2(.03,.05));
         float power=(.50+seed*.49)*min(1.,(7.2-dist)*.71);
         mvPosition.xy+=push*power*t;
         mvPosition.z+=power*t*(.20+seed*.43);
         mvPosition.y+=.16*t-.019*t*t;
       }
       mvPosition=viewMatrix*mvPosition;
       gl_Position=projectionMatrix*mvPosition;`)
     }
     mat.customProgramCacheKey=()=> 'breach'+i
   })
   house.updateMatrixWorld(true)
   const ray=new T.Raycaster(V(0,4.2,zAt(at)-8),V(0,0,1))
   const hit=ray.intersectObject(house,true)[0]
   if(hit)house.position.z+=zAt(at)-hit.point.z
   console.log('M2',at,house.position.toArray(),hit?.point.toArray())
   return {age,house}
 })
}
function breach(c,f){
 const d=f-3246,phase=u(3248,3321,f),sink=e(3305,3321,f),skid=1-(1-u(3321,3348,f))**2
 const z=zAt(f)+4.42*skid
 const centre=[.56*sin(phase*TAU),3.60+1.54*sin(phase*PI)-2.56*sink+.38*pulse(f,3325,4,6),z]
 if(f>=3250){
   const impulse=e(3249,3266,f)
   c.actor(0,...centre,PI+.35*sin(phase*6),{
      r:.55+.75*impulse-1.79*phase,l:.83+.46*impulse-1.57*phase,
      rs:.68-.34*phase,ls:.67-.24*phase,
      rl:.83*sin(phase*7)*(1-sink),ll:-.76*sin(phase*7)*(1-sink),
      wide:.22,pitch:-1.48*impulse+.16*sin(phase*9)*(1-sink),
      turn:.35*sin(phase*9),lean:-.24*(1-sink),nod:.22+.2*sink
   })
   const doom=c.doom
   const target=doom.b.Torso.localToWorld(c.V(0,1.36,0))
   doom.root.position.add(c.V(...centre).sub(target))
   c.drape(f,z,1-skid,.53*(1-skid))
   doom.root.updateMatrixWorld(true)
 }
 if(d<18){
   hit(c,pair,3246,PALE,1.1,.061);hit(c,pairA,3246,PALE,1.1,.061)
   const q=d/18
   for(const side of [-1,1]){
     const p=side===1?pair:pairA
     for(let n=0;n<4;n++){
       const angle=(n+.6)*PI/4
       arc(c,p,add(p,side*7*q*sin(angle),6*q*cos(angle),3.2*q),ICE,.064*(1-q),1.2*(1-q))
     }
   }
   c.ring([0,3.42,1.87],ICE,.37+9.3*q,.81*(1-q),[1.57,0,0])
   c.fx.flash=max(c.fx.flash||0,.35*pulse(f,3249,3,6));c.fx.tint=PALE
 }
 if(f>=3256&&f<3286){
   const wave=(f-3256)/30
   c.ring([0,.19,2],PALE,.58+25*wave,.86*(1-wave))
   c.ring([0,.13,2],ICE,.17+21*wave,.63*(1-wave))
   for(let n=0;n<11;n++){
     const a=n*2.399
     c.cloud([cos(a)*14*wave,.18+.67*wave,2+sin(a)*14*wave],1+3*wave,.78*(1-wave),0xcaf6ff,a)
   }
 }
 for(const [i,t] of events.entries()){
   const dt=f-t
   if(dt<0||dt>=43)continue
   const strike=[.56*sin(TAU*u(3248,3321,t)),3.6+1.54*sin(PI*u(3248,3321,t)),zAt(t)]
   rubble(c,strike,dt,19,1.25)
   hit(c,strike,t,GOLD,1.07,.048)
   for(let n=0;n<7;n++){
     const a=n*2.4+i,tt=dt/42,r=1.9+8.35*tt
     c.cloud(add(strike,cos(a)*r,sin(a)*r*.78,.31*dt),1.67+tt*6.7,.86*(1-tt),0xe8c5a7,a+.02*dt)
   }
 }
 if(f>=3257&&f<3305){
   const v=e(3257,3304,f)
   c.cam([1.7-3.06*v,4.1+1.07*v,z-9.63-1.05*sin(PI*v)],add(centre,0,.2,2.32),72-5*v,-.11+.2*v)
 }else if(f>=3305){
   const v=e(3310,3333,f),settle=e(3320,3359,f)
   c.cam([-1.36-7.65*v+3.47*settle,5.17-3.76*v,z-9.63+7.11*v+2.7*settle],add(centre,0,.25-.15*v,2.32-1.69*settle-1.65*pulse(f,3323,12,13)),67-7*v,.09-.09*v)
 }
 if(f>=3321){
   const dt=f-3321,s=e(3330,3360,f)
   hit(c,[.1,.32,38.5],3321,GOLD,1.14,.11)
   rubble(c,[0,.06,38.5],dt,23,1.34)
   mist(c,[0,.17,38.5],dt/54,5.46,0xe6c7a6,.82)
   for(let i=0;i<6;i++){
     const turbulent=dt/39,j=i*2.4
     c.cloud([-.67-i*.21-turbulent*3.6,.42+.24*i+turbulent,38.45+i*.8+sin(j)*1.84],.92+dt*.22,.79*e(3320+i*2,3329+i*2,f),0xf1d4b3,j+turbulent*.56)
   }
   c.scene.fog.density=.012+.195*s
   c.scene.fog.color.set(0xf4eada)
   c.fx.tint=0xfff2e5;c.fx.flash=max(c.fx.flash||0,.85*s)
 }
}

export function strike(c){
 const guards=contacts(c),track=tracks(guards)
 const walls=estates(c)
 const impacts=[2780,2827,2851,2954,2980,3030,3103,3120,3246,3268,3288,3305,3321]
 return f=>{
    c.scene.fog.density=.0085;c.scene.fog.color.set(0xffdcc1)
    walls.forEach((w,i)=>{w.age.value=f-events[i]+2;w.house.visible=f<events[i]+19})
    if(f<=3249)defense(c,f)
    if(f<=3256)animateWeapons(c,f,track,guards)
    if(f>=3246)breach(c,f)
    const kick=impacts.reduce((s,t)=>s+(f>=t&&f<t+10?(1-(f-t)/10)**2*(t===3246?2:1):0),0)
    c.camera.rotateZ(.013*kick*sin(f*2.78))
    c.camera.translateY(.082*kick*cos(f*1.73));c.fx.blur=.34*kick
    c.sun.target.position.set(0,1,c.actors[0].root.position.z)
    c.sun.position.set(-19,23,12+c.actors[0].root.position.z)
 }
}
