import * as T from './three.js'
import {poses,end} from './actors.js'
import {setup} from './plasma.js'
import {ash,drift} from './ash.js'
import {path} from './trench.js'
const {sin,cos,PI,abs}=Math, C=0x26ff49,L=0xd996ff,V=0xa128ff,W=0xffedff,rand=i=>{let a=sin(i*312.3612)*6193.21;return a-Math.floor(a)}
export function choreography(ctx){
 let {f,u,e,shot,stage,orbit,pulse,act,at,camera,lin,fx,track}=ctx
 ctx.pl=setup(ctx)
 stage(f<610||f>=858&&f<1440?'ritual':'roof')
 if(f<610){morning(ctx);return}
 if(f<858){watch(ctx);return}
 if(f<1152){charge(ctx);return}
 if(f<1440){rush(ctx);return}
 if(f<1584){guard(ctx);return}
 if(ctx.index<1770){impact(ctx);return}
 if(ctx.index<1842){nova(ctx);return}
 if(f<1932){vortex(ctx);if(ctx.index>=1884){secondWind(ctx);drift(ctx,eddy)}return}
 if(f>=2460){e.fade=1;camera([0,0,3,10,0,0,0,51,0]);return}
 ash(ctx)
}
import {approach} from './footwork.js'
import {terrace,cursed} from './terrace.js'
function crew(c){
 let {f,act,at,u,fx,pulse}=c
 let a=act('Utahime',[[0,-3.47,0,.5,14,'stand'],[378,-3.47,0,.5,14,'stand'],[425,-3.2,0,.66,38,'prayer'],[448,-2.8,.18,1,129,'leap'],[461,-2.63,.12,1.12,271,'split'],[471,-2.64,0,1.1,360,'upper'],[497,-2.83,0,1.01,413,'prayer'],[540,-3.13,0,.6,417,'sign'],[639,-3.13,0,.6,429,'split'],[900,-3.13,0,.6,429,'prayer'],[1152,-3.13,0,.6,414,'brace']])
 let g=at('Gakuganji',[3.06,-.49,1.2],-45,[8,0,-2,4,9+7*sin(f*.31),0,-59+23*sin((f-453)*.38),11,-90,3,-88,-88,13,28,-12])
 let b=at('Biwa',[2.71,.59,1.57],-45,'stand');b.root.rotation.z=-.72+.039*sin(f*.4);b.root.rotation.x=.05
 if(f>447&&f<466){fx.light(end(g),0xffca7a,.6*pulse(453,5))}
 if(f>=471&&f<493)fx.ring([-2.64,.018,1.1],.1+u(471,493)*1.3,C,.6*(1-u(471,490)),PI/2)
}
function anchor(c){
 const {f,at,fx,u,act}=c
 let k=u(481,504),i=act('Ijichi',[[481,-1,0,1.04,3,'stand'],[491,-1,-.18,1.04,3,'kneel'],[504,-1,-.27,1.04,1,[14,0,52,0,-14,0,-64,2,-64,2,62,62,9,2,-2]]])
 i.ll.position.y=i.rl.position.y=0
 i.root.position.y+=k*(.06-end(i)[1])
 if(f>=498)for(let a of ['ra','la']){let p=end(i,a);p[1]=.03;fx.haze(p,C,.96,k*.95);fx.light([p[0],.16,p[2]],C,.37*k,1.8)}
}
const field=m=>Math.atan(Math.tan(61*PI/360)/m)*360/PI
function street({f,u,e,lin,pulse,camera,shot}){
 // The release of "today" is delivery f291. Clear the buildings along the
 // avenue first, then bank round the same tower into the rooftop orbit.
 if(f>=297.11235955){
  const start=297.1123595505618
  shot([294,0,-116,0,-11.78,-18.46,256.8,104,-.02],
       [start,0,-116,0,-11.668,-17.81,264.067,105.609,.296],
       [305,0,-106,0,-11.36,-14.8,275,107,.17],
       [313,0,-77,0,-11.9,-8.3,274,103,-1],
       [322,0,-36,0,-17.5,2.5,244,96,-3.6],
       [332,0,-12,0,-42,19,197,87,-5],
       [344,0,-5,-1,-95,32,148,81.9,-1.55],
       [352,0,-3.9,-1.73,-128,34.23,132,80.41,1.34],
       [360,0,-3.7,-1.9,-160,35,127+4*cos(.7),field(.7),1.4*cos(.7)],
       [368,0,-3.7,-1.9,-192,38.49,130.96,field(.7),.429])
  e.lockLens=true
  e.blur=.08*pulse(start,6)+.37*pulse(322,9)+.21*pulse(341,7)
  e.fog=.00131+.00008*u(318,360)
  return
 }
 const near=f<241,t=lin(168,240)
 let x,y,z,yaw,pitch,roll,view
 if(near){
  const d=.94*t+.06*u(168,240)
  x=-223+134*d;y=-210.5-18.05*u(186,223);z=-42
  yaw=Math.atan2(-x,-z)-PI*.5*(1-u(168,175))
  pitch=Math.atan2(-158+25*t-y,Math.hypot(x,z))+.28*u(227,241)
  roll=-6*(1-t)+3.4*sin(t*PI)-4*u(229,242)
  view=field(.8)
 }else{
  // Switch streets under the soffit. One uninterrupted dolly out starts
  // before the first sliver of sky, with no second turn at twelve seconds.
  // Travel 87% of the route in the first three seconds. Match speed on
  // the two sides of f312, then bleed off the last 27 m under the turn.
  const k=lin(241,312),tail=lin(312,360)
  const s=.87*(1.14*k+.04*k*k-.18*k*k*k)+.13*(1-(1-tail)**(48*.87*.68/(71*.13)))
  z=94+209*s
  x=-32.7-.12*(z-95)
  y=-211.2+19.8*s
  yaw=Math.atan2(-x,-z)+1.26*u(352,360)
  pitch=Math.atan2(-116-y,Math.hypot(x,z))
  roll=4*(1-s)**2-6*u(352,360)
  view=field(.8-.30*u(242,281)-.10*u(281,312))
 }
 const d=Math.hypot(x,z)
 camera([f,x,y,z,x+d*sin(yaw),y+Math.tan(pitch)*d,z+d*cos(yaw),view,roll])
 e.lockLens=true
 e.pan=Math.max(1.72*pulse(168,4),1.57*pulse(360,4))
 e.blur=.57*pulse(168,5)+.64*pulse(360,5)+(near?.18+.43*pulse(240,5):.038+.184*(1-u(291,331))+.133*pulse(241,3.6))
 e.fog=.00131
}
function morning(c){
 let {f,e,act,at,shot,camera,orbit,u,fx,pulse,lin,walk}=c
 if(f<481)approach(c)
 else{
  act('h',[[481,0,0,2.78,0,'stand'],[508,0,0,2.78,2,'hung'],[551,0,0,2.78,6,[0,0,1,2,9,-5,-33,21,-32,20,4,-3,10,0,0]],[582,0,0,2.78,0,'sign'],[615,0,0,2.78,0,'prayer']])
  anchor(c)
 }
 crew(c)
 if(f>=168&&f<360){street(c);if(f>=346)cursed(c);return}
 if(f<168){
  shot([0,0,-158,0,39,-22,138,66,-3],[23,0,-80,0,66,-7,147,65,1],[47,0,-12,0,134,34,203,70,4],
  [62,0,-5,-6,174,42,170,68,2],[73,0,-3,-9,194,36,105,65,0],[79,0,-1,-10,202,31,55,62,-1],
  [85,.1,-.27,-10.19,211,24,14.8,56,-2],[91,.15,-.02,-9.81,215,20,9.26,53,0],
  [111,.17,.22,-9.33,213,19,8.48,51,0],[120,.16,.41,-9,210,18,8.28,50,0],
  [138,.08,.88,-8.45,237,23,9.2,55,2],[153,.08,.95,-7.68,283,28,12,61,2],
  [161,0,1.01,-7.4,312,31,16.8,65,-2],[168,.08,1.01,-6.9,390,19,37,73,-7],[174,.08,1.02,-6.6,480,13,56,74,-4])
  e.fog=.00126+.0012*u(68,104)
  e.pan=.119*pulse(81,4)+1.8*pulse(168,4.24)
  e.blur=1.96*pulse(81,5.12)+.4*pulse(24,17)+.64*pulse(168,5)+.21*u(120,147)
  return
 }
 shot([355,0,.84,-3.12,207,36,20,92,4],[360,0,.91,-2,273,40,14.2,68,3],
 [371,0,.86,-1.66,334,46,11.9,56,1],[388,0,.84,-.98,377,54,9.73,55,-1],[408,0,.76,.34,449,57,10.66,58,-2],
 [434,0,.62,1.38,527,50,13.56,58,-1],[461,0,.46,1.75,529,48,14.6,59,0],[481,-.27,.57,1.67,476,42,11.5,53,1],
 [500,-.62,.43,1.8,372,38,6.8,54,3],[515,-.52,.5,2.21,343,34,5.85,55,-1],
 [528,-.51,.51,2.24,327,42.8,7.48,59,-1.4],[546,-.50,.48,2.24,309,55,11.7,69,0],
 [561,-.52,.5,2.2,297,63,15.8,78,1],[576,-.54,1,2.09,288,63,17.7,field(.5),0],
 [582,-.54,2.04,2.09,277,44,17.94,field(.5),-1],[589,-.54,4.41,2.09,269,13,18.95,field(.5),-3],
 // Ease above the deck. Tilt to follow the light while keeping its origin
 // inside the lower third, even as the upper end rises into the whiteout.
 [595,-.54,7.35,2.09,263,-4,19.75,field(.5),-1.5],
 [600,-.54,8.45,2.09,258,-8,20.39,field(.5),-.55],
 [604,-.54,8.7,2.09,254,-9,20.7,field(.5),0],
 [614,-.54,9.1,2.09,245,-9,21.2,83,1])
 e.fog=.0025
 e.pan=.18*pulse(491,9)
 e.blur=0
 if(f<495)terrace(c,field(.7))
 if(f>=494)ritual(c)
 cursed(c)
}
// CGHOW's Summon FX preview guides the choreography. Draw the glyphs on the
// registered deck with instanced effect strokes so the camera can orbit them.
function seal(c,p,r,k){
 const {fx,f,u,lin}=c,green=0x31ff52,mint=0xa5ff9e
 const polar=(a,d,h=.01)=>[p[0]+r*d*cos(a),p[1]+h,p[2]+r*d*sin(a)]
 const stroke=(a,b,w=.004,col=green,amount=.93)=>fx.line(a,b,w*r,col,k*amount,'rod','air')
 if(k<=0)return
 // Rim bands, central seal and counter-rotating inscribed triangles.
 for(let [i,d] of [.30,.505,.546,.732,.78,.962,1].entries()){
  let o=fx.ring(p,r*d,i%2?mint:green,(.83+.14*sin(.11*f+i))*k,PI/2)
  o.material.color.multiplyScalar(1.28)
 }
 const angle=(f-494)*.008
 for(let j=0;j<2;j++){
  for(let i=0;i<6;i++){
   let a=angle+PI*i/3+(j?.52:0),v=j?.47:.764
   stroke(polar(a,v),polar(a+2*PI/3,v),j?.003:.0043,j?green:mint,.87)
  }
 }
 // Marks sit along the arc, travelling independently from the columns.
 const marks=['06240','2167','06381','0753','61275','83160','7035','36058','62406','17523','615','04268']
 for(let i=0;i<54;i++){
  const a=i*PI/27-.014*(f-494),d=.874,form=marks[(i*5+Math.floor(i/8))%marks.length]
  const pt=n=>polar(a+((n%3)-1)*.031,d+(Math.floor(n/3)-1)*.056,.012)
  for(let j=1;j<form.length;j++)stroke(pt(+form[j-1]),pt(+form[j]),.005,green,.93)
 }
 const rise=u(515,542),intake=u(563,584),height=rise*(2.54+1.32*u(539,568))+.3
 for(let i=0;i<6;i++){
  let a=i*PI/3+angle,base=polar(a,.75,.005)
  let disc=fx.ring(base,.065*r,mint,k*.98,PI/2)
  disc.scale.z*=4
  let arm=rise*(1-u(575,586))
  if(arm<.002)continue
  const origin=polar(a,.75*(1-intake)),top=[origin[0],height*(.89+.12*sin(i+.11*f))+intake*5,origin[2]]
  for(let [width,col,op] of [[.033,0x14fb37,.12],[.014,green,.52],[.006,0xc9ffc0,1]]){
   stroke(origin,top,width,col,op*arm)
  }
  fx.haze(origin,green,r*.37,.62*arm)
  fx.haze([top[0],top[1]*.51,top[2]],green,[.22*r,top[1]*1.76,1],.34*arm)
 }
}
function ritual(c){
 let {f,u,e,lin,fx,pulse}=c
 e.lockLens=f>=562
 const k=u(494,515),s=u(513,564),fold=u(544,578),fire=u(574,586),p=[-.56,.056,2.08]
 e.charge=.948*k;e.shock=.59*k;e.kick=.13*pulse(504,5)+.036*k+.43*pulse(581,6)
 const radius=.34+1.13*k+1.59*s
 const teal=0x29ff51,white=0xecffdc
 seal(c,p,radius,k)
 for(let j=0;j<156;j++){
  let a=j*1.1473+f*(.016+.013*rand(j)),v=(rand(j+4)+f*.017)%1
  let d=(.53+rand(j)*.55)*radius*(1-.88*fold*v),y=.074+v*v*(.38+s*.77+fire*13)
  let q=[p[0]+cos(a)*d,y,p[2]+sin(a)*d]
  fx.item('spray',q,j%5?teal:white,[.023,.03+v*.068+fire*.19,.036],k*sin(PI*v),'air').rotation.y=-a
  let mist=[q[0],.07+y*.51+.11*sin(f*.09+j),q[2]]
  fx.haze(mist,j%4?0x12e43e:0x6aff75,[1.36+s, .76+s*.89,1],k*(.032+.042*s)*sin(PI*v))
 }
 // Funnel the outer rings into a single shaft on the floor.
 for(let j=0;j<6;j++){
  let old
  for(let n=0;n<=27;n++){
   let t=n/27,m=fold*t,a=PI*j/3+.078*f+m*1.57,d=radius*(1-.956*m)
   let q=[p[0]+d*cos(a),.079+.48*sin(m*PI)+.13*m,p[2]+d*sin(a)]
   if(old)fx.line(old,q,.012+.013*fold,j%2?teal:white,s*fold*(1-.57*fire),'rod','air')
   old=q
  }
 }
 const h=.1+1.1*fold+7*fire+171*lin(580,619)**2
 fx.light([p[0],.47,p[2]],teal,1.01*k+.94*s+12*fire,6)
 fx.haze(p,teal,4+4*s,.33*k)
 if(f>566){
  let top=[p[0],h,p[2]],w=.08+.94*fire+.66*u(585,615)
  for(let [scale,col,op] of [[1.9,0x15ef47,.14],[1.35,0x28ff54,.48],[1.02,0x78ff77,.75],[.73,white,1]]){
   fx.line(p,top,w*scale,col,op*u(566,578),'rod','air')
  }
  for(let j=0;j<29;j++){
   let t=(rand(j)+f*.027)%1,a=2.4*j+f*.071,d=w*(1.11+.71*rand(j+4))
   let q=[p[0]+cos(a)*d,h*t,p[2]+sin(a)*d]
   fx.line(q,[q[0],t*h+.31*h,q[2]],w*.048,j%2?teal:white,fire*(1-t),'burst','air')
   fx.haze([p[0],h*j/29,p[2]],teal,7*w,fire*.34)
  }
  fx.haze(top,white,w*8,1.15*fire)
  fx.ring([p[0],.17,p[2]],.2+10*lin(575,607),white,fire*(1-u(588,606)),PI/2)
  e.point=top;e.sun=.57*u(584,597);e.white=u(591,604)
  e.blur=.34*pulse(588,5)+.56*u(591,604)
  e.kick*=1-u(583,594)
 }
}
const sk=[-11.97,212.244,134.8],behind=[-10.17,212.244,133.47]
function watch(c){
 const {f,e,act,at,camera,shot,u,lin,pulse,fx}=c
 const s=act('s',[[640,...sk,-68,'stand'],[724,...sk,-65,'stand'],[749,...sk,-63,[1,-2,1,1,9,-12,4,5,4,5,2,-3,5,0,0]],[778,...sk,-86,'stand'],[817,...sk,-88,'stand'],[848,...sk,-88,'look']])
 at('Uraume',behind,-103-18*sin(f*.04),f<818?'stand':'ready')
 let p=[-3741.81,204.54,27.67]
 e.white=1-u(613,633);e.fog=.00117-.000975*u(755,783)
 if(f<720){
 // The tilt is interpolated in angles. Passing the horizon no longer
 // accelerates as an animated look-at point moves close to the camera.
 const t=lin(610,720),a=.53*t+.47*u(610,720)
 const az=(15+13.01*a)*PI/180,rad=209-109.9*a
 const elevation=365-52*a,x=5.55-rad*sin(az),z=133.5+rad*cos(az)
 const level=Math.atan2(209-elevation,rad),pitch=level+(1-u(604,698))*(1.14-level)
 const d=rad/Math.cos(pitch)
 camera([f,x,elevation,z,x+rad*sin(az),elevation+d*sin(pitch),z-rad*cos(az),80-25*a,3*(1-u(610,692))])
 e.sun=.29*(1-u(611,658));e.point=[x+.34*rad,elevation+48,z-rad]
 return}
 if(f<=752){
 camera([720,-41,313,221,5.55,209,133.5,55,0],[726,-25,241,160,-11,215,134,68,-6],[731,-15.1,215,136.8,-12,213.75,134.8,49,2],[735,-13.18,214,135.62,-12,213.75,134.81,41,0],[752,-13.04,213.93,135.51,-12.09,213.76,134.87,40,-2])
 e.blur=1.95*pulse(727,4.8);e.pan=.21*pulse(728,3);e.kick=.09*pulse(733,3);return}
 shot([752,-12.09,213.76,134.87,-56,8,1.15,40,-2],[762,-11.96,213.72,134.86,18,19,2.24,61,4],[774,-12,214.03,134.61,76,7,1.74,88,4],[792,-12.03,214.14,134.46,90,16,1.15,105,0],[830,-12.13,214.16,134.53,92,17,1.28,108,-1],[846,-12.16,214.2,134.46,91,16,1.39,104,0],[857,-12,214,134.7,172,2,1.5,97,-11])
 e.focus=1.7+260*u(767,789);e.pan=.48*pulse(764,6)+1.12*pulse(858,5)
 let k=u(794,823),r=18+162*k+19*sin(f*.64),v=pulse(826,5)
 if(f>794){
 e.charge=.64*k;e.shock=.97*k;e.aura=.6*k;e.blur=.47*k+.74*v;e.kick=(.28+v*.9)*k+.2*sin(.91*f)*k;e.tint=V;e.point=p;e.flash=.16*k+.33*v
 fx.item('ball',p,W,r*.8,k);fx.haze(p,0xf821ff,[6600*k,1760*k,1],k*1.51);fx.haze(p,W,1450*k,k*1.9)
 for(let j=0;j<25;j++){
 let a=j*2.4+.016*f,q=[p[0]+110,p[1]+sin(a)*k*(1100+rand(j)*1200),p[2]+cos(a)*k*2300]
 fx.line(p,q,(5+rand(j)*22)*k,j%2?W:V,.37*k,'burst','air')
 if(j%3===0)fx.crack(p,q,L,j,6,k*.59,222,16)
 }
 fx.light([-13,214,135],V,k*2,5)
 }
}


const held=[2,-2,4,-6,7,6,-79,1,-79,1,-16,12,8,34,-34]
const aim=[4,-4,3,13,-12,-8,-101,0,-81,3,-21,14,8,25,-14]
function conjure({act}){
 return act('h',[[858,0,0,2.78,-4,[2,0,-1,1,14,0,-93,0,-93,0,3,-6,3,40,-40]],
 [880,0,0,2.78,1,held],[1149,0,0,2.78,1,held],[1152,0,0,2.78,0,aim],
 [1156,0,0,2.64,0,[-6,1,-4,12,8,-8,-107,4,-85,15,-22,20,8,7,6]],
 [1177,0,0,2.71,0,'brace']])
}
// The outside edges of the smoke turn slowly. Each stream accelerates
// as it spirals into the point between Gojo's arms.
function drawShadow({f,fx,u,lin,pulse,e},p,r){
 const currents=e.currents=[]
 const time=lin(868,1152),gain=u(865,919),force=time*time,clear=1-.93*pulse(1098,15)
 const clock=2.75*time+4.2*time**3,amplitude=(.42+.58*time)*clear*gain*(1-u(1145,1152))
 for(let j=0;j<26;j++){
  const a=rand(j+341)*6.283+time*2.8,tilt=rand(j+143)*1.75-.6
  const head=(rand(j+644)+clock*(.73+rand(j+593)*.43))%1,len=.22+rand(j+386)*.41
  let prev
  for(let n=0;n<=14;n++){
   let t=n/14,v=head*(1+len)-t*len
   if(v<0||v>1)continue
   let d=(3.1+rand(j+7)*3.4)*(1-v**1.83)+r*.82
   let angle=a+v*(1.12+force*.76)+.26*sin(v*5.14+2*j-4*time)
   let h=tilt+.18*sin(3*v+4*j+time*11)
   let q=[p[0]+d*cos(angle),Math.max(.09,p[1]+d*h),p[2]+d*sin(angle)]
   let scale=amplitude*sin(PI*v)**.52*(q[1]>1.42&&q[1]<2.21&&Math.abs(q[0])<.51?.17:1)
   let width=.006+(.052+.069*rand(j+99))*sin(PI*t)**1.33*(.5+.5*time)*(.86+.14*sin(7*v+3*j+time*14))
   if(prev){
    currents.push(fx.line(prev,q,width,0x0a021c,Math.min(1,1.35*scale),'rod','light'))
    const rim=[q[0],q[1]-width,q[2]]
    if(j%3!==1)currents.push(fx.line([prev[0],prev[1]-width,prev[2]],rim,.009+force*.007,0xae47ff,scale*.94,'rod','air'))
   }
   currents.push(fx.item('dot',q,0x0d0321,width*(8+8*rand(19*j+n)),.91*scale,'fog'))
   prev=q
  }
 }
 for(let j=0;j<126;j++){
  const v=(rand(j+660)+clock*(.72+.62*rand(j+14)))%1
  let a=j*2.39+v*1.65+time*3.3,d=(1-v**1.73)*(1.9+rand(j+73)*3.2)+.85*r
  let s=[cos(a),rand(j+250)*1.34-.5,sin(a)]
  let q=p.map((x,k)=>x+s[k]*d),foot=q.map((x,k)=>x+s[k]*(.025+v*v*(.07+.18*force)))
  if(q[1]<0)continue
  fx.line(foot,q,.004+rand(j+44)*.013,j%3?L:W,gain*sin(v*PI)*clear,'burst','air')
 }
}
function sustain(c){
 const {f,fx,e,u}=c
 // Keep the original deck registration. The first pulse has already fired.
 const center=[-.56,.056,2.08],level=(.72+.09*sin(.118*f)+.065*sin(.237*f))*(1-u(1157,1178))
 seal(c,center,3.06,level)
 e.buff=level
 const green=0x28ff65
 fx.light([-.56,.19,2.28],green,.85*level,3.6)
 for(let i=0;i<63;i++){
  const t=(rand(i*29)+(f-858)*(.007+.009*rand(i+190)))%1
  const a=i*2.399-.014*f-.24*t, d=(.7+2.3*rand(7*i+12))*(1-.33*t)
  const p=[center[0]+d*cos(a),.073+.86*t*t,center[2]+d*sin(a)]
  fx.haze(p,green,[.94,.45,1],.154*level*sin(PI*t))
  if(i%2)fx.item('spray',p,green,[.018,.054,.018],level*sin(PI*t),'air')
 }
 cursed(c)
}
function charge(c){
 const {f,e,shot,u,lin,pulse,fx,pl}=c
 const h=conjure(c),face=end(h,'head')
 crew(c);anchor(c)
 let time=lin(858,1152),a=u(873,1148),b=u(1116,1152),v=pulse(1095,4)+pulse(1149,6)
 const pt=end(h,'ra'),q=end(h,'la')
 let p=pt.map((x,i)=>(x+q[i])*.5);p[2]+=.128
 p=p.map((x,i)=>x+([0,1.32,3.6][i]-x)*u(1145,1152))
 let r=(.05+.242*time**1.56+.19*b)*(1+.025*sin(f*.427))
 e.protect=r
 pl.purple(p,r,.66+.26*a);e.aura=.31+.48*a;e.shock=.43+.48*a;e.fog=.0022
 e.point=p;e.tint=L;e.flash=.11*v+.11*b;e.kick=.022+.046*a+.19*v+.17*b;e.pan=1.16*pulse(858,6)+.18*pulse(1132,12)
 e.blur=.035+.08*time+.31*pulse(1087,4)+.51*b
 fx.light([face[0]-.62,face[1]+.45,face[2]+.95],0xa98aff,.94+.23*v,2.4)
 fx.light([.71,1.43,2.12],V,2.36+1.6*a,5)
 drawShadow(c,p,r)
 sustain(c)
 for(let i=0;i<67;i++){
  let t=(rand(i)+f*.0025+.38*time**2)%1,ang=i*2.4+f*.006+t*1.22
  let d=.88+(1-t)*3.84,ht=t*.87+rand(232+i)*2.18
  let s=[cos(ang)*d,ht,2.78+sin(ang)*d],density=sin(t*PI)*(.32+.34*a)*(1-.85*pulse(1098,16))
  fx.item('dot',s,i%3?0x230446:0x7a2bbb,1.7+rand(i+80)*1.9,density*.69,'fog')
 }
 for(let i=0;i<5;i++){
  let ang=f*.022+i*2.399,d=.63+.66*a,s=[p[0]+cos(ang)*d,Math.max(.04,p[1]+sin(i*23+f*.024)*1.17),p[2]+sin(ang)*d]
  if((s[1]<1.42||f<1080||f>1123)&&((f+12*i)%28<2+a*5))fx.crack(s,p,i%2?L:V,i,.0025+.004*a,.54,.23,11)
 }
 for(let i=0;i<3;i++){
  const t=(i*.333+time*2.1+time**3*3.28)%1
  let m=fx.ring([0,.03,2.77],.2+(1-t)*2.23,i%2?L:V,.55*sin(t*PI),PI/2,0,true);m.rotation.z=f*.04+2*i
 }
 let z=face[2],y=face[1]
 shot([858,.02,1.17,2.82,-105,3,1.97,87,-11],[867,.02,1.26,2.94,-25,1,3.03,59,2],
 [883,-.1,1.18,3.15,9,12,2.74,56,-4],[912,-.18,1.16,3.08,50,22,2.71,64,2],[936,-.03,1.14,2.94,8,-4,2.94,68,-5],
 [958,0,1.11,2.89,-26,10,3.73,59,-4],[987,-.03,1,2.85,52,24,4.34,58,3],[1019,0,.79,2.73,156,44,6,56,6],
 [1043,-.06,1.02,2.85,245,29,4.94,54,-5],[1078,0,1.36,2.91,334,10,2.9,47,-4],
 [1095,face[0],y,z,359,4,1.4,45,1],[1109,face[0],y,z,367,1,1.36,44,2],
 [1123,-.01,1.48,2.87,402,17,2.91,53,4],[1138,-.1,1.2,2.92,488,35,4.27,61,7],[1152,0,1.32,2.9,566,19,3.6,73,0])
}


function rush(c){
 const {f,e,u,lin,fx,pulse,shot,pl}=c
 const [x,y,z,r]=path(f),p=[x,y,z]
 if(f<1182){crew(c);anchor(c);conjure(c)}
 // Local offsets use the same survey curve as the displacement of the city.
 shot(...[
 [1152,0,0,-.7,206,19,3.6,73,0],[1158,0,0,-.78,196,14,8.4,75,3],
 [1167,0,0,0,171,14,36,73,-2],[1181,0,-15,3,143,13,112,73,-3],[1194,0,-25,7,118,14,169,70,-2],
 [1208,0,-21,7,102,13,193,68,1],[1224,0,5,2,108,13,206,69,0],[1239,0,24,0,131,16,198,72,-2],
 [1258,0,6,0,158,20,196,71,-7],[1297,0,-2,0,107,5,163,65,5],
 [1323,0,-4,0,101,8,155,70,3],[1350,0,0,0,131,32,191,71,-2],
 [1385,0,0,-18,203,78,305,71,-7],[1410,0,0,-38,233,88.7,410,61,-3],
 [1432,0,0,-45,218,84,452,60,0],[1440,0,0,0,308,32,227,76,-8]
 ].map(([n,dx,dy,dz,...a])=>[n,x+dx,y+dy,z+dz,...a]))
 const hit=Math.max(...[1154,1234,1240,1251,1284,1318,1351,1390,1420].map(t=>pulse(t,3.4))),g=u(1153,1176)
 pl.purple(p,r,.89-.23*g)
 e.protect=r
 if(f<1178)sustain(c)
 e.aura=.91-.37*u(1201,1238)-.18*u(1360,1416);e.fog=.00065
 e.point=p;e.tint=L;e.flash=.24*hit+.21*pulse(1153,6);e.white=.34*pulse(1156,2.25)
 e.shock=.99+.22*hit-.26*u(1350,1410);e.kick=(.39+.11*sin(f*.85)+.77*hit)*(1-.51*u(1360,1422));e.blur=.38+.5*hit+.39*pulse(1178,19)-.19*u(1360,1422)
 // Contact corona, ion trails and a torn wave at launch.
 if(f<1170){
 let a=lin(1152,1168),p0=[0,1.32,3.7]
 for(let i=0;i<4;i++){
 let hoop=fx.ring(p0,.53+(4.2+i*.17)*a,i%2?L:W,(1-a)*.8,0,0,true);hoop.rotation.z=i*2.05+a*2.63}
 }
 for(let i=0;i<29;i++){
 let a=i*2.4+f*.014,d=(1+rand(15+i)*.47)*r,life=(rand(i)+f*.039)%1,h=life*4.9*r
 let q=[x+d*cos(a),y+d*sin(a),z-h]
 if(h>z-3.65)continue
 let vel=[q[0]-.035*r*sin(a),q[1]+.045*r*cos(a),q[2]-.73*r]
 fx.line(q,vel,(i%4?.008:.037)*r,i%4?L:V,.62*(1-life),'burst','air')
 if(i%2)fx.haze(q,V,r*(1.8+life*1.3),.37*(1-life))
 }
 for(let i=0;i<7;i++){
  let a=f*.055+i*2.399,s=i%2?1:-1,t=(.11*f+rand(i))%1
  let q=[x+s*r*(1.15+1.68*t),y+r*(i%3?-.57:.99+t*.4),z+r*(sin(a)-.37)]
  if(i<3||t<.26)fx.crack(p,q,i%2?W:L,i*12,(i%3?.018:.029)*r,.77,r*.46,12)
 }
 e.lockLens=f>=1457
 e.pan=1.59*pulse(1440,4.05);e.blur+=.61*pulse(1440,4.8)
 // Residual light samples earlier flight positions. Its bend shows where
 // the shot has actually been when viewed from the side.
 if(f<1260)for(let j=0;j<21;j++){
  let dt=(j+1)*1.22
  if(dt>=f-1152)break
  let [px,py,pz,pr]=path(f-dt),h=(1-dt/27)*u(1164,1185)*(1-u(1235,1260))
  fx.haze([px,py,pz],0xb20aff,pr*3.73,.27*h)
  if(j<14)for(let n=0;n<3;n++){
   let a=2.09*n+.084*(f-dt),d=pr*(.51+.2*cos(j*.18))
   let [bx,by,bz,br]=path(f-dt+1.25)
   fx.line([px+d*cos(a),py+d*sin(a),pz],[bx+d*cos(a+.105),by+d*sin(a+.105),bz],(.88+.043*pr)*h,n===1?0xff70f9:0x9137ff,h*.68,'rod','air')
  }
 }
 if(f<1234)return
 // A single ink exposure as the head catches the first roof, then
 // retain a thin white sideways slipstream against the darkened street.
 if(f===1235)e.ink=.83
 if(f===1236)e.white=.49
 let wide=u(1238,1264)*(1-u(1340,1364))
 for(let i=0;i<48;i++){
  let t=(rand(i+31)+f*(.051+rand(i+312)*.037))%1,h=rand(i+119),d=rand(i+93)
  let q=[x+(1.3+d)*r,y+(.15+1.46*h-.58)*r,z+(1.48-3.22*t)*r]
  let length=r*(.62+rand(56+i)*1.11)
  if(i%3===0){
   let w=.67+1.82*d,q2=[q[0]-.45*t*r,q[1]+r*(t-1.7*t*t),q[2]]
   let o=fx.item('box',q2,0x291f42,[w,2.02*w,.79*w],wide*sin(t*PI),'solid')
   o.rotation.set(i*4-t*4,d*7+t*5,t*5)
  }else{
   fx.line(q,[q[0],q[1]-.8*sin(i),q[2]-length],.05+.26*d,i%5?0xffdbff:0xcf6eff,wide*sin(t*PI)*(.32+d*.61),'burst','air')
  }
 }
 for(let i=0;i<80;i++){
  let t=(f*.023+rand(i*8))%1,a=rand(31+i),s=i%2?1:-1
  let q=[x+s*r*(.77+t*(.6+a*1.8)),y+r*(-.6+sin(t*2.44)*rand(i+7)*1.61),z+r*(.51-t*7.2)]
  fx.item('dot',q,i%3?0x8151ae:0x3b2067,r*(.71+1.31*t)*(.85+a),.52*(1-t)*u(1234,1243),'fog')
  if(i%4===0)fx.haze(q,0xaf1aff,r*(1.3+2.15*t),.24*(1-t))
 }
 fx.haze([x,y-r*.46,z],0xff6bca,[r*6,r*.52,1],.83)
}


// Window panels are cut from the registered facade in facade.js. Small chips
// and violet dust follow the same travelling front, with slower drift for dust.
let cloudTexture
function eddy(fx,q,size,opacity,k,t){
 if(!cloudTexture){
  let canvas=document.createElement('canvas');canvas.width=canvas.height=256
  let pen=canvas.getContext('2d'),data=pen.createImageData(256,256)
  for(let j=0;j<256;j++)for(let i=0;i<256;i++){
   let x=(i-128)/128,y=(j-128)/128,a=Math.atan2(y,x),d=Math.hypot(x,y)
   let n=.059*sin(6*a+.78*sin(3*a))+.035*cos(13*a+2.35*y)+.024*sin(20*a+4*x)+.01*cos(41*a+7*y)
   let cloud=d+n+.057*sin(14*y+4*x)*cos(11*x)+.02*sin(36*x+8*y)*sin(27*y+5*x)
   let shade=.66+.34*cos(9*cloud+1.7*y),rim=Math.exp(-Math.abs(cloud-.714)*21)
   data.data.set([35+shade*68+138*rim,6+shade*16+44*rim,79+shade*84+145*rim,248*(1-Math.min(1,Math.max(0,(cloud-.52)/.31)))],(j*256+i)*4)
  }
  pen.putImageData(data,0,0)
  cloudTexture=new T.CanvasTexture(canvas);cloudTexture.colorSpace=T.SRGBColorSpace
 }
 let o=fx.item('dot',q,0xffffff,[size,size*.92,1],opacity,'violetDust')
 o.material.map=cloudTexture;o.material.rotation=k*43.5+t*.014*(k%2?1:-1)
}
const lens=m=>360/PI*Math.atan(Math.tan(22*PI/180)/m)
function guard(c){
 const {f,e,act,at,fx,pl,lin,shot,u,pulse,camera,track}=c
 const grow=u(1440,1537),flare=u(1534,1589),lunge=pulse(1475,4)
 let a=u(1440,1515)
 e.charge=.31+.67*grow;e.aura=.18+.76*grow;e.shock=.33+.66*grow;e.kick=.05+.19*grow+.34*lunge+.52*flare;e.tint=V
 e.fog=.00054+.00065*grow
 if(f<1593){
 let s=act('s',[[1440,...sk,-89,[1,0,2,4,4,-2,2,8,0,7,1,-1,4,0,0]],
 [1455,...sk,-83,[4,2,3,4,-3,-10,-15,25,-12,19,4,-12,7,0,0]],
 [1467,-11.93,212.227,134.8,-89,[6,-1,1,-6,3,8,-52,42,-47,37,-14,21,9,-14,14]],
 [1475,-12.03,212.223,134.8,-90,[6,-4,6,3,-10,0,-98,7,-94,6,-22,27,9,1,-1]],
 [1486,-11.99,212.243,134.8,-90,[4,-1,6,1,-7,0,-90,2,-90,3,-21,25,9,-4,4]],
 [1541,-12.08,212.244,134.8,-90,[5,-2,6,-1,-8,1,-91,5,-92,3,-22,23,11,5,-4]],
 [1583,-11.89,212.234,134.8,-90,[0,3,3,5,-6,-6,-107,0,-103,1,-14,16,11,8,-8]]])
 act('Uraume',[[1440,...behind,-106,'ready'],[1476,...behind,-86,'brace'],[1550,...behind,-108,'kneel']])
 shot([1440,-12.1,213.8,134.78,-158,10,2.07,85,-7],[1448,-12.1,213.78,134.78,-68,7,1.08,78,-5.5],[1457,-12.13,213.76,134.8,-81,6,1.03,77,-5.25],
 [1460,-12.16,213.73,134.8,-84,7,1.28,78,-5.18],
 [1464,-12.21,213.69,134.8,-87,8,1.51,lens(.4),-5.1],[1477,-12.28,213.58,134.8,-96,10,1.75,lens(.4),-4.7],
 [1481,-12.28,213.49,134.8,-101,11,1.84,lens(.3),-4.6],[1499,-12.19,213.43,134.76,-124,17,1.98,lens(.3),-4.3],
 [1503,-12.16,213.35,134.78,-134,22,2.13,lens(.2),-4.2],[1516,-12.07,213.55,134.78,-194,33,3.07,lens(.2),-4.8],
 [1529,-13.83,213.64,134.82,-242,41,8.55,115,-4.4],
 [1549,-20,213.4,134.88,-245,36,21.3,111,-3.9],[1563,-30,213.2,134.82,-251,33,39.6,105,-3.4],[1578,-32.5,213.04,134.94,-253,31,46.3,96,-3.25],[1593,-29,212.66,135,-259,28,44,89,-3.15])
 e.lockLens=f>=1457
 e.pan=1.59*pulse(1440,4.05)+.54*pulse(1516,8);e.blur=.75*pulse(1440,4.8)+.19*lunge+.36*pulse(1524,9)+.61*flare+.4*pulse(1462,2)+.47*pulse(1479,2)+.5*pulse(1501,2)
 if(f>=1467&&f<=1494){
  const force=u(1467,1476)*(1-u(1476,1494))
  for(let j=0;j<33;j++){
   let t=(f*.074+rand(j))%1,v=rand(47+j)
   let q=[-14+3.7*t,212.49+v*2.01,134.8+(j%2?1:-1)*(.54+rand(j+99)*.93)]
   fx.line(q,[q[0]+1.37,q[1]+.10*(v-.39),q[2]],.004+.019*rand(j+3),j%4?0xf8c1ff:W,.81*force*sin(PI*t),'burst','air')
  }
  e.flash=.54*lunge;e.point=[-12.74,213.65,134.8]
  fx.haze([-12.88,213.55,134.8],0xf253ff,[2.22,.32,1],.72*force)
 }
 fx.light([-13,214.71,135.26],0xee93ff,.23+grow*.97+.24*sin(f*.4)**2,4)
 fx.light([-13.36,212.94,134.56],0xb006ff,.12+3.7*grow+flare*11,6)
 const [x,y,r]=track([[1440,-690,50,36],[1500,-484,95,40],[1532,-310,180,50],[1553,-185,203,59],[1573,-94,209,62],[1584,-51,209,65],[1593,-26,209,79]],.94)
 let p=[x,y,134.84]
 if(f>=1506){
 pl.purple(p,r,e.charge)
 e.point=p;e.flash=.19*flare+1.38*u(1571,1587);e.white=.76*u(1573,1586)+.20*pulse(1589,3)
 for(let i=0;i<27;i++){
 let ang=i*2.4+.021*f,q=[x+r*.41,y+sin(ang)*1.15*r,134.8+cos(ang)*1.15*r]
 fx.haze(q,i%2?0xf710eb:0x9f17ff,1.94*r,.4)
 if(i%4===0&&f<=1573)fx.crack(p,[x+1.26*r,y+sin(ang)*1.6*r,134.8+cos(ang)*1.6*r],L,i,r*.009,.84,r*.46,13)
 }
 for(let i=0;i<79;i++){
 let t=(rand(i+9)+.048*f)%1,ang=i*2.4,d=(.81+t)*r
 let q=[x+1.37*r*t,y+sin(ang)*d,134.8+cos(ang)*d]
 let m=fx.item('box',q,0x433352,(.27+rand(i)**3*3.88)*(.84+.35*t),1-u(1571,1580),'solid')
 m.rotation.set(t*6,ang,t*4.24)
 }
 }
 for(let i=0;i<68;i++){
 let t=(rand(i+2)+.011*f)%1,h=rand(i)*2.5
 let q=[-12.7+4.6*t,212.17+h,134.8+(i%2?1:-1)*(.6+rand(i+28)*3)]
 fx.item('dot',q,i%3?0x62039b:0xc812ff,2.67,(.21+.64*grow)*sin(t*PI)*.53,'fog')
 if(i%3===0)fx.haze(q,V,.95,grow*.2)
 }
 return
 }
}
// Keep the selected bearing and elevation. The simulation starts at contact.
// Travel on delivery time, independently of the speed ramp on the debris.
function impact(ctx){
 const {e,fx,camera,lin,u,pulse,f}=ctx
 const t=f-1584,start=u(1584,1608),pan=lin(1608,1764)
 const head=[-12,162,134], angle=66.02607783564815
 const n=ctx.lensFrame-1584
 const bearing=Math.atan2(-501.517448946242,230.11919619982405)
 const pitch=Math.atan2(78.00742419715186,Math.hypot(501.517448946242,230.11919619982405))
 const d0=396,step=7.2
 const horizontal=d0*cos(pitch)+n*step,altitude=d0*sin(pitch)+n*step
 const distance=Math.hypot(horizontal,altitude)
 const k=.5625*Math.tan(angle*PI/360)
 const diameter=(d,r)=>r/(k*Math.sqrt(d*d-r*r))
 const entry=diameter(d0,65)
 const collapse=diameter(Math.hypot(d0*cos(pitch)+24*step,d0*sin(pitch)+24*step),176)
 // Ease the luminous front out of compression, then grow through whiteout.
 // Equal endpoint tangents on the two phases prevent a second size kick.
 const q=Math.max(0,Math.min(1,n/24)), tail=Math.max(0,(n-24)/66)
 const extent=entry+(collapse-entry)*q*q*(3-2*q)+q*(1-q)*(.095*(1-q)-.096*q)
   +.264*tail-.05*tail*tail
 const slope=k*extent, r=distance*slope/Math.hypot(1,slope)
 camera([f,head[0]+horizontal*sin(bearing),head[1]+altitude,head[2]+horizontal*cos(bearing),...head,angle,1.97923900463])
 e.framing=.074
 const hit=pulse(1587,2.7)+.68*pulse(1603,3.1),settle=u(1593,1643)
 const pop=pulse(1764,6)
 e.lockLens=true;e.point=head;e.tint=0xff29cf
 e.aura=.61-.18*settle;e.charge=.47+.11*start-.14*settle+.07*pan
 e.fog=.00079-.000516*settle;e.shock=.41+.35*settle
 e.flash=.06+.16*hit+.16*pop;e.blur=.048+.31*hit+.08*pan+.29*pop
 e.kick=0
 const flash=f<1764?.67*u(1755,1764):1
 e.white=.04*(1-u(1584,1587))+flash
 e.detonate=.5*.5625*extent*(.96+.13*settle)
 e.impact=[...head,r,extent]
 const hot=0xff4dde
 const globe=fx.item('ball',head,W,r,1)
 globe.material.color.multiplyScalar(1.21)
 fx.light([head[0]-r,head[1],134],hot,12500+27500*settle,740)
 fx.haze(head,0xef02b5,r*4.05,.51)
 // Light glances off the same shell as the camera rises. All arcs follow r.
 for(let i=0;i<3;i++){
  const y=[.14,.62,.92][i],q=[-12,head[1]+r*y,134]
  const radius=r*Math.sqrt(1-y*y)*1.093
  const hoop=fx.ring(q,radius,i===1?hot:W,(.61+.31*settle)*u(1588,1598),PI/2)
  hoop.material.color.multiplyScalar(2.8)
 }
 for(let j=0;j<33;j++){
  let a=j*2.399+.0006*t,v=rand(j+73)*1.87-1,h=Math.sqrt(1-v*v)
  const point=b=>[head[0]+b*h*cos(a),head[1]+b*v,134+b*h*sin(a)]
  let length=(1.28+.62*rand(j+31))*(1+.15*hit)
  fx.line(point(.86*r),point(length*r),r*(.003+rand(j+53)**4*.026),j%4?hot:W,.19+.41*hit,'burst','air')
  fx.haze(point(r*1.04),j%3?0xff0bbd:W,(.33+rand(j))*.88*r,.25+.16*settle)
 }
 // Simultaneous vents on all four walls from the full height of the tower.
 // The expanding core backlights the near-side debris as the far side disappears.
 if(t<101)for(let i=0;i<173;i++){
  let dt=t-rand(i+19)*1.91
  if(dt<=0)continue
  let h=9+rand(14+i)*208,dir=i*2.4,reach=(1-Math.exp(-.037*dt))*1.37
  let radius=24+reach*(88+rand(i)*106),size=(.47+rand(i+4))*(42+45*reach)
  let pos=[2+radius*cos(dir),Math.max(9,h+dt*1.25-.045*dt*dt),134+radius*sin(dir)]
  let fade=(1-Math.exp(-dt*.37))*Math.max(0,1-dt/84)
  eddy(fx,pos,size,.40*fade,i,dt)
  fx.item('dot',pos,i%4?0x281534:0xb3638e,1.51*size,.38*fade,'fog')
  if(i%3===0)fx.haze(pos,0xda1dff,.86*size,.3*fade)
 }
 if(t<98) for(let j=0;j<364;j++){
  const dt=Math.max(0,t-1.4*rand(j+108)),theta=j*2.399,travel=33*(1-Math.exp(-dt/33))
  const rho=22+travel*(3.9+10.31*rand(j+5))
  // Light splinters are thrown ahead of the fire front and lose speed in air.
  const throwOut=rand(j+211)**2
  const kick=throwOut*182*(1-Math.exp(-dt/6.8))
  let y=9+rand(j+89)*198+dt*(rand(j+42)*6.15-.63)-.108*dt*dt
  const pos=[5+(rho+kick)*cos(theta),Math.max(3,y),134+(rho+kick)*sin(theta)]
  let sz=(.78+rand(j+71)**2.2*9.6)*u(1584,1587)
  let a=fx.item(j%4?'box':'stone',pos,j%4?0x39273b:0x6d5667,[sz*1.2,sz*.8,sz*.58],1-u(1648,1681),'solid')
  const spin=Math.min(dt,Math.sqrt(2040))
  a.rotation.set(theta+spin*.171,j*1.43+spin*.206,spin*.084)
 }
}
function nova(c){
 let {f,e,shot,u,lin,pulse,fx}=c
 const p=[-12,77,134],pink=0xff1ac5
 e.fog=.000274;e.point=p;e.tint=pink
 shot([1770,...p,-62,37,1272,63,-2],[1782,...p,-62,37,1225,63,-2],
  [1791,...p,-61,34,1015,60,-.6],[1801,...p,-60,31,745,56,0],
  [1812,...p,-65,21,296,51,1],[1824,-12,58,134,-75,9,211,61,-3],[1842,-12,46,134,-86,0,164,77,2])
 // 1769 is the final white frame. The first live frame is the inverted city.
 if(f<1782){
  e.shock=.28;e.charge=.42;e.aura=.47;e.negative=1;e.star=.44+.075*sin(lin(1770,1782)*PI);e.kick=.12;e.blur=.23
  fx.light([-97,145,134],0xff237b,19599,688)
  return
 }
 // Empty space where the shaft stood. Fragments blow up through the star
 // before the white second rupture opens into the vortex.
 const k=u(1811,1834)
 e.charge=.42;e.aura=.58;e.star=(.25-.093*u(1782,1811))*(1-k);e.shock=.38
 e.flash=.017+.87*k;e.blur=.18+.37*pulse(1784,2.4)+.49*pulse(1792,2.7)
 e.kick=.13+.73*pulse(1823,6);e.white=u(1818,1834)
 fx.light([-34,137,134],0xfc29cb,9299+5200*k,490)
 fx.haze(p,0xff1197,258,.27+k*.6)
 if(f>=1791)for(let j=0;j<133;j++){
  let theta=j*2.4,r=18+rand(4+j)*119,dt=Math.max(0,f-1791)
  let s=rand(j+60)*4.39+.59
  let a=[-12+r*cos(theta),21+rand(j+2)*107+dt*(1.13+rand(j))-.026*dt*dt,134+r*sin(theta)]
  let o=fx.item('box',a,j%3?0x453041:0x996492,[s*.61,s*.4,s*1.38],1,'solid')
  o.rotation.set(theta+dt*.12,dt*.19,j)
  if(j%4===0)fx.item('dot',a,0xa65b9e,66,.41,'fog')
 }
 if(k>0){
  fx.item('ball',p,W,[151*k,167*k,161*k],1)
  for(let j=0;j<18;j++){
   let theta=2.4*j
   fx.line(p,[-91,77+184*sin(theta),134+215*cos(theta)],1+k*5.8,j%2?W:pink,k*.91,'burst','air')
  }
 }
}
function vortex(c){
 let {f,e,shot,u,lin,pulse,fx}=c
 // Azimuth changes only gradually so the incoming burn remains at lower left.
 if(f<1856)shot([1722,-12,14,134,-31,85,361,61,-5],[1751,-12,7,134,-47,88,413,63,-4],
 [1764,-12,17,134,-51,82,444,63,-2],[1786,44,74,103,-47,53,431,63,1],
 [1800,58,110,29,-42,32,340,60,1],[1816,66,103,-12,-48,23,271,58,-2],
 [1837,91,65,-51,-62,31,282,62,1],[1855,98,37,-70,-72,51,359,63,-1])
 else shot([1856,-14,0,134,-60,89,819,63,0],[1866,-19,0,133,-61,89,870,64,-.5],[1932,-68,0,128,-66,88,1164,61,-2])
 let flow=1-u(1762,1781),k=lin(1722,1803),pull=u(1760,1803)
 e.fog=.000298;e.blur=.14+.61*flow+.71*pulse(1857,4);e.white=1-u(1726,1751)
 e.kick=.23*flow+.42*pulse(1800,4);e.aura=.91*flow;e.charge=.63*flow+.064;e.shock=.73*flow
 let p=[-12,23-18*pull,134]
 e.point=p;e.tint=0xf82dff;e.flash=.54*flow
 if(f<1776){
 let d=1-u(1760,1776),r=4+49*(1-k)**2+6*d
 fx.light(p,0xfe24af,17700*d,448)
 fx.item('ball',p,W,r*d,1)
 fx.haze(p,0xff0cbb,r*9+77,.87*d);fx.haze(p,W,r*5,.92*d)
 // Tapered spiral arms draw material into the same three-dimensional sink.
 for(let i=0;i<8;i++){
  let prev
  for(let j=0;j<=49;j++){
   let t=j/49,a=i*PI*.25+3.8*t-f*.051-1.61*k*k+.11*sin(8*t+i-.024*f),dr=(i%2?.76:1)*(219*t**1.45+12)*d*(1+.042*sin(17*t+3*i+f*.063))
   let q=[p[0]+cos(a)*dr,p[1]+t*t*112*d+sin(2*a+i)*6*d,p[2]+sin(a)*dr]
   let width=d*(.4+(i%2?1.1:6.7)*sin(t*PI))*t*1.8
   if(prev){
    fx.line(prev,q,width,i%2?0xff70ed:W,d*.92,'rod','air')
    if(j%4===0)fx.haze(q,0xee00ce,33+width*15,.66*d)
   }
   prev=q
  }
 }
 for(let i=0;i<361;i++){
  let t=Math.min(1,(rand(i+98)+k*(.62+.71*rand(i+3)))%1),a=i*2.399-1.6*t-3.1*t*t-k
  let dr=(1-t)*d*(143+rand(i+36)*121),ht=9+125*(1-t)**.89*d
  let q=[p[0]+dr*cos(a),ht,p[2]+dr*sin(a)]
  let size=d*(.18+rand(i+29)**4*6.3)*(.44+.51*(1-t))
  let m=fx.item(i%3?'box':'stone',q,i%4?0x2a152f:0xc6608f,[size*1.3,size*.74,size*.61],1,'solid')
  m.rotation.set(a+t*6,t*7,i+f*.09)
  if(i%11===0)fx.haze(q,0xe100b8,51*d,.34)
 }
 }
 if(f>1773){
 let settled=u(1773,1811)
 for(let i=0;i<95;i++){
  let t=(rand(i+77)+.0031*f)%1,a=i*2.3999,v=rand(i+43),g=(i%3!==2),dd=60+v*72+34*t
  let q=[-12+(g?dd*cos(a):-79-590*v)+40*t,10+t*128,134+(g?dd*sin(a):cos(a)*55)]
  fx.item('dot',q,i%4?0xdfdbea:0x807380,106+t*68,.24*sin(t*PI)*settled,'fog')
 }
 fx.haze([-11,6,134],0xff2604,112,settled*.42)
 }
}


import {blocks as struck} from './crosswind.js'
// Pressure starts at the centre of the implosion. Match speed to the break
// time of each building so the front actually touches it before it gives way.
function secondWind({index,f,e,fx,u,pulse}){
 const t=index-1884,r=7.1*t,blast=1-u(1765,1784),air=1-u(1826,1856)
 const p=[-12,36,134],lilac=0xf6bcff
 e.point=p;e.tint=0xe170ff
 e.flash+=1.45*blast;e.kick+=1.13*pulse(1766,4)+.33*pulse(1787,4)+.22*pulse(1832,4)
 e.blur+=.65*pulse(1768,6)+.26*pulse(1789,6)
 e.white+=.29*pulse(1766,2.8);e.shock+=.19*air;e.kick+=.44*pulse(1847,6)
 if(blast>0){
  fx.light(p,0xff52ee,blast*64000,468)
  fx.item('ball',p,W,[(17+r)*blast,(26+r*.39)*blast,(17+r)*blast],1)
  fx.haze(p,0xea17ff,420,blast);fx.haze(p,W,330,blast)
 }
 if(t>0&&air>0){
  let sheet=fx.ring([-12,80,134],r,lilac,.94*air,PI/2)
  sheet.material.color.multiplyScalar(3.2)
  fx.ring([-12,75,134],r*.965,0xc5dcff,.66*air,PI/2)
  // Shredded arcs at different heights and the sliding window of wind behind them.
  for(let i=0;i<4;i++){
   let o=fx.ring([-12,32+i*33,134],r*(1-i*.052),i%2?0xc2beff:W,air*.6,PI/2+.037*sin(i),0,true)
   o.rotation.z=i*2.33+t*.019
  }
  for(let j=0;j<229;j++){
   let a=j*2.4,h=25+rand(10+j)*142,q=(rand(j+29)+t*(.026+.021*rand(j+70)))%1
   let v=sin(PI*q),g=r*(.53+.52*q),len=Math.min(g,22+rand(j)*106)
   let x=cos(a),z=sin(a),end=[-12+g*x,h,134+g*z]
   fx.line([end[0]-len*x,h-8*v,end[2]-len*z],end,(.32+rand(82+j)**4*2.3)*v,j%4?W:0xc78fff,air*v*.76,'burst','air')
   let s=[-12+r*x,65+sin(a*7)*21,134+r*z]
   if(j%2===0)fx.haze(s,j%4?0xd9b7ff:W,Math.min(r*.6,72+44*rand(j+21)),air*.41)
   if(j%3===0)fx.item('dot',[-12+.92*r*x,28+34*rand(10+j),134+.92*r*z],0xe7e1ed,Math.min(r*.6,137),.62*air,'fog')
  }
 }
 // Each set of floors sheds dust at its own impact site, away from the core.
 for(let [id,x,h,z] of struck){
  let dist=Math.hypot(x+12,z-134),age=t-dist/7.1,nx=(x+12)/dist,nz=(z-134)/dist
  if(age<=0)continue
  for(let k=0;k<3;k++){
   const dt=age-(43+9*k),offset=h*(.16+.17*k)
   if(dt>0&&dt<78)fx.dust(f-dt,[x+nx*offset,12,z+nz*offset],22+6*k,78,26)
  }
  for(let i=0;i<46;i++){
   let k=id*31+i,impact=i>=16
   let d=age-(impact?39+22*rand(k):13*rand(k)),v=Math.min(1,d/(impact?84:55))
   if(d<=0||v>=1)continue
   let lateral=(rand(k+7)-.5)*(60+99*v)
   let radial=(impact?12+h*.41*rand(k+9):4)+d*(1.4+rand(k+6)*2.2)
   let Y=impact?9+v*(34+rand(k+3)*111):h*(.32+rand(k+3)*.66)-v*29
   let pos=[x+radial*nx-lateral*nz,Y,z+radial*nz+lateral*nx]
   let size=(impact?50:33)*(1+v*1.63)
   let opacity=Math.min(1,v*7)*(1-v)**1.2
   fx.item('dot',pos,i%5?0xd1c8c4:0x675965,[size*1.34,size,1],opacity*(impact?.94:.54),'fog')
   if(!impact)fx.line([pos[0]-29*nx,Y+1,pos[2]-29*nz],pos,.65,W,.5*opacity,'burst','air')
  }
 }
}

