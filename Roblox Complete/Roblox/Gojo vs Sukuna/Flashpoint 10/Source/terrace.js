// One full pass above the outer parapet, then a descending follow to the
// ceremony. The orbit uses the same 61-degree reference lens as the street.
import {end} from './actors.js'
import {bank} from './ash.js'
const {sin,cos,PI}=Math
const seed=n=>{let v=sin(n*231.123+1456.51)*8957.01;return v-Math.floor(v)}
export function terrace(c,wide){
 const {f,e,u,lin,pulse,actors,orbit,fx,shot}=c

 if(f<481){
  // Complete the revolution before the lens tightens. Match the incoming
  // key tangents on the tighter camera that follows Ijichi down to the tiles.
  if(f<=450){
   let t=(f-360)/90,theta=t*2*PI
   const az=920-360*t
   const pitch=44-9*cos(theta)+4*sin(theta)
   const distance=127+4*cos(theta-.7)
   orbit(0,-3.7,-1.9,az,pitch,distance,wide,1.4*cos(theta+.7))
   e.orbit=[az,pitch,distance]
  }else{
   shot([441,0,-3.7,-1.9,596,34,128,wide,1.398],
        [450,0,-3.7,-1.9,560,35,127+4*cos(.7),wide,1.4*cos(.7)],
        [455,0,-3.45,-1.65,542,36.7,118.6,wide-.23,-.12],
        [463,0,-1.64,.26,520,42.1,61.5,75.1,-2],
        [471,-.07,.36,1.35,503,45.3,20.3,61.4,-.4],
        [481,-.27,.57,1.67,476,42,11.5,53,1],
        [500,-.62,.43,1.8,372,38,6.8,54,3],
        [521,-.52,.5,2.21,336,34,5.85,55,-1])
  }
  e.lockLens=true
  e.pan=0
  e.fog=.00139+.00111*u(450,481)
  e.blur=.37*pulse(467,5.7)
 }
 }
export function cursed(c){
 const {f,e,u,pulse,actors,fx}=c
 const {cloud}=bank(c)
 if(!actors.Ceremony.root.visible||f>=1178)return
 e.lead=actors.Ceremony.root
 // Curls advect up and back in world space. The white core stays on
 // Gojo's chest as the camera crosses his path and the wake lags behind.
 const p=end(actors.Ceremony,'chest'), [x,y,z]=p
 const spark=Math.max(pulse(362,2.6),pulse(383,2.3),pulse(405,2.7),
                      pulse(427,2.1),pulse(449,2.8),pulse(460,2.55),pulse(472,2.6))
 const breath=.5+.5*cos(.286*(f-361))
 const tail=(1-u(1156,1178))*u(346,360)
 const power=(.56+.205*breath+.72*spark+.12*u(478,505)+.12*u(870,1146))*tail
 const size=1-.70*u(450,481)+.32*u(529,571)-.32*u(582,610)
 const nearCharge=f>=858
 const scale=size*(.96+.18*breath+.22*spark)
 const far=1-u(456,476)
 e.spirit={p:p.map(t=>+t.toFixed(4)),pulse:+spark.toFixed(3),level:+power.toFixed(3)}
 if(f<494){
  e.charge=(.12+.058*spark)*tail+.34*u(423,505)
  e.flash=.137*spark*tail*size;e.tint=0x1582ff;e.point=p
 }else if(f<515)e.charge+=.46*(1-u(494,515))
 const wide=Math.max(far,.32*u(530,575)*(1-u(587,610)))
 fx.light([x,y+.18,z-.55],0x0054ff,(.74+wide*(84+116*spark))*power,2.8+8*wide)
 if(f<481)fx.light([x,y+1.16,z-1],0x149eff,28*power*size*size,6*size)
 fx.haze(p,0x043bff,16*scale,power*(nearCharge?.045:.11+.58*wide))
 fx.haze([x,y+.74,z],0x54e1ff,7*scale,power*(.32+.95*spark)*(.12+.88*wide))
 const lag=.88+.12*(1-u(424,454))
 for(let i=0;i<60;i++){
  const base=seed(i+1),age=(base+(f-360)*(.015+.011*seed(i+2)))%1
  const a=2*PI*seed(i+6)+age*1.74+.042*f
  const r=(1.11+age*(2.13+3.67*seed(i+132)))*size
  const h=age*(1.3+10.3*seed(75+i))*size
  const pos=[x+r*cos(a)+age*2.9*size,y*.49+h,z+r*sin(a)-age*size*lag*7.12]
  const w=(1.22+age*4.3)*(.65+.72*seed(i+7))*size
  const alpha=(.92+.18*breath+.15*spark)*tail*sin(age*PI)**1.25
  cloud(87+i,...pos,w,w*1.67,alpha*(i%4?.25:.34)*(nearCharge?.115:.32+.68*wide),i%3?0x010529:0x020e29,i%4?0x004cff:0x0cc4ff)
  if(i%4==0)fx.haze(pos,0x005aff,w*.87,(nearCharge?.085:.22)*alpha)
 }
 // Sharp, fleeting threads among the rising vapour. Keep the body and
 // the four cast silhouettes visible through the flashes.
 for(let i=0;i<38;i++){
  const a=seed(i)*6.28+f*.032,t=(seed(i+41)+(f-360)*(.02+.04*seed(i+121)))%1
  const d=(.73+t*4.87)*size
  const q=[x+cos(a)*d,y+.22+t*(1.84+4.4*seed(i+17))*size,z+sin(a)*d-.57*t]
  const op=sin(PI*t)*power*(nearCharge?.26:.51+.49*wide)
  const o=fx.line(q,[q[0]+.19*size*cos(a),q[1]+size*(.18+.53*seed(i+10)),q[2]+.2*size*sin(a)],.048*size,i%3?0x86ffff:0x0067ff,op,'burst','air')
  o.material.color.multiplyScalar(2.4)
 }
 if(spark>.045)for(let i=0;i<5;i++){
  const a=i*2*PI/5+f*.042,d=scale*(3+2*seed(i+3))
  const q=[x+cos(a)*.68,y+.35,z+sin(a)*.68],v=[x+cos(a)*d,y+d*(.34+seed(i*43+2)),z+sin(a)*d]
  fx.crack(q,v,0x63cfff,i+28,.085*size,spark*tail,.93*size,7)
  fx.haze(v,0x298cff,2.72*size,power*spark*.62)
 }
}
