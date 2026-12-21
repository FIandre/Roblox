import * as T from 'three'
import {charges} from './energy.js'
import {pool,E,U,L,A} from './resources.js'
import {V,box,load,originals,size} from './library.js'
import {consoleView} from './holo.js'
import {mountCourt} from './room.js'
import {keys} from './curves.js'
import {suppliedDoom} from './doom.js'
const S=(a,b,f)=>{let u=Math.min(1,Math.max(0,(f-a)/(b-a)));return u*u*(3-2*u)}
export async function setup(opts){
 const {c}=await consoleView(opts),{b:blue,beast}=await mountCourt(c,opts),{renderer:r,scene,camera}=c
 const doom=await suppliedDoom()
 doom.root.position.set(0,0,2);doom.root.rotation.y=Math.PI;scene.add(doom.root)
 doom.root.updateMatrixWorld(true)
 const paving=scene.children.filter(o=>o.name==='floor')
 const stone=new T.Raycaster(V(0,4,2),V(0,-1,0),.01,10).intersectObjects(paving,true)[0]
 if(stone)doom.root.position.y+=stone.point.y-box(doom.root).min.y
 const rim=new T.DirectionalLight(0xffe5a0,1.22)
 rim.position.set(9,13,-9);scene.add(rim)
 const lift=new T.PointLight(0xc2d7ff,6.4,5.8,2)
 lift.position.set(-3.6,5.72,-13.88);scene.add(lift)
 const {body,b}=c.reed
 c.key.intensity=3.79

 for(const name of ['S19','hammer','axe','beam'])await load(name)
 const lamp=new T.PointLight(0x35ffd0,0,7,2);scene.add(lamp)
 const pulse=new T.PointLight(0x4df6ff,0,9,2);scene.add(pulse)
 const d={...pool(scene),key:lamp,originals};charges(d)
 const {beam,shine,cloud,ring,burst,prop}=d
 const cameraTo=(a,t,l,roll=0)=>{
  camera.position.fromArray(a);camera.fov=l;camera.lookAt(...t);camera.rotateZ(roll);camera.updateProjectionMatrix()
 }
 const {sin,cos,PI}=Math
 const rig=c.reed,port=scene.children.find(o=>o.name==='port'),cable=scene.children.find(o=>o.name==='cable')
 const cap=port.getObjectByName('coupler')
 const cablePose=(q)=>{
    const edge=V(1.058+.195*q,1.6791083-1.05*q,-11.65+.165*q).addScaledVector(V(cos(-.95*q),sin(-.95*q),0),.136)
    const end=V(1.91,2.0926083,-12.39),delta=end.clone().sub(edge),axis=V(.44,.02,-.28)
    const scale=delta.length()/axis.length()
    cable.scale.set(scale,.97-.64*q,scale);cable.quaternion.setFromUnitVectors(axis.normalize(),delta.normalize())
    cable.position.copy(edge).sub(V(-.22,1.62,.14).multiply(cable.scale).applyQuaternion(cable.quaternion))
    cap.position.set(.086+.065*q,-.0545-.35*q,.055*q);cap.rotation.z=-.95*q
    return edge
 }
 console.log('BEAST PIVOTS',JSON.stringify(Object.fromEntries(Object.entries(blue).map(([k,o])=>[k,o.position.toArray()]))))
 const signal=(f)=>{
   const [lean,turn,face,nod,tilt,left,right]=keys([
    [3799,.062,.018,.014,.013,-.031,1.81,1.499],
    [3810,.059,.063,.212,.192,.008,1.84,1.515],
    [3820,.139,.118,.348,.334,-.05,1.403,1.496],
    [3826,.11,.105,.31,.267,-.01,1.422,1.47],
    [3834,.09,.073,.16,.112,-.013,1.44,1.49],
    [3849,.034,.067,.003,.018,-.037,1.55,1.47],
    [3858,.03,.053,.016,-.021,.003,1.54,1.45],
    [3871,.065,.056,.028,.048,.028,1.473,1.44],
    [3886,.057,.04,.02,.003,.02,1.471,1.46],
    [3894,.093,.02,.27,.16,-.055,1.464,1.47],
    [3911,.157,.115,.57,.39,-.17,1.569,1.41],
    [3928,.17,.119,.699,.414,-.091,1.624,1.41],
    [3941,.147,.12,.41,.29,-.095,1.59,1.457],
    [3951,.048,.082,.128,-.007,-.018,1.52,1.461],
    [3962,.011,.059,.099,-.05,.018,1.571,1.492],
    [4021,.019,.04,.12,-.014,.027,1.569,1.458],
    [4260,.071,.069,.136,.056,.011,1.62,1.513],
    [4269,.038,.015,.296,.15,-.009,2.213,1.522],
    [4275,-.015,.07,.321,.18,.032,2.448,1.486],
    [4280,.149,.176,.312,.38,-.067,1.345,1.452],
    [4284,.132,.14,.214,.299,-.021,1.39,1.47],
    [4292,.105,.091,-.072,-.124,.012,1.42,1.536],
    [4306,.064,-.12,-.323,-.38,.03,1.39,1.516]
   ],f)
   body.rotation.set(lean,turn,.012*sin(f*.127),'YXZ')
   b.Head.rotation.set(nod-lean,face-turn,tilt,'YXZ')
   b['Right Arm'].rotation.set(-right-lean,-.045-turn,-.114,'YXZ')
   const arm=b['Left Arm']
   const contact=(E(3808,3820,f)-E(3832,3848,f))+E(4275,4280,f)
   function place(a){arm.rotation.set(-a-lean,-.121-turn,.107,'YXZ');rig.root.updateMatrixWorld(true);return arm.localToWorld(V(.0,-1.497,-.49))}
   if(contact>0){
     let min=.93,max=1.84
     for(let j=0;j<13;j++){
       const m=(min+max)*.5
       if(boxAfter(m)<2.455)min=m;else max=m
     }
     function boxAfter(m){place(m);return box(arm).min.y}
     place(L(left,max,contact))
   }else place(left)
   const tip=arm.localToWorld(V(.0,-1.488,-.395))
   const red=E(3887,3891,f)-E(3940,3947,f),green=E(3940,3947,f)
   const hue=red>.47?0xff1726:green>.32?0x27ff95:0x4cdfff
   pulse.color.set(hue);pulse.position.set(-1.66,3.78,-13.78)
   pulse.intensity=(f>3887&&f<3964?6.49+red*(2+2*sin(f*.58)):1.9)+green*2.93
   if(contact>.8){
      const w=f>4200?f-4280:f-3820
      if(w>=0){
        shine(tip.toArray(),hue,1.2+.72*green,.31+.6*(1-E(0,9,w)))
        burst(tip.toArray(),hue,1.33,(w/13),13)
        ring(tip.toArray(),hue,.054+w*.116,.62*(1-E(0,12,w)))
      }
   }
   return tip.toArray()
 }
 return {draw(f){
   d.reset();d.best=0;lamp.intensity=0
   const tip=signal(f)
   beast.visible=f<4108
   const loose=1-E(4066,4086,f)
   const fitting=cablePose(loose)
   scene.fog.density=.011;c.fx.blur=0;c.fx.flash=0;c.fx.bloom=.156;c.fx.tint=0xffffff
   if(f<3900){
     const h=E(3800,3821,f)-E(3824,3858,f)
     const u=E(3832,3896,f)
     cameraTo([-.55-.57*u,4.9+.39*h,-8.27-.68*u],[-1.706+.59*h,3.82-.42*h+.35*u,-15.34+.58*h],51-6*u)
     if(f===3820)console.log('PALM',tip,box(b['Left Arm']).min.y)
   }else if(f<3922){
     const t=E(3900,3923,f)
     cameraTo([3.78-.66*t,2.9-.61*t,-7.63-.49*t],[1.26,1.696-.264*t,-11.55],40-.85*t,.045)
     burst([.995,1.88,-11.46],0xffb846,1.61,((f-3900)%13)/13,22)
     shine([1.05,1.95,-11.35],0xff1424,1.45,.61+.36*sin(f*.78))
     shine(fitting.toArray(),0xff5311,.58,.52)
   }else if(f<3964){
     const t=E(3920,3965,f)
     cameraTo([-.94-1.76*t,4.68-.18*t,-11.43+.41*t],[-1.64-.14*t,4.27+.079*t,-15.61],38-2.7*t,-.019)
   }else{
     encounter(f,fitting)
   }
   r.setRenderTarget(c.pass.target);r.render(scene,camera);c.pass.show(c.fx)
 }}
 function encounter(f,fitting){
   const propAt=(name,center,scale,angle,grip)=>{
     let g=prop(name,center,scale,angle)
     g.position.sub(V(...grip).multiplyScalar(scale).applyQuaternion(g.quaternion))
     return g
   }
   const green=0x32ff8a,ice=0x60cdff,ruby=0xff1035
   const aura=(point,i,t)=>{
     const u=(f-t)/20
     if(u<0||u>1)return
     burst(point,0xcd9aff,2.76,u,17)
     shine(point,0x941aff,4.1,.54*(1-u))
     for(let j=0;j<3;j++)cloud([point[0]+sin(j*2.13+u)*.85,point[1]+u*1.54,point[2]+cos(2.13*j+u)*.8],1.6+u*2,1-u,0x912af6,j+u)
   }
   const {body:chest,b:j,root}=doom
   const reach=E(4011,4032,f),raise=E(4033,4041,f),brace=E(4109,4146,f)
   const recoil=E(4248,4254,f)
   const fz=E(3961,4018,f),pace=sin((f-3969)*PI/17)*(1-E(4002,4016,f))
   const move=f<4018?pace:0
   root.position.set(.4-.4*fz,.017+.181*Math.abs(move),2+5.06*(1-fz)+2.1*recoil)
   root.rotation.set(0,PI+.088*move+.142*reach-.39*brace+.63*E(4200,4247,f),0)
   chest.rotation.set(.072-.29*raise+.36*brace-.58*recoil,-.104*move+.29*E(4201,4241,f),-.113*brace,'YXZ')
   j.Head.rotation.set(.046-.42*raise+.268*brace+.253*E(4190,4215,f)-.68*E(4221,4242,f),-.174+.124*move+.354*brace-.94*E(4201,4235,f),-.061,'YXZ')
   for(let s of [-1,1]){
     const limb=s<0?'Right':'Left'
     j[limb+' Leg'].rotation.x=-s*.441*move
     j[limb+' Arm'].rotation.set(s*.413*move-(.112+1.25*reach+1.13*raise-.54*brace)-s*.12*brace,-s*.465*reach+s*.426*raise,s*(.112-.471*reach+.63*raise-.49*brace),'YXZ')
   }
   root.updateMatrixWorld(true)
   const hand=s=>j[s+' Arm'].localToWorld(V(0,-1.62,.03)).toArray()
   const l=hand('Left'),rr=hand('Right'),mid=A(l,rr,.5)
   const glow=E(3975,4035,f)*(1-E(4044,4056,f))
   if(f<4050){
     const loc=mid.map((v,i)=>v+[0,.14,-.21][i])
     for(const p of [l,rr])shine(p,green,1.26,.42+glow*.48)
     if(f>4015){
        shine(loc,green,1+2.93*glow,.79*glow)
        beam(l,rr,green,.084,glow)
        for(let k=0;k<3;k++)ring(loc,green,1.11*glow,.29*glow,[1.57+sin(f*.13+k),cos(k+f*.14),0])
     }
     for(let i=0;i<9;i++)cloud([i*1.86-6.95+1.82*fz,1.52+(i%3),5+(i%3)*1.8-4.14*(1-fz)],8.9,.37-.16*fz,0xe7c1a5,.6*i+fz*.57)
     if(f<3999){
       const p=E(3964,3998,f)
       cameraTo([-2.995-1.54*p,4.76-.46*p,-18.78+6.54*p],[-.67+.7*p,3.96+.22*p,root.position.z],34-14.5*p,.024-.023*p)
     }else{
       const u=E(3999,4036,f),v=E(4031,4050,f)
       cameraTo([-.98+3.45*u+4.54*v,4.63-2.56*u-.39*v,-2.44-2.84*u-1.29*v],[0,4.31-1.12*u+2.31*v,1.87],34+19*u+13*v,-.084*u)
       if(f>=4029){
         const inwards=E(4028,4040,f)
         for(let [s,p] of [[-1,l],[1,rr]]){
           propAt('beam',[p[0]+s*(.22+6.9*(1-inwards)),p[1]-.118,p[2]+.19],.914,[.19,s*.18,s*(1.51-.63*inwards)],[0,2.219,0])
           burst(p,0xffb944,1.97,(f-4040)/10,19)
         }
         const up=E(4039,4046,f)
         beam(loc,A(loc,[1,62,-4],up),green,.566*up,1.32)
         c.fx.flash=.26*(E(4039,4042,f)-E(4042,4049,f));c.fx.tint=green
       }
     }
     return
   }
   if(f<4108){
     // Drive the reach from the actual live coupler position. Keep the bolt and wire separate.
     const down=E(4050,4065,f),u=E(4065,4086,f),release=E(4090,4109,f)
     const reach=E(4053,4067,f)-.55*release
     const y=.88+1.43*(1-down)+.105*u
     beast.position.set(3.765+(1-down)*3.81+.094*u+.63*release,y-1.976,-10.315-.079*down)
     beast.rotation.set(0,-PI*.5,0,'YXZ')
     blue.Torso.rotation.set(.57+.57*down-.094*u,0,-.023,'YXZ')
     blue.Head.rotation.set(-.289-.711*down-.183*release,-.269+.028*u,.079,'YXZ')
     for(const s of [-1,1])blue[s===-1?'Right Leg':'Left Leg'].rotation.set(.36+(1.037+.127*s)*down,0,s*.07)
     blue['Left Arm'].rotation.set(-.38-.86*down,.19,.191,'YXZ')
     const arm=blue['Right Arm']
     beast.updateMatrixWorld(true)
     let destination=fitting.clone().add(V(.15,-.045,.077))
     const shoulder=arm.getWorldPosition(V())
     destination.lerp(shoulder.clone().add(V(1,-1.21,.028)),1-reach)
     const axis=arm.parent.worldToLocal(destination.clone()).sub(arm.position).normalize()
     arm.quaternion.setFromUnitVectors(V(0,-1,0),axis)
     arm.updateMatrixWorld(true)
     if([4065,4076,4086].includes(f))console.log('REACH',f,'shoulder',shoulder.toArray(),'gap',shoulder.distanceTo(fitting),'fitting',fitting.toArray(),'arm',box(arm).min.toArray(),box(arm).max.toArray())
     pulse.color.set(u<1?ruby:green);pulse.position.set(.79,2.51,-10.64);pulse.intensity=1.6+1.52*u
     shine([1.04,1.84,-11.4],u<1?ruby:green,.743+.2*u,.38)
     if(f<4083)burst([1,1.85,-11.53],0xffae41,1.32,(f%16)/15,8)
     burst([1.18,1.85,-11.38],green,1.41,(f-4086)/17,18)
     if(f<4068){
       cameraTo([3.76-1.83*down,2.07-.92*down,-4.21-.74*down],[6.49-3.96*down,2.59-1.2*down,-10.47],56-.5*down,.021-.108*down)
       cloud([6.36,1.15,-10.11],3.7,.57*down,0xffdbb4,down)
     }else{
       let t=E(4067,4092,f)
       cameraTo([.87-.26*t,1.25+1.11*t,-7.01-.45*t],[1.57-.027*t,1.23+.54*t,-11.233],47-9*t,-.048+.057*t)
     }
     return
   }
   if(f<4260){
     const light=E(4139,4144,f)-E(4198,4201,f)
     const buildup=E(4158,4210,f)
     const converge=E(4222,4249,f)
     const hit=E(4248,4251,f)
     const target=[.08,3.99,1.59]
     aura([-2.81,3.51,-.76],0,4114);aura([1.79,3.9,3.51],0,4132)
     if(f<4144)shine([.09,4.4,2.93],0xbc58ff,4.6,.44)
     if(light>0){
       beam([-13,4.9,-16],mid,ruby,.19,light)
       burst(mid,0xffb46e,2.19,(f%11)/11,24)
       shine(mid,ruby,3.76,.66*light)
       ring(mid,ruby,.43+.82*((f%13)/13),.34,[1.34,.33,0])
     }
     const ka=keys([
       [4147,7.25,8.76,1.11],[4186,4.62,10.03,1.92],[4214,4.48,9.58,2.63],[4236,1.94,6.64,2.25],[4249,.813,4.22,1.97],[4260,.28,3.65,1.85]
     ],f)
     const kh=keys([
       [4196,-8.01,1.96,4.35],[4220,-3.797,2.87,2.28],[4235,-2.02,3.72,1.22],[4249,-.893,3.98,1.98],[4260,-.42,4.33,2.02]
     ],f)
     if(f>=4158){
       propAt('axe',ka,.827,[.27,.53,-.85+3.43*converge],[0,4.55,0])
       shine(ka,ice,2.83,.25+.45*buildup)
       const spark=(p,q,i)=>{
         let prev=p
         for(let n=1;n<=12;n++){
           let k=n/12,v=A(p,q,k),a=sin(k*PI)*.68
           v[0]+=a*sin(Math.floor(f*.5)*15+n*3.5+i)
           v[2]+=a*cos(f*1.9+n*2.4+i)
           beam(prev,v,ice,.026+.024*sin(n*.12),1.64)
           prev=v
         }
       }
       for(let k=0;k<3;k++)spark(ka,[ka[0]-3+k*2.7,22,ka[2]-3+k],k)
       if(f>=4197){
         propAt('hammer',kh,.696,[.16,.073,1.43+5.1*(1-converge)],[0,4.23,0])
         shine(kh,ice,2.25,.37+.18*converge)
         spark(kh,[kh[0]-2,kh[1]+3,kh[2]+2],2)
       }
     }
     const [x,y,z,tx,ty,tz,h,roll]=keys([
       [4108,-4.43,4.13,-5.8,-.76,3.98,.68,57,-.084],
       [4114,-4.07,3.95,-6.43,-1.37,3.62,.88,55,-.079],
       [4133,5.6,4.84,-5.12,.713,3.94,2.1,55,.116],
       [4148,5.713,4.11,-4.316,.2,4.26,1.71,49,.052],
       [4164,3.816,2.114,-5.52,1.25,5.234,1.91,63,-.094],
       [4185,1.687,4.73,-5.316,3.606,9.206,1.57,46,-.117],
       [4201,-1.315,5.124,-8.275,1.203,6.143,2,61,-.01],
       [4215,-2.46,3.51,-10.541,-.544,5.43,2.34,74,.11],
       [4236,-3.12,4.37,-7.66,-.064,4.34,1.93,57,.041],
       [4249,-1.197,3.94,-5.324,.1,4.073,1.83,46,-.033],
       [4259,1.3,3.5,-4.213,0,4.11,2,52,.064]
     ],f)
     cameraTo([x,y,z],[tx,ty,tz],h,roll)
     c.fx.blur=.157*(E(4111,4124,f)-E(4124,4133,f))+.05*converge
     c.fx.flash=hit;c.fx.bloom=.22
     if(f>=4249){
       for(const p of [ka,kh])burst(p,ice,5,(f-4249)/13,37)
       ring(target,ice,(f-4248)*.93,1.1,[1.21,.021,0])
       shine(target,0xc8eeff,3+14*hit,.92)
     }
     return
   }
   if(f<4297){
     const u=E(4264,4281,f),v=E(4283,4297,f)
     c.fx.flash=1-E(4260,4269,f)
     cameraTo([.32-1.26*u-1.37*v,5.008+.76*u-.82*v,-7.74-.77*u],[-1.25+.156*u-.31*v,3.81-.55*u+.58*v,-14.937],46.75+.57*u,.045*(1-u))
     if(f>=4280)shine([-.33,2.557,-14.12],green,2.21,.82*(1-E(4283,4295,f)))
   }else{
     const t=E(4296,4311,f),z=E(4354,4368,f)
     const muzzle=[-10,42.34,-32]
     cameraTo(A([9.6,5.51,-4.38],[9.91,43.28,-11.56],t),A([-10,17.31,-32],[-10,43.54+z*4,-32],t),67-6*t,-.108+.108*t)
     shine(muzzle,0xffb639,15.7,1.09*t)
     if(f>=4356){
        beam(muzzle,[-10,102,-32],0xffd767,2.23,1.33)
        ring(muzzle,0xffbf34,2+15*z,1-z)
        c.fx.flash=.82*E(4361,4366,f);c.fx.bloom=.39
     }
   }
 }
}
